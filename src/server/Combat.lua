--[[
	Combat (ModuleScript, server only)

	Attacks of the players, with what they have in their hands (see ItemUse). The client of each
	one aims, and tells what it hit through the RemoteEvent Attack:

		Attack:FireServer(origin, hits)                   -- A blow. hits: { { position, part? } }
		Attack:FireServer(origin, nil, shot, directions)  -- A shot goes off. shot: a number of the
		                                                     client's; directions: one for each bullet
		Attack:FireServer(origin, hits, shot)             -- Its bullets have all stopped. hits:
			{ { position, part?, bullet (its number), stop? (where it stopped) }... }, in order

	The bullets fly, and go through what their penetration lets them (see Ballistics and, on the
	client, Bullets): what they go through makes them hurt less. Nothing of that is believed without
	checking it. What explodes (`blast` in its attack) also hurts every zombie that near where it
	stopped; what is quiet does not tell the zombies where the player is. Then everybody else is
	told, so that they see and hear it, through the RemoteEvent Combat:

		"Shot", character, origin?, directions?, sound?  -- Somebody else attacked: with a firearm,
		                                                     from there and towards those directions
		"Blast", position, radius     -- What somebody else shot exploded there.
		"Hit", isHead, isDead         -- The player who gets this hurt something.
		"Push", velocity              -- And this one is thrown by a blow (see Zombies).

	Through that one, clients ask for something too: "Reload", isEmpty (see Magazines), and "Inspect" and
	"StopInspect", to look at the weapon in their hands. While they do, the attribute "Inspecting"
	of their character is since when, in time of the server; the clients play the animation (see
	BodyChoices) and stop on their own when it ends, or when they attack or change weapon.

	The Sandworm and the worms that it calls (see Worms) are hurt like the zombies, but their bodies are
	other: where each piece is, what it stops and what comes off are asked to Worms.

	TODO: decision pending. Only zombies can be hurt for now; fights between players come later.
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local HeldItem = require(Shared:WaitForChild("HeldItem"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Ballistics = require(Shared:WaitForChild("Ballistics"))
local Perks = require(Shared:WaitForChild("Perks"))
local Damage = require(script.Parent.Damage)
local Fights = require(script.Parent.Fights)
local Hitboxes = require(script.Parent.Hitboxes)
local ItemUse = require(script.Parent.ItemUse)
local Magazines = require(script.Parent.Magazines)
local ShootingRange = require(script.Parent.ShootingRange)
local Worms = require(script.Parent.Worms)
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
local MELEE_MARGIN = 2.5 -- Studs: blows reach the middle of a body that much farther (see Weapons).
local BLAST_EDGE = 0.35 -- Share of the damage at the edge of an explosion; all of it in the middle.
-- Of the bullets that fly (see Ballistics and Bullets, on the client).
local LATE_SECONDS = 2 -- More than they take to fly all their reach, for what they say they hit to count.
local FORGOTTEN_SECONDS = 10
local MOST_HITS = 8 -- Of each bullet.
local PENETRATION_MARGIN = 0.4 -- Forgiven, because the walls are a little different for each one.

local nextAttack = {} -- [player] = time
local fired = {} -- [player] = { [shot] = { attack, from, at } }: the shots whose bullets fly.
local listeners = {}
local combatRemote

local function isPoint(value)
	return typeof(value) == "Vector3" and value.X == value.X and value.Y == value.Y and value.Z == value.Z
		and value.Magnitude < 1e6
end

-- The zombie, or the worm, of which that is a part, if it is alive.
local function zombieOf(part)
	if typeof(part) ~= "Instance" or not part:IsA("BasePart") then
		return nil
	end
	local model = part:FindFirstAncestorOfClass("Model")
	while model and not CollectionService:HasTag(model, ZOMBIE_TAG) and not Worms.Has(model) do
		model = model:FindFirstAncestorOfClass("Model")
	end
	local humanoid = model and model:FindFirstChildOfClass("Humanoid")
	if humanoid and humanoid.Health > 0 and model:FindFirstChild("HumanoidRootPart") then
		return model, humanoid
	end
	return nil
end

-- The bodies, which do not count as walls.
local function bodies()
	local list = CollectionService:GetTagged(ZOMBIE_TAG)
	for _, worm in ipairs(CollectionService:GetTagged(Worms.TAG)) do
		table.insert(list, worm)
	end
	for _, player in ipairs(Players:GetPlayers()) do
		table.insert(list, player.Character)
	end
	return list
end

-- Whether what they say they hit was there.
local function isAt(zombie, part, position)
	if Worms.Has(zombie) then
		return Worms.IsAt(zombie, part, position)
	end
	return (zombie.HumanoidRootPart.Position - position).Magnitude < HIT_DISTANCE
end

-- Whether nothing of the world is in the way.
local function isClear(from, to)
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = bodies()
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
	local isWorm, isMelee = Worms.Has(zombie), attack.ammo == nil
	local isHead, armor, hunters
	if isWorm then
		isHead, armor = Worms.Read(zombie, hit.part)
	else
		isHead = Hitboxes.PartOf(hit.part).Name == "Head"
	end
	local damage = Damage.Of(player, zombie, attack, { isHead = isHead, isUnaware = isUnaware and not isWorm, armor = armor })
	if isWorm then
		Worms.Hurt(zombie, player, hit.part, damage)
		hunters = Worms.GetHunters(zombie)
	else
		Zombies.Alert(zombie, player)
		hunters = Zombies.GetHunters(zombie)
		humanoid:TakeDamage(damage)
	end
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
	if isDead and not isWorm and direction.Magnitude > 0.1 then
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
	if not entry and ItemUse.CanPunch(player) then
		attack = ItemCatalog.FISTS
	end
	local now = os.clock()
	if not attack or now < (nextAttack[player] or 0) or attack.ammo and not Magazines.Shoot(player, entry) then
		return nil
	end
	-- A little early is fine, but not time after time.
	local seconds = attack.seconds / (1 + (attack.ammo and 0 or Perks.Share(player, "Quick Hands")))
	nextAttack[player] = math.max(now - seconds * (1 - EARLY), nextAttack[player] or 0) + seconds
	return attack
end

-- Who hears that player, but them.
local function hearers(player, root)
	local list = {}
	for _, other in ipairs(Players:GetPlayers()) do
		local ears = other ~= player and other.Character and other.Character:FindFirstChild("HumanoidRootPart")
		if ears and (ears.Position - root.Position).Magnitude < HEARD_DISTANCE then
			table.insert(list, other)
		end
	end
	return list
end

-- A blow, which hits at once.
local function onBlow(player, root, origin, hits)
	local attack = weaponOf(player)
	if not attack then
		return
	end
	if attack.ammo then
		return -- Firearms say when they fire, and then what their bullets hit (see onFire).
	end
	local positions = {}
	local anyHit, anyHead, anyDead = false, false, false
	local struck
	local reach = attack.reach * (1 + Perks.Share(player, "Long Arm"))
	local function land(zombie, humanoid, hit)
		local isHead, isDead = hurt(player, zombie, humanoid, attack, hit, hit.position - origin, not Zombies.IsAfter(zombie, player))
		anyHit, anyHead, anyDead = true, anyHead or isHead, anyDead or isDead
	end
	local hit = hits[1]
	if type(hit) == "table" and isPoint(hit.position) then
		table.insert(positions, hit.position)
		local zombie, humanoid = zombieOf(hit.part)
		if zombie and (hit.position - origin).Magnitude < reach + ORIGIN_DISTANCE + MELEE_MARGIN
			and isAt(zombie, hit.part, hit.position)
			and isClear(root.Position + Vector3.yAxis, hit.position) then
			struck = zombie
			land(zombie, humanoid, hit)
		end
	end
	if struck and Perks.Has(player, "Cleave") then
		for _, other in ipairs(sweep(player, root, attack, struck)) do
			land(zombieOf(other.part), other.part.Parent:FindFirstChildOfClass("Humanoid"), other)
		end
	end
	if anyHit then
		combatRemote:FireClient(player, "Hit", anyHead, anyDead)
	end
	for _, other in ipairs(hearers(player, root)) do
		combatRemote:FireClient(other, "Shot", player.Character)
	end
end

-- A firearm goes off: its bullets fly from there towards those directions, one for each.
local function onFire(player, root, origin, shot, directions)
	if type(shot) ~= "number" or type(directions) ~= "table" then
		return
	end
	local attack = weaponOf(player)
	if not attack or not attack.ammo then
		return
	end
	local now = os.clock()
	local own = fired[player] or {}
	fired[player] = own
	for id, old in pairs(own) do
		if now - old.at > FORGOTTEN_SECONDS then
			own[id] = nil
		end
	end
	-- Where the bullets start: where the player says, if nothing is in the way from their head (they
	-- may lean out, see Peek on the client); if not, from their head.
	local head = root.Position + Vector3.yAxis * 1.5
	local from = Ballistics.WallsBetween(head, origin, bodies()) == 0 and origin or head
	own[shot] = { attack = attack, from = from, at = now }
	if not attack.quiet then
		Zombies.Reveal(player)
		Worms.Hear(root.Position)
	end
	local seen = {}
	for i = 1, attack.pellets or 1 do
		local direction = directions[i]
		if isPoint(direction) and direction.Magnitude > 0.5 then
			table.insert(seen, direction.Unit)
		end
	end
	for _, other in ipairs(hearers(player, root)) do
		combatRemote:FireClient(other, "Shot", player.Character, origin, seen, attack.sound)
	end
end

-- All the bullets of a shot have stopped: what they hit, in order, and where they stopped. Each one
-- has the number of its bullet; what it went through before (see Ballistics) is worked out here.
local function onLand(player, root, shot, hits)
	local own = fired[player]
	local shotData = own and own[shot]
	if not shotData then
		return
	end
	own[shot] = nil
	local attack, from = shotData.attack, shotData.from
	if os.clock() - shotData.at > attack.reach / math.max(attack.velocity or 1000, 1) + LATE_SECONDS then
		return
	end
	local pellets = attack.pellets or 1
	local reach = attack.reach + ORIGIN_DISTANCE
	local ignore = bodies()
	local anyHit, anyHead, anyDead = false, false, false
	local isUnaware = {} -- [zombie] = whether it was not after them before this.
	local times = {} -- [zombie] = how many times it has been hit.
	local passed = {} -- [bullet] = bodies that it has gone through.
	local free = Perks.Of(player, "Piercing")
	local blastAt
	for i = 1, math.min(#hits, pellets * MOST_HITS) do
		local hit = hits[i]
		local bullet = type(hit) == "table" and hit.bullet
		if type(bullet) ~= "number" or bullet < 1 or bullet > pellets or not isPoint(hit.position)
			or (hit.position - from).Magnitude > reach then
			continue
		end
		local zombie, humanoid = zombieOf(hit.part)
		if zombie and (times[zombie] or 0) < pellets and isAt(zombie, hit.part, hit.position) then
			local before = passed[bullet] or 0
			local spent = Ballistics.WallsBetween(from, hit.position, ignore, WALL_DISTANCE)
				+ math.max(0, before - free) * Ballistics.BODY
			passed[bullet] = before + 1
			if spent <= (attack.penetration or 0) + PENETRATION_MARGIN then
				times[zombie] = (times[zombie] or 0) + 1
				if isUnaware[zombie] == nil then
					isUnaware[zombie] = not Zombies.IsAfter(zombie, player)
				end
				local share = Ballistics.Share(spent, attack.penetration or 0)
				local kept = attack
				if share < 1 then
					kept = table.clone(attack)
					kept.damage *= share
				end
				local isHead, isDead = hurt(player, zombie, humanoid, kept, hit, hit.position - from, isUnaware[zombie])
				anyHit, anyHead, anyDead = true, anyHead or isHead, anyDead or isDead
			end
		elseif hit.stop then
			if bullet == 1 then
				blastAt = hit.position
			end
			if not zombie then
				local isTarget, isMiddle = ShootingRange.Hit(hit.part)
				anyHit, anyHead = anyHit or isTarget, anyHead or isMiddle
			end
		end
	end
	if attack.blast and blastAt and isClear(from, blastAt) then
		Worms.Hear(blastAt, true)
		for _, zombie in ipairs(bodies()) do
			local torso, distance = zombie:FindFirstChild("UpperTorso"), nil
			if Worms.Has(zombie) then
				torso, distance = Worms.Nearest(zombie, blastAt)
			elseif torso then
				distance = (torso.Position - blastAt).Magnitude
			end
			local humanoid = torso and select(2, zombieOf(torso))
			if humanoid and distance < attack.blast and not times[zombie] then
				local share = 1 - (1 - BLAST_EDGE) * distance / attack.blast
				local splash = table.clone(attack)
				splash.damage *= share
				local isHead, isDead = hurt(player, zombie, humanoid, splash, { part = torso, position = torso.Position },
					torso.Position - blastAt, not Zombies.IsAfter(zombie, player))
				anyHit, anyHead, anyDead = true, anyHead or isHead, anyDead or isDead
			end
		end
		for _, other in ipairs(hearers(player, root)) do
			combatRemote:FireClient(other, "Blast", blastAt, attack.blast)
		end
	end
	if anyHit then
		combatRemote:FireClient(player, "Hit", anyHead, anyDead)
	end
end

-- origin: where it attacks from. A blow: hits = { what it hit }. A shot, when it goes off: hits =
-- nil, shot (a number of the client's own) and the directions of its bullets; and when they have
-- all stopped, hits and that number again.
local function onAttack(player, origin, hits, shot, directions)
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	if not root or not isPoint(origin) or (origin - root.Position).Magnitude > ORIGIN_DISTANCE then
		return
	end
	if shot ~= nil and hits == nil then
		onFire(player, root, origin, shot, directions)
	elseif shot ~= nil and type(hits) == "table" then
		onLand(player, root, shot, hits)
	elseif type(hits) == "table" then
		onBlow(player, root, origin, hits)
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
		fired[player] = nil
	end)
end

return Combat
