--[[
	Combat (ModuleScript, server only)

	Attacks of the players, with what they have in their hands (see ItemUse). The client of each
	one aims, and tells what it hit through the RemoteEvent Attack:

		Attack:FireServer(origin, hits)   -- hits: { { position, part? (of what it hit) }... }

	Nothing of that is believed without checking it. What explodes (`blast` in its attack) also
	hurts every zombie that near where it hit; what is quiet does not tell the zombies where the
	player is. Then everybody else is told, so that they see and hear it, through the RemoteEvent
	Combat:

		"Shot", character, positions, sound, blast  -- Somebody else attacked.
		"Hit", isHead, isDead         -- The player who gets this hurt something.
		"Push", velocity              -- And this one is thrown by a blow (see Zombies).

	Through that one, clients ask for something too: "Reload", isEmpty (see Magazines), and "Inspect" and
	"StopInspect", to look at the weapon in their hands. While they do, the attribute "Inspecting"
	of their character is since when, in time of the server; the clients play the animation (see
	BodyChoices) and stop on their own when it ends, or when they attack or change weapon.

	TODO: decision pending. Only zombies can be hurt for now; fights between players come later.
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local HeldItem = require(Shared:WaitForChild("HeldItem"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Perks = require(Shared:WaitForChild("Perks"))
local Damage = require(script.Parent.Damage)
local Fights = require(script.Parent.Fights)
local ItemUse = require(script.Parent.ItemUse)
local Magazines = require(script.Parent.Magazines)
local ShootingRange = require(script.Parent.ShootingRange)
local Zombies = require(script.Parent.Zombies)

local Combat = {}

local ZOMBIE_TAG = "Zombie"
-- What is forgiven, because what each player sees is a little late.
local ORIGIN_DISTANCE = 16 -- From the player to where they say they shoot: the camera may be behind.
local HIT_DISTANCE = 12 -- From a zombie to where they say they hit it.
local WALL_DISTANCE = 2.5 -- From a wall to what is hit behind it.
local EARLY = 0.85 -- Share of the time between attacks that has to pass.
local HEARD_DISTANCE = 600
local PUSH = 14 -- Studs per second, of the one that kills.
local SWEEP = math.rad(65) -- A blow that hits several, hits those within that angle.
local SWEEP_MARGIN = 1.5 -- Studs.
local BLAST_EDGE = 0.35 -- Share of the damage at the edge of an explosion; all of it in the middle.

local nextAttack = {} -- [player] = time
local listeners = {}
local combatRemote

local function isPoint(value)
	return typeof(value) == "Vector3" and value.X == value.X and value.Y == value.Y and value.Z == value.Z
		and value.Magnitude < 1e6
end

-- The zombie of which that is a part, if it is alive.
local function zombieOf(part)
	if typeof(part) ~= "Instance" or not part:IsA("BasePart") then
		return nil
	end
	local model = part:FindFirstAncestorOfClass("Model")
	while model and not CollectionService:HasTag(model, ZOMBIE_TAG) do
		model = model:FindFirstAncestorOfClass("Model")
	end
	local humanoid = model and model:FindFirstChildOfClass("Humanoid")
	if humanoid and humanoid.Health > 0 and model:FindFirstChild("HumanoidRootPart") then
		return model, humanoid
	end
	return nil
end

-- Whether nothing of the world is in the way.
local function isClear(from, to)
	local bodies = CollectionService:GetTagged(ZOMBIE_TAG)
	for _, player in ipairs(Players:GetPlayers()) do
		table.insert(bodies, player.Character)
	end
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = bodies
	params.RespectCanCollide = true
	local hit = workspace:Raycast(from, to - from, params)
	return hit == nil or (hit.Position - to).Magnitude < WALL_DISTANCE
end

-- The skills of those who strike with a blade, once it has hit that zombie.
local function afterBlow(player, zombie, isDead, direction)
	local shove = Perks.Of(player, "Shove")
	local away = direction * Vector3.new(1, 0, 1)
	if isDead then
		local own = player.Character:FindFirstChildOfClass("Humanoid")
		own.Health = math.min(own.MaxHealth, own.Health + Perks.Of(player, "Bloodthirst"))
	elseif shove > 0 and away.Magnitude > 0.1 then
		Zombies.Shove(zombie, away.Unit * shove)
	end
end

-- Returns whether it was in the head, and whether that was the end of it.
local function hurt(player, zombie, humanoid, attack, hit, direction, isUnaware)
	local isHead, isMelee = hit.part.Name == "Head", attack.ammo == nil
	local damage = Damage.Of(player, zombie, attack, { isHead = isHead, isUnaware = isUnaware })
	Zombies.Alert(zombie, player)
	local hunters = Zombies.GetHunters(zombie)
	humanoid:TakeDamage(damage)
	Fights.Join(player)
	local isDead = humanoid.Health <= 0
	if isMelee then
		afterBlow(player, zombie, isDead, direction)
	end
	if isDead then
		Damage.OnKill(player)
		for _, listener in ipairs(listeners) do
			task.spawn(listener, player, zombie, { isHead = isHead, isMelee = isMelee, hunters = hunters })
		end
	end
	if isDead and direction.Magnitude > 0.1 then
		zombie.HumanoidRootPart.AssemblyLinearVelocity += (direction.Unit + Vector3.yAxis * 0.3) * PUSH
	end
	return isHead, isDead
end

-- The other zombies that a blow hits, for those who can hit several: the nearest ones in front, as
-- hits (see onAttack).
local function sweep(player, root, attack, struck)
	local found = {}
	local reach = attack.reach * (1 + Perks.Share(player, "Long Arm")) + SWEEP_MARGIN
	local toward = (struck.HumanoidRootPart.Position - root.Position) * Vector3.new(1, 0, 1)
	for _, zombie in ipairs(CollectionService:GetTagged(ZOMBIE_TAG)) do
		local torso = zombie:FindFirstChild("UpperTorso")
		if zombie ~= struck and torso and zombieOf(torso) then
			local offset = torso.Position - root.Position
			if offset.Magnitude < reach and (offset * Vector3.new(1, 0, 1)):Angle(toward) < SWEEP
				and isClear(root.Position + Vector3.yAxis, torso.Position) then
				table.insert(found, { part = torso, position = torso.Position, distance = offset.Magnitude })
			end
		end
	end
	table.sort(found, function(a, b)
		return a.distance < b.distance
	end)
	return { table.unpack(found, 1, Perks.Of(player, "Cleave")) }
end

-- What the player has in their hands, if they can attack with it now.
local function weaponOf(player)
	local entry = ItemUse.GetReady(player)
	local attack = entry and ItemCatalog.GetAttack(entry)
	local now = os.clock()
	if not attack or now < (nextAttack[player] or 0) or attack.ammo and not Magazines.Shoot(player, entry) then
		return nil
	end
	-- A little early is fine, but not time after time.
	local seconds = attack.seconds / (1 + (attack.ammo and 0 or Perks.Share(player, "Quick Hands")))
	nextAttack[player] = math.max(now - seconds * (1 - EARLY), nextAttack[player] or 0) + seconds
	return attack
end

local function onAttack(player, origin, hits)
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	if not root or not isPoint(origin) or type(hits) ~= "table" or (origin - root.Position).Magnitude > ORIGIN_DISTANCE then
		return
	end
	local attack = weaponOf(player)
	if not attack then
		return
	end

	if not attack.quiet then
		Zombies.Reveal(player)
	end
	local positions = {}
	local anyHit, anyHead, anyDead = false, false, false
	local isUnaware = {} -- [zombie] = whether it was not after them before this.
	local times = {} -- [zombie] = how many times it has been hit.
	local struck
	local pellets, isMelee = attack.pellets or 1, attack.ammo == nil
	local reach = attack.reach * (1 + (isMelee and Perks.Share(player, "Long Arm") or 0))
	local function land(zombie, humanoid, hit)
		if isUnaware[zombie] == nil then
			isUnaware[zombie] = not Zombies.IsAfter(zombie, player)
		end
		local isHead, isDead = hurt(player, zombie, humanoid, attack, hit, hit.position - origin, isUnaware[zombie])
		anyHit, anyHead, anyDead = true, anyHead or isHead, anyDead or isDead
	end
	for i = 1, pellets * (1 + (isMelee and 0 or Perks.Of(player, "Piercing"))) do
		local hit = hits[i]
		if type(hit) ~= "table" or not isPoint(hit.position) then
			break
		end
		table.insert(positions, hit.position)
		local zombie, humanoid = zombieOf(hit.part)
		if zombie and (times[zombie] or 0) < pellets
			and (hit.position - origin).Magnitude < reach + ORIGIN_DISTANCE
			and (zombie.HumanoidRootPart.Position - hit.position).Magnitude < HIT_DISTANCE
			and isClear(root.Position + Vector3.yAxis, hit.position) then
			times[zombie] = (times[zombie] or 0) + 1
			struck = zombie
			land(zombie, humanoid, hit)
		elseif not zombie and not isMelee then
			local isTarget, isMiddle = ShootingRange.Hit(hit.part)
			anyHit, anyHead = anyHit or isTarget, anyHead or isMiddle
		end
	end
	local blastAt = attack.blast and positions[1]
	if blastAt and (blastAt - origin).Magnitude < reach + ORIGIN_DISTANCE and isClear(root.Position + Vector3.yAxis, blastAt) then
		for _, zombie in ipairs(CollectionService:GetTagged(ZOMBIE_TAG)) do
			local torso = zombie:FindFirstChild("UpperTorso")
			local humanoid = torso and select(2, zombieOf(torso))
			local distance = torso and (torso.Position - blastAt).Magnitude
			if humanoid and distance < attack.blast and not times[zombie] then
				local share = 1 - (1 - BLAST_EDGE) * distance / attack.blast
				local splash = table.clone(attack)
				splash.damage *= share
				local isHead, isDead = hurt(player, zombie, humanoid, splash, { part = torso, position = torso.Position },
					torso.Position - blastAt, not Zombies.IsAfter(zombie, player))
				anyHit, anyHead, anyDead = true, anyHead or isHead, anyDead or isDead
			end
		end
	else
		blastAt = nil
	end
	if struck and isMelee and Perks.Has(player, "Cleave") then
		for _, hit in ipairs(sweep(player, root, attack, struck)) do
			land(zombieOf(hit.part), hit.part.Parent:FindFirstChildOfClass("Humanoid"), hit)
		end
	end
	if anyHit then
		combatRemote:FireClient(player, "Hit", anyHead, anyDead)
	end

	for _, other in ipairs(Players:GetPlayers()) do
		local ears = other ~= player and other.Character and other.Character:FindFirstChild("HumanoidRootPart")
		if ears and (ears.Position - root.Position).Magnitude < HEARD_DISTANCE then
			combatRemote:FireClient(other, "Shot", player.Character, positions, attack.sound, blastAt and attack.blast)
		end
	end
end

-- Calls listener(player, zombie, how) whenever somebody kills one. how: { isHead, isMelee, hunters
-- (list of the players who have hurt it) }.
function Combat.OnKill(listener)
	table.insert(listeners, listener)
end

function Combat.Start()
	combatRemote = ReplicatedStorage:WaitForChild("Combat")
	combatRemote.OnServerEvent:Connect(function(player, what, saysEmpty)
		local character = player.Character
		if what == "Reload" then
			Magazines.Reload(player, saysEmpty == true)
		elseif what == "Inspect" and character and not character:GetAttribute("Reloading") then
			local held = HeldItem.Of(character)
			local item = held and ItemCatalog.ITEMS[held:GetAttribute("ItemId")]
			if item and item.attack then
				character:SetAttribute("Inspecting", workspace:GetServerTimeNow())
			end
		elseif what == "StopInspect" and character then
			character:SetAttribute("Inspecting", nil)
		end
	end)
	ReplicatedStorage:WaitForChild("Attack").OnServerEvent:Connect(onAttack)
	Players.PlayerRemoving:Connect(function(player)
		nextAttack[player] = nil
	end)
end

return Combat
