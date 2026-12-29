-- Footprints are read once from the authored map, including rotated models.
local Population = {}
local zones, cleared = {}, {}
local tiers = {
	City = 2, PowerPlant = 2, Bunker = 2, Airfield = 2, ["Cinder Borough"] = 2,
	Junkyard = 1, Ruins = 1, ToxicLake = 1, ["River Works"] = 1, Quarry = 1, RadioTower = 1,
}
local profiles = {
	[0] = { day = 4, night = 8, initial = 0, travel = 40, idle = 50, chance = 0.55, special = 12 },
	[1] = { day = 6, night = 10, initial = 2, travel = 30, idle = 25, chance = 0.72, special = 22 },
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
