--[[
	NightLights (ModuleScript, client only)

	The lamps of the map, which are on when it is dark (see DayCycle): any part tagged "NightLight".
	Then it shines with the colour of its attribute NightColor, and the lights in it are enabled.

		NightLights.Start()
]]

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local DayCycle = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("DayCycle"))

local NightLights = {}

local TAG = "NightLight"
local CHECK_SECONDS = 1
-- A little before sunset, and a little after sunrise.
local ON_HOUR, OFF_HOUR = 17.6, 6.4

local areOn = false

-- How a part is by day is kept in itself: what is far comes and goes (see StreamingEnabled).
local function apply(part)
	if not part:IsA("BasePart") then
		return
	end
	if not part:GetAttribute("DayColor") then
		part:SetAttribute("DayColor", part.Color)
		part:SetAttribute("DayMaterial", part.Material.Name)
	end
	part.Color = areOn and part:GetAttribute("NightColor") or part:GetAttribute("DayColor")
	part.Material = areOn and Enum.Material.Neon or Enum.Material[part:GetAttribute("DayMaterial")]
	for _, child in ipairs(part:GetChildren()) do
		if child:IsA("Light") then
			child.Enabled = areOn
		end
	end
end

function NightLights.Start()
	CollectionService:GetInstanceAddedSignal(TAG):Connect(apply)
	for _, part in ipairs(CollectionService:GetTagged(TAG)) do
		apply(part)
	end
	task.spawn(function()
		while true do
			local hour = DayCycle.GetHour()
			local isDark = hour >= ON_HOUR or hour < OFF_HOUR
			if isDark ~= areOn then
				areOn = isDark
				for _, part in ipairs(CollectionService:GetTagged(TAG)) do
					apply(part)
				end
			end
			task.wait(CHECK_SECONDS)
		end
	end)
end

return NightLights
