--[[
	Zombies (ModuleScript, server only)

	They come out around whoever leaves the safe zone, more of them and faster at night, wander
	until they see somebody, and go after them. They never enter the safe zone. Dead, some leave a
	bag (see LootTable). Every night a Juggernaut comes out too, and it knows where to go.

		Zombies.Start()
		Zombies.Alert(zombie, player)  -- They hurt it: it goes after them.
		Zombies.GetHunters(zombie)     -> list of the players who have hurt it
		Zombies.IsAfter(zombie, player) -> whether it is going after them
		Zombies.Shove(zombie, velocity) -- Along the ground, for a moment. The Juggernaut is too heavy.
		Zombies.Reveal(player)         -- They have attacked: those that cannot be noticed are, for a while.

	Each one is a model tagged "Zombie". The clients move its body (see BodyAnimator), make it
	growl (see ZombieSounds) and show the Juggernaut (see Juggernauts). Its attributes:
		Kind      a name of ZombieKinds
		Armor     share of the damage that its body does not take
		Attacks   how many times it has struck
		WindUp    from starting to strike to hitting, in seconds (see ZombieKinds)
		Chasing   it is going after somebody
		Charges   how many times it has got ready to charge
		GoneAt    dead, when its body disappears, in server time (workspace:GetServerTimeNow())

	TODO: decision pending. All these numbers are a first proposal for the team to balance.
]]

local CollectionService = game:GetService("CollectionService")
local Debris = game:GetService("Debris")
local PathfindingService = game:GetService("PathfindingService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Currencies = require(Shared:WaitForChild("Currencies"))
local DayCycle = require(Shared:WaitForChild("DayCycle"))
local Perks = require(Shared:WaitForChild("Perks"))
local Avatar = require(script.Parent.Avatar)
local Drops = require(script.Parent.Drops)
local Fights = require(script.Parent.Fights)
local Harm = require(script.Parent.Harm)
local LootTable = require(script.Parent.LootTable)
local PlayerInventory = require(script.Parent.PlayerInventory)
local Ragdoll = require(script.Parent.Ragdoll)
local TestWorld = require(script.Parent.TestWorld)
local WornModels = require(script.Parent.WornModels)
local ZombieKinds = require(script.Parent.ZombieKinds)

local Zombies = {}

local TAG = "Zombie"
local CROWD_DISTANCE, CROWD_PUSH = 4, 3 -- They keep this far from one another, if they can.
local HIDDEN = { Crouch = 0.5, Prone = 0.35 } -- Times the sight, for who is in those stances.
local REVEALED_SECONDS = 10
local SHOVE_SECONDS = 0.2

local NEAR_PLAYER, MAX_BY_DAY, MAX_BY_NIGHT, MAX_TOTAL = 120, 4, 8, 30 -- How many within that distance of each player.
local SPAWN_SECONDS = 3
local SPAWN_DISTANCE = NumberRange.new(45, 85)
local SPAWN_ATTEMPTS = 6
local JUGGERNAUT_CHANCE = 0.06 -- Of coming out, each time that zombies do, at night.
local JUGGERNAUT_DISTANCE = NumberRange.new(70, 110)
local JUGGERNAUT_NEWS = "A Juggernaut is out there tonight"
local CORPSE_SECONDS = 8
-- Where its arms are when it falls, if it was going after somebody: up to the front, as the
-- clients show them (see poseZombieArm in BodyAnimator). If not, they hang as at rest.
local REACHING = {
	{ "RightShoulder", CFrame.Angles(math.rad(78), 0, 0) },
	{ "RightElbow", CFrame.Angles(math.rad(14), 0, 0) },
	{ "LeftShoulder", CFrame.Angles(math.rad(62), 0, 0) },
	{ "LeftElbow", CFrame.Angles(math.rad(34), 0, 0) },
}
local FALL_SECONDS = 0.7 -- What the body takes to fall: its bag appears after that...
local DROP_DISTANCE = 30 -- ...on the ground, if it is not farther down than this.

local THINK_SECONDS = 0.15
local PATH_SECONDS = 1
local WANDER_RADIUS = 24
local WANDER_SECONDS = NumberRange.new(4, 10)
local EYES = Vector3.new(0, 1.5, 0)
local ZONE_MARGIN = 6 -- Studs.
local IN_VIEW_DISTANCE, IN_VIEW = 160, 0.2 -- Of a player, and the cosine of the angle from where they face.

local random = Random.new()
-- [model] = { humanoid, root, kind (of ZombieKinds), target (a character), hunters ({ [player] =
-- true }), seenAt, attackAt, wanderAt, path, chargeAt and chargeEnds (while it charges), restUntil }
local zombies = {}
local count = 0
local juggernaut -- The one there is, or nil.
local wasNight, isJuggernautOver = false, false -- Over for tonight.
local revealed = {} -- [player] = until when. See Zombies.Reveal.
local combatRemote
local folder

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
local function findGround(around, distances)
	local angle = random:NextNumber(0, 2 * math.pi)
	local distance = random:NextNumber(distances.Min, distances.Max)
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

local function newBody(kindName)
	local kind = ZombieKinds[kindName]
	local body = Avatar.NewBody()
	body.Name = kindName
	body:SetAttribute("Kind", kindName)
	body:SetAttribute("Armor", kind.armor)
	body:SetAttribute("WindUp", kind.windUp)
	local skin = kind.skins[random:NextInteger(1, #kind.skins)]
	for _, part in ipairs(body:GetDescendants()) do
		if part:IsA("BasePart") then
			part.Color = skin
		elseif part:IsA("Decal") then
			part:Destroy() -- The smile.
		end
	end
	local humanoid = body:FindFirstChildOfClass("Humanoid")
	humanoid.MaxHealth, humanoid.Health = kind.health, kind.health
	humanoid.WalkSpeed = kind.walk
	humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	humanoid.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	for _, state in ipairs({ "Climbing", "FallingDown", "Ragdoll", "Seated", "PlatformStanding" }) do
		humanoid:SetStateEnabled(Enum.HumanoidStateType[state], false)
	end
	local clothes = WornModels.Wear(kind.clothes)
	clothes.Name = "Worn"
	WornModels.Attach(clothes, body)
	clothes.Parent = body
	body:ScaleTo(kind.scale)
	return body, humanoid
end

local function forget(model)
	if zombies[model] then
		zombies[model] = nil
		count -= 1
	end
	if model == juggernaut then
		juggernaut = nil
	end
end

local function leaveBag(model, kindName, hunters)
	local entries, virions = LootTable.RollBag(kindName, hunters)
	if entries then
		task.wait(FALL_SECONDS)
		local torso = model:FindFirstChild("UpperTorso")
		if torso and torso:IsDescendantOf(workspace) then
			local ground = workspace:Raycast(torso.Position, Vector3.new(0, -DROP_DISTANCE, 0), worldParams())
			if ground then
				Drops.Place(entries, ground.Position, { virions = virions, scale = ZombieKinds[kindName].bagScale })
			end
		end
	end
end

local function payBounty(hunters, usual, what)
	for _, player in ipairs(hunters) do
		local bounty = math.round(usual * (1 + Perks.Share(player, "Bounty")))
		if PlayerInventory.AddMoney(player, "Virions", bounty, what) then
			PlayerInventory.Notify(player, "+" .. Currencies.Name(bounty, "Virions"), true)
		end
	end
end

local function spawnAt(ground, kindName)
	local kind = ZombieKinds[kindName]
	local model, humanoid = newBody(kindName)
	local root = model:FindFirstChild("HumanoidRootPart")
	local turn = CFrame.Angles(0, random:NextNumber(0, 2 * math.pi), 0)
	model:PivotTo(CFrame.new(ground + Vector3.new(0, 3.2 * kind.scale, 0)) * turn * root.CFrame:ToObjectSpace(model:GetPivot()))
	local data = { humanoid = humanoid, root = root, kind = kind, hunters = {}, seenAt = 0, attackAt = 0, wanderAt = 0, restUntil = 0 }
	zombies[model] = data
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
	Ragdoll.Watch(model, function()
		return model:GetAttribute("Chasing") and kind == ZombieKinds.Zombie and REACHING or nil
	end)
	humanoid.Died:Once(function()
		local hunters = Zombies.GetHunters(model)
		forget(model)
		Debris:AddItem(model, CORPSE_SECONDS)
		model:SetAttribute("GoneAt", workspace:GetServerTimeNow() + CORPSE_SECONDS)
		if kind.bounty then
			payBounty(hunters, kind.bounty, kindName .. " bounty")
		end
		leaveBag(model, kindName, hunters)
	end)
	model.Destroying:Once(function()
		forget(model)
	end)
	return model, data
end

-- At night, one, near somebody. Once it is dead, no more until the next night.
local function summonJuggernaut()
	local isNight = DayCycle.IsNight()
	if isNight ~= wasNight then
		wasNight, isJuggernautOver = isNight, false
	end
	if not isNight or juggernaut or isJuggernautOver or random:NextNumber() > JUGGERNAUT_CHANCE then
		return
	end
	for character, root in pairs(findPrey()) do
		local ground = findGround(root.Position, JUGGERNAUT_DISTANCE)
		if ground then
			local model, data = spawnAt(ground, "Juggernaut")
			juggernaut = model
			data.target, data.seenAt = character, os.clock()
			data.humanoid.Died:Once(function()
				isJuggernautOver = true
			end)
			for _, player in ipairs(Players:GetPlayers()) do
				PlayerInventory.Notify(player, JUGGERNAUT_NEWS)
			end
			return
		end
	end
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
				local ground = findGround(preyRoot.Position, SPAWN_DISTANCE)
				if ground then
					spawnAt(ground, "Zombie")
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
			isNear = isNear or root ~= nil and (root.Position - data.root.Position).Magnitude < data.kind.forget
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

-- From how far it sees that character: `sight`, or less. Skills make some harder to notice.
local function noticeDistance(data, character, root, sight)
	local player = Players:GetPlayerFromCharacter(character)
	if DayCycle.IsNight() and Perks.Has(player, "Nightmare") and not data.hunters[player] and os.clock() > (revealed[player] or 0) then
		return 0
	end
	local stance = character:GetAttribute("Stance")
	local distance = sight * (HIDDEN[stance] or 1) * (1 - Perks.Share(player, "Quiet"))
	if HIDDEN[stance] then
		distance *= 1 - Perks.Share(player, "Shadow")
	end
	if data.root.CFrame.LookVector:Dot(root.Position - data.root.Position) < 0 then
		distance *= 1 - Perks.Share(player, "Blind Side")
	end
	return distance
end

-- The one to go after: the one it was after, or the nearest it sees.
local function chooseTarget(data, prey, params, now)
	local position, kind = data.root.Position, data.kind
	local current = data.target and prey[data.target]
	local patience = 1 - Perks.Share(current and Players:GetPlayerFromCharacter(data.target), "Lost Trail")
	if current and (current.Position - position).Magnitude < kind.lose * patience then
		if canSee(data, current, params) then
			data.seenAt = now
		end
		if now - data.seenAt < kind.loseAfter * patience then
			return data.target, current
		end
	end
	local sight = DayCycle.IsNight() and kind.nightSight or kind.sight
	local best, bestRoot, bestDistance
	for character, root in pairs(prey) do
		local distance = (root.Position - position).Magnitude
		if distance < math.min(sight, bestDistance or math.huge) and distance < noticeDistance(data, character, root, sight) and canSee(data, root, params) then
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
		local path = PathfindingService:CreatePath({ AgentRadius = data.kind.radius, AgentHeight = data.kind.height, AgentCanJump = true })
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

local function countUp(model, attribute)
	model:SetAttribute(attribute, (model:GetAttribute(attribute) or 0) + 1)
end

local function hit(data, character, root)
	local kind = data.kind
	local isHurt = Harm.Hurt(character, kind.damage)
	local player = Players:GetPlayerFromCharacter(character)
	Fights.Join(player)
	if isHurt and player and kind.push then
		local away = flat(root.Position - data.root.Position)
		if away.Magnitude > 0.1 then
			combatRemote:FireClient(player, "Push", (away.Unit + Vector3.yAxis * 0.5) * kind.push)
		end
	end
end

local function strike(model, data, character)
	local kind = data.kind
	data.attackAt = os.clock()
	countUp(model, "Attacks")
	task.wait(kind.windUp)
	if data.humanoid.Health <= 0 then
		return
	end
	for other, root in pairs(findPrey()) do
		if (other == character or kind.slams) and (root.Position - data.root.Position).Magnitude < kind.reach then
			hit(data, other, root)
		end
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

-- Goes on with its charges: first it stops for a moment, and then it runs. Returns its speed
-- meanwhile, or nil.
local function charge(model, data, distance, sees, now)
	local info = data.kind.charge
	if not info then
		return nil
	elseif not data.chargeAt then
		if not sees or now < data.restUntil or distance < info.from or distance > info.to then
			return nil
		end
		data.chargeAt = now + info.windUp
		data.chargeEnds = data.chargeAt + info.seconds
		countUp(model, "Charges")
	end
	if now > data.chargeEnds then
		data.chargeAt, data.restUntil = nil, now + info.rest
		return nil
	end
	return now < data.chargeAt and 0 or info.speed
end

local function chase(model, data, character, root, params, now)
	local humanoid, kind = data.humanoid, data.kind
	local position = data.root.Position
	local distance = (root.Position - position).Magnitude
	local toward = flat(root.Position - position)
	local sees = canSee(data, root, params)
	local attacks = sees and distance < kind.range
	humanoid.WalkSpeed = charge(model, data, distance, sees, now) or DayCycle.IsNight() and kind.nightChase or kind.chase
	humanoid.AutoRotate = not attacks
	if attacks and toward.Magnitude > 0.1 then
		data.root.CFrame = data.root.CFrame:Lerp(CFrame.lookAlong(position, toward), 0.5)
	end
	if sees then
		data.path = nil
		-- A little ahead of them, or it would always arrive where they were.
		local goal = root.Position + flat(root.AssemblyLinearVelocity) * 0.2 + pushOf(data)
		if toward.Magnitude > 0.1 then
			goal -= toward.Unit * kind.stop
		end
		humanoid:MoveTo(goal)
	else
		followPath(data, root.Position, now)
	end
	if attacks and now - data.attackAt > kind.cooldown then
		data.chargeEnds = 0 -- It got there.
		task.spawn(strike, model, data, character)
	end

	-- It jumps when something stops it.
	if distance > kind.range and humanoid.WalkSpeed > 0 and data.lastPosition and (position - data.lastPosition).Magnitude < 0.3 then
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
	data.humanoid.WalkSpeed = data.kind.walk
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
	if model:GetAttribute("Chasing") ~= (character ~= nil) then
		model:SetAttribute("Chasing", character ~= nil)
	end
end

-------------------------------------------------------------------------------

function Zombies.Alert(zombie, player)
	local data = zombies[zombie]
	if not data then
		return
	end
	data.hunters[player] = true
	if not data.target then
		data.target, data.seenAt = player.Character, os.clock()
	end
end

function Zombies.IsAfter(zombie, player)
	local data = zombies[zombie]
	return data ~= nil and data.target ~= nil and data.target == player.Character
end

function Zombies.Shove(zombie, velocity)
	local data = zombies[zombie]
	if not data or data.kind.slams then
		return
	end
	local over = os.clock() + SHOVE_SECONDS
	task.spawn(function()
		-- Its legs would stop it at once.
		while os.clock() < over and data.humanoid.Health > 0 and data.root:IsDescendantOf(workspace) do
			data.root.AssemblyLinearVelocity = flat(velocity) + Vector3.yAxis * data.root.AssemblyLinearVelocity.Y
			RunService.Heartbeat:Wait()
		end
	end)
end

function Zombies.Reveal(player)
	revealed[player] = os.clock() + REVEALED_SECONDS
end

function Zombies.GetHunters(zombie)
	local hunters = {}
	for player in pairs(zombies[zombie] and zombies[zombie].hunters or {}) do
		table.insert(hunters, player)
	end
	return hunters
end

function Zombies.Start()
	combatRemote = ReplicatedStorage:WaitForChild("Combat")
	folder = Instance.new("Folder")
	folder.Name = "Zombies"
	folder.Parent = workspace
	Players.PlayerRemoving:Connect(function(player)
		revealed[player] = nil
	end)

	task.spawn(function()
		while true do
			task.wait(SPAWN_SECONDS)
			removeFarAway()
			populate()
			summonJuggernaut()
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
