--[[
	DayCycle (ModuleScript, shared)

	What time it is in the world. It is the same in all servers, because it comes from Roblox's
	clock: nobody has to keep it. The sky is DayNight's, on the client.

		DayCycle.GetHour()   -> 0 to 24
		DayCycle.IsNight()   -> boolean

	To test at another time, give Workspace the attribute "DayOffset": seconds to go forward.
]]

local DayCycle = {}

-- TODO: decision pending (how long they last). In seconds.
local DAY, NIGHT = 16 * 60, 8 * 60
local SUNRISE, SUNSET = 6, 18

function DayCycle.SetHour(hour,moon)
	local now=workspace:GetAttribute("OpsClock") or workspace:GetServerTimeNow()
	local day=math.floor((now+(workspace:GetAttribute("DayOffset") or 0))/(DAY+NIGHT))
	if moon then day+=3-day%4 end
	local phase=hour>=SUNRISE and hour<SUNSET and (hour-SUNRISE)*DAY/12 or DAY+(hour-SUNSET)%24*NIGHT/12
	workspace:SetAttribute("DayOffset",day*(DAY+NIGHT)+phase-now)
end

function DayCycle.Freeze(on)
	local frozen=workspace:GetAttribute("OpsClock")
	if on and not frozen then
		workspace:SetAttribute("OpsClock",workspace:GetServerTimeNow())
	elseif not on and frozen then
		workspace:SetAttribute("DayOffset",(workspace:GetAttribute("DayOffset") or 0)+frozen-workspace:GetServerTimeNow())
		workspace:SetAttribute("OpsClock",nil)
	end
end

function DayCycle.GetHour()
	local seconds = (workspace:GetAttribute("OpsClock") or workspace:GetServerTimeNow()) + (workspace:GetAttribute("DayOffset") or 0)
	local time = seconds % (DAY + NIGHT)
	if time < DAY then
		return SUNRISE + (SUNSET - SUNRISE) * time / DAY
	end
	return (SUNSET + (24 - SUNSET + SUNRISE) * (time - DAY) / NIGHT) % 24
end

function DayCycle.IsNight()
	local hour = DayCycle.GetHour()
	return hour < SUNRISE or hour >= SUNSET
end

-- Every fourth night. DayOffset also advances the event calendar in Studio.
function DayCycle.IsBloodMoon()
	local seconds = (workspace:GetAttribute("OpsClock") or workspace:GetServerTimeNow()) + (workspace:GetAttribute("DayOffset") or 0)
	return math.floor(seconds / (DAY + NIGHT)) % 4 == 3 and DayCycle.IsNight()
end

return DayCycle
