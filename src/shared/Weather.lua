-- Independent regional fronts. Each replicated string is one atomic event including server time.
local Weather = {}
Weather.Regions = {
	Temperate = { "Drizzle", "LightRain", "Rain", "Storm", "Thunderstorm", "RadioactiveRain" },
	Alpine = { "Blizzard" },
	Arid = { "Sandstorm" },
}

-- Precipitation, horizontal wind, temperature offset, visibility and duration in seconds.
Weather.Events = {
	Clear = { rain = 0, wind = 0, air = 0, haze = 0, dim = 0, min = 90, max = 240 },
	Drizzle = { rain = 0.15, wind = 4, air = -1, haze = 0.4, dim = 0.08, min = 80, max = 160 },
	LightRain = { rain = 0.32, wind = 8, air = -2, haze = 0.8, dim = 0.15, min = 100, max = 210 },
	Rain = { rain = 0.62, wind = 14, air = -3, haze = 1.4, dim = 0.24, min = 110, max = 240 },
	Storm = { rain = 0.88, wind = 32, air = -4, haze = 2.5, dim = 0.36, min = 90, max = 180 },
	Thunderstorm = { rain = 1, wind = 41, air = -5, haze = 3, dim = 0.42, min = 100, max = 180 },
	RadioactiveRain = { rain = 0.72, wind = 19, air = -3, haze = 3.4, dim = 0.34, min = 95, max = 155 },
	Blizzard = { rain = 0.47, wind = 45, air = -6, haze = 5, dim = 0.23, min = 90, max = 170 },
	Sandstorm = { rain = 0, wind = 43, air = 3, haze = 5.5, dim = 0.29, min = 80, max = 150 },
}

function Weather.Region(land)
	if land == "Snow" then return "Alpine" end
	if land == "Desert" or land == "Canyon" then return "Arid" end
	return "Temperate"
end

function Weather.Read(region, encoded, now)
	if type(encoded) ~= "string" then return "Clear", 0 end
	local fields = string.split(encoded, "|")
	local name, start, duration = fields[1], tonumber(fields[2]), tonumber(fields[3])
	if not start or not duration or not table.find(Weather.Regions[region], name) then return "Clear", 0 end
	local elapsed = now - start
	if elapsed < 0 or elapsed >= duration then return "Clear", 0 end
	local fade = math.min(15, duration / 3)
	local t = math.clamp(math.min(elapsed, duration - elapsed) / fade, 0, 1)
	return name, t * t * (3 - 2 * t)
end

function Weather.At(land)
	local region = Weather.Region(land)
	local name, amount = Weather.Read(region, workspace:GetAttribute("Weather" .. region), workspace:GetServerTimeNow())
	local def = Weather.Events[name]
	local base = land == "Snow" and 0.16 or 0
	return name, amount, base + (def.rain - base) * amount, def.wind * amount, def.air * amount
end

return Weather
