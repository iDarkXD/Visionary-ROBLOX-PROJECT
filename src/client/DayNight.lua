--[[
	DayNight (ModuleScript, client only)

	Tactical Decay world lighting & atmosphere cycle (see docs/guia_de_marca.md §6):
	  01 · Dawn (05:00-07:30): Cold misty stillness (Sat -0.25, Density 0.48)
	  02 · Overcast Day (07:30-16:30): Desaturated dusty clarity (Sat -0.18, Density 0.40)
	  03 · Dust Dusk (16:30-19:00): Amber backlight & glare (Sat -0.05, Glare 0.8, SunRays 0.12)
	  04 · Night (19:00-05:00): Readable cold darkness (Sat -0.22, Bloom 0.60)
	  05 · Safe Zone (local refuge): Smooth 1.5s transition, retaining daylight and blue shadows.

	Also applies LowGraphics +0.2 Brightness compensation (see Graphics.lua) and Perks Night Eyes.

		DayNight.Start(isPaused)  -- isPaused() -> boolean: something else owns Lighting (e.g. MenuScene).
]]

local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local DayCycle = require(Shared:WaitForChild("DayCycle"))
local Perks = require(Shared:WaitForChild("Perks"))
local Climate = require(script.Parent:WaitForChild("Climate"))
local Graphics = require(script.Parent:WaitForChild("Graphics"))

local Tree = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Mutations"))
local DayNight = {}
local moonBlend = 0

local UPDATE_SECONDS = 0.1
local SAFE_CHECK_SECONDS = 0.25
local SAFE_TRANSITION_SECONDS = 1.5
local SAFE_ZONE_TAG = "SafeZone"
local NIGHT_EYES = 1.1

local PROPERTIES = { "Brightness", "Ambient", "OutdoorAmbient", "ColorShift_Top", "ExposureCompensation" }

local rgb = Color3.fromRGB

-- 01 · Dawn (05:00 - 07:30): Cold mist, low saturation, quiet tension
local dawn = {
	Brightness = 1.6,
	Ambient = rgb(74, 80, 88), -- #4A5058
	OutdoorAmbient = rgb(124, 134, 144), -- #7C8690
	ColorShift_Top = rgb(96, 112, 132),
	ExposureCompensation = 0.05,
	tint = rgb(230, 236, 240), -- #E6ECF0
	saturation = -0.25,
	bloom = { Intensity = 0.25, Threshold = 1.1 },
	sunRays = 0.04,
	air = {
		Density = 0.48,
		Haze = 3.0,
		Glare = 0.15,
		Color = rgb(178, 190, 202),
		Decay = rgb(114, 126, 140),
	},
}

-- 02 · Overcast Day (07:30 - 16:30): Flat dusty light, desaturated so enemies & loot pop
local day = {
	Brightness = 2.4,
	Ambient = rgb(99, 101, 105),
	OutdoorAmbient = rgb(143, 153, 165),
	ColorShift_Top = rgb(220, 206, 181),
	ExposureCompensation = 0.05,
	tint = rgb(250, 248, 242),
	saturation = -0.13,
	bloom = { Intensity = 0.18, Threshold = 1.25 },
	sunRays = 0.05,
	air = {
		Density = 0.32,
		Haze = 1.55,
		Glare = 0.2,
		Color = rgb(194, 210, 225),
		Decay = rgb(136, 145, 158),
	},
}

-- 03 · Dust Dusk (16:30 - 19:00): Amber backlight, dusty glare, rising tension
local dusk = {
	Brightness = 2.2,
	Ambient = rgb(90, 68, 52), -- #5A4434
	OutdoorAmbient = rgb(140, 106, 76), -- #8C6A4C
	ColorShift_Top = rgb(180, 108, 54),
	ExposureCompensation = 0.1,
	tint = rgb(255, 226, 192), -- #FFE2C0
	saturation = -0.05,
	bloom = { Intensity = 0.45, Threshold = 1.0 },
	sunRays = 0.12,
	air = {
		Density = 0.45,
		Haze = 3.2,
		Glare = 0.8,
		Color = rgb(214, 168, 124),
		Decay = rgb(148, 104, 72),
	},
}

-- 04 · Night (19:00 - 05:00): Cool darkness; flashlight and loot signals guide readability
local night = {
	Brightness = 1.2,
	Ambient = rgb(30, 36, 48), -- #1E2430
	OutdoorAmbient = rgb(56, 66, 90), -- #38425A
	ColorShift_Top = rgb(24, 38, 72),
	ExposureCompensation = 0.18,
	tint = rgb(200, 212, 240), -- #C8D4F0
	saturation = -0.22,
	bloom = { Intensity = 0.32, Threshold = 1.1 },
	sunRays = 0,
	air = {
		Density = 0.36,
		Haze = 1.6,
		Glare = 0,
		Color = rgb(86, 102, 136),
		Decay = rgb(44, 52, 78),
	},
}

-- 05 · Safe Zone / Refuge local thermal warmth
local SAFE_TINT = rgb(255, 232, 204) -- #FFE8CC
local SAFE_SATURATION = -0.05
local SAFE_AMBIENT = rgb(82, 64, 48)
local COURTYARD = {
	Ambient = rgb(69, 73, 80),
	OutdoorAmbient = rgb(138, 148, 162),
	ColorShift_Top = rgb(156, 151, 142),
	Brightness = 3.15,
}

-- Keyframes across the 24h cycle separating cold dawn from amber dust dusk.
local HOURS = {
	{ 0, night },
	{ 5.0, night },
	{ 6.25, dawn },
	{ 7.5, day },
	{ 16.5, day },
	{ 17.75, dusk },
	{ 19.0, night },
	{ 24, night },
}

local player = Players.LocalPlayer
local correction
local bloom
local sunRays
local safeBlend = 0
local inSafeZone = false
local nextSafeCheck = 0

local function between(a, b, amount)
	if typeof(a) == "Color3" then
		return a:Lerp(b, amount)
	end
	return a + (b - a) * amount
end

local function isPlayerInSafeZone()
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if not root then
		return false
	end
	local pos = root.Position
	for _, volume in ipairs(CollectionService:GetTagged(SAFE_ZONE_TAG)) do
		if volume:IsA("BasePart") and volume:IsDescendantOf(workspace) then
			local point = volume.CFrame:PointToObjectSpace(pos)
			local half = volume.Size * 0.5
			if math.abs(point.X) <= half.X and math.abs(point.Y) <= half.Y and math.abs(point.Z) <= half.Z then
				return true
			end
		end
	end
	return false
end

local function updateAir(from, to, amount)
	local atmosphere = Lighting:FindFirstChildOfClass("Atmosphere")
	if not atmosphere then
		return
	end
	for property in pairs(night.air) do
		atmosphere[property] = Climate.Air(property, between(from.air[property], to.air[property], amount))
	end
end

local function update(dt)
	local hour = DayCycle.GetHour()
	moonBlend += ((workspace:GetAttribute("BloodMoon") and 1 or 0) - moonBlend) * math.min(1, dt * 0.6)
	local index = 1
	while index < #HOURS - 1 and hour >= HOURS[index + 1][1] do
		index += 1
	end
	local from, to = HOURS[index], HOURS[index + 1]
	local amount = math.clamp((hour - from[1]) / (to[1] - from[1]), 0, 1)
	local a, b = from[2], to[2]

	-- Throttled SafeZone detection + smooth 1.5s thermal blend
	local now = os.clock()
	if now >= nextSafeCheck then
		nextSafeCheck = now + SAFE_CHECK_SECONDS
		inSafeZone = isPlayerInSafeZone()
	end
	local targetSafe = inSafeZone and 1 or 0
	if safeBlend ~= targetSafe then
		local step = dt / SAFE_TRANSITION_SECONDS
		if targetSafe > safeBlend then
			safeBlend = math.min(1, safeBlend + step)
		else
			safeBlend = math.max(0, safeBlend - step)
		end
	end

	Lighting.ClockTime = hour
	updateAir(a, b, amount)

	local baseTint = between(a.tint, b.tint, amount)
	local baseSat = between(a.saturation, b.saturation, amount)
	local daylight = safeBlend * ((a == day and 1 - amount or 0) + (b == day and amount or 0))
	local warmth = safeBlend * .32
	correction.TintColor = baseTint:Lerp(SAFE_TINT, warmth):Lerp(rgb(245, 247, 249), daylight)
	correction.TintColor = correction.TintColor:Lerp(rgb(255, 124, 117), moonBlend * 0.72)
	correction.Saturation = between(baseSat, SAFE_SATURATION, warmth)

	for _, property in ipairs(PROPERTIES) do
		local value = between(a[property], b[property], amount)
		if property == "Ambient" and safeBlend > 0 then
			value = value:Lerp(SAFE_AMBIENT, safeBlend * 0.45)
		elseif property == "Brightness" then
			value = value * (1 - Climate.Dimming()) + Graphics.GetBrightnessBoost()
		end
		if COURTYARD[property] then
			value = between(value, COURTYARD[property], daylight)
		end
		if property == "OutdoorAmbient" then value = value:Lerp(rgb(110, 43, 46), moonBlend * 0.7) end
		Lighting[property] = value
	end

	if bloom and bloom.Parent == Lighting then
		bloom.Intensity = between(a.bloom.Intensity, b.bloom.Intensity, amount) * (1 - .38 * safeBlend)
		bloom.Threshold = between(a.bloom.Threshold, b.bloom.Threshold, amount)
	end
	if sunRays and sunRays.Parent == Lighting then
		sunRays.Intensity = between(a.sunRays, b.sunRays, amount) * (1 - Climate.Dimming() * 2)
	end

	if Perks.Has(player, "Night Eyes") or Tree.Has(player, 3, 3) then
		local darkness = (a == night and 1 - amount or 0) + (b == night and amount or 0)
		Lighting.ExposureCompensation += NIGHT_EYES * darkness
	end
end

function DayNight.Start(isPaused)
	require(script.Parent:WaitForChild("TownAtmosphere")).Start(isPaused)
	correction = Lighting:FindFirstChild("VisionaryDayNight") or Instance.new("ColorCorrectionEffect")
	correction.Name = "VisionaryDayNight"
	correction.Parent = Lighting

	bloom = Lighting:FindFirstChildOfClass("BloomEffect")
	if not bloom then
		bloom = Instance.new("BloomEffect")
		bloom.Name = "VisionaryBloom"
		bloom.Size = 24
		bloom.Parent = Lighting
	end

	sunRays = Lighting:FindFirstChildOfClass("SunRaysEffect")
	if not sunRays then
		sunRays = Instance.new("SunRaysEffect")
		sunRays.Name = "VisionarySunRays"
		sunRays.Spread = 0.72
		sunRays.Parent = Lighting
	end

	task.spawn(function()
		local last = os.clock()
		while true do
			local now = os.clock()
			local dt = math.min(0.5, now - last)
			last = now
			if not isPaused() then
				update(dt)
			end
			task.wait(UPDATE_SECONDS)
		end
	end)
end

return DayNight
