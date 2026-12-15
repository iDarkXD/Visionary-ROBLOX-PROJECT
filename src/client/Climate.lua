--[[
	Climate (ModuleScript, client only)

	What the air is like in each land of the map: it snows in the mountains, the desert has sand in
	the air, the swamp has mist... The map says which land is where (see tools/map/MapBuilder.lua);
	without it, the air is the same everywhere.

		Climate.Start(isPaused)           -- isPaused() -> boolean: something else is lighting the scene.
		Climate.Air(property, value)      -- What that property of the Atmosphere should be here,
		                                     if without any climate it would be that (see DayNight).
]]

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Graphics = require(script.Parent:WaitForChild("Graphics"))

local Climate = {}

local rgb = Color3.fromRGB
local CHECK_SECONDS = 0.5
local CHANGE_RATE = 0.5 -- Share, per second, that the air goes towards that of the new land.
local USUAL = { Density = 0.34, Haze = 1.9, Color = rgb(210, 190, 160) } -- That of the day (see DayNight).
local ROOF = 60 -- Studs. Under a roof nothing falls.

-- air: what the Atmosphere would be by day. falls: a name of FALLING, and how much of it.
local CLIMATES = {
	Snow = { air = { Density = 0.4, Haze = 2.3, Color = rgb(204, 214, 228) }, falls = { "Snow", 1 } },
	Desert = { air = { Density = 0.38, Haze = 2.6, Color = rgb(226, 190, 138) }, falls = { "Sand", 1 } },
	Canyon = { air = { Density = 0.37, Haze = 2.3, Color = rgb(222, 168, 126) }, falls = { "Sand", 0.5 } },
	Savanna = { air = { Density = 0.33, Haze = 1.9, Color = rgb(222, 198, 150) }, falls = { "Seeds", 0.5 } },
	Toxic = { air = { Density = 0.47, Haze = 4, Color = rgb(166, 182, 84) }, falls = { "Spores", 1 } },
	Burnt = { air = { Density = 0.45, Haze = 3, Color = rgb(150, 134, 122) }, falls = { "Ash", 1 } },
	Swamp = { air = { Density = 0.46, Haze = 2.8, Color = rgb(158, 172, 140) }, falls = { "Spores", 0.4 } },
	Jungle = { air = { Density = 0.4, Haze = 2.2, Color = rgb(176, 194, 152) }, falls = { "Seeds", 0.6 } },
	Forest = { air = { Density = 0.36, Haze = 1.9, Color = rgb(192, 196, 168) }, falls = { "Seeds", 0.6 } },
	Meadow = { air = { Density = 0.31, Haze = 1.6, Color = rgb(204, 202, 178) }, falls = { "Seeds", 0.8 } },
}

-- What is in the air, around the camera. rate: how many a second, at most.
local FALLING = {
	Snow = { color = rgb(240, 244, 250), size = 0.2, rate = 110, seconds = { 4, 6 }, speed = { 5, 9 }, wind = Vector3.new(1.2, -0.4, 0.6) },
	Sand = { color = rgb(214, 176, 124), size = 0.1, rate = 60, seconds = { 2, 3 }, speed = { 1, 3 }, wind = Vector3.new(9, 0.2, 3) },
	Ash = { color = rgb(96, 92, 90), size = 0.16, rate = 46, seconds = { 5, 8 }, speed = { 2, 4 }, wind = Vector3.new(0.8, 0, 0.4) },
	Spores = { color = rgb(196, 214, 96), size = 0.12, rate = 40, seconds = { 5, 8 }, speed = { 0.4, 1.2 }, wind = Vector3.new(0.3, 0.2, 0.2), glow = 0.8 },
	Seeds = { color = rgb(236, 230, 196), size = 0.09, rate = 26, seconds = { 6, 9 }, speed = { 0.8, 2 }, wind = Vector3.new(0.9, 0, 0.4) },
}
local LOW_SHARE = 0.4 -- How much of it, with low graphics.
local CLOUD = Vector3.new(90, 44, 90) -- Where it appears, around the camera.

local emitters = {}
local cloud
-- What the air is like now; it goes towards that of the land little by little.
local air = table.clone(USUAL)

-- The name of the land where a point is, or nil.
local function landAt(position)
	local map = workspace:FindFirstChild("Map")
	local lands = map and map:FindFirstChild("Lands")
	if not lands then
		return nil
	end
	local step, rows = lands:GetAttribute("Step"), lands:GetAttribute("Rows")
	local point = lands:GetAttribute("Origin"):PointToObjectSpace(position)
	local column, row = math.floor(point.X / step), math.floor(point.Z / step)
	if column < 0 or row < 0 or row >= rows then
		return nil
	end
	local letter = lands.Value:byte(column * rows + row + 1)
	return letter and lands:GetAttribute("Names"):split(",")[letter - 64]
end

local function brightness(color)
	return math.max(color.R, color.G, color.B)
end

function Climate.Air(property, value)
	if property == "Color" then
		-- At night what colours it has less light.
		local light = brightness(value) / brightness(USUAL.Color)
		local here = Color3.new(air.Color.R * light, air.Color.G * light, air.Color.B * light)
		local strength = math.clamp((math.abs(air.Color.R - USUAL.Color.R) + math.abs(air.Color.G - USUAL.Color.G) + math.abs(air.Color.B - USUAL.Color.B)) * 4, 0, 0.75)
		return value:Lerp(here, strength)
	elseif air[property] then
		return value * air[property] / USUAL[property]
	end
	return value
end

local function newEmitter(name, info)
	local emitter = Instance.new("ParticleEmitter")
	emitter.Name = name
	emitter.Shape = Enum.ParticleEmitterShape.Box
	emitter.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	emitter.Color = ColorSequence.new(info.color)
	emitter.LightEmission = info.glow or 0
	emitter.LightInfluence = info.glow and 0.2 or 1
	emitter.Size = NumberSequence.new(info.size)
	emitter.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.15, 0.2),
		NumberSequenceKeypoint.new(0.8, 0.2), NumberSequenceKeypoint.new(1, 1),
	})
	emitter.Lifetime = NumberRange.new(info.seconds[1], info.seconds[2])
	emitter.Speed = NumberRange.new(info.speed[1], info.speed[2])
	emitter.SpreadAngle = Vector2.new(24, 24)
	emitter.Acceleration = info.wind
	emitter.EmissionDirection = Enum.NormalId.Bottom
	emitter.Rate = 0
	emitter.Parent = cloud
	return emitter
end

local function isUnderRoof(position)
	local params = RaycastParams.new()
	params.RespectCanCollide = true
	local character = Players.LocalPlayer.Character
	params.FilterDescendantsInstances = character and { character } or {}
	return workspace:Raycast(position, Vector3.yAxis * ROOF, params) ~= nil
end

local function check(isPaused)
	local position = workspace.CurrentCamera.CFrame.Position
	local climate = not isPaused and CLIMATES[landAt(position)]
	local falls = climate and not isUnderRoof(position) and climate.falls
	local share = Graphics.IsLow() and LOW_SHARE or 1
	for name, emitter in pairs(emitters) do
		emitter.Rate = falls and falls[1] == name and FALLING[name].rate * falls[2] * share or 0
	end
	return climate and climate.air or USUAL
end

function Climate.Start(isPaused)
	require(script.Parent:WaitForChild("GroundCover")).Start(isPaused,landAt,Graphics)
	cloud = Instance.new("Part")
	cloud.Name = "VisionaryClimate"
	cloud.Anchored = true
	cloud.Transparency = 1
	cloud.CanCollide, cloud.CanTouch, cloud.CanQuery, cloud.CastShadow = false, false, false, false
	cloud.Size = CLOUD
	cloud.Parent = workspace
	for name, info in pairs(FALLING) do
		emitters[name] = newEmitter(name, info)
	end

	local goal, sinceCheck = USUAL, CHECK_SECONDS
	RunService.RenderStepped:Connect(function(deltaTime)
		cloud.CFrame = CFrame.new(workspace.CurrentCamera.CFrame.Position + Vector3.yAxis * 8)
		sinceCheck += deltaTime
		if sinceCheck >= CHECK_SECONDS then
			sinceCheck = 0
			goal = check(isPaused())
		end
		local amount = 1 - math.exp(-CHANGE_RATE * deltaTime)
		air.Density += (goal.Density - air.Density) * amount
		air.Haze += (goal.Haze - air.Haze) * amount
		air.Color = air.Color:Lerp(goal.Color, amount)
	end)
end

return Climate
