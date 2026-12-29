-- Run on Studio server. No mutation of the running weather clock.
local W = require(game.ReplicatedStorage.Shared.Weather)
assert(W.Region("Canyon") == "Arid" and W.Region("Desert") == "Arid")
assert(W.Region("Snow") == "Alpine" and W.Region("Plains") == "Temperate")
local count = 0
for region, options in pairs(W.Regions) do
	for _, name in ipairs(options) do
		local encoded = name .. "|100|90"
		local kind, peak = W.Read(region, encoded, 145)
		assert(kind == name and peak == 1)
		local _, rising = W.Read(region, encoded, 105)
		local _, falling = W.Read(region, encoded, 185)
		assert(rising > 0 and rising < 1 and rising == falling)
		assert(W.Read(region, encoded, 190) == "Clear")
		for other in pairs(W.Regions) do
			if other ~= region then assert(W.Read(other, encoded, 145) == "Clear") end
		end
		count += 1
	end
end
assert(count == 8)
assert(W.Events.Sandstorm.rain == 0 and W.Events.Blizzard.air < 0)
assert(W.Events.Drizzle.rain < W.Events.LightRain.rain and W.Events.LightRain.rain < W.Events.Rain.rain)
return "8 weather profiles, regions, fade and expiry OK"
