--[[
	ChestEffects (ModuleScript, client only)

	Everything that moves in the chests, on each client. Two kinds of things inside a chest:

	Tagged "ChestPiece", the floating pieces (crystals, rings, wings). Attributes:
		Spin (number)  degrees per second around its pivot
		Bob (number)   studs it rises and falls

	Tagged "ChestLid", a model that swings around its pivot to open. Attributes:
		OpenAngles (Vector3)  degrees it turns from closed to open

	The lids follow the attributes of the chest, set by Crates on the server: while somebody is
	"Opening" it, they jump with the blows of the crowbar, and they burst open when it is "Open".
	What "IsBag" has no lid: it only sounds. When several are opened at once, next to each other,
	only one of them sounds.
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CrateTiming = require(Shared:WaitForChild("CrateTiming"))
local LootChest = require(Shared:WaitForChild("LootChest"))
local CameraFeel = require(script.Parent:WaitForChild("CameraFeel"))
local Effects = require(script.Parent:WaitForChild("Effects"))

local ChestEffects = {}

local PIECE_TAG, LID_TAG = "ChestPiece", "ChestLid"
local RANGE = 250 -- Studs from the camera; farther chests stay still.
local BOB_SPEED = 1.6 -- Radians per second.

-- The lid is a spring: stiff enough to snap open, loose enough to bounce a little.
local LID_STIFFNESS = 90
local LID_DAMPING = 9
local LID_BOUNCE = 0.35 -- Share of its speed that it keeps when it falls shut.
local MAX_STEP = 1 / 30

-- Breaking it open. Speeds are what each thing gives the lid; a loose lid is a bit open.
local BLOW_SPEED, PULL_SPEED, BURST_SPEED = 1.1, 1.6, 12
local LOOSE = 0.1
local TOGETHER = 40 -- Studs between chests that are opened together.
local BREAKER_DISTANCE = 12 -- Studs from a chest to whoever is breaking it.
local METAL = Color3.fromRGB(84, 88, 94)
local steps = {} -- { at, pull }, in order.
for _, seconds in ipairs(CrateTiming.BLOWS) do
	table.insert(steps, { at = seconds, pull = false })
end
for _, seconds in ipairs(CrateTiming.PULLS) do
	table.insert(steps, { at = seconds, pull = true })
end

local BURST_SPARKS = 70
local BURST_SECONDS = 1.4
local BURST_BRIGHTNESS, BURST_RANGE, BURST_WIDTH = 5, 1.6, 2.6 -- Times the normal.

local pieces = {} -- [part] = { hitbox, rest (its pivot, relative to the hitbox), spin, bob }
local lids = {} -- [model] = { chest, hitbox, rest, angles, amount (0 closed, 1 open), speed }
local breaking = {} -- [chest] = { since (time of the server), done (how many steps), order }
local breakCount = 0 -- For their order.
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

-- Where the crowbar hits a chest, and the way out of the chest there: on the side of whoever is
-- breaking it.
local function hitPoint(hitbox)
	local from = hitbox.CFrame * Vector3.new(0, 0, -hitbox.Size.Z)
	for _, player in ipairs(Players:GetPlayers()) do
		local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
		if root and player.Character:GetAttribute("Prying")
			and (root.Position - hitbox.Position).Magnitude < BREAKER_DISTANCE then
			from = root.Position
		end
	end
	local half = hitbox.Size / 2
	local point = hitbox.CFrame:PointToObjectSpace(from)
	local side
	if math.abs(point.X) / half.X > math.abs(point.Z) / half.Z then
		side = Vector3.new(math.sign(point.X), 0, 0)
	else
		side = Vector3.new(0, 0, math.sign(point.Z))
	end
	local along = Vector3.new(math.clamp(point.X, -half.X, half.X) * 0.7, half.Y * 0.35, math.clamp(point.Z, -half.Z, half.Z) * 0.7)
	local onSurface = along * (Vector3.one - side:Abs()) + side * half
	return hitbox.CFrame * onSurface, hitbox.CFrame:VectorToWorldSpace((side + Vector3.yAxis * 0.5).Unit)
end

local function pushLids(chest, speed)
	for _, data in pairs(lids) do
		if data.chest == chest then
			data.speed += speed
		end
	end
end

-- Of the chests that are being broken open together, only the first one sounds.
local function isHeard(chest, hitbox)
	for other, state in pairs(breaking) do
		local otherHitbox = other:FindFirstChild("Hitbox")
		if state.order < breaking[chest].order and otherHitbox
			and (otherHitbox.Position - hitbox.Position).Magnitude < TOGETHER then
			return false
		end
	end
	return true
end

local function hit(chest, step)
	local hitbox = chest:FindFirstChild("Hitbox")
	if not hitbox then
		return
	end
	local point, out = hitPoint(hitbox)
	if step.pull then
		pushLids(chest, PULL_SPEED)
		Effects.Dust(point, out, 3, METAL)
	else
		pushLids(chest, BLOW_SPEED)
		Effects.Sparks(point, out, 14)
		Effects.Splinters(point, out, 2, METAL)
	end
	if isHeard(chest, hitbox) then
		Effects.Sound(step.pull and "Creak" or "Clang", point)
		CameraFeel.Shake(step.pull and 0.25 or 0.6, point)
	end
end

local function breakOpen(chest)
	burst(chest)
	local hitbox = chest:FindFirstChild("Hitbox")
	if hitbox then
		local point, out = hitPoint(hitbox)
		pushLids(chest, BURST_SPEED)
		Effects.Sparks(point, out, 30)
		Effects.Splinters(point, out, 12, METAL)
		Effects.Dust(point, out, 10, METAL)
		if Effects.Sound("Break", point) then
			Effects.Sound("MetalHit", point)
			CameraFeel.Shake(1, point)
		end
	end
end

local function updateBreaking(now)
	for chest, state in pairs(breaking) do
		local nextStep = steps[state.done + 1]
		if nextStep and (now - state.since) * (chest:GetAttribute("OpeningSpeed") or 1) >= nextStep.at then
			state.done += 1
			hit(chest, nextStep)
		end
	end
end

local function watchChest(chest)
	if watched[chest] then
		return
	end
	watched[chest] = true
	local kind = chest:GetAttribute("BoxKind")
	if kind == "Drawers" or kind == "Trashcan" then
		chest:GetAttributeChangedSignal("Opening"):Connect(function()
			if chest:GetAttribute("Opening") then Effects.Sound("Rummage", chest.Hitbox.Position) end
		end)
		chest.Destroying:Once(function() watched[chest] = nil end)
		return
	end
	chest:GetAttributeChangedSignal("Open"):Connect(function()
		if chest:GetAttribute("Open") then
			breakOpen(chest)
		end
	end)
	chest:GetAttributeChangedSignal("Opening"):Connect(function()
		local since = chest:GetAttribute("Opening")
		breakCount += 1
		breaking[chest] = since and { since = since, done = 0, order = breakCount } or nil
	end)
	chest.Destroying:Once(function()
		watched[chest], breaking[chest] = nil, nil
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
			offset = lid:GetAttribute("OpenOffset") or Vector3.zero,
			amount = 0,
			speed = 0,
		}
		watchChest(chest)
	end
end

local function updateLid(lid, data, deltaTime)
	local target = 0
	if data.chest:GetAttribute("Open") then
		target = 1
	elseif breaking[data.chest] then
		target = LOOSE * breaking[data.chest].done / #steps
	end
	if data.amount == target and data.speed == 0 then
		return
	end

	data.speed += ((target - data.amount) * LID_STIFFNESS - data.speed * LID_DAMPING) * deltaTime
	data.amount += data.speed * deltaTime
	if data.amount < 0 then
		data.amount, data.speed = 0, -data.speed * LID_BOUNCE
	end
	if math.abs(target - data.amount) < 0.002 and math.abs(data.speed) < 0.05 then
		data.amount, data.speed = target, 0
	end
	local angles = data.angles * data.amount
	lid:PivotTo(data.hitbox.CFrame * data.rest * CFrame.new(data.offset * data.amount) * CFrame.Angles(angles.X, angles.Y, angles.Z))
end

local function watchBag(bag)
	local hitbox = bag:GetAttribute("IsBag") and bag:IsDescendantOf(workspace) and bag:WaitForChild("Hitbox", 10)
	if hitbox then
		bag:GetAttributeChangedSignal("Opening"):Connect(function()
			if bag:GetAttribute("Opening") then
				Effects.Sound("Rummage", hitbox.Position)
			end
		end)
	end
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
	updateBreaking(workspace:GetServerTimeNow())
	for lid, data in pairs(lids) do
		if (data.hitbox.Position - eye).Magnitude < RANGE then
			updateLid(lid, data, math.min(deltaTime, MAX_STEP))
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
	track(LootChest.TAG, {}, watchBag)
	RunService.RenderStepped:Connect(update)
end

return ChestEffects
