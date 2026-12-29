-- Footprints are read once from the authored map, including rotated models.
local Population = {}
local zones, cleared = {}, {}
local tiers = {
	City = 4, PowerPlant = 2, Bunker = 5, Airfield = 3, ["Cinder Borough"] = 2,
	Junkyard = 1, Ruins = 1, ToxicLake = 1, ["River Works"] = 1, Quarry = 1, RadioTower = 1,
}
local profiles = {
	[3] = { day = 16, night = 26, initial = 8, travel = 17, idle = 10, chance = 0.94, special = 28, pack = 2 },
	[4] = { day = 20, night = 32, initial = 10, travel = 14, idle = 8, chance = 1, special = 25, pack = 3 },
	[5] = { day = 2, night = 4, initial = 0, travel = 65, idle = 80, chance = 0.3, special = 5 },
	[0] = { day = 6, night = 12, initial = 1, travel = 34, idle = 36, chance = 0.55, special = 12 },
	[1] = { day = 6, night = 12, initial = 2, travel = 30, idle = 25, chance = 0.72, special = 22 },
	[2] = { day = 8, night = 14, initial = 4, travel = 22, idle = 16, chance = 0.88, special = 30 },
}
local variants = { "Runner", "Runner", "Spitter", "Exploder", "Screamer", "HalfTurned", "HalfTurned" }
local horizontal = Vector3.new(1, 0, 1)
local COOLDOWN, RADIUS = 120, 150

function Population.Index(map)
	table.clear(zones)
	if not map then return end
	for _, name in { "Places", "County" } do
		local folder = map:FindFirstChild(name)
		if not folder then continue end
		for _, model in folder:GetChildren() do
			local tier = tiers[model.Name]
			if tier and model:IsA("Model") then
				local frame, size = model:GetBoundingBox()
				table.insert(zones, { frame = frame, half = size / 2, tier = tier })
			end
		end
	end
end

function Population.At(pos)
	local tier = 0
	for _, zone in zones do
		local point = zone.frame:PointToObjectSpace(pos)
		if math.abs(point.X) <= zone.half.X + 40 and math.abs(point.Z) <= zone.half.Z + 40 then
			tier = math.max(tier, zone.tier)
		end
	end
	return profiles[tier]
end

function Population.Kind(pos, random)
	if random:NextInteger(1, 100) > Population.At(pos).special then return "Zombie" end
	return variants[random:NextInteger(1, #variants)]
end

function Population.Killed(origin, position, now)
	table.insert(cleared, { origin = origin, position = position, ends = now + COOLDOWN })
end

function Population.Blocked(pos, now)
	local blocked = false
	for i = #cleared, 1, -1 do
		local entry = cleared[i]
		if now >= entry.ends then
			table.remove(cleared, i)
		elseif ((pos - entry.position) * horizontal).Magnitude <= RADIUS
			or ((pos - entry.origin) * horizontal).Magnitude <= RADIUS then
			blocked = true
		end
	end
	return blocked
end

return Population
