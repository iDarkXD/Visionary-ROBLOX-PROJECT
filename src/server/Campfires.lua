--[[
	Campfires (ModuleScript, server only)

	Fires that players light on the ground with a Campfire Kit (an item with `use.campfire`, see
	SupplyCatalog). Each one is a station "Campfire" (see Workshop and CraftCatalog: cooking meat,
	boiling dirty water) and warms whoever is near it (see Survival). It burns for a while and
	goes out. A player has at most MAX_EACH lit at once: the oldest goes out first.

		Campfires.Start()
		Campfires.Light(position, owner?) -> the model
		Campfires.WarmthAt(position)      -> degrees of the air it adds there (0 when far)
		Campfires.OnLit(listener)         -- listener(player), once a player lights one

	Models are tagged "Station" (for Workshop) and "Campfire".

	TODO: decision pending. Every number here is a first proposal for the team to balance.
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")

local ItemUse = require(script.Parent.ItemUse)
local PlayerInventory = require(script.Parent.PlayerInventory)

local Campfires = {}

local TAG, STATION_TAG = "Campfire", "Station"
local BURN_SECONDS = 360
local DYING_SECONDS = 30 -- At the end, the flames go down.
local WARM_RADIUS = 16 -- Studs.
local WARMTH = 16 -- Degrees of the air, right next to it; less the farther.
local MAX_EACH = 2
local AHEAD = 4 -- Studs in front of the player.
local GROUND_RAY = 12
local STONES, STONE_RING = 8, 1.7
local LOGS, LOG_FOOT, LOG_TOP, LOG_WIDTH = 4, 1.1, 1.6, 0.4

local WOOD = Color3.fromRGB(92, 64, 42)
local STONE = Color3.fromRGB(110, 108, 102)
local EMBER = Color3.fromRGB(255, 120, 40)
local LIGHT = Color3.fromRGB(255, 170, 90)

local fires = {} -- [model] = { position, owner, litAt }
local litListeners = {}

local function part(parent, name, size, cframe, color, material)
	local piece = Instance.new("Part")
	piece.Name = name
	piece.Size = size
	piece.CFrame = cframe
	piece.Color = color
	piece.Material = material
	piece.Anchored = true
	piece.CanCollide = false
	piece.CanQuery = false
	piece.CanTouch = false
	piece.CastShadow = false
	piece.Parent = parent
	return piece
end

local function build(position)
	local model = Instance.new("Model")
	model.Name = "Campfire"
	local base = part(model, "Base", Vector3.new(1, 0.2, 1), CFrame.new(position), EMBER, Enum.Material.Neon)
	base.Transparency = 0.2
	model.PrimaryPart = base

	for index = 1, STONES do
		local angle = index / STONES * math.pi * 2
		local at = position + Vector3.new(math.cos(angle), 0, math.sin(angle)) * STONE_RING
		part(model, "Stone", Vector3.new(0.7, 0.45, 0.6), CFrame.new(at) * CFrame.Angles(0, angle, 0.2),
			STONE, Enum.Material.Slate)
	end
	local top = position + Vector3.yAxis * LOG_TOP
	for index = 1, LOGS do
		local angle = index / LOGS * math.pi * 2
		-- Leaning in, their tops together over the middle. A cylinder lies along its X.
		local bottom = position + Vector3.new(math.cos(angle), 0, math.sin(angle)) * LOG_FOOT
		local cframe = CFrame.lookAt((bottom + top) / 2, top) * CFrame.Angles(0, math.pi / 2, 0)
		local length = (top - bottom).Magnitude
		local log = part(model, "Log", Vector3.new(length, LOG_WIDTH, LOG_WIDTH), cframe, WOOD, Enum.Material.Wood)
		log.Shape = Enum.PartType.Cylinder
	end

	local flames = Instance.new("Fire")
	flames.Name = "Flames"
	flames.Size = 5
	flames.Heat = 9
	flames.Color = Color3.fromRGB(255, 140, 50)
	flames.SecondaryColor = Color3.fromRGB(255, 60, 20)
	flames.Parent = base
	local smoke = Instance.new("Smoke")
	smoke.Name = "Smoke"
	smoke.Color = Color3.fromRGB(70, 70, 70)
	smoke.Opacity = 0.08
	smoke.RiseVelocity = 4
	smoke.Size = 2
	smoke.Parent = base
	local light = Instance.new("PointLight")
	light.Name = "Glow"
	light.Color = LIGHT
	light.Range = 22
	light.Brightness = 2
	light.Shadows = true
	light.Parent = base

	-- Workshop puts the prompt over this (see Workshop).
	local interact = Instance.new("Attachment")
	interact.Name = "Interact"
	interact.Parent = base
	return model
end

local function putOut(model)
	fires[model] = nil
	if model.Parent then
		model:Destroy()
	end
end

-- Its flames go down at the end, then it is gone.
local function burn(model)
	task.wait(BURN_SECONDS - DYING_SECONDS)
	local base = model.Parent and model.PrimaryPart
	local flames = base and base:FindFirstChild("Flames")
	local light = base and base:FindFirstChild("Glow")
	local steps = 10
	for step = 1, steps do
		if not model.Parent then
			return
		end
		local left = 1 - step / steps
		if flames then
			flames.Size = math.max(2, 5 * left)
		end
		if light then
			light.Brightness = 2 * left
		end
		task.wait(DYING_SECONDS / steps)
	end
	putOut(model)
end

function Campfires.Light(position, owner)
	if owner then
		local own = {}
		for model, fire in pairs(fires) do
			if fire.owner == owner then
				table.insert(own, model)
			end
		end
		table.sort(own, function(a, b)
			return fires[a].litAt < fires[b].litAt
		end)
		for index = 1, #own - MAX_EACH + 1 do
			putOut(own[index])
		end
	end
	local model = build(position)
	fires[model] = { position = position, owner = owner, litAt = os.clock() }
	model.Parent = workspace
	-- Tagged once it is whole and in the world, so Workshop finds the Interact point.
	CollectionService:AddTag(model, TAG)
	CollectionService:AddTag(model, STATION_TAG)
	task.spawn(burn, model)
	return model
end

function Campfires.WarmthAt(position)
	local best = 0
	for _, fire in pairs(fires) do
		local distance = (fire.position - position).Magnitude
		if distance < WARM_RADIUS then
			best = math.max(best, WARMTH * (1 - distance / WARM_RADIUS))
		end
	end
	return best
end

-- The ground in front of them, or nil if there is none near.
local function groundAhead(character)
	local root = character:FindFirstChild("HumanoidRootPart")
	if not root then
		return nil
	end
	local look = root.CFrame.LookVector * Vector3.new(1, 0, 1)
	local from = root.Position + (look.Magnitude > 0 and look.Unit or Vector3.zero) * AHEAD
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { character }
	local hit = workspace:Raycast(from + Vector3.yAxis * 2, Vector3.yAxis * -GROUND_RAY, params)
	if not hit or hit.Material == Enum.Material.Water then
		return nil
	end
	return hit.Position
end

local function onUsed(player, itemId, use)
	if not use.campfire then
		return
	end
	local ground = player.Character and groundAhead(player.Character)
	if not ground then
		PlayerInventory.Notify(player, "No ground to light it on: it went back to your bag")
		PlayerInventory.GiveAll(player, { { id = itemId, amount = 1 } })
		return
	end
	Campfires.Light(ground, player)
	for _, listener in ipairs(litListeners) do
		task.spawn(listener, player)
	end
end

function Campfires.OnLit(listener)
	table.insert(litListeners, listener)
end

function Campfires.Start()
	ItemUse.AddCheck(function(player, _, use)
		if not use.campfire then
			return true
		end
		return player.Character ~= nil and groundAhead(player.Character) ~= nil, "No ground to light it on, in front of you"
	end)
	ItemUse.OnUsed(onUsed)
	Players.PlayerRemoving:Connect(function(player)
		for _, fire in pairs(fires) do
			if fire.owner == player then
				fire.owner = nil -- It burns on, and goes out by itself.
			end
		end
	end)
end

return Campfires
