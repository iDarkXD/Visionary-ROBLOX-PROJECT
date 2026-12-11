--[[
	MenuScene (ModuleScript, client only)

	Shows the 3D scene behind the start menu. The scene is the model
	ReplicatedStorage.MenuScene, which artists edit in Studio, plus the ground drawn by
	MenuTerrain. Each client shows its own copy while its menu is open, far from the map, so it costs
	nothing during the match and needs no streaming.

	Pieces the script looks for (all optional except MenuCamera):
		MenuCamera (BasePart)  framing of the shot
		StashCamera (BasePart) framing while the stash is open
		Rotor (Model)          spins around its pivot's Z axis (windmill)
		Soldier (Model)        breathes gently
]]

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local MenuTerrain = require(script.Parent:WaitForChild("MenuTerrain"))

local MenuScene = {}

local TEMPLATE_NAME = "MenuScene"
local TEMPLATE_TIMEOUT = 10
local FIELD_OF_VIEW = 50
local ROTOR_SPEED = math.rad(28) -- Radians per second.
-- Slow camera drift: studs sideways/up and seconds per cycle.
local SWAY = Vector2.new(0.9, 0.3)
local SWAY_PERIOD = 18
local FRAME_SECONDS = 0.03 -- What is put in the world in each frame.
local SHOT_CHANGE_TIME = 1.1 -- Seconds to glide from one shot to another.

-- Sunset, applied only on this client and only while the menu is open.
local LIGHTING = {
	ClockTime = 17.42,
	Brightness = 3.2,
	Ambient = Color3.fromRGB(80, 74, 70),
	OutdoorAmbient = Color3.fromRGB(150, 140, 130),
	ColorShift_Top = Color3.fromRGB(255, 190, 120),
	ExposureCompensation = 0.25,
	EnvironmentDiffuseScale = 0.6,
}
local ATMOSPHERE = {
	Density = 0.35,
	Offset = 0,
	Color = Color3.fromRGB(206, 176, 146),
	Decay = Color3.fromRGB(150, 116, 92),
	Glare = 0.4,
	Haze = 2.5,
}
local COLOR_CORRECTION = {
	TintColor = Color3.fromRGB(255, 240, 220),
	Contrast = 0.08,
	Saturation = 0.15,
}

local CLOUDS = { Cover = 0.58, Density = 0.35, Color = Color3.fromRGB(255, 218, 184) }
local SUN_RAYS = { Intensity = 0.09, Spread = 0.75 }
local SUN_SIZE = 8 -- Degrees.
local DEPTH_OF_FIELD = { FocusDistance = 40, InFocusRadius = 55, NearIntensity = 0.25, FarIntensity = 0.12 }

local current -- { scene, camera, connection, restore } while shown.
local shotName -- Part that frames the shot; nil for the main one.

local function applyTemporarily(instance, properties, restore)
	for name, value in pairs(properties) do
		table.insert(restore, { instance, name, instance[name] })
		instance[name] = value
	end
end

-- Adds an effect of the scene's own; the place's effects of that class are switched off meanwhile.
local function addEffect(className, properties, parent, restore, owned)
	for _, existing in ipairs(parent:GetChildren()) do
		if existing:IsA(className) and not existing:IsA("Atmosphere") then
			applyTemporarily(existing, { Enabled = false }, restore)
		end
	end
	local effect = Instance.new(className)
	for name, value in pairs(properties) do
		effect[name] = value
	end
	effect.Parent = parent
	table.insert(owned, effect)
end

local function applySunset(restore, owned)
	applyTemporarily(Lighting, LIGHTING, restore)
	local atmosphere = Lighting:FindFirstChildOfClass("Atmosphere")
	if atmosphere then
		applyTemporarily(atmosphere, ATMOSPHERE, restore)
	else
		atmosphere = Instance.new("Atmosphere")
		for name, value in pairs(ATMOSPHERE) do
			atmosphere[name] = value
		end
		atmosphere.Parent = Lighting
		table.insert(owned, atmosphere)
	end
	local sky = Lighting:FindFirstChildOfClass("Sky")
	if sky then
		applyTemporarily(sky, { SunAngularSize = SUN_SIZE }, restore)
	end
	addEffect("ColorCorrectionEffect", COLOR_CORRECTION, Lighting, restore, owned)
	addEffect("SunRaysEffect", SUN_RAYS, Lighting, restore, owned)
	addEffect("DepthOfFieldEffect", DEPTH_OF_FIELD, Lighting, restore, owned)
	addEffect("Clouds", CLOUDS, workspace.Terrain, restore, owned)
end

local function animate(scene)
	local rotor = scene:FindFirstChild("Rotor", true)
	local rotorPivot = rotor and rotor:IsA("Model") and rotor:GetPivot()
	local soldier = scene:FindFirstChild("Soldier", true)
	local soldierPivot = soldier and soldier:IsA("Model") and soldier:GetPivot()
	local started = os.clock()
	return RunService.RenderStepped:Connect(function()
		local elapsed = os.clock() - started
		if rotorPivot then
			rotor:PivotTo(rotorPivot * CFrame.Angles(0, 0, elapsed * ROTOR_SPEED))
		end
		if soldierPivot then
			soldier:PivotTo(soldierPivot * CFrame.Angles(math.rad(0.7) * math.sin(elapsed * 1.6), math.rad(2) * math.sin(elapsed * 0.5), 0))
		end
	end)
end

-- Puts the scene in the world, some of it in each frame. Returns whether it is all there.
local function addSlowly(scene, isStillWanted)
	local pieces = scene:GetChildren()
	for _, piece in ipairs(pieces) do
		piece.Parent = nil
	end
	scene.Parent = workspace
	local began = os.clock()
	for _, piece in ipairs(pieces) do
		if isStillWanted() then
			piece.Parent = scene
		else
			piece:Destroy()
		end
		if os.clock() - began > FRAME_SECONDS then
			task.wait()
			began = os.clock()
		end
	end
	return isStillWanted()
end

-- Yields until the scene is available. Does nothing if the place has no scene.
-- isStillWanted() is checked after waiting, in case the menu closed meanwhile.
-- onProgress(share): optional.
function MenuScene.Show(isStillWanted, onProgress)
	if current then
		return
	end
	local template = ReplicatedStorage:WaitForChild(TEMPLATE_NAME, TEMPLATE_TIMEOUT)
	if not game:IsLoaded() then
		game.Loaded:Wait() -- Its parts arrive together with the rest of the place.
	end
	if not template or current or not isStillWanted() then
		return
	end

	local scene = template:Clone()
	local camera = scene:FindFirstChild("MenuCamera", true)
	if not (camera and camera:IsA("BasePart")) then
		warn("MenuScene: the model has no MenuCamera part; the scene is not shown.")
		scene:Destroy()
		return
	end
	local hideTerrain = MenuTerrain.Show(isStillWanted, onProgress)
	if not hideTerrain then
		scene:Destroy()
		return
	end
	if not addSlowly(scene, isStillWanted) then
		scene:Destroy()
		hideTerrain()
		return
	end
	local restore, owned = {}, {}
	applySunset(restore, owned)
	current = {
		scene = scene,
		camera = camera,
		started = os.clock(),
		restore = restore,
		owned = owned,
		hideTerrain = hideTerrain,
		connection = animate(scene),
	}
end

function MenuScene.Hide()
	shotName = nil
	local shown = current
	if not shown then
		return
	end
	current = nil
	shown.connection:Disconnect()
	shown.scene:Destroy()
	if shown.hideTerrain then
		shown.hideTerrain()
	end
	for _, entry in ipairs(shown.restore) do
		entry[1][entry[2]] = entry[3]
	end
	for _, instance in ipairs(shown.owned) do
		instance:Destroy()
	end
end

-- The model, or nil while it is not shown.
function MenuScene.GetModel()
	return current and current.scene
end

local function currentFraming()
	local part = shotName and current.scene:FindFirstChild(shotName, true)
	local target = part and part:IsA("BasePart") and part.CFrame or current.camera.CFrame
	local progress = current.glideFrom and (os.clock() - current.glideStarted) / SHOT_CHANGE_TIME or 1
	if progress >= 1 then
		return target
	end
	return current.glideFrom:Lerp(target, TweenService:GetValue(progress, Enum.EasingStyle.Cubic, Enum.EasingDirection.InOut))
end

-- Glides to the shot framed by the part with that name (nil, or a part the scene does not
-- have: the main shot).
function MenuScene.SetShot(name)
	if current then
		current.glideFrom = currentFraming()
		current.glideStarted = os.clock()
	end
	shotName = name
end

-- Returns the CFrame and field of view for this frame, or nil while no scene is shown.
function MenuScene.GetShot()
	if not current then
		return nil
	end
	local phase = (os.clock() - current.started) * 2 * math.pi / SWAY_PERIOD
	local drift = CFrame.new(math.sin(phase) * SWAY.X, math.sin(phase * 2) * SWAY.Y, 0)
		* CFrame.Angles(0, math.rad(0.8) * math.sin(phase), 0)
	return currentFraming() * drift, FIELD_OF_VIEW
end

return MenuScene
