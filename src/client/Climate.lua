--[[
	Climate (ModuleScript, client only)

	What the air is like in each land of the map: it snows in the mountains, the desert has sand in
	the air, the swamp has mist... Which land is where is Lands'; without a map,
	the air is the same everywhere.

		Climate.Start(isPaused)           -- isPaused() -> boolean: something else is lighting the scene.
		Climate.Air(property, value)      -- What that property of the Atmosphere should be here,
		                                     if without any climate it would be that (see DayNight).
]]

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Graphics = require(script.Parent:WaitForChild("Graphics"))
local Lands = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Lands"))

local Weather = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Weather"))
local Lightning = require(script.Parent:WaitForChild("Lightning"))
local Climate = {}
local dim, targetDim = 0, 0
local rainCloud
local sky, originalCover, originalColor

function Climate.Dimming()
	return dim
end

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
	Rain = { color = rgb(183, 207, 230), size = 0.32, rate = 390, seconds = { 0.4, 0.54 }, speed = { 72, 84 }, wind = Vector3.zero },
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
	if name == "Rain" then
		emitter.Texture = "rbxasset://textures/particles/smoke_main.dds"
		emitter.Orientation = Enum.ParticleOrientation.VelocityParallel
		emitter.Squash = NumberSequence.new(-3)
		emitter.LightEmission = 0.24
		emitter.Transparency = NumberSequence.new(0.36)
		emitter.SpreadAngle = Vector2.new(1, 1)
		emitter.LightInfluence = 0.45
		emitter.Parent = rainCloud
	else
		emitter.Parent = cloud
	end
	return emitter
end

local function isUnderRoof(position)
	local params = RaycastParams.new()
	params.RespectCanCollide = true
	local character = Players.LocalPlayer.Character
	params.FilterDescendantsInstances = character and { character } or {}
	return workspace:Raycast(position, Vector3.yAxis * ROOF, params) ~= nil
end

local function localLand()
	local player = Players.LocalPlayer
	return player:GetAttribute("WeatherLand") or Lands.At(workspace.CurrentCamera.CFrame.Position)
end

local function check(isPaused)
	local position = workspace.CurrentCamera.CFrame.Position
	local land = localLand()
	local climate = not isPaused and CLIMATES[land]
	local name, amount, rain, wind = Weather.At(land)
	if isPaused then amount = 0 end
	local def = Weather.Events[name]
	local base = climate and climate.air or USUAL
	local covered = isPaused or isUnderRoof(position)
	local falls = climate and climate.falls
	local share = Graphics.IsLow() and LOW_SHARE or 1
	local dust, snow = name == "Sandstorm", name == "Blizzard"
	local precipitation = amount > 0 and not dust and not snow
	for kind, emitter in pairs(emitters) do
		local scale = falls and falls[1] == kind and falls[2] or 0
		if kind == "Rain" then
			scale = precipitation and rain or 0
		elseif (dust and kind == "Sand") or (snow and kind == "Snow") then
			scale += amount * 2.4
		else
			scale *= 1 - amount
		end
		local rate = covered and 0 or FALLING[kind].rate * scale * share
		if rate == 0 and emitter.Rate > 0 then emitter:Clear() end
		emitter.Rate = rate
		emitter.Acceleration = FALLING[kind].wind + Vector3.new(wind, 0, wind * 0.3) * (kind == "Rain" and 2 or 0.45)
	end
	targetDim = def.dim * amount
	local clouds = workspace.Terrain:FindFirstChildOfClass("Clouds")
	if not isPaused and clouds then
		if clouds ~= sky then
			sky, originalCover, originalColor = clouds, clouds.Cover, clouds.Color
		end
		clouds.Cover = originalCover + (1 - originalCover) * math.min(1, dim * 3)
		clouds.Color = originalColor:Lerp(rgb(87, 99, 117), dim * 2)
	end
	local radioactive = name == "RadioactiveRain"
	local drop = FALLING.Rain.color
	emitters.Rain.Color = ColorSequence.new(radioactive and drop:Lerp(rgb(172, 240, 98), amount) or drop)
	local tint = radioactive and rgb(154, 189, 88) or dust and rgb(219, 159, 90) or snow and rgb(222, 235, 248) or rgb(142, 161, 185)
	return {
		Color = base.Color:Lerp(tint, amount * (dust and 0.95 or 0.7)),
		Density = base.Density + def.haze * amount * 0.04,
		Haze = base.Haze + def.haze * amount,
	}
end

function Climate.Start(isPaused)
	require(script.Parent:WaitForChild("GroundCover")).Start(isPaused, Lands.At, Graphics)
	cloud = Instance.new("Part")
	cloud.Name = "VisionaryClimate"
	cloud.Anchored = true
	cloud.Transparency = 1
	cloud.CanCollide, cloud.CanTouch, cloud.CanQuery, cloud.CastShadow = false, false, false, false
	cloud.Size = CLOUD
	rainCloud = cloud:Clone()
	rainCloud.Name = "LocalRain"
	rainCloud.Size = Vector3.new(32, 2, 32)
	rainCloud.Parent = workspace
	cloud.Parent = workspace
	Lightning.Start(function()
		return not isPaused() and Weather.At(localLand()) == "Thunderstorm"
	end, Graphics)
	for name, info in pairs(FALLING) do
		emitters[name] = newEmitter(name, info)
	end

	local goal, sinceCheck = USUAL, CHECK_SECONDS
	RunService.RenderStepped:Connect(function(deltaTime)
		cloud.CFrame = CFrame.new(workspace.CurrentCamera.CFrame.Position + Vector3.yAxis * 8)
		local view = workspace.CurrentCamera.CFrame
		rainCloud.CFrame = CFrame.new(view.Position + Vector3.yAxis * 24 + view.LookVector * Vector3.new(8, 0, 8))
		sinceCheck += deltaTime
		if sinceCheck >= CHECK_SECONDS then
			sinceCheck = 0
			goal = check(isPaused())
		end
		local amount = 1 - math.exp(-CHANGE_RATE * deltaTime)
		dim += (targetDim - dim) * amount
		air.Density += (goal.Density - air.Density) * amount
		air.Haze += (goal.Haze - air.Haze) * amount
		air.Color = air.Color:Lerp(goal.Color, amount)
	end)
end

return Climate
