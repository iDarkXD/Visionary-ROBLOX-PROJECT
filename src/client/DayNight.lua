--[[
	DayNight (ModuleScript, client only)

	The light of the world at each time of the day (see DayCycle). By day it is the one that the
	place has in Lighting; at night there is only the moon, barely enough to see (see Flashlight),
	apart from the lamps (see NightLights). And each land of the map has its own air (see Climate).

		DayNight.Start(isPaused)  -- isPaused() -> boolean: something else is lighting the scene.
]]

local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local DayCycle = require(Shared:WaitForChild("DayCycle"))
local Perks = require(Shared:WaitForChild("Perks"))
local Climate = require(script.Parent:WaitForChild("Climate"))

local DayNight = {}

local UPDATE_SECONDS = 0.1
local PROPERTIES = { "Brightness", "Ambient", "OutdoorAmbient", "ColorShift_Top", "ExposureCompensation" }

-- How Lighting is, its Atmosphere (air) and a ColorCorrectionEffect (tint and saturation).
local day = { tint = Color3.fromRGB(255, 244, 226), saturation = 0.06 } -- Its air is that of the place.
for _, property in ipairs(PROPERTIES) do
	day[property] = Lighting[property]
end
local twilight = {
	Brightness = 2,
	Ambient = Color3.fromRGB(72, 58, 62),
	OutdoorAmbient = Color3.fromRGB(112, 90, 88),
	ColorShift_Top = Color3.fromRGB(90, 40, 8),
	ExposureCompensation = 0.1,
	tint = Color3.fromRGB(255, 232, 212),
	saturation = 0.08,
	air = { -- That of the menu (see MenuScene).
		Density = 0.35,
		Haze = 2.5,
		Glare = 0.4,
		Color = Color3.fromRGB(206, 176, 146),
		Decay = Color3.fromRGB(150, 116, 92),
	},
}
local night = {
	Brightness = 1.8,
	Ambient = Color3.fromRGB(38, 44, 64),
	OutdoorAmbient = Color3.fromRGB(66, 76, 110),
	ColorShift_Top = Color3.fromRGB(20, 34, 70),
	ExposureCompensation = 0.2,
	tint = Color3.fromRGB(206, 218, 255),
	saturation = -0.12,
	air = {
		Density = 0.32,
		Haze = 1.4,
		Glare = 0,
		Color = Color3.fromRGB(110, 124, 160),
		Decay = Color3.fromRGB(54, 62, 92),
	},
}
-- From each hour to the next, it goes from one to the other.
local HOURS = {
	{ 0, night }, { 4.8, night }, { 6, twilight }, { 7.5, day },
	{ 16.5, day }, { 18, twilight }, { 19.2, night }, { 24, night },
}

local NIGHT_EYES = 1.1 -- What is added to the exposure of the night, for those who see in the dark (see Perks).

local correction

local function between(a, b, amount)
	if typeof(a) == "Color3" then
		return a:Lerp(b, amount)
	end
	return a + (b - a) * amount
end

local function updateAir(from, to, amount)
	local atmosphere = Lighting:FindFirstChildOfClass("Atmosphere")
	if not atmosphere then
		return
	end
	if not day.air then
		day.air = {}
		for property in pairs(night.air) do
			day.air[property] = atmosphere[property]
		end
	end
	for property in pairs(night.air) do
		atmosphere[property] = Climate.Air(property, between(from.air[property], to.air[property], amount))
	end
end

local function update()
	local hour = DayCycle.GetHour()
	local index = 1
	while index < #HOURS - 1 and hour >= HOURS[index + 1][1] do
		index += 1
	end
	local from, to = HOURS[index], HOURS[index + 1]
	local amount = math.clamp((hour - from[1]) / (to[1] - from[1]), 0, 1)

	Lighting.ClockTime = hour
	updateAir(from[2], to[2], amount)
	correction.TintColor = between(from[2].tint, to[2].tint, amount)
	correction.Saturation = between(from[2].saturation, to[2].saturation, amount)
	for _, property in ipairs(PROPERTIES) do
		Lighting[property] = between(from[2][property], to[2][property], amount)
	end
	if Perks.Has(Players.LocalPlayer, "Night Eyes") then
		local darkness = (from[2] == night and 1 - amount or 0) + (to[2] == night and amount or 0)
		Lighting.ExposureCompensation += NIGHT_EYES * darkness
	end
end

function DayNight.Start(isPaused)
	correction = Instance.new("ColorCorrectionEffect")
	correction.Name = "VisionaryDayNight"
	correction.Parent = Lighting
	task.spawn(function()
		while true do
			if not isPaused() then
				update()
			end
			task.wait(UPDATE_SECONDS)
		end
	end)
end

return DayNight
