-- One exposure sample per survival tick. No client input or world queries here.
local Catalog = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("SurvivalCatalog"))
local Thermal = {}

function Thermal.Step(temp, wet, gear, env, seconds)
	local normal = Catalog.BODY_TEMP
	local function approach(target, rate)
		local change = rate * seconds
		return math.round(math.clamp(temp + math.clamp(target - temp, -change, change), 30, 43) * 100) / 100
	end
	if env.safe then
		return approach(normal, 0.08), math.max(0, wet - 2 * seconds)
	end

	local wind = env.roof and 0 or math.clamp(env.wind / 45, 0, 1)
	local air = env.air * (env.roof and 0.65 or 1)
	local rain = env.roof and 0 or math.clamp(env.rain, 0, 1)
	local activity = math.clamp(env.activity, 0, 1)
	local fire = env.fire
	if env.swimming then
		wet = 100
	elseif env.wading then
		wet = math.min(100, wet + 3 * seconds)
	else
		local soak = rain * 2.4 * (1 - gear.waterproof)
		local dry = (0.25 + math.max(0, air) * 0.06 + wind * 0.25 + activity * 0.15) * (1 - rain)
		wet = math.clamp(wet + (soak - dry - fire * 0.2) * seconds, 0, 100)
	end

	local moisture = wet / 100
	local insulation = gear.warmth * (1 - 0.65 * moisture)
	local chill = wind * (1 - gear.windproof) * (air <= 0 and 4 or 1)
	local exposure = air - chill - moisture * 4 - (env.swimming and 4 or 0)
	local target
	if exposure > 0 then
		target = normal + (exposure + insulation * 0.25 + activity * 2) * 0.25
	else
		target = normal + math.min(0, exposure + insulation + fire + activity * 2) * 0.3
	end
	return approach(target, env.swimming and 0.08 or 0.03 + math.min(fire, 16) * 0.003), math.round(wet * 100) / 100
end

return Thermal
