--[[
	Zombies (ModuleScript, server only)

	They come out around whoever leaves the safe zone, more of them and faster at night, wander
	until they see somebody, and go after them. They never enter the safe zone. Dead, some drop
	something (see LootTable).

		Zombies.Start()
		Zombies.Alert(zombie, character)  -- It goes after that one: it was hit by them.

	Each one is a model tagged "Zombie". The clients move its body (see BodyAnimator) and make it
	growl (see ZombieSounds); the attribute "Attacks" is how many times it has struck.

	TODO: decision pending. All these numbers are a first proposal for the team to balance.
]]

local CollectionService = game:GetService("CollectionService")
local Debris = game:GetService("Debris")
local PathfindingService = game:GetService("PathfindingService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local DayCycle = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("DayCycle"))
local Avatar = require(script.Parent.Avatar)
local Drops = require(script.Parent.Drops)
local Fights = require(script.Parent.Fights)
local LootTable = require(script.Parent.LootTable)
local Ragdoll = require(script.Parent.Ragdoll)
local TestWorld = require(script.Parent.TestWorld)
local WornModels = require(script.Parent.WornModels)

local Zombies = {}

local TAG = "Zombie"
local HEALTH = 100
local DAMAGE = 12
local ATTACK_RANGE, ATTACK_REACH = 5, 7 -- From where it attacks, and up to where it hits.
local STOP_DISTANCE = 3 -- It does not get nearer than this.
local CROWD_DISTANCE, CROWD_PUSH = 4, 3 -- They keep this far from one another, if they can.
local WIND_UP, COOLDOWN = 0.45, 1.5 -- Seconds.
local WALK_SPEED, CHASE_SPEED, NIGHT_CHASE_SPEED = 6, 13, 16.5
local SIGHT, NIGHT_SIGHT = 55, 75
local HIDDEN = { Crouch = 0.5, Prone = 0.35 } -- Times the sight, for who is in those stances.
local LOSE_DISTANCE, LOSE_SECONDS = 95, 8 -- When it gives up: farther, or without seeing them for that long.

local NEAR_PLAYER, MAX_BY_DAY, MAX_BY_NIGHT, MAX_TOTAL = 120, 4, 8, 30 -- How many within that distance of each player.
local SPAWN_SECONDS = 3
local SPAWN_DISTANCE = NumberRange.new(45, 85)
local SPAWN_ATTEMPTS = 6
local FORGET_DISTANCE = 170 -- They disappear with no player nearer than this.
local CORPSE_SECONDS = 8
local FALL_SECONDS = 0.7 -- What the body takes to fall: what it drops appears after that...
local DROP_DISTANCE = 30 -- ...on the ground, if it is not farther down than this.

local THINK_SECONDS = 0.15
local PATH_SECONDS = 1
local WANDER_RADIUS = 24
local WANDER_SECONDS = NumberRange.new(4, 10)
local EYES = Vector3.new(0, 1.5, 0)
local ZONE_MARGIN = 6 -- Studs.
local IN_VIEW_DISTANCE, IN_VIEW = 160, 0.2 -- Of a player, and the cosine of the angle from where they face.

local random = Random.new()
-- [model] = { humanoid, root, target (a character), seenAt, attackAt, thinkAt, wanderAt, path }
local zombies = {}
local count = 0
local folder

local SKINS = { Color3.fromRGB(112, 128, 92), Color3.fromRGB(126, 132, 108), Color3.fromRGB(98, 116, 96) }

local function flat(vector)
	return Vector3.new(vector.X, 0, vector.Z)
end

------------------------------------------------------------------------------- The world

local function livingRoot(character)
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	return humanoid and humanoid.Health > 0 and character:FindFirstChild("HumanoidRootPart") or nil
end

-- What can be attacked: { [character] = root }.
local function findPrey()
	local prey = {}
	for _, player in ipairs(Players:GetPlayers()) do
		local root = livingRoot(player.Character)
		if root and not TestWorld.IsSafePosition(root.Position) then
			prey[player.Character] = root
		end
	end
	return prey
end

-- Ignores bodies: only the world.
local function worldParams()
	local bodies = { folder }
	for _, player in ipairs(Players:GetPlayers()) do
		table.insert(bodies, player.Character)
	end
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = bodies
	params.RespectCanCollide = true
	return params
end

local function isNearSafeZone(position)
	for _, offset in ipairs({ Vector3.zero, Vector3.xAxis, -Vector3.xAxis, Vector3.zAxis, -Vector3.zAxis }) do
		if TestWorld.IsSafePosition(position + offset * ZONE_MARGIN) then
			return true
		end
	end
	return false
end

-- Whether some player could see it appear there.
local function isInView(position, params)
	for _, player in ipairs(Players:GetPlayers()) do
		local root = livingRoot(player.Character)
		local offset = root and position - root.Position
		if offset and offset.Magnitude < IN_VIEW_DISTANCE and offset.Unit:Dot(root.CFrame.LookVector) > IN_VIEW
			and not workspace:Raycast(root.Position + EYES, offset - EYES, params) then
			return true
		end
	end
	return false
end

-- A spot around there where one can stand, out of everybody's sight, or nil.
local function findGround(around)
	local angle = random:NextNumber(0, 2 * math.pi)
	local distance = random:NextNumber(SPAWN_DISTANCE.Min, SPAWN_DISTANCE.Max)
	local above = around + Vector3.new(math.cos(angle) * distance, 30, math.sin(angle) * distance)
	local params = worldParams()
	local hit = workspace:Raycast(above, Vector3.new(0, -80, 0), params)
	if not hit or hit.Normal.Y < 0.7 or hit.Material == Enum.Material.Water or isNearSafeZone(hit.Position + EYES) then
		return nil
	elseif workspace:Raycast(hit.Position + Vector3.new(0, 0.5, 0), Vector3.new(0, 6, 0), params) then
		return nil -- No room for the head.
	elseif isInView(hit.Position + EYES, params) then
		return nil
	end
	return hit.Position
end

------------------------------------------------------------------------------- Coming and going

local function newBody()
	local body = Avatar.NewBody()
	body.Name = "Zombie"
	local skin = SKINS[random:NextInteger(1, #SKINS)]
	for _, part in ipairs(body:GetDescendants()) do
		if part:IsA("BasePart") then
			part.Color = skin
		elseif part:IsA("Decal") then
			part:Destroy() -- The smile.
		end
	end
	local humanoid = body:FindFirstChildOfClass("Humanoid")
	humanoid.MaxHealth, humanoid.Health = HEALTH, HEALTH
	humanoid.WalkSpeed = WALK_SPEED
	humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	humanoid.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	for _, state in ipairs({ "Climbing", "FallingDown", "Ragdoll", "Seated", "PlatformStanding" }) do
		humanoid:SetStateEnabled(Enum.HumanoidStateType[state], false)
	end
	local clothes = WornModels.Wear("Zombie")
	clothes.Name = "Worn"
	WornModels.Attach(clothes, body)
	clothes.Parent = body
	return body, humanoid
end

local function forget(model)
	if zombies[model] then
		zombies[model] = nil
		count -= 1
	end
end

local function drop(model)
	local entry = LootTable.RollZombie()
	if entry then
		task.wait(FALL_SECONDS)
		local torso = model:FindFirstChild("Torso")
		if torso and torso:IsDescendantOf(workspace) then
			local ground = workspace:Raycast(torso.Position, Vector3.new(0, -DROP_DISTANCE, 0), worldParams())
			if ground then
				Drops.Place(entry, ground.Position)
			end
		end
	end
end

local function spawnAt(ground)
	local model, humanoid = newBody()
	local root = model:FindFirstChild("HumanoidRootPart")
	local turn = CFrame.Angles(0, random:NextNumber(0, 2 * math.pi), 0)
	model:PivotTo(CFrame.new(ground + Vector3.new(0, 3.2, 0)) * turn * root.CFrame:ToObjectSpace(model:GetPivot()))
	zombies[model] = { humanoid = humanoid, root = root, seenAt = 0, attackAt = 0, thinkAt = 0, wanderAt = 0 }
	count += 1
	CollectionService:AddTag(model, TAG)
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	model.Parent = folder
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") and part:CanSetNetworkOwnership() then
			part:SetNetworkOwner(nil)
			break
		end
	end
	Ragdoll.Watch(model)
	humanoid.Died:Once(function()
		forget(model)
		Debris:AddItem(model, CORPSE_SECONDS)
		drop(model)
	end)
	model.Destroying:Once(function()
		forget(model)
	end)
end

local function populate()
	local wanted = DayCycle.IsNight() and MAX_BY_NIGHT or MAX_BY_DAY
	for _, preyRoot in pairs(findPrey()) do
		local near = 0
		for _, data in pairs(zombies) do
			if (data.root.Position - preyRoot.Position).Magnitude < NEAR_PLAYER then
				near += 1
			end
		end
		if near < wanted and count < MAX_TOTAL then
			for _ = 1, SPAWN_ATTEMPTS do
				local ground = findGround(preyRoot.Position)
				if ground then
					spawnAt(ground)
					break
				end
			end
		end
	end
end

local function removeFarAway()
	for model, data in pairs(table.clone(zombies)) do
		local isNear = false
		for _, player in ipairs(Players:GetPlayers()) do
			local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
			isNear = isNear or root ~= nil and (root.Position - data.root.Position).Magnitude < FORGET_DISTANCE
		end
		if not isNear or not data.root:IsDescendantOf(workspace) then
			model:Destroy()
		end
	end
end

------------------------------------------------------------------------------- Thinking

local function canSee(data, root, params)
	local from = data.root.Position + EYES
	return workspace:Raycast(from, root.Position - from, params) == nil
end

-- The one to go after: the one it was after, or the nearest it sees.
local function chooseTarget(data, prey, params, now)
	local position = data.root.Position
	local current = data.target and prey[data.target]
	if current and (current.Position - position).Magnitude < LOSE_DISTANCE then
		if canSee(data, current, params) then
			data.seenAt = now
		end
		if now - data.seenAt < LOSE_SECONDS then
			return data.target, current
		end
	end
	local sight = DayCycle.IsNight() and NIGHT_SIGHT or SIGHT
	local best, bestRoot, bestDistance
	for character, root in pairs(prey) do
		local distance = (root.Position - position).Magnitude
		local limit = sight * (HIDDEN[character:GetAttribute("Stance")] or 1)
		if distance < limit and distance < (bestDistance or math.huge) and canSee(data, root, params) then
			best, bestRoot, bestDistance = character, root, distance
		end
	end
	if best then
		data.seenAt = now
	end
	return best, bestRoot
end

local function findPath(data, goal, now)
	if data.finding or now - (data.foundAt or 0) < PATH_SECONDS then
		return
	end
	data.finding = true
	task.spawn(function()
		local path = PathfindingService:CreatePath({ AgentRadius = 1.6, AgentHeight = 5, AgentCanJump = true })
		local ok = pcall(path.ComputeAsync, path, data.root.Position, goal)
		data.finding, data.foundAt = false, os.clock()
		if ok and path.Status == Enum.PathStatus.Success then
			data.path, data.step = path:GetWaypoints(), 2
		else
			data.path = nil
		end
	end)
end

-- Around the obstacles.
local function followPath(data, goal, now)
	findPath(data, goal, now)
	local waypoint = data.path and data.path[data.step]
	if not waypoint then
		data.humanoid:MoveTo(goal)
		return
	end
	local offset = waypoint.Position - data.root.Position
	if Vector3.new(offset.X, 0, offset.Z).Magnitude < 2.5 then
		data.step += 1
	end
	if waypoint.Action == Enum.PathWaypointAction.Jump then
		data.humanoid.Jump = true
	end
	data.humanoid:MoveTo(waypoint.Position)
end

local function strike(model, data, character)
	data.attackAt = os.clock()
	model:SetAttribute("Attacks", (model:GetAttribute("Attacks") or 0) + 1)
	task.wait(WIND_UP)
	local root = livingRoot(character)
	if root and data.humanoid.Health > 0 and not TestWorld.IsSafePosition(root.Position)
		and (root.Position - data.root.Position).Magnitude < ATTACK_REACH then
		character:FindFirstChildOfClass("Humanoid"):TakeDamage(DAMAGE)
		Fights.Join(Players:GetPlayerFromCharacter(character))
	end
end

-- Where the other zombies push it.
local function pushOf(data)
	local push = Vector3.zero
	for _, other in pairs(zombies) do
		local offset = flat(data.root.Position - other.root.Position)
		local distance = offset.Magnitude
		if other ~= data and distance < CROWD_DISTANCE and distance > 0.01 then
			push += offset / distance * (1 - distance / CROWD_DISTANCE)
		end
	end
	return push * CROWD_PUSH
end

local function chase(model, data, character, root, params, now)
	local humanoid = data.humanoid
	humanoid.WalkSpeed = DayCycle.IsNight() and NIGHT_CHASE_SPEED or CHASE_SPEED
	local position = data.root.Position
	local distance = (root.Position - position).Magnitude
	local toward = flat(root.Position - position)
	local sees = canSee(data, root, params)
	local attacks = sees and distance < ATTACK_RANGE
	humanoid.AutoRotate = not attacks
	if attacks and toward.Magnitude > 0.1 then
		data.root.CFrame = data.root.CFrame:Lerp(CFrame.lookAlong(position, toward), 0.5)
	end
	if sees then
		data.path = nil
		-- A little ahead of them, or it would always arrive where they were.
		local goal = root.Position + flat(root.AssemblyLinearVelocity) * 0.2 + pushOf(data)
		if toward.Magnitude > 0.1 then
			goal -= toward.Unit * STOP_DISTANCE
		end
		humanoid:MoveTo(goal)
	else
		followPath(data, root.Position, now)
	end
	if attacks and now - data.attackAt > COOLDOWN then
		task.spawn(strike, model, data, character)
	end

	-- It jumps when something stops it.
	if distance > ATTACK_RANGE and data.lastPosition and (position - data.lastPosition).Magnitude < 0.3 then
		data.stuck = (data.stuck or 0) + 1
		if data.stuck > 4 then
			humanoid.Jump = true
			data.stuck = 0
		end
	else
		data.stuck = 0
	end
	data.lastPosition = position
end

local function wander(data, now)
	data.humanoid.WalkSpeed = WALK_SPEED
	data.humanoid.AutoRotate = true
	if now < data.wanderAt then
		return
	end
	data.wanderAt = now + random:NextNumber(WANDER_SECONDS.Min, WANDER_SECONDS.Max)
	local goal = data.root.Position + random:NextUnitVector() * Vector3.new(WANDER_RADIUS, 0, WANDER_RADIUS)
	if not isNearSafeZone(goal) then
		data.humanoid:MoveTo(goal)
	end
end

-- Out of the safe zone by the nearest side: away from where it is safe.
local function leaveSafeZone(data)
	local position = data.root.Position
	for _, distance in ipairs({ 10, 20, 40, 70 }) do
		for i = 1, 8 do
			local angle = i / 8 * 2 * math.pi
			local goal = position + Vector3.new(math.cos(angle), 0, math.sin(angle)) * distance
			if not isNearSafeZone(goal) then
				data.humanoid:MoveTo(goal)
				return
			end
		end
	end
end

local function think(model, data, prey, params, now)
	if TestWorld.IsSafePosition(data.root.Position) then
		data.target = nil
		leaveSafeZone(data)
		return
	end
	local character, root = chooseTarget(data, prey, params, now)
	if character then
		chase(model, data, character, root, params, now)
	else
		if data.target then
			data.path, data.wanderAt = nil, 0 -- It has just lost them.
		end
		wander(data, now)
	end
	data.target = character
end

-------------------------------------------------------------------------------

function Zombies.Alert(zombie, character)
	local data = zombies[zombie]
	if data and not data.target then
		data.target, data.seenAt = character, os.clock()
	end
end

function Zombies.Start()
	folder = Instance.new("Folder")
	folder.Name = "Zombies"
	folder.Parent = workspace

	task.spawn(function()
		while true do
			task.wait(SPAWN_SECONDS)
			removeFarAway()
			populate()
		end
	end)
	task.spawn(function()
		while true do
			task.wait(THINK_SECONDS)
			if next(zombies) then
				local prey, params, now = findPrey(), worldParams(), os.clock()
				for model, data in pairs(zombies) do
					if data.humanoid.Health > 0 and data.root:IsDescendantOf(workspace) then
						think(model, data, prey, params, now)
					end
				end
			end
		end
	end)
end

return Zombies
