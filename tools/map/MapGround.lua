--!optimize 2
--[[
	The ground of the map (see MapBuilder): its terrain. Studio tool: the game does not run it.

		Ground.Prepare()            -- Before anything else. Yields.
		Ground.Sample(x, z)         -> height, land, flat, water. In map space (see MapPlan).
		Ground.Draw(origin)         -- Yields: it takes a minute.

	What takes long to work out (where the lands, the rivers and the mountains are) is worked out on
	a coarse grid, and what is between its points is guessed from them.
]]

local Town = script.Parent.Parent.town
local TownGround = require(Town.TownGround)
local Plan = require(script.Parent.MapPlan)

local Ground = {}

local M = Enum.Material
local rgb = Color3.fromRGB
local noise, clamp, abs, floor, min, max, sqrt = math.noise, math.clamp, math.abs, math.floor, math.min, math.max, math.sqrt

local STEP = Plan.STEP
local LOW, HIGH = Plan.LOW, Plan.HIGH
local COLUMNS, ROWS = (HIGH.X - LOW.X) / STEP + 1, (HIGH.Y - LOW.Y) / STEP + 1

local CELL = 4
local CHUNK = 64 -- Cells.
local PASS_HALF, PASS_REACH, PASS_ROUNDS = 28, 90, 400 -- Of the passes: see levelPasses.
local CRUST = 64 -- Studs that are filled under the ground: where it is thinner, it may not be seen while streaming.
local TOWN_RADIUS = TownGround.RADIUS -- Up to here, the ground is the town's.
local FAR = 1e6

-- The edge of the map is a ring of mountains.
local RIM_WIDTH = 720
Ground.EDGE = 70 -- Nobody gets closer to the end of the ground than this.

-- Terrain materials of the map's own. The first free slot is 23.
local OWN_MATERIALS = {
	MossRock = { 23, M.Rock, rgb(104, 104, 82) },
	SnowRock = { 24, M.Slate, rgb(124, 128, 138) },
	JungleGrass = { 25, M.LeafyGrass, rgb(70, 92, 46) },
	JungleBlades = { 26, M.Grass, rgb(66, 92, 44) },
	DryGrass = { 27, M.LeafyGrass, rgb(122, 126, 66) },
	ToxicMud = { 28, M.Mud, rgb(104, 122, 38) },
	ToxicGrass = { 29, M.LeafyGrass, rgb(140, 150, 44) },
	Street = { 30, M.Asphalt, rgb(84, 82, 80) },
	Sidewalk = { 31, M.Pavement, rgb(146, 140, 130) },
	DarkRock = { 32, M.Slate, rgb(92, 84, 74) },
	ForestFloor = { 33, M.LeafyGrass, rgb(80, 102, 46) },
	RedRock = { 34, M.Sandstone, rgb(152, 86, 56) },
	OchreRock = { 35, M.Sandstone, rgb(188, 128, 78) },
	PaleRock = { 36, M.Sandstone, rgb(208, 172, 128) },
	RedSand = { 37, M.Sand, rgb(184, 118, 78) },
	SavannaGrass = { 38, M.LeafyGrass, rgb(158, 142, 70) },
	SavannaBlades = { 39, M.Grass, rgb(152, 142, 72) },
	MeadowGrass = { 40, M.LeafyGrass, rgb(98, 124, 56) },
	MeadowBlades = { 41, M.Grass, rgb(104, 130, 58) },
	Ash = { 42, M.Ground, rgb(74, 70, 68) },
	AshGrass = { 43, M.LeafyGrass, rgb(100, 92, 74) },
	SwampMud = { 44, M.Mud, rgb(74, 72, 52) },
	SwampGrass = { 45, M.LeafyGrass, rgb(80, 92, 50) },
	Shingle = { 46, M.Ground, rgb(128, 118, 102) },
}

-- And of Roblox's.
local COLORS = {
	[M.Sand] = rgb(193, 162, 112),
	[M.Ground] = rgb(134, 108, 78),
	[M.Mud] = rgb(102, 82, 62),
	[M.Grass] = rgb(104, 112, 56),
	[M.LeafyGrass] = rgb(96, 100, 54),
	[M.Rock] = rgb(128, 112, 90),
	[M.Snow] = rgb(214, 214, 212),
}
local WATER = { color = rgb(40, 84, 88), transparency = 0.55, reflectance = 0.6, waves = 0.12, speed = 8 }

local DESERT, FOREST, JUNGLE, SNOW, PLAINS, TOXIC, CANYON, SAVANNA, MEADOW, BURNT, SWAMP = 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11

-- The mountains that are higher than this have snow.
local SNOW_LINE = 235
-- From how far the ground goes down to a river, or to a lake.
local BANK = 170
local BANK_HEIGHT = 2.5

-- What Ground.Prepare works out: { height, flat, rock, river, level = lists; lands = a list for each }.
local grid

local function smoothstep(a, b, v)
	local t = clamp((v - a) / (b - a), 0, 1)
	return t * t * (3 - 2 * t)
end

-- How far a point is from a line, as a list of numbers: { ax, az, bx - ax, bz - az, 1 / length squared }.
local function segmentDistance(x, z, s)
	local dx, dz = x - s[1], z - s[2]
	local t = clamp((dx * s[3] + dz * s[4]) * s[5], 0, 1)
	dx, dz = dx - s[3] * t, dz - s[4] * t
	return sqrt(dx * dx + dz * dz)
end

local function segmentsOf(line)
	local points, segments = Plan.Route(line, TownGround.GATES), {}
	for i = 1, #points - 1 do
		local a, b = points[i], points[i + 1]
		local d = b - a
		table.insert(segments, { a.X, a.Y, d.X, d.Y, 1 / max(d:Dot(d), 1) })
	end
	return segments
end

local function distanceTo(x, z, segments)
	local best = FAR
	for _, segment in ipairs(segments) do
		best = min(best, segmentDistance(x, z, segment))
	end
	return best
end

------------------------------------------------------------------------------- The shape of each land

local function ridged(x, z, seed)
	local r = 1 - abs(noise(x, z, seed)) * 2
	return r * abs(r)
end

local LAND_HEIGHT = {
	[DESERT] = function(x, z)
		return 4 + 26 * noise(x / 430, z / 430, 1.1) + 13 * ridged(x / 230, z / 140, 4.7)
	end,
	[FOREST] = function(x, z)
		return 10 + 70 * noise(x / 470, z / 470, 2.6) + 18 * noise(x / 150, z / 150, 8.2)
	end,
	[JUNGLE] = function(x, z)
		return 4 + 48 * noise(x / 360, z / 360, 3.4) + 17 * noise(x / 115, z / 115, 6.9)
	end,
	[SNOW] = function(x, z)
		return 42 + 84 * noise(x / 560, z / 560, 5.8) + 40 * ridged(x / 300, z / 300, 9.3)
	end,
	[PLAINS] = function(x, z)
		return 3 + 18 * noise(x / 480, z / 480, 7.7)
	end,
	[TOXIC] = function(x, z)
		return -2 + 9 * noise(x / 240, z / 240, 4.1)
	end,
	-- Flat mountains, in steps.
	[CANYON] = function(x, z)
		local n = noise(x / 460, z / 460, 12.3) + 0.3 * noise(x / 130, z / 130, 3.9)
		return 4 + 8 * noise(x / 300, z / 300, 1.8)
			+ 52 * smoothstep(0.09, 0.14, n) + 46 * smoothstep(0.22, 0.27, n) + 44 * smoothstep(0.36, 0.41, n)
	end,
	[SAVANNA] = function(x, z)
		return 6 + 30 * noise(x / 520, z / 520, 10.4) + 5 * noise(x / 120, z / 120, 2.7)
	end,
	[MEADOW] = function(x, z)
		return 9 + 44 * noise(x / 420, z / 420, 13.6) + 8 * noise(x / 130, z / 130, 4.4)
	end,
	[BURNT] = function(x, z)
		return 6 + 36 * noise(x / 380, z / 380, 15.2) + 10 * noise(x / 110, z / 110, 7.3)
	end,
	[SWAMP] = function(x, z)
		return 1 + 6 * noise(x / 190, z / 190, 16.8)
	end,
}

-- How far from each land a point is, and the height that they give it together.
local function landsAt(x, z, distances)
	local nearest = FAR
	for land, spots in ipairs(grid.spots) do
		local best = FAR
		for _, spot in ipairs(spots) do
			local dx, dz = x - spot[1], z - spot[2]
			best = min(best, sqrt(dx * dx + dz * dz) - spot[3])
		end
		distances[land] = best
		nearest = min(nearest, best)
	end
	local height, total = 0, 0
	for land, distance in ipairs(distances) do
		local weight = 1 - (distance - nearest) / 380
		if weight > 0 then
			weight = weight * weight
			height += LAND_HEIGHT[land](x, z) * weight
			total += weight
		end
	end
	return height / total
end

-- How far outside a place a point is; 0 inside it.
local function outsideOf(place, x, z)
	local dx, dz = abs(x - place.at.X), abs(z - place.at.Y)
	if place.radius then
		return max(sqrt(dx * dx + dz * dz) - place.radius, 0)
	end
	dx, dz = max(dx - place.half.X, 0), max(dz - place.half.Y, 0)
	return sqrt(dx * dx + dz * dz)
end

-- The mountains of a range: how high they are there.
local function rangeHeight(x, z, range)
	local distance = distanceTo(x, z, range.segments)
	if distance > range.width * 1.3 then
		return 0
	end
	distance += noise(x / 300, z / 300, 3.8) * range.width * 0.4
	local amount = 1 - smoothstep(0, range.width, distance)
	local peaks = 0.62 + 0.3 * ridged(x / 520, z / 520, 6.6) + 0.22 * ridged(x / 210, z / 210, 2.9) + 0.35 * noise(x / 700, z / 700, 9.8)
	return max(range.height * amount * peaks, 0)
end

-- The level of the water of a river at a point, and how far from its edge it is.
local function riverAt(x, z)
	local best, level = FAR, 0
	for _, river in ipairs(grid.rivers) do
		for _, s in ipairs(river.segments) do
			local dx, dz = x - s[1], z - s[2]
			local t = clamp((dx * s[3] + dz * s[4]) * s[5], 0, 1)
			dx, dz = dx - s[3] * t, dz - s[4] * t
			local distance = sqrt(dx * dx + dz * dz) - river.half
			if distance < best then
				best, level = distance, s[6] + (s[7] - s[6]) * t
			end
		end
	end
	return best, level
end

-- Makes the passes go up and down little by little, whatever the land that they cross. ways: the points
-- of the grid that are near of a pass = how far. Those of the places stay as they are. Yields.
local function levelPasses(ways)
	local list, heights = {}, {}
	for index, way in pairs(ways) do
		heights[index] = grid.height[index]
		if grid.flat[index] < 0.95 then
			local near = {}
			for _, other in ipairs({ index - 1, index + 1, index - ROWS, index + ROWS }) do
				if ways[other] then
					table.insert(near, other)
				end
			end
			if #near > 0 then
				table.insert(list, { index, near })
			end
		end
	end
	for round = 1, PASS_ROUNDS do
		for _, entry in ipairs(list) do
			local total = 0
			for _, other in ipairs(entry[2]) do
				total += heights[other]
			end
			heights[entry[1]] = total / #entry[2]
		end
		if round % 20 == 0 then
			task.wait()
		end
	end
	for _, entry in ipairs(list) do
		local index = entry[1]
		local share = 1 - smoothstep(PASS_HALF, PASS_REACH, ways[index])
		grid.height[index] += (heights[index] - grid.height[index]) * share
		grid.rock[index] *= 1 - share
	end
end

function Ground.Prepare()
	if grid then
		return
	end
	grid = {
		height = {}, flat = {}, rock = {}, river = {}, level = {}, lands = {}, spots = {}, rivers = {},
		city = Plan.PLACES.City,
	}
	for land, name in ipairs(Plan.LANDS) do
		grid.lands[land], grid.spots[land] = {}, {}
		for _, spot in ipairs(Plan.SPOTS[name]) do
			local point = Plan.At(spot[1], spot[2])
			table.insert(grid.spots[land], { point.X, point.Y, spot[3] })
		end
		for _, direction in ipairs(Plan.AROUND_TOWN[name] or {}) do
			local point = Plan.Toward(direction, Plan.AROUND_TOWN_DISTANCE)
			table.insert(grid.spots[land], { point.X, point.Y, 0 })
		end
	end
	local passes, ranges, cliffs, hills, places, ways = {}, {}, {}, {}, {}, {}
	for _, pass in ipairs(Plan.PASSES) do
		table.move(segmentsOf(pass), 1, 100, #passes + 1, passes)
	end
	for i, river in ipairs(Plan.RIVERS) do
		local segments = segmentsOf(river)
		for k, segment in ipairs(segments) do
			segment[6], segment[7] = river[k][3], river[k + 1][3]
		end
		grid.rivers[i] = { segments = segments, half = river.half }
	end
	for i, range in ipairs(Plan.RANGES) do
		ranges[i] = { segments = segmentsOf(range), height = range.height, width = range.width }
	end
	for i, cliff in ipairs(Plan.CLIFFS) do
		cliffs[i] = { segments = segmentsOf(cliff), height = cliff.height, width = cliff.width }
	end
	for i, hill in ipairs(Plan.HILLS) do
		local point = Plan.At(hill[1], hill[2])
		hills[i] = { x = point.X, z = point.Y, height = hill[3], radius = hill[4] }
	end
	local distances = {}
	for _, place in pairs(Plan.PLACES) do
		place.height = place.height or landsAt(place.at.X, place.at.Y, distances)
		table.insert(places, place)
	end
	-- The lake belongs to the power plant.
	Plan.PLACES.ToxicLake.height = Plan.PLACES.PowerPlant.height
	table.insert(places, { at = Vector2.zero, radius = TOWN_RADIUS + 10, margin = 190, height = 0 })
	for _, lake in ipairs(Plan.LAKES) do
		lake.level = lake.level or landsAt(lake.at.X, lake.at.Y, distances) - 4
	end

	local index = 0
	for column = 0, COLUMNS - 1 do
		local x = LOW.X + column * STEP
		for row = 0, ROWS - 1 do
			local z = LOW.Y + row * STEP
			index += 1
			local height = landsAt(x, z, distances)
			for land, distance in ipairs(distances) do
				grid.lands[land][index] = distance
			end
			local river, level = riverAt(x, z)
			grid.river[index], grid.level[index] = river, level

			-- Where the mountains may be: not on a place, nor on what leads to it.
			local way = distanceTo(x, z, passes)
			if way < PASS_REACH then
				ways[index] = way
			end
			local open = min(smoothstep(50, 480, way), smoothstep(40, 420, river), smoothstep(TOWN_RADIUS + 75, TOWN_RADIUS + 475, sqrt(x * x + z * z)))
			local flat, flatHeight = 0, 0
			for _, place in ipairs(places) do
				local outside = outsideOf(place, x, z)
				if place ~= Plan.PLACES.Cave and place ~= Plan.PLACES.RadioTower then
					open = min(open, smoothstep(40, 500, outside))
				end
				local amount = 1 - smoothstep(0, place.margin, outside)
				if amount > flat then
					flat, flatHeight = amount, place.height
				end
			end
			for _, lake in ipairs(Plan.LAKES) do
				local dx, dz = x - lake.at.X, z - lake.at.Y
				open = min(open, smoothstep(0, 400, sqrt(dx * dx + dz * dz) - lake.radius))
			end

			local rock = 0
			for _, range in ipairs(ranges) do
				local more = rangeHeight(x, z, range) * open
				height += more
				rock = max(rock, smoothstep(30, 120, more))
			end
			local pass = smoothstep(16, 72, way)
			for _, cliff in ipairs(cliffs) do
				local distance = distanceTo(x, z, cliff.segments)
				if distance < cliff.width * 1.4 then
					distance += noise(x / 90, z / 90, 3.8) * cliff.width * 0.45
					local amount = 1 - smoothstep(cliff.width * 0.35, cliff.width * 0.85, distance)
					height += cliff.height * amount * (1 + noise(x / 170, z / 170, 6.6) * 0.8) * pass
					rock = max(rock, amount * pass)
				end
			end
			for _, hill in ipairs(hills) do
				local dx, dz = x - hill.x, z - hill.z
				local distance = sqrt(dx * dx + dz * dz) / hill.radius + noise(x / 120, z / 120, 2.9) * 0.3
				if distance < 1 then
					local amount = 1 - smoothstep(0, 1, distance)
					height += hill.height * amount * (0.2 + 0.8 * smoothstep(0, 220, way))
					if hill.height > 90 then
						rock = max(rock, min(amount * 1.6, 1) * smoothstep(30, 130, way))
					end
				end
			end
			for _, peak in ipairs(Plan.PEAKS) do
				local dx, dz = x - peak.at.X, z - peak.at.Y
				local distance = sqrt(dx * dx + dz * dz) / peak.radius + noise(x / 270, z / 270, 8.4) * 0.16
				if distance < 1 then
					local shape = 1 + 0.26 * ridged(x / 320, z / 320, 4.2) + 0.2 * noise(x / 140, z / 140, 10.7)
					local more = peak.height * (1 - max(distance, 0)) ^ 1.25 * shape * smoothstep(10, 150, way)
					height += more
					rock = max(rock, smoothstep(40, 140, more))
				end
			end
			local edge = min(x - LOW.X, HIGH.X - x, z - LOW.Y, HIGH.Y - z) + noise(x / 190, z / 190, 1.9) * 130
			local rim = 1 - smoothstep(60, RIM_WIDTH, edge)
			local rimHeight = rim * (200 + 110 * ridged(x / 300, z / 300, 7.1) + 120 * noise(x / 500, z / 500, 3.3))
			height += rimHeight
			rock = max(rock, smoothstep(40, 120, rimHeight))

			grid.height[index] = height + (flatHeight - height) * flat
			grid.flat[index], grid.rock[index] = flat, rock * (1 - flat)
		end
		if column % 12 == 0 then
			task.wait()
		end
	end
	levelPasses(ways)
end

------------------------------------------------------------------------------- A point of it

-- Where in the grid a point is: the index of its corner, and how far from it.
local function locate(x, z)
	local column, row = (x - LOW.X) / STEP, (z - LOW.Y) / STEP
	local c, r = clamp(floor(column), 0, COLUMNS - 2), clamp(floor(row), 0, ROWS - 2)
	return c * ROWS + r + 1, clamp(column - c, 0, 1), clamp(row - r, 0, 1)
end

local function between(values, index, u, v)
	local a, b, c, d = values[index], values[index + 1], values[index + ROWS], values[index + ROWS + 1]
	local near, far = a + (b - a) * v, c + (d - c) * v
	return near + (far - near) * u
end

local QUARRY_DEPTH, QUARRY_FLOOR, QUARRY_STEPS = 80, 62, 5

-- An open pit with steps, and a ramp that goes down from the east.
local function quarryDepth(x, z)
	local distance = sqrt(x * x + z * z)
	distance += noise(x / 60, z / 60, 2.2) * 16
	local share = clamp((240 - distance) / (240 - QUARRY_FLOOR), 0, 1)
	local level = share * QUARRY_STEPS
	local whole = floor(level)
	local depth = min((whole + smoothstep(0, 0.4, level - whole)) / QUARRY_STEPS, 1)
	local onRamp = x > 0 and smoothstep(30, 18, abs(z)) or 0
	return QUARRY_DEPTH * (depth + (share - depth) * onRamp)
end

-- The ground under some water and next to it. edge: how far from the edge of the water a point is,
-- less than zero inside it. reach: from there to where it is as deep as it gets.
local function carve(height, edge, level, depth, reach)
	local bank = level + BANK_HEIGHT
	if edge > 0 then
		return bank + (height - bank) * smoothstep(0, BANK, edge)
	end
	return bank - (BANK_HEIGHT + depth) * smoothstep(0, reach, -edge)
end

-- The height of a point, its land (an index of Plan.LANDS), how much of it is the flat ground of a
-- place (0 to 1) and, if there may be water there, its level and whether it is ice.
function Ground.Sample(x, z)
	local index, u, v = locate(x, z)
	local height = between(grid.height, index, u, v)
	local flat = between(grid.flat, index, u, v)
	local rock = between(grid.rock, index, u, v)
	local water, isIce

	local rough = 1 - flat
	height += rough * (noise(x / 31, z / 31, 2.3) * 2.6 + noise(x / 13, z / 13, 8.1))
	if rock > 0 then
		height += rock * (noise(x / 39, z / 39, 5.5) * 22 + ridged(x / 88, z / 88, 11.2) * 26)
	end

	local river = between(grid.river, index, u, v)
	local isRiver = false
	if river < BANK + 20 and flat < 1 then
		river += noise(x / 60, z / 60, 9.1) * 16
		local level = between(grid.level, index, u, v)
		local carved = carve(height, river, level, 9 + noise(x / 110, z / 110, 5.2) * 4, 24)
		height += (carved - height) * (1 - flat)
		if river < 0 and flat == 0 then
			water, isRiver = level, true
		end
	end
	for _, lake in ipairs(Plan.LAKES) do
		local dx, dz = x - lake.at.X, z - lake.at.Y
		local edge = sqrt(dx * dx + dz * dz) - lake.radius
		if edge < BANK + 60 and flat < 1 then
			edge += noise(x / 130, z / 130, 6.7) * 110 + 30
			local carved
			if lake.isSwamp then -- Pools and islands.
				carved = carve(height, edge, lake.level, lake.depth, 60)
				if edge < 0 then
					carved += (noise(x / 62, z / 62, 8.8) * 14 + noise(x / 23, z / 23, 3.1) * 3) * smoothstep(0, 60, -edge)
				end
			else
				carved = carve(height, edge, lake.level, lake.depth, lake.radius * 0.5)
			end
			-- Where a river comes in, or goes out, there is no bank.
			carved = height + (carved - height) * (1 - flat)
			height = isRiver and min(height, carved) or carved
			if edge < 0 and flat == 0 then
				water, isIce = lake.level, lake.isFrozen
			end
		end
	end
	if isIce and height < water then
		height, water = water, nil
	else
		isIce = false
	end

	local distance = x * x + z * z
	if distance < (TOWN_RADIUS + 60) ^ 2 then
		height += TownGround.HeightAt(x, z) * (1 - smoothstep(TOWN_RADIUS - 10, TOWN_RADIUS + 60, sqrt(distance)))
	end
	local place = Plan.PLACES.Quarry.at
	local dx, dz = x - place.X, z - place.Y
	if dx * dx + dz * dz < 270 * 270 then
		height -= quarryDepth(dx, dz)
	end
	place = Plan.PLACES.ToxicLake.at
	dx, dz = x - place.X, z - place.Y
	if dx * dx + dz * dz < 240 * 240 then
		height -= 13 * smoothstep(195, 120, sqrt(dx * dx * 0.7 + dz * dz * 1.6) + noise(x / 70, z / 70, 3.3) * 60)
	end
	place = Plan.PLACES.Ruins
	dx, dz = abs(x - place.at.X), abs(z - place.at.Y)
	if dx < 170 and dz < 170 then
		height -= (7 + noise(x / 40, z / 40, 1.4) * 5) * smoothstep(166, 148, max(dx, dz))
		water = place.height - 1.6
	end

	-- The limits between the lands wind.
	index, u, v = locate(x + noise(x / 90, z / 90, 11.5) * 85 + noise(x / 15, z / 15, 2.4) * 26, z + noise(x / 90, z / 90, 14.5) * 85 + noise(x / 15, z / 15, 7.9) * 26)
	local land, nearest = 1, FAR
	for i = 1, #grid.lands do
		local away = between(grid.lands[i], index, u, v)
		if away < nearest then
			land, nearest = i, away
		end
	end
	return height, land, flat, water, isIce
end

-- Streets of the city, from its middle: where they are and half their width.
Ground.STREETS_X, Ground.STREETS_Z = { -366, -183, 0, 183, 366 }, { -190, 0, 190 }
Ground.STREET_HALF = 14

local function isStreet(dx, dz)
	for _, street in ipairs(Ground.STREETS_X) do
		if abs(dx - street) < Ground.STREET_HALF then
			return true
		end
	end
	for _, street in ipairs(Ground.STREETS_Z) do
		if abs(dz - street) < Ground.STREET_HALF then
			return true
		end
	end
	return false
end

-- The stripes of the rock of the canyon, by height.
local STRATA = { "RedRock", "OchreRock", "RedRock", "PaleRock", "OchreRock" }
local STEEP = { [SNOW] = "SnowRock", [FOREST] = "MossRock", [JUNGLE] = "MossRock", [MEADOW] = "MossRock", [SWAMP] = "MossRock", [TOXIC] = "DarkRock", [BURNT] = "DarkRock" }

-- Enum.Material, or a name of OWN_MATERIALS.
local function materialAt(x, z, height, slope, land, water, isIce)
	if x * x + z * z < (TOWN_RADIUS - 4) ^ 2 then
		return TownGround.MaterialAt(x, z, height)
	end
	local city = grid.city
	local dx, dz = x - city.at.X, z - city.at.Y
	if abs(dx) < city.half.X and abs(dz) < city.half.Y then
		return isStreet(dx, dz) and "Street" or noise(x / 26, z / 26, 4.4) > 0.22 and M.LeafyGrass or "Sidewalk"
	end
	if isIce then
		return noise(x / 30, z / 30, 1.3) > 0.2 and M.Snow or M.Ice
	end
	local grain = noise(x / 9, z / 9, 2.5)
	if water and height < water + 0.9 then
		return land == SWAMP and "SwampMud" or land == SNOW and "Shingle" or grain > 0.15 and "Shingle" or M.Sand
	end
	if land == CANYON and slope > 0.55 then
		return STRATA[floor((height + noise(x / 60, z / 60, 2.2) * 9) / 11) % #STRATA + 1]
	end
	local isHigh = height + noise(x / 50, z / 50, 12.7) * 60 > SNOW_LINE
	if isHigh and slope < 1.15 and land ~= DESERT then
		return slope > 0.85 and grain > 0.1 and "SnowRock" or M.Snow
	end
	if slope > 0.8 then
		return isHigh and "SnowRock" or STEEP[land] or M.Rock
	end
	local patch = noise(x / 44, z / 44, 6.2)
	if land == DESERT then
		return grain + patch * 0.6 > 0.46 and M.Ground or M.Sand
	elseif land == CANYON then
		return grain + patch > 0.42 and "OchreRock" or patch < -0.4 and "SavannaGrass" or "RedSand"
	elseif land == SAVANNA then
		return grain > 0.3 and "SavannaBlades" or grain + patch > 0.5 and M.Ground or "SavannaGrass"
	elseif land == MEADOW then
		return grain > 0.22 and "MeadowBlades" or grain + patch > 0.55 and M.Ground or "MeadowGrass"
	elseif land == BURNT then
		return grain + patch > 0.2 and "AshGrass" or "Ash"
	elseif land == SWAMP then
		return grain + patch > -0.05 and "SwampGrass" or "SwampMud"
	elseif land == SNOW then
		return slope > 0.62 and grain > 0 and "SnowRock" or patch < -0.5 and M.Glacier or M.Snow
	elseif land == PLAINS then
		return grain + patch > 0.35 and M.Ground or patch < -0.35 and "SavannaGrass" or "DryGrass"
	elseif land == TOXIC then
		return grain + patch > -0.1 and "ToxicMud" or "ToxicGrass"
	elseif land == JUNGLE then
		return grain > 0.28 and "JungleBlades" or grain + patch > -0.45 and "JungleGrass" or M.Mud
	end
	-- Only some of the forest has blades of grass, which are expensive.
	return grain > 0.26 and M.Grass or grain + patch > -0.55 and "ForestFloor" or M.Ground
end

------------------------------------------------------------------------------- Drawing it

-- [material] = the number that the terrain knows it by.
local function prepareSlots()
	local terrain = workspace.Terrain
	local slots = {}
	for material, color in pairs(COLORS) do
		terrain:SetMaterialColor(material, color)
	end
	terrain.WaterColor, terrain.WaterTransparency, terrain.WaterReflectance = WATER.color, WATER.transparency, WATER.reflectance
	terrain.WaterWaveSize, terrain.WaterWaveSpeed = WATER.waves, WATER.speed
	for name, own in pairs(OWN_MATERIALS) do
		terrain:SetMaterialSlot(own[1], own[2], "", own[3])
		slots[name] = own[1]
	end
	for slot = 2, 22 do
		local material = terrain:GetMaterialSlot(slot)
		if material then
			slots[material] = slot
		end
	end
	return slots
end

-- x0, z0: the corner of the chunk in the world.
local function drawChunk(origin, slots, x0, z0, sizeX, sizeZ)
	local heights, info = {}, {}
	local lowest, highest = math.huge, -math.huge
	local isWet = false
	for ix = 1, sizeX + 1 do
		local heightRow, infoRow = {}, {}
		heights[ix], info[ix] = heightRow, infoRow
		for iz = 1, sizeZ + 1 do
			-- The north of the map is towards -X, and its east towards -Z.
			local mapX, mapZ = origin.Z - (z0 + (iz - 0.5) * CELL), x0 + (ix - 0.5) * CELL - origin.X
			local height, land, _, water, isIce = Ground.Sample(mapX, mapZ)
			heightRow[iz] = height
			infoRow[iz] = { land, water, mapX, mapZ, isIce }
			lowest, highest = min(lowest, height), max(highest, height, water or height)
			isWet = isWet or water ~= nil
		end
	end
	local bottom = floor((origin.Y + lowest - CRUST) / CELL) * CELL
	local sizeY = math.ceil((origin.Y + highest - bottom) / CELL) + 3
	local materials, solids, liquids = table.create(sizeX), table.create(sizeX), isWet and table.create(sizeX) or nil
	for ix = 1, sizeX do
		local material, solid, liquid = table.create(sizeY), table.create(sizeY), isWet and table.create(sizeY) or nil
		for iy = 1, sizeY do
			material[iy], solid[iy] = table.create(sizeZ, 0), table.create(sizeZ, 0)
			if liquid then
				liquid[iy] = table.create(sizeZ, 0)
			end
		end
		for iz = 1, sizeZ do
			local point = info[ix][iz]
			local land, water, mapX, mapZ, isIce = point[1], point[2], point[3], point[4], point[5]
			if mapX * mapX + mapZ * mapZ > TownGround.HOLLOW * TownGround.HOLLOW then
				local height = heights[ix][iz]
				local slope = max(abs(heights[ix + 1][iz] - height), abs(heights[ix][iz + 1] - height)) / CELL
				local slot = slots[materialAt(mapX, mapZ, height, slope, land, water, isIce)]
				-- Roblox draws the surface half a cell higher than the fill says.
				local surface = origin.Y + height - bottom - CELL / 2
				-- Where it is steep, the fill goes up little by little: if not, it would look like stairs.
				local blend = CELL * clamp(slope, 1, 5)
				for iy = 1, sizeY do
					local fill = (surface - (iy - 0.5) * CELL) / blend + 0.5
					if fill > 0 then
						material[iy][iz] = slot
						solid[iy][iz] = min(fill, 1)
					end
					if water and fill < 1 then
						local depth = (origin.Y + water - bottom - CELL / 2 - (iy - 0.5) * CELL) / CELL + 0.5
						liquid[iy][iz] = clamp(depth, 0, 1)
					end
				end
			end
		end
		materials[ix], solids[ix] = material, solid
		if liquids then
			liquids[ix] = liquid
		end
	end
	workspace.Terrain:WriteVoxelChannels(
		Region3.new(Vector3.new(x0, bottom, z0), Vector3.new(x0 + sizeX * CELL, bottom + sizeY * CELL, z0 + sizeZ * CELL)),
		CELL,
		{ SolidMaterialIndex = materials, SolidOccupancy = solids, LiquidOccupancy = liquids }
	)
end

-- origin: where the middle of the town is in the world (see TownBuilder.ORIGIN).
-- onProgress(share): optional.
function Ground.Draw(origin, onProgress)
	local slots = prepareSlots()
	origin = origin.Position
	local lowX, highX = origin.X + LOW.Y, origin.X + HIGH.Y
	local lowZ, highZ = origin.Z - HIGH.X, origin.Z - LOW.X
	local size = CHUNK * CELL
	local done, total = 0, math.ceil((highX - lowX) / size) * math.ceil((highZ - lowZ) / size)
	for x0 = lowX, highX - CELL, size do
		for z0 = lowZ, highZ - CELL, size do
			local sizeX, sizeZ = min(CHUNK, (highX - x0) / CELL), min(CHUNK, (highZ - z0) / CELL)
			drawChunk(origin, slots, x0, z0, sizeX, sizeZ)
			done += 1
			if onProgress then
				onProgress(done / total)
			end
			task.wait()
		end
	end
end

-- The land of each square of the map of `step` studs, for the game to know (see Climate): a letter
-- for each, "A" for the first of Plan.LANDS; the columns from the west, one after another.
function Ground.Lands(step)
	local letters = {}
	for x = LOW.X + step / 2, HIGH.X, step do
		for z = LOW.Y + step / 2, HIGH.Y, step do
			local _, land = Ground.Sample(x, z)
			table.insert(letters, string.char(64 + land))
		end
	end
	return table.concat(letters)
end

-- What the map looks like from above, for tools/map/draw_map.py: some of its rows of points, from the
-- north to the south, one every `step` studs. For each point, two characters: its land ("A" for the first of Plan.LANDS, "~"
-- for water or "!" for ice) and its height, one character more ("!" is the first) every 4 studs from -20, and every 14 from 160.
function Ground.Survey(step, firstRow, rows)
	local lines = {}
	for row = firstRow, firstRow + rows - 1 do
		local z = LOW.Y + (row + 0.5) * step
		if z > HIGH.Y then
			break
		end
		local line = {}
		for x = LOW.X + step / 2, HIGH.X, step do
			local height, land, _, water, isIce = Ground.Sample(x, z)
			table.insert(line, (water and height < water and "~" or isIce and "!" or string.char(64 + land))
				.. string.char(33 + clamp(floor(height < 160 and (height + 20) / 4 or 45 + (height - 160) / 14), 0, 90)))
		end
		table.insert(lines, table.concat(line))
		task.wait()
	end
	return table.concat(lines, "\n")
end

return Ground
