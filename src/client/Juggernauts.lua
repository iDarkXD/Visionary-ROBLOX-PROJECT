--[[
	Juggernauts (ModuleScript, client only)

	What is seen, heard and felt of the Juggernaut (see ZombieKinds, on the server) besides its
	body, which is BodyAnimator's: its steps shake the ground, it roars before charging, its blows
	raise the dust, and its health is at the top of the screen when it is near.

		Juggernauts.Start(isVisible)  -- isVisible() says when to show its health.
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local CameraFeel = require(script.Parent:WaitForChild("CameraFeel"))
local Effects = require(script.Parent:WaitForChild("Effects"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local Juggernauts = {}

local TAG, KIND = "Zombie", "Juggernaut"
local STEP = 6.5 -- Studs between one step and the next.
local STEP_SHAKE, ROAR_SHAKE, SLAM_SHAKE = 0.16, 0.35, 0.9
local SLAM_SECONDS = 0.9 -- From starting a blow to hitting: the windUp of ZombieKinds.
local SLAM_AHEAD = 5 -- Studs.
local FEET = 1.5 -- From its middle to the ground: times the height of its root part.
local DUST = Color3.fromRGB(128, 116, 98)

local SHOWN_DISTANCE = 130 -- Of its health.
local SIZE, TOP = Vector2.new(420, 40), 62 -- Under the sign of the fights (see Hud).
local COLOR = UiKit.WARNING
local BAR_RESPONSE = 10
local DESIGN_HEIGHT, MIN_SCALE, MAX_SCALE = 600, 0.75, 1.5

local alive = {} -- [model] = { humanoid, root, walked (since the last step) }

local function groundOf(data)
	return data.root.Position - Vector3.yAxis * data.root.Size.Y * FEET
end

local function slam(model, data)
	task.wait(SLAM_SECONDS)
	if alive[model] == data then
		local position = groundOf(data) + data.root.CFrame.LookVector * SLAM_AHEAD
		Effects.Sound("Slam", position)
		Effects.Dust(position, Vector3.yAxis, 22, DUST)
		CameraFeel.Shake(SLAM_SHAKE, position)
	end
end

local function add(model)
	local humanoid, root = model:WaitForChild("Humanoid", 10), model:WaitForChild("HumanoidRootPart", 10)
	if model:GetAttribute("Kind") ~= KIND or not humanoid or not root then
		return
	end
	local data = { humanoid = humanoid, root = root, walked = 0 }
	alive[model] = data
	model:GetAttributeChangedSignal("Enraged"):Connect(function()
		if model:GetAttribute("Enraged") then
			Effects.Sound("Roar", root.Position)
			CameraFeel.Shake(ROAR_SHAKE, root.Position)
		end
	end)
	model:GetAttributeChangedSignal("Charges"):Connect(function()
		Effects.Sound("Roar", root.Position)
		CameraFeel.Shake(ROAR_SHAKE, root.Position)
	end)
	model:GetAttributeChangedSignal("Attacks"):Connect(function()
		slam(model, data)
	end)
	humanoid.Died:Once(function()
		Effects.Sound("Roar", root.Position)
	end)
end

local function walk(data, deltaTime)
	data.walked += (data.root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)).Magnitude * deltaTime
	if data.walked > STEP then
		data.walked = 0
		local ground = groundOf(data)
		Effects.Sound("Stomp", ground)
		Effects.Dust(ground, Vector3.yAxis, 4, DUST)
		CameraFeel.Shake(STEP_SHAKE, ground)
	end
end

-- Returns the screen it is in, and what fills it.
local function newBar()
	local gui = create("ScreenGui", Players.LocalPlayer:WaitForChild("PlayerGui"), {
		Name = "VisionaryJuggernaut",
		ResetOnSpawn = false,
		Enabled = false,
		ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets,
	})
	local frame = create("Frame", gui, {
		AnchorPoint = Vector2.new(0.5, 0),
		Size = UDim2.fromOffset(SIZE.X, SIZE.Y),
		BackgroundTransparency = 1,
	})
	local scale = create("UIScale", frame, {})
	local function fit()
		scale.Scale = math.clamp(gui.AbsoluteSize.Y / DESIGN_HEIGHT, MIN_SCALE, MAX_SCALE)
		frame.Position = UDim2.new(0.5, 0, 0, TOP * scale.Scale)
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()
	local title = label(frame, "JUGGERNAUT", 20, UiKit.FONT_DISPLAY)
	title.Size = UDim2.new(1, 0, 0, 22)
	title.TextXAlignment = Enum.TextXAlignment.Center
	title.TextColor3 = UiKit.WARNING
	title.TextStrokeTransparency = 0.5
	local track = create("Frame", frame, {
		Position = UDim2.fromOffset(0, 26),
		Size = UDim2.new(1, 0, 0, 12),
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.2,
		BorderSizePixel = 0,
	})
	UiKit.outline(track, UiKit.WARNING, 0.3, 1)
	local fill = create("Frame", track, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = COLOR, BorderSizePixel = 0 })
	return gui, fill, title
end

-- Goes on with their steps. Returns the nearest one, if it is near enough.
local function update(deltaTime)
	local eyes = workspace.CurrentCamera.CFrame.Position
	local nearest, nearestDistance = nil, SHOWN_DISTANCE
	for model, data in pairs(alive) do
		if data.humanoid.Health <= 0 or not data.root:IsDescendantOf(workspace) then
			alive[model] = nil
		else
			walk(data, deltaTime)
			local distance = (eyes - data.root.Position).Magnitude
			if distance < nearestDistance then
				nearest, nearestDistance = data, distance
			end
		end
	end
	return nearest
end

function Juggernauts.Start(isVisible)
	local gui, fill, title = newBar()
	local share = 1
	CollectionService:GetInstanceAddedSignal(TAG):Connect(add)
	for _, model in ipairs(CollectionService:GetTagged(TAG)) do
		task.spawn(add, model)
	end
	RunService.Heartbeat:Connect(function(deltaTime)
		local nearest = update(deltaTime)
		gui.Enabled = nearest ~= nil and isVisible()
		if nearest then
			title.Text = nearest.root.Parent:GetAttribute("Enraged") and "JUGGERNAUT  /  ENRAGED" or "JUGGERNAUT"
			local health = nearest.humanoid.Health / math.max(nearest.humanoid.MaxHealth, 1)
			share += (health - share) * (1 - math.exp(-BAR_RESPONSE * deltaTime))
			fill.Size = UDim2.fromScale(math.clamp(share, 0, 1), 1)
		end
	end)
end

return Juggernauts
