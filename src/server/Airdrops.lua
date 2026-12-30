--[[
	Airdrops (ModuleScript, server only)

	From the computer of a radio tower, a player can call a supply drop: they choose on the map where
	it falls (see AirdropMenu, on the client), and spend some batteries. It cannot be inside the wall of
	the tower, nor in the other places of AirdropRules. A crate falls by parachute, and everybody in
	the server is told where (see Pings, on the client); once on the ground, red smoke rises from it,
	which draws the zombies around (see Zombies.Lure),
	and it is broken open like any other crate (see Crates), with better loot. Each tower needs time
	to call again.

	A radio tower is any model tagged "RadioTower" in Workspace, with a part named "Console" where
	the prompt goes (else its PrimaryPart, or its first part). Its attribute "Origin" (CFrame) is the
	middle of what its wall encloses, and how it is turned; without it, the ground around the console
	is kept clear. In Studio, if the map has none, a
	plain one is put beside the safe zone, to try it.

		Airdrops.Start()
		Airdrops.Call(tower, player?, ground?)  -- Without asking for anything (for tests). Without
			ground, it falls somewhere around the tower.

	Through the RemoteEvent AirdropCall: to the client "Open" (with the ground of the tower, see
	AirdropRules), "Done" or "Failed" (with why); from the client, the x and z chosen, in map space.

	TODO: decision pending. Every number here is a first proposal for the team to balance, and the
	towers are waiting for their models.
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local AirdropRules = require(Shared:WaitForChild("AirdropRules"))
local Lands = require(Shared:WaitForChild("Lands"))
local MapSites = require(Shared:WaitForChild("MapSites"))
local Crates = require(script.Parent.Crates)
local Guard = require(script.Parent.Guard)
local LootTable = require(script.Parent.LootTable)
local PlayerInventory = require(script.Parent.PlayerInventory)
local TestWorld = require(script.Parent.TestWorld)
local Zombies = require(script.Parent.Zombies)

local Airdrops = {}

local TAG = "RadioTower"
local CONSOLE = "Console"
local HOLD_SECONDS = 1
local COST_ITEM, COST = AirdropRules.COST_ITEM, AirdropRules.COST
local REACH, MENU_REACH = 11, 20 -- Studs from the console: to turn it on, and to go on using it.
local TOWER_EVERY = 15 * 60 -- Seconds before a tower can call again.
local NEAREST, FARTHEST = 120, 260 -- Studs to where it falls, when nobody chooses.
local BESIDE, BESIDE_STEP = 150, 15 -- Studs around the point chosen where open ground is looked for.
local CLIFF, ROOF = 40, 12 -- Studs over the lowest ground there, or over the lowest thing if there is no ground.
local ROOM, STEP = 5, 4 -- Studs around the crate with nothing higher or lower than that, if possible.
local HEIGHT, FALL_SECONDS = 420, AirdropRules.FALL_SECONDS
local RARITY = "Legendary"
local SLOTS = 12
local LIFETIME = 15 * 60 -- Seconds that the crate stays on the ground.
local SMOKE_SECONDS = 180
local MARK_KIND = "Airdrop" -- See Pings, on the client.
local WHO = "#airdrop" -- In place of a name: no display name can have "#".

local towers = {} -- [tower] = { readyAt }
local using = {} -- [player] = the tower whose map they have open.
local random = Random.new()
local pingRemote, callRemote

local function partOf(tower)
	return tower:FindFirstChild(CONSOLE, true) or tower.PrimaryPart or tower:FindFirstChildWhichIsA("BasePart", true)
end

local function groundAt(position, ignore)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	params.IgnoreWater = false
	local hit = workspace:Raycast(position + Vector3.new(0, 600, 0), Vector3.new(0, -1400, 0), params)
	if hit and hit.Material ~= Enum.Material.Water and hit.Normal.Y > 0.7 then
		return hit.Position, hit.Instance == workspace.Terrain
	end
	return nil
end

local function charactersAnd(...)
	local ignore = { ... }
	for _, player in ipairs(Players:GetPlayers()) do
		table.insert(ignore, player.Character)
	end
	return ignore
end

-- What the wall of a tower encloses, and some more, in map space: see AirdropRules.
local function keepOutOf(tower, corner)
	local middle, half = tower:GetAttribute("Origin"), AirdropRules.WALL
	if typeof(middle) ~= "CFrame" then
		middle, half = CFrame.new(partOf(tower).Position), AirdropRules.UNKNOWN
	end
	local clear = AirdropRules.CLEAR
	return { frame = corner:ToObjectSpace(middle), half = half + Vector2.new(clear, clear) }
end

-- Whether the crate fits there without touching a wall or a trunk.
local function hasRoom(ground, ignore)
	for _, side in ipairs({ Vector3.new(1, 0, 0), Vector3.new(-1, 0, 0), Vector3.new(0, 0, 1), Vector3.new(0, 0, -1) }) do
		local beside = groundAt(ground + side * ROOM, ignore)
		if not beside or math.abs(beside.Y - ground.Y) > STEP then
			return false
		end
	end
	return true
end

-- The open ground nearest to a point of the map, but not on top of a cliff that has ground at its foot.
-- If there is none, the lowest thing there is: a road rather than a roof.
local function landingAt(x, z, corner, keepOut)
	local ignore = charactersAnd()
	local open, rest = { spots = {}, lowest = math.huge }, { spots = {}, lowest = math.huge }
	for distance = 0, BESIDE, BESIDE_STEP do
		local count = math.max(1, math.floor(math.pi * distance / BESIDE_STEP))
		for index = 1, count do
			local angle = 2 * math.pi * index / count
			local thisX, thisZ = x + math.cos(angle) * distance, z + math.sin(angle) * distance
			if not AirdropRules.Blocked(thisX, thisZ, keepOut) then
				local ground, isOpen = groundAt(corner * Vector3.new(thisX, 400, thisZ), ignore)
				if ground and not TestWorld.IsSafePosition(ground + Vector3.new(0, 3, 0)) then
					local kind = isOpen and open or rest
					table.insert(kind.spots, ground)
					kind.lowest = math.min(kind.lowest, ground.Y)
				end
			end
		end
	end
	for _, kind in ipairs({ open, rest }) do
		local tight
		for _, ground in ipairs(kind.spots) do -- From the nearest.
			if ground.Y <= kind.lowest + (kind == open and CLIFF or ROOF) then
				if hasRoom(ground, ignore) then
					return ground
				end
				tight = tight or ground
			end
		end
		if tight then
			return tight
		end
	end
	return nil
end

-- Somewhere on the ground, away from the model and from the safe zone. farther: studs to add.
local function landingNear(tower, farther)
	local center = tower:GetPivot().Position
	local ignore = charactersAnd(tower)
	for _ = 1, 20 do
		local angle = random:NextNumber(0, 2 * math.pi)
		local distance = random:NextNumber(NEAREST, FARTHEST) + (farther or 0)
		local ground = groundAt(center + Vector3.new(math.cos(angle), 0, math.sin(angle)) * distance, ignore)
		if ground and not TestWorld.IsSafePosition(ground + Vector3.new(0, 3, 0)) then
			return ground
		end
	end
	return nil
end

local function newPart(parent, name, size, cframe, color, material)
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.CFrame = cframe
	part.Color = color
	part.Material = material or Enum.Material.SmoothPlastic
	part.Anchored = true
	part.CanCollide = false
	part.CanTouch = false
	part.CastShadow = false
	part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	part.Parent = parent
	return part
end

-- The crate (its Hitbox, for Crates) under its parachute, with the pivot where it touches the ground.
local function newCrate()
	local model = Instance.new("Model")
	model.Name = "Airdrop"
	local olive, dark = Color3.fromRGB(86, 96, 62), Color3.fromRGB(40, 44, 32)
	local box = newPart(model, "Hitbox", Vector3.new(4.4, 3.2, 3.2), CFrame.new(0, 1.6, 0), olive, Enum.Material.Wood)
	box.CanCollide = true
	for _, x in ipairs({ -1.6, 1.6 }) do
		newPart(model, "Band", Vector3.new(0.3, 3.3, 3.3), CFrame.new(x, 1.6, 0), dark, Enum.Material.Metal)
	end
	newPart(model, "Lid", Vector3.new(4.5, 0.25, 3.3), CFrame.new(0, 3.3, 0), dark, Enum.Material.Metal)
	local light = newPart(model, "Beacon", Vector3.new(0.4, 0.4, 0.4), CFrame.new(0, 3.6, 0), Color3.fromRGB(255, 60, 40), Enum.Material.Neon)
	local glow = Instance.new("PointLight")
	glow.Color, glow.Range, glow.Brightness = light.Color, 14, 2
	glow.Parent = light

	local chute = Instance.new("Model")
	chute.Name = "Parachute"
	chute.Parent = model
	local canopy = newPart(chute, "Canopy", Vector3.new(16, 5, 16), CFrame.new(0, 16, 0), Color3.fromRGB(214, 214, 200), Enum.Material.Fabric)
	local mesh = Instance.new("SpecialMesh")
	mesh.MeshType = Enum.MeshType.Sphere
	mesh.Parent = canopy
	for _, corner in ipairs({ Vector3.new(-2, 3.3, -1.5), Vector3.new(2, 3.3, -1.5), Vector3.new(-2, 3.3, 1.5), Vector3.new(2, 3.3, 1.5) }) do
		local top = Vector3.new(corner.X * 3, 14.5, corner.Z * 4)
		local length = (top - corner).Magnitude
		newPart(chute, "Rope", Vector3.new(0.08, 0.08, length), CFrame.lookAt((top + corner) / 2, top), dark)
	end
	model.PrimaryPart = box
	model.WorldPivot = CFrame.new()
	model:SetAttribute("Rarity", RARITY)
	return model
end

local function smokeAt(model)
	local smoke = Instance.new("ParticleEmitter")
	smoke.Name = "Smoke"
	smoke.Color = ColorSequence.new(Color3.fromRGB(230, 60, 50), Color3.fromRGB(150, 70, 60))
	smoke.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 2), NumberSequenceKeypoint.new(1, 10) })
	smoke.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 1) })
	smoke.Lifetime = NumberRange.new(6, 9)
	smoke.Rate = 14
	smoke.Speed = NumberRange.new(8, 12)
	smoke.SpreadAngle = Vector2.new(8, 8)
	smoke.Acceleration = Vector3.new(1.5, 1, 0.5)
	smoke.LightEmission = 0.2
	smoke.Parent = model:FindFirstChild("Beacon")
	Zombies.Lure(model:GetPivot().Position, SMOKE_SECONDS) -- The smoke is seen from afar.
	task.delay(SMOKE_SECONDS, function()
		smoke.Enabled = false
	end)
end

local function contentsFor(player)
	local contents = LootTable.Roll(RARITY, player)
	for _, entry in ipairs(LootTable.Roll("Epic", player)) do
		if #contents >= SLOTS then
			break
		end
		table.insert(contents, entry)
	end
	return contents
end

local function tellEverybody(text)
	for _, player in ipairs(Players:GetPlayers()) do
		PlayerInventory.Notify(player, text, true)
	end
end

local function drop(ground, caller)
	local model = newCrate()
	local landed = CFrame.new(ground) * CFrame.Angles(0, random:NextNumber(0, 2 * math.pi), 0)
	model:PivotTo(landed + Vector3.new(0, HEIGHT, 0))
	model.Parent = workspace
	pingRemote:FireAllClients(WHO, ground, MARK_KIND)
	local started = os.clock()
	local connection
	connection = RunService.Heartbeat:Connect(function()
		local share = math.min(1, (os.clock() - started) / FALL_SECONDS)
		local sway = math.sin(os.clock() * 1.3) * math.rad(4) * (1 - share)
		model:PivotTo((landed + Vector3.new(0, HEIGHT * (1 - share), 0)) * CFrame.Angles(sway, 0, sway * 0.6))
		if share >= 1 then
			connection:Disconnect()
			model.Parachute:Destroy()
			smokeAt(model)
			Crates.Place(model, {
				title = "Airdrop",
				contents = contentsFor(caller),
				slots = SLOTS,
				lifetime = LIFETIME,
			})
			pingRemote:FireAllClients(WHO, ground, MARK_KIND)
		end
	end)
end

local function nameOf(ground)
	local corner = MapSites.Origin()
	local point = corner and corner:PointToObjectSpace(ground)
	local name = point and MapSites.NameAt(point.X, point.Z) or Lands.At(ground)
	return name and " / " .. string.upper(name) or ""
end

function Airdrops.Call(tower, player, ground)
	ground = ground or landingNear(tower, AirdropRules.UNKNOWN.X)
	if not ground then
		return false
	end
	towers[tower].readyAt = os.clock() + TOWER_EVERY
	tellEverybody(("%s called an airdrop%s! Follow the red smoke"):format(player and player.DisplayName or "Someone", nameOf(ground)))
	task.spawn(drop, ground, player)
	return true
end

-- Whether they can call from that tower now; if not, why (nil if they have been told, or need not be).
local function mayCall(tower, player, reach)
	local console = towers[tower] and partOf(tower)
	if not console or not Guard.Near(player, console.Position, reach) or not require(script.Parent.Facilities).Can(player, "Radio", 1) then
		return false
	end
	local left = towers[tower].readyAt - os.clock()
	if left > 0 then
		return false, ("The radio is recharging: %d:%02d left"):format(left // 60, left % 60)
	elseif PlayerInventory.Count(player, COST_ITEM) < COST then
		return false, ("The radio needs %d batteries"):format(COST)
	end
	return true
end

-- Returns why not, if it is not called.
local function callAt(tower, player, ground)
	if not ground then
		return "There is no open ground there. Try another point"
	elseif not PlayerInventory.Take(player, COST_ITEM, COST) then
		return ("The radio needs %d batteries"):format(COST)
	end
	Airdrops.Call(tower, player, ground)
	return nil
end

-- They turn the computer on: the map opens. Without a map, it falls somewhere around.
local function onUsed(tower, player)
	local may, why = mayCall(tower, player, REACH)
	local corner = MapSites.Origin()
	if may and corner then
		using[player] = tower
		local keepOut = keepOutOf(tower, corner)
		callRemote:FireClient(player, "Open", keepOut.frame, keepOut.half)
		return
	elseif may then
		why = callAt(tower, player, landingNear(tower, AirdropRules.UNKNOWN.X))
	end
	if why then
		PlayerInventory.Notify(player, why)
	end
end

-- They have chosen where, on the map.
local function onChosen(player, x, z)
	local tower, corner = using[player], MapSites.Origin()
	if type(x) ~= "number" or type(z) ~= "number" or not tower or not corner or not Guard.Allow(player, "airdrop", 1, 2) then
		return
	end
	local may, why = mayCall(tower, player, MENU_REACH)
	if may then
		local keepOut = keepOutOf(tower, corner)
		why = AirdropRules.Blocked(x, z, keepOut) or callAt(tower, player, landingAt(x, z, corner, keepOut))
	end
	if may and not why then
		using[player] = nil
		callRemote:FireClient(player, "Done")
	else
		callRemote:FireClient(player, "Failed", why or "The radio does not answer")
	end
end

local function addTower(tower)
	local part = tower:IsA("Model") and tower:IsDescendantOf(workspace) and not towers[tower] and partOf(tower)
	if not part then
		return
	end
	towers[tower] = { readyAt = 0 }
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "CallAirdrop"
	prompt.Style = Enum.ProximityPromptStyle.Custom -- Shown by HoldPrompt.
	prompt.ActionText = "Choose where to drop"
	prompt.ObjectText = "Radio Tower"
	prompt.KeyboardKeyCode = Enum.KeyCode.F
	prompt.HoldDuration = HOLD_SECONDS
	prompt.MaxActivationDistance = 10
	prompt.RequiresLineOfSight = false
	prompt.Triggered:Connect(function(player)
		onUsed(tower, player)
	end)
	prompt.Parent = part
end

-- A plain tower, to try it in Studio when the map has none: a mast, and a console at its foot.
local function placeTestTower()
	local zone = CollectionService:GetTagged("SafeZone")[1]
	if not (zone and zone:IsA("BasePart")) then
		return
	end
	local spot = zone.Position + Vector3.new(zone.Size.X / 2 + 40, 0, 0)
	local ground = groundAt(spot, {})
	if not ground then
		return
	end
	local tower = Instance.new("Model")
	tower.Name = "RadioTower (Studio test)"
	local steel, dark = Color3.fromRGB(150, 150, 140), Color3.fromRGB(50, 54, 46)
	local mast = newPart(tower, "Mast", Vector3.new(1.4, 46, 1.4), CFrame.new(ground + Vector3.new(0, 23, 0)), steel, Enum.Material.Metal)
	mast.CanCollide = true
	newPart(tower, "Light", Vector3.new(0.8, 0.8, 0.8), CFrame.new(ground + Vector3.new(0, 46.6, 0)), Color3.fromRGB(255, 50, 40), Enum.Material.Neon)
	local console = newPart(tower, CONSOLE, Vector3.new(3, 3.4, 2), CFrame.new(ground + Vector3.new(3, 1.7, 0)), dark, Enum.Material.Metal)
	console.CanCollide = true
	tower.PrimaryPart = mast
	tower.Parent = workspace
	CollectionService:AddTag(tower, TAG)
end

function Airdrops.Start()
	pingRemote = ReplicatedStorage:WaitForChild("Ping")
	callRemote = ReplicatedStorage:WaitForChild("AirdropCall")
	Guard.Connect(callRemote, onChosen)
	Players.PlayerRemoving:Connect(function(player)
		using[player] = nil
	end)
	CollectionService:GetInstanceAddedSignal(TAG):Connect(addTower)
	CollectionService:GetInstanceRemovedSignal(TAG):Connect(function(tower)
		towers[tower] = nil
	end)
	for _, tower in ipairs(CollectionService:GetTagged(TAG)) do
		addTower(tower)
	end
	if RunService:IsStudio() and #CollectionService:GetTagged(TAG) == 0 then
		task.delay(5, placeTestTower) -- After the safe zone is made.
	end
end

return Airdrops
