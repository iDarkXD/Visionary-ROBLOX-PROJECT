--[[
	DayNight (ModuleScript, client only)

	The light of the world at each time of the day (see DayCycle). By day it is the one that the
	place has in Lighting; at night there is only the moon, barely enough to see (see Flashlight).

		DayNight.Start(isPaused)  -- isPaused() -> boolean: something else is lighting the scene.
]]

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local DayCycle = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("DayCycle"))

local DayNight = {}

local UPDATE_SECONDS = 0.1

-- How Lighting is, and a ColorCorrectionEffect (tint and saturation).
local day = { tint = Color3.new(1, 1, 1), saturation = 0 }
for _, property in ipairs({ "Brightness", "Ambient", "OutdoorAmbient", "ColorShift_Top", "ExposureCompensation" }) do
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
}
local night = {
	Brightness = 1.8,
	Ambient = Color3.fromRGB(38, 44, 64),
	OutdoorAmbient = Color3.fromRGB(66, 76, 110),
	ColorShift_Top = Color3.fromRGB(20, 34, 70),
	ExposureCompensation = 0.2,
	tint = Color3.fromRGB(206, 218, 255),
	saturation = -0.12,
}
-- From each hour to the next, it goes from one to the other.
local HOURS = {
	{ 0, night }, { 4.8, night }, { 6, twilight }, { 7.5, day },
	{ 16.5, day }, { 18, twilight }, { 19.2, night }, { 24, night },
}

local correction

local function between(a, b, amount)
	if typeof(a) == "Color3" then
		return a:Lerp(b, amount)
	end
	return a + (b - a) * amount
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
	for property in pairs(day) do
		local value = between(from[2][property], to[2][property], amount)
		if property == "tint" then
			correction.TintColor = value
		elseif property == "saturation" then
			correction.Saturation = value
		else
			Lighting[property] = value
		end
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
