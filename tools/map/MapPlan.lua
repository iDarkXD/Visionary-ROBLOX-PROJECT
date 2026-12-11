--[[
	What there is in the map and where, from the drawing of the team (see MapBuilder). Studio tool:
	the game does not run it.

	The drawing is 2576 x 1438 pixels, with the town in the middle of it. In it the places look big
	and close to each other; here they have their real size, and SIZE says how far apart they are. It
	is not as long as the drawing: what is in it is closer together from west to east.

	In map space, as in that of the town: studs from the middle of the town, X to the east, Z to the
	south, and Y = 0 is its ground. The Y of the Vector2s is that Z.
]]

local Plan = {}

-- Of the map, in studs: to make it bigger, or smaller, change only this.
local SIZE = Vector2.new(12000, 9000)

local TOWN = Vector2.new(1295, 725)
local DRAWING = Vector2.new(2576, 1438)
local SCALE = SIZE / DRAWING -- Studs for each pixel.
-- The lands and the mountains grow with it.
local GROWTH = math.sqrt(SCALE.X * SCALE.Y) / 3
local STEP = 16 -- The sides of the map are multiples of this.

local function at(x, y)
	return (Vector2.new(x, y) - TOWN) * SCALE
end
Plan.At = at

local function snap(point)
	return Vector2.new(math.round(point.X / STEP), math.round(point.Y / STEP)) * STEP
end

-- The corners of the map.
Plan.STEP = STEP
Plan.LOW, Plan.HIGH = snap(at(0, 0)), snap(at(DRAWING.X, DRAWING.Y))

-- How much wider than tall it is.
Plan.Aspect = (Plan.HIGH.X - Plan.LOW.X) / (Plan.HIGH.Y - Plan.LOW.Y)

local PLANT, CAVE_HILL, BUNKER = at(800, 245), at(2390, 1108), at(2320, 200)

-- The ground is flat there, so that things can be built on it.
-- half: half its size, or radius. margin: what the ground takes to go back to what it is around.
-- sign: in which direction from its middle its name is written (degrees from the north, clockwise).
Plan.PLACES = {
	Airfield = { at = at(330, 240), half = Vector2.new(450, 360), margin = 160, title = "AIRFIELD", sign = 113 },
	PowerPlant = { at = PLANT, radius = 190, margin = 120, title = "POWER PLANT", sign = 160 },
	ToxicLake = { at = PLANT + Vector2.new(70, 720), radius = 230, margin = 110 },
	Camp = { at = at(1540, 250), half = Vector2.new(170, 160), margin = 120, title = "SURVIVORS' CAMP", sign = 276 },
	RadioTower = { at = at(1895, 190), radius = 70, margin = 150, height = 92, title = "RADIO TOWER", sign = 180 },
	Bunker = { at = BUNKER, half = Vector2.new(110, 90), margin = 140, title = "BUNKER", sign = 178 },
	City = { at = at(645, 700), half = Vector2.new(560, 390), margin = 130, title = "DEAD CITY", sign = 90 },
	Quarry = { at = at(270, 1200), radius = 260, margin = 120, title = "QUARRY", sign = 84 },
	Ruins = { at = at(840, 1120), half = Vector2.new(190, 190), margin = 110, title = "SUNKEN RUINS", sign = 350 },
	Pyramid = { at = at(1320, 1180), half = Vector2.new(230, 230), margin = 140, title = "PYRAMID", sign = 0 },
	Coliseum = { at = at(2035, 715), radius = 260, margin = 150, title = "COLISEUM", sign = 270 },
	Junkyard = { at = at(1800, 1130), radius = 250, margin = 120, title = "JUNKYARD", sign = 296 },
	Cave = { at = CAVE_HILL + Vector2.new(0, 180), radius = 45, margin = 70, title = "CAVE", sign = 225 },
	Outpost = { at = at(2210, 1280), half = Vector2.new(80, 90), margin = 90, title = "OUTPOST", sign = 270 },
}

-- Each point of the map has the land of the nearest of these spots. The third number is how much
-- farther than the others it reaches, in thirds of a pixel of the drawing.
Plan.LANDS = { "Desert", "Forest", "Jungle", "Snow", "Plains", "Toxic", "Canyon", "Savanna", "Meadow", "Burnt", "Swamp" }
Plan.SPOTS = {
	-- Dunes around the pyramid, and nowhere else.
	Desert = {
		{ 1320, 1180, 260 }, { 1400, 1360, 160 }, { 1230, 1330, 60 }, { 1640, 1380, 80 },
	},
	-- Red rock: flat mountains, and the quarry.
	Canyon = {
		{ 1600, 1010, 130 }, { 1800, 1110, 260 }, { 1950, 960, 150 }, { 1700, 890, 40 }, { 1760, 1300, 120 }, { 1990, 1240, 120 },
		{ 2200, 1300, 240 }, { 2440, 1330, 150 }, { 270, 1220, 280 }, { 420, 1290, 60 },
	},
	Savanna = {
		{ 2000, 740, 360 }, { 1760, 740, 160 }, { 1560, 740, 40 }, { 1640, 830, 60 }, { 1440, 880, 40 }, { 1820, 620, 60 },
	},
	Meadow = {
		{ 1080, 740, 60 }, { 1180, 780 }, { 1210, 930, 80 }, { 1330, 920, 60 }, { 1060, 1010, 60 }, { 1160, 1150 }, { 1480, 620, 20 },
		{ 1470, 760 },
	},
	Forest = {
		{ 1020, 60 }, { 1010, 200, 60 }, { 1060, 340, 80 }, { 1180, 430, 40 }, { 1300, 100, 200 }, { 1330, 300, 200 },
		{ 1500, 60, 150 }, { 1540, 250, 260 }, { 1390, 460, 80 }, { 1540, 470, 60 }, { 1640, 140, 120 }, { 1640, 350, 60 },
		{ 840, 60 }, { 1210, 570 }, { 1300, 560 }, { 1380, 590 },
	},
	-- What the fire left, between the power plant and the city.
	Burnt = { { 960, 450, 70 }, { 1010, 560, 70 }, { 1110, 520, 20 } },
	Jungle = {
		{ 90, 540, 60 }, { 160, 700, 100 }, { 110, 860, 100 }, { 60, 1040, 60 }, { 90, 1360, 60 }, { 240, 960, 60 },
		{ 480, 1010, 80 }, { 780, 1380, 80 }, { 980, 1330, 60 }, { 1010, 930, 40 },
		{ 560, 930 }, { 780, 950, 60 }, { 1090, 880, 20 }, { 1180, 830 },
	},
	Swamp = { { 640, 1220, 260 }, { 840, 1120, 220 }, { 540, 1330, 60 }, { 960, 1130 } },
	Snow = {
		{ 1800, 80, 120 }, { 1890, 220, 240 }, { 1850, 400, 120 }, { 2080, 330, 240 }, { 2150, 80, 140 }, { 2330, 180, 320 },
		{ 2500, 400, 180 }, { 2400, 560, 140 }, { 2460, 760, 200 }, { 2440, 950, 200 }, { 1690, 520 }, { 1590, 600, 40 }, { 1460, 640 }, { 2390, 1080, 60 },
	},
	Plains = {
		{ 330, 240, 560 }, { 120, 420, 80 }, { 620, 100, 60 }, { 600, 380 }, { 645, 700, 660 },
	},
	Toxic = { { 812, 365, 330 }, { 790, 240, 130 } },
}

-- And around the town, whose own ground has them all (see TownGround): which one there is in each
-- direction from it, in degrees from the north, clockwise.
Plan.AROUND_TOWN = {
	Forest = { 300, 325, 350, 15, 38 }, Snow = { 62 }, Meadow = { 92, 125, 160, 195, 268 }, Jungle = { 233 },
}
Plan.AROUND_TOWN_DISTANCE = 640

-- Ways between the places. Nothing marks them: there are no roads, but the mountains and the cliffs
-- open there, so that one can get everywhere on foot. Each point is of the drawing, or the name of a
-- place or of a gate of the town: to its edge, on the side of the point that it is next to.
Plan.PASSES = {
	-- West: the city, the jungle and the airfield.
	{ "West", { 1100, 736 }, { 985, 716 }, { 832, 700 }, { 645, 700 }, { 458, 700 }, { 380, 712 }, { 290, 740 }, { 190, 762 } },
	{ { 190, 762 }, { 150, 880 }, { 190, 1010 }, { 225, 1105 }, "Quarry" },
	{ { 190, 762 }, { 235, 620 }, { 250, 500 }, { 320, 420 }, "Airfield" },
	{ { 645, 700 }, { 645, 570 }, { 655, 500 }, { 705, 420 }, { 700, 330 } },
	{ { 645, 700 }, { 645, 830 }, { 680, 910 }, { 780, 985 }, { 835, 1050 }, "Ruins" },
	{ "Ruins", { 720, 1120 }, { 660, 1140 }, { 520, 1178 }, { 440, 1200 }, "Quarry" },
	-- North: the forest, the power plant and the mountains.
	{ "North", { 1345, 560 }, { 1312, 492 }, { 1330, 420 }, { 1378, 330 }, { 1440, 250 }, "Camp" },
	{ { 1312, 492 }, { 1200, 430 }, { 1080, 392 }, { 960, 360 }, { 880, 318 }, { 790, 322 }, { 700, 330 }, { 590, 340 }, "Airfield" },
	{ { 1345, 560 }, { 1480, 545 }, { 1640, 480 }, { 1750, 350 }, { 1840, 270 }, "RadioTower" },
	{ { 1840, 270 }, { 1960, 190 }, { 2080, 215 }, { 2200, 300 }, { 2335, 345 } },
	-- East: the coliseum and the snow behind it.
	{ "East", { 1500, 742 }, { 1640, 735 }, { 1780, 716 }, "Coliseum" },
	{ "Coliseum", { 2250, 705 }, { 2350, 680 }, { 2405, 590 }, { 2385, 470 }, { 2335, 345 }, "Bunker" },
	{ { 2350, 680 }, { 2330, 800 }, { 2300, 930 }, { 2280, 1050 }, { 2300, 1180 }, { 2280, 1230 } },
	-- South: the pyramid, the junkyard and the outpost.
	{ "South", { 1302, 920 }, { 1322, 1030 }, "Pyramid" },
	{ { 1302, 920 }, { 1450, 950 }, { 1600, 1000 }, "Junkyard" },
	{ "Coliseum", { 2035, 830 }, { 1960, 920 }, { 1880, 1010 }, "Junkyard" },
	{ "Junkyard", { 1980, 1215 }, { 2080, 1272 }, "Outpost" },
	{ "Outpost", { 2262, 1258 }, { 2280, 1230 }, { 2340, 1195 }, { 2388, 1170 }, "Cave" },
}

-- The great mountains: where their ridge goes, how high it is and how far from it they reach, in studs.
Plan.RANGES = {
	-- The wall of ice, from the radio tower to the snow in the east.
	{ { 1985, 30 }, { 2085, 120 }, { 2160, 230 }, { 2205, 350 }, { 2280, 470 }, { 2300, 640 }, { 2270, 800 }, { 2235, 950 }, height = 430, width = 680 },
	-- And its end, red, around the junkyard.
	{ { 2235, 950 }, { 2140, 1075 }, { 2060, 1200 }, { 1950, 1285 }, { 1830, 1350 }, { 1650, 1405 }, height = 250, width = 400 },
	-- Between the power plant and the camp.
	{ { 1190, 10 }, { 1215, 110 }, { 1190, 220 }, { 1235, 320 }, height = 330, width = 520 },
	-- Between the camp and the radio tower.
	{ { 1700, 50 }, { 1715, 190 }, { 1690, 310 }, height = 300, width = 430 },
	-- Those seen from the town.
	{ { 1120, 660 }, { 1165, 615 }, { 1215, 580 }, { 1275, 560 }, height = 250, width = 350 },
	{ { 1405, 600 }, { 1450, 645 }, { 1475, 695 }, height = 240, width = 330 },
	{ { 1180, 890 }, { 1230, 910 }, height = 150, width = 260 },
	-- The jungle behind the city.
	{ { 440, 470 }, { 350, 545 }, { 290, 650 }, { 280, 770 }, { 305, 900 }, { 370, 1030 }, { 430, 1130 }, height = 270, width = 420 },
	-- Behind the airfield.
	{ { 500, 50 }, { 515, 180 }, { 480, 300 }, height = 230, width = 330 },
	-- South of the ruins.
	{ { 760, 1400 }, { 900, 1360 }, { 1080, 1400 }, height = 210, width = 320 },
}

-- Walls of rock: where they go, how high and how wide.
Plan.CLIFFS = {
	{ { 20, 965 }, { 130, 1000 }, { 130, 1080 }, height = 70, width = 100 },
	{ { 120, 1180 }, { 130, 1290 }, { 230, 1345 }, { 360, 1330 }, height = 60, width = 90 },
}

-- Lone mountains: where, how high and their radius, in studs. The one that is fixed does not grow with
-- the map: the tunnel of the cave is in it.
Plan.HILLS = {
	{ 1822, 420, 190, 300 }, { 2490, 870, 220, 380 }, { 2480, 480, 200, 320 },
	{ 2510, 610, 180, 300 }, { 1895, 190, 70, 420 }, { 2450, 80, 200, 340 }, { 2390, 1108, 150, 250, isFixed = true },
	{ 560, 1060, 60, 260 }, { 1080, 1200, 60, 260 }, { 80, 720, 110, 300 }, { 1560, 380, 110, 300 }, { 880, 560, 60, 260 },
}

-- The highest mountains: where their summit is, how high and their radius, in studs. Unlike the others
-- they come right up to the places. The bunker is inside of its own, and its entrance, at the foot.
Plan.PEAKS = {
	{ at = BUNKER + Vector2.new(20, -560), height = 640, radius = 900 },
}

-- Rivers: the points where they go, each with the height of the water, downstream. half: half their
-- width, in studs.
Plan.RIVERS = {
	{ -- From the frozen mountains to the swamp.
		{ 1960, 470, 42 }, { 1905, 520, 41 }, { 1800, 580, 30 }, { 1700, 640, 22 }, { 1650, 720, 16 }, { 1635, 800, 12 }, { 1560, 890, 8 },
		{ 1470, 975, 5 }, { 1390, 1050, 3 }, { 1180, 1065, 0 }, { 1060, 1085, -1 }, { 960, 1180, -2 }, { 860, 1200, -2.5 }, { 740, 1230, -3 }, { 640, 1230, -3 },
		half = 42,
	},
	{ -- From the jungle to the swamp.
		{ 430, 560, 24 }, { 455, 640, 18 }, { 465, 760, 12 }, { 470, 860, 8 }, { 500, 980, 3 }, { 560, 1110, -2 }, { 640, 1230, -3 },
		half = 34,
	},
}

-- Lakes: how deep they are and, if it is not that of the ground there, the height of the water.
Plan.LAKES = {
	{ at = at(1960, 470), radius = 400, depth = 16, level = 42 },
	{ at = at(640, 1230), radius = 620, depth = 3, level = -3, isSwamp = true },
	{ at = at(1500, 1270), radius = 170, depth = 7 }, -- An oasis.
	{ at = at(1440, 400), radius = 300, depth = 12 },
	{ at = at(1090, 130), radius = 240, depth = 10 },
	{ at = at(2440, 320), radius = 330, depth = 8, isFrozen = true },
}

for _, spots in pairs(Plan.SPOTS) do
	for _, spot in ipairs(spots) do
		spot[3] = (spot[3] or 0) * GROWTH
	end
end
local WIDER, HIGHER = GROWTH ^ 0.75, GROWTH ^ 0.35
for _, cliff in ipairs(Plan.CLIFFS) do
	cliff.width, cliff.height = cliff.width * WIDER, cliff.height * HIGHER
end
for _, hill in ipairs(Plan.HILLS) do
	if not hill.isFixed then
		hill[3], hill[4] = hill[3] * HIGHER, hill[4] * WIDER
	end
end

local TOWN_EDGE = 425

-- Where something is that is seen from the town in that direction, at that distance.
function Plan.Toward(degrees, distance)
	return Vector2.new(math.sin(math.rad(degrees)), -math.cos(math.rad(degrees))) * distance
end

-- The edge of a place, in that direction (a unit vector) from its middle.
function Plan.EdgeOf(place, direction)
	local reach = place.radius
		or math.min(place.half.X / math.max(math.abs(direction.X), 1e-3), place.half.Y / math.max(math.abs(direction.Y), 1e-3))
	return place.at + direction * reach
end

-- The points of a pass, a range or a cliff, in studs. gates: those of the town, TownGround.GATES.
function Plan.Route(line, gates)
	local points = {}
	local function pointOf(value)
		return type(value) == "table" and at(value[1], value[2]) or nil
	end
	for i, value in ipairs(line) do
		if type(value) == "table" then
			table.insert(points, pointOf(value))
		elseif type(value) == "string" then
			local place = Plan.PLACES[value]
			local beside = pointOf(line[i + 1]) or pointOf(line[i - 1])
			table.insert(points, place and Plan.EdgeOf(place, (beside - place.at).Unit) or Plan.Toward(gates[value], TOWN_EDGE))
		end
	end
	return points
end

return Plan
