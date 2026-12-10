--[[
	ChestEffects (ModuleScript, client only)

	Everything that moves in the chests, on each client. Two kinds of things inside a chest:

	Tagged "ChestPiece", the floating pieces (crystals, rings, wings). Attributes:
		Spin (number)  degrees per second around its pivot
		Bob (number)   studs it rises and falls

	Tagged "ChestLid", a model that swings around its pivot to open. Attributes:
		OpenAngles (Vector3)  degrees it turns from closed to open

	The lids follow the attributes of the chest, set by Crates on the server: they rattle while
	it is "Opening" and go up, with a burst of light, when it is "Open".
]]

local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local ChestEffects = {}

local PIECE_TAG, LID_TAG = "ChestPiece", "ChestLid"
local RANGE = 250 -- Studs from the camera; farther chests stay still.
local BOB_SPEED = 1.6 -- Radians per second.

-- The lid is a spring: stiff enough to snap open, loose enough to bounce a little.
local LID_STIFFNESS = 90
local LID_DAMPING = 9
local LID_BOUNCE = 0.35 -- Share of its speed that it keeps when it falls shut.
local RATTLE_SPEED, RATTLE_AMOUNT = 55, 0.07
local MAX_STEP = 1 / 30

local BURST_SPARKS = 70
local BURST_SECONDS = 1.4
local BURST_BRIGHTNESS, BURST_RANGE, BURST_WIDTH = 5, 1.6, 2.6 -- Times the normal.

local pieces = {} -- [part] = { hitbox, rest (its pivot, relative to the hitbox), spin, bob }
local lids = {} -- [model] = { chest, hitbox, rest, angles, amount (0 closed, 1 open), speed }
local watched = {} -- [chest] = true
local started = false

-- The chest of something inside it, and its hitbox, which places it in the world.
local function findChest(item)
	local chest = item:FindFirstAncestorOfClass("Model")
	local hitbox = chest and chest:WaitForChild("Hitbox", 10)
	if hitbox and item:IsDescendantOf(workspace) then
		return chest, hitbox
	end
	return nil
end

local function burst(chest)
	local info = TweenInfo.new(BURST_SECONDS, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	-- From much more of it to what there was. The normal values are kept for the next time.
	local function flare(item, property, times)
		local name = "Normal" .. property
		local normal = item:GetAttribute(name) or item[property]
		item:SetAttribute(name, normal)
		item[property] = normal * times
		TweenService:Create(item, info, { [property] = normal }):Play()
	end
	for _, item in ipairs(chest:GetDescendants()) do
		if item:IsA("ParticleEmitter") and item.Name == "Sparks" then
			item:Emit(BURST_SPARKS)
		elseif item:IsA("Light") then
			flare(item, "Brightness", BURST_BRIGHTNESS)
			flare(item, "Range", BURST_RANGE)
		elseif item:IsA("Beam") then
			flare(item, "Width0", BURST_WIDTH)
			flare(item, "Width1", BURST_WIDTH)
		end
	end
end

local function watchChest(chest)
	if watched[chest] then
		return
	end
	watched[chest] = true
	chest:GetAttributeChangedSignal("Open"):Connect(function()
		if chest:GetAttribute("Open") then
			burst(chest)
		end
	end)
	chest.Destroying:Once(function()
		watched[chest] = nil
	end)
end

local function addPiece(part)
	if not part:IsDescendantOf(workspace) then
		return -- The models kept in storage.
	end
	local _, hitbox = findChest(part)
	if hitbox then
		pieces[part] = {
			hitbox = hitbox,
			rest = hitbox.CFrame:ToObjectSpace(part:GetPivot()),
			spin = math.rad(part:GetAttribute("Spin") or 0),
			bob = part:GetAttribute("Bob") or 0,
		}
	end
end

local function addLid(lid)
	if not lid:IsDescendantOf(workspace) then
		return
	end
	local chest, hitbox = findChest(lid)
	if chest then
		local angles = lid:GetAttribute("OpenAngles") or Vector3.zero
		lids[lid] = {
			chest = chest,
			hitbox = hitbox,
			rest = hitbox.CFrame:ToObjectSpace(lid:GetPivot()),
			angles = angles * math.rad(1),
			amount = 0,
			speed = 0,
		}
		watchChest(chest)
	end
end

local function updateLid(lid, data, deltaTime, now)
	local target = data.chest:GetAttribute("Open") and 1 or 0
	local rattle = 0
	if target == 0 and data.chest:GetAttribute("Opening") then
		rattle = math.abs(math.sin(now * RATTLE_SPEED)) * RATTLE_AMOUNT * (0.5 + 0.5 * math.sin(now * 9))
	end
	local resting = data.amount == target and data.speed == 0
	if resting and rattle == 0 and not data.rattled then
		return
	end
	data.rattled = rattle ~= 0

	if not resting then
		data.speed += ((target - data.amount) * LID_STIFFNESS - data.speed * LID_DAMPING) * deltaTime
		data.amount += data.speed * deltaTime
		if data.amount < 0 then
			data.amount, data.speed = 0, -data.speed * LID_BOUNCE
		end
		if math.abs(target - data.amount) < 0.002 and math.abs(data.speed) < 0.05 then
			data.amount, data.speed = target, 0
		end
	end
	local angles = data.angles * (data.amount + rattle)
	lid:PivotTo(data.hitbox.CFrame * data.rest * CFrame.Angles(angles.X, angles.Y, angles.Z))
end

local function update(deltaTime)
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local eye = camera.CFrame.Position
	local now = os.clock()
	for part, piece in pairs(pieces) do
		if (piece.hitbox.Position - eye).Magnitude < RANGE then
			part:PivotTo(piece.hitbox.CFrame * piece.rest
				* CFrame.new(0, math.sin(now * BOB_SPEED) * piece.bob, 0)
				* CFrame.Angles(0, now * piece.spin, 0))
		end
	end
	for lid, data in pairs(lids) do
		if (data.hitbox.Position - eye).Magnitude < RANGE then
			updateLid(lid, data, math.min(deltaTime, MAX_STEP), now)
		end
	end
end

local function track(tag, list, add)
	CollectionService:GetInstanceRemovedSignal(tag):Connect(function(item)
		list[item] = nil
	end)
	CollectionService:GetInstanceAddedSignal(tag):Connect(add)
	for _, item in ipairs(CollectionService:GetTagged(tag)) do
		task.spawn(add, item)
	end
end

function ChestEffects.Start()
	if started then
		return
	end
	started = true
	track(PIECE_TAG, pieces, addPiece)
	track(LID_TAG, lids, addLid)
	RunService.RenderStepped:Connect(update)
end

return ChestEffects
