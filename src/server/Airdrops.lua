--[[
	Airdrops (ModuleScript, server only)

	From a radio tower, a player can call a supply drop: holding its prompt, and spending some
	batteries. A crate falls by parachute some way off, away from the safe zone, and everybody in
	the server sees where (see Pings, on the client); once on the ground, red smoke rises from it,
	which draws the zombies around (see Zombies.Lure),
	and it is broken open like any other crate (see Crates), with better loot. Each tower needs time
	to call again.

	A radio tower is any model tagged "RadioTower" in Workspace, with a part named "Console" where
	the prompt goes (else its PrimaryPart, or its first part). In Studio, if the map has none, a
	plain one is put beside the safe zone, to try it.

		Airdrops.Start()
		Airdrops.Call(tower, player?)  -- Without asking for anything (for tests).

	TODO: decision pending. Every number here is a first proposal for the team to balance, and the
	towers are waiting for their models.
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Crates = require(script.Parent.Crates)
local LootTable = require(script.Parent.LootTable)
local PlayerInventory = require(script.Parent.PlayerInventory)
local TestWorld = require(script.Parent.TestWorld)
local Zombies = require(script.Parent.Zombies)

local Airdrops = {}

local TAG = "RadioTower"
local CONSOLE = "Console"
local HOLD_SECONDS = 3
local COST_ITEM, COST = "Batteries", 2
local TOWER_EVERY = 15 * 60 -- Seconds before a tower can call again.
local NEAREST, FARTHEST = 120, 260 -- Studs from the tower to where it falls.
local HEIGHT, FALL_SECONDS = 420, 40
local RARITY = "Legendary"
local SLOTS = 12
local LIFETIME = 15 * 60 -- Seconds that the crate stays on the ground.
local SMOKE_SECONDS = 180
local MARK_KIND = "Airdrop" -- See Pings, on the client.
local WHO = "#airdrop" -- In place of a name: no display name can have "#".

local towers = {} -- [tower] = { readyAt }
local random = Random.new()
local pingRemote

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
		return hit.Position
	end
	return nil
end

-- Somewhere on the ground, away from the tower and from the safe zone.
local function landingNear(tower)
	local center = tower:GetPivot().Position
	local ignore = { tower }
	for _, player in ipairs(Players:GetPlayers()) do
		table.insert(ignore, player.Character)
	end
	for _ = 1, 20 do
		local angle = random:NextNumber(0, 2 * math.pi)
		local distance = random:NextNumber(NEAREST, FARTHEST)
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

local opsReady = 0
function Airdrops.SpawnForOps(player)
	if not RunService:IsStudio() or not player.Character then return end
	if os.clock() < opsReady then return "Wait for the previous airdrop to land." end
	local ground = landingNear(player.Character)
	if not ground then return "No safe landing site nearby." end
	opsReady = os.clock() + FALL_SECONDS
	task.spawn(drop, ground, player)
	return ("Airdrop inbound at %.0f, %.0f, %.0f (%ds)."):format(ground.X, ground.Y, ground.Z, FALL_SECONDS)
end

function Airdrops.Call(tower, player)
	local ground = landingNear(tower)
	if not ground then
		return false
	end
	towers[tower].readyAt = os.clock() + TOWER_EVERY
	tellEverybody(("%s called an airdrop! Follow the red smoke"):format(player and player.DisplayName or "Someone"))
	task.spawn(drop, ground, player)
	return true
end

local function onCall(tower, player)
	local console=partOf(tower)
	if not console or not require(script.Parent.Guard).Near(player,console.Position,11)
		or not require(script.Parent.Facilities).Can(player,"Radio",1) then return end
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not humanoid or humanoid.Health <= 0 then
		return
	end
	local left = towers[tower].readyAt - os.clock()
	if left > 0 then
		PlayerInventory.Notify(player, ("The radio is recharging: %d:%02d left"):format(left // 60, left % 60))
		return
	end
	if PlayerInventory.Count(player, COST_ITEM) < COST then
		PlayerInventory.Notify(player, ("The radio needs %d batteries"):format(COST))
		return
	end
	if not Airdrops.Call(tower, player) then
		PlayerInventory.Notify(player, "Nobody answers. Try again")
		return
	end
	PlayerInventory.Take(player, COST_ITEM, COST)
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
	prompt.ActionText = "Call an airdrop"
	prompt.ObjectText = "Radio Tower"
	prompt.KeyboardKeyCode = Enum.KeyCode.F
	prompt.HoldDuration = HOLD_SECONDS
	prompt.MaxActivationDistance = 10
	prompt.RequiresLineOfSight = false
	prompt.Triggered:Connect(function(player)
		onCall(tower, player)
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
