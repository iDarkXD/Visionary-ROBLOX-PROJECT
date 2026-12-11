--[[
	Combat (ModuleScript, server only)

	Attacks of the players, with what they have in their hands (see ItemUse). The client of each
	one aims, and tells what it hit through the RemoteEvent Attack:

		Attack:FireServer(origin, hits)   -- hits: { { position, part? (of what it hit) }... }

	Nothing of that is believed without checking it. Then everybody else is told, so that they
	see and hear it, through the RemoteEvent Combat:

		"Shot", character, positions  -- Somebody else attacked.
		"Hit", isHead, isDead         -- The player who gets this hurt something.

	Through that one, clients ask for something too: "Reload" (see Magazines), and "Inspect" and
	"StopInspect", to look at the weapon in their hands. While they do, the attribute "Inspecting"
	of their character is since when, in time of the server; the clients move the hands (see
	HoldPoses) and stop on their own when it ends, or when they attack or change weapon.

	TODO: decision pending. Only zombies can be hurt for now; fights between players come later.
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local HeldItem = require(Shared:WaitForChild("HeldItem"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Fights = require(script.Parent.Fights)
local ItemUse = require(script.Parent.ItemUse)
local Magazines = require(script.Parent.Magazines)
local Zombies = require(script.Parent.Zombies)

local Combat = {}

local ZOMBIE_TAG = "Zombie"
local HEAD_DAMAGE = 2 -- Times the normal.
-- What is forgiven, because what each player sees is a little late.
local ORIGIN_DISTANCE = 16 -- From the player to where they say they shoot: the camera may be behind.
local HIT_DISTANCE = 9 -- From a zombie to where they say they hit it.
local WALL_DISTANCE = 2.5 -- From a wall to what is hit behind it.
local EARLY = 0.85 -- Share of the time between attacks that has to pass.
local HEARD_DISTANCE = 600
local PUSH = 14 -- Studs per second, of the one that kills.

local nextAttack = {} -- [player] = time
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

-- Returns whether it was in the head, and whether that was the end of it.
local function hurt(player, zombie, humanoid, damage, hit, direction)
	local isHead = hit.part.Name == "Head"
	humanoid:TakeDamage(damage * (isHead and HEAD_DAMAGE or 1))
	Zombies.Alert(zombie, player.Character)
	Fights.Join(player)
	local isDead = humanoid.Health <= 0
	if isDead and direction.Magnitude > 0.1 then
		zombie.HumanoidRootPart.AssemblyLinearVelocity += (direction.Unit + Vector3.yAxis * 0.3) * PUSH
	end
	return isHead, isDead
end

-- What the player has in their hands, if they can attack with it now.
local function weaponOf(player)
	local entry = ItemUse.GetReady(player)
	local attack = entry and ItemCatalog.ITEMS[entry.id].attack
	local now = os.clock()
	if not attack or now < (nextAttack[player] or 0) or attack.ammo and not Magazines.Shoot(player, entry) then
		return nil
	end
	-- A little early is fine, but not time after time.
	nextAttack[player] = math.max(now - attack.seconds * (1 - EARLY), nextAttack[player] or 0) + attack.seconds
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

	local positions = {}
	local anyHit, anyHead, anyDead = false, false, false
	for i = 1, attack.pellets or 1 do
		local hit = hits[i]
		if type(hit) ~= "table" or not isPoint(hit.position) then
			break
		end
		table.insert(positions, hit.position)
		local zombie, humanoid = zombieOf(hit.part)
		if zombie and (hit.position - origin).Magnitude < attack.reach + ORIGIN_DISTANCE
			and (zombie.HumanoidRootPart.Position - hit.position).Magnitude < HIT_DISTANCE
			and isClear(root.Position + Vector3.yAxis, hit.position) then
			local isHead, isDead = hurt(player, zombie, humanoid, attack.damage, hit, hit.position - origin)
			anyHit, anyHead, anyDead = true, anyHead or isHead, anyDead or isDead
		end
	end
	if anyHit then
		combatRemote:FireClient(player, "Hit", anyHead, anyDead)
	end

	for _, other in ipairs(Players:GetPlayers()) do
		local ears = other ~= player and other.Character and other.Character:FindFirstChild("HumanoidRootPart")
		if ears and (ears.Position - root.Position).Magnitude < HEARD_DISTANCE then
			combatRemote:FireClient(other, "Shot", player.Character, positions)
		end
	end
end

function Combat.Start()
	combatRemote = ReplicatedStorage:WaitForChild("Combat")
	combatRemote.OnServerEvent:Connect(function(player, what)
		local character = player.Character
		if what == "Reload" then
			Magazines.Reload(player)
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
