--[[
	The places of the map (see MapBuilder), as sketches: how big each one is and what it looks like
	from afar. Studio tool: the game does not run it.

	Each of them is drawn from its middle: X to the east, Z to the south, Y = 0 on the ground.
]]

local Town = script.Parent.Parent.town
local Kit = require(Town.TownKit)
local Ground = require(script.Parent.MapGround)
local Plan = require(script.Parent.MapPlan)

local Places = {}

local C, M = Kit.Colors, Enum.Material
local rgb, v3, turn, shade = Color3.fromRGB, Vector3.new, Kit.Turn, Kit.Shade

local INK, BOARD = rgb(226, 204, 158), rgb(70, 56, 44)

------------------------------------------------------------------------------- Shapes

-- Panels around a circle, from one height and radius to others. gaps: which ones are left out, from
-- the north and clockwise: { [0] = true, ... }.
local function ring(b, name, y0, r0, y1, r1, sides, thickness, color, material, gaps)
	local rise, spread = y1 - y0, r1 - r0
	local length, radius = math.sqrt(rise * rise + spread * spread), (r0 + r1) / 2
	local width = 2 * (math.max(r0, r1) + thickness / 2) * math.tan(math.pi / sides)
	for i = 0, sides - 1 do
		if not (gaps and gaps[i]) then
			local placed = CFrame.Angles(0, -i / sides * 2 * math.pi, 0) * CFrame.new(0, 0, -radius) * CFrame.Angles(-math.atan2(spread, rise), 0, 0)
			b.solid(name, 0, (y0 + y1) / 2, 0, width, length, thickness, shade(color, 0.06), material, placed)
		end
	end
end

-- A flat circle. y: of its top.
local function disc(b, name, y, radius, color, material)
	return Kit.MakeSolid(b.tube(name, 0, y - 1, 0, radius * 2, 2, color, material))
end

-- A wall along the sides of a rectangle, in pieces, with a gate where each of `gates` is: { side
-- ("N", "S", "E" or "W"), where along it, how wide }. draw(brush, length): a piece along X.
local function enclose(b, halfX, halfZ, piece, gates, draw)
	local function side(name, x, z, yaw, half)
		local openings = {}
		for _, gate in ipairs(gates) do
			if gate[1] == name then
				table.insert(openings, gate)
			end
		end
		local count = math.round(2 * half / piece)
		local length = 2 * half / count
		for i = 1, count do
			local along = -half + (i - 0.5) * length
			local isOpen = false
			for _, gate in ipairs(openings) do
				isOpen = isOpen or math.abs(along - gate[2]) < gate[3] / 2
			end
			if not isOpen then
				local isAlongX = yaw % 180 == 0
				draw(b.turned(x + (isAlongX and along or 0), 0, z + (isAlongX and 0 or along), turn(yaw)), length)
			end
		end
	end
	side("N", 0, -halfZ, 180, halfX)
	side("S", 0, halfZ, 0, halfX)
	side("E", halfX, 0, 90, halfZ)
	side("W", -halfX, 0, -90, halfZ)
end

local function concreteWall(height)
	return function(b, length)
		b.solid("Wall", 0, height / 2 - 1, 0, length, height + 2, 2, shade(C.Concrete, 0.07), M.Concrete)
		b.solid("Foot", 0, 0.4, 0, length, 2, 4.4, C.ConcreteDark, M.Concrete)
	end
end

local function woodenWall(height)
	return function(b, length)
		local tall = height * Kit.Random(0.9, 1.1)
		b.solid("Wall", 0, tall / 2 - 1, 0, length, tall + 2, 1.4, shade(C.Wood, 0.16), M.WoodPlanks)
		b.box("Post", length / 2, tall / 2 + 0.5, 0, 1.8, tall + 4, 1.8, C.WoodDark, M.Wood)
	end
end

local function shed(b, width, height, length, wall, roof)
	b.solid("Walls", 0, height / 2, 0, width, height, length, wall, M.CorrodedMetal)
	b.gable("Gable", 0, height, length / 2 - 0.5, width, width * 0.28, 1, wall, M.CorrodedMetal)
	b.gable("Gable", 0, height, -length / 2 + 0.5, width, width * 0.28, 1, wall, M.CorrodedMetal)
	b.gableRoof("Roof", 0, height, 0, width, width * 0.28, length + 3, roof, M.CorrodedMetal)
	b.box("Door", 0, height * 0.4, length / 2 + 0.1, width * 0.42, height * 0.8, 0.4, C.Dark, M.SmoothPlastic)
end

local function plane(b, x, z, yaw)
	local p = b.within("Plane", x, 0, z, turn(yaw))
	local lying = turn(0, 90)
	Kit.MakeSolid(p.tube("Fuselage", 0, 5, 0, 5, 40, C.Steel, M.Metal, lying))
	p.ball("Nose", 0, 5, -20, 5, C.SteelDark, M.Metal)
	p.solid("Wing", 0, 4.6, -3, 46, 0.8, 8, shade(C.Steel, 0.1), M.Metal)
	p.solid("Tail", 0, 5.6, 18, 17, 0.6, 5, C.Steel, M.Metal)
	p.solid("Fin", 0, 9, 18.5, 0.6, 7, 5, C.Rust, M.CorrodedMetal)
	for _, side in ipairs({ -1, 1 }) do
		p.tube("Engine", side * 9, 3.6, -5, 2.6, 6, C.SteelDark, M.Metal, lying)
		p.box("Gear", side * 4, 1.6, -2, 0.8, 3.2, 1.6, C.Rubber, M.Rubber)
	end
	p.box("Gear", 0, 1.4, -15, 0.8, 2.8, 1.4, C.Rubber, M.Rubber)
end

-- What it is called, on a board next to the road that comes to it.
local function sign(b, x, z, yaw, title)
	local s = b.within("Sign", x, 0, z, turn(yaw))
	for _, side in ipairs({ -1, 1 }) do
		Kit.MakeSolid(s.box("Post", side * 7, 5, -0.4, 1, 12, 1, C.WoodDark, M.Wood))
	end
	Kit.Sign(s, 0, 8.6, 0, 18, 4.4, title, BOARD, INK)
end

------------------------------------------------------------------------------- The places

local draw = {}

function draw.Airfield(b)
	local function runway(x, z, yaw, length, width)
		local r = b.within("Runway", x, 0, z, turn(yaw))
		r.solid("Tarmac", 0, 0.05, 0, length, 0.5, width, rgb(78, 76, 74), M.Asphalt)
		for along = -length / 2 + 20, length / 2 - 20, 34 do
			r.box("Mark", along, 0.34, 0, 16, 0.1, 1.6, rgb(198, 190, 172), M.SmoothPlastic)
		end
	end
	runway(-120, 20, -43, 700, 56)
	runway(120, -34, 0, 560, 46)
	for _, x in ipairs({ -130, 110 }) do
		local h = b.within("Hangar", x, 0, -270)
		Kit.MakeSolid(h.tube("Shell", 0, 0, 0, 92, 110, C.Steel, M.CorrodedMetal, turn(x < 0 and 90 or 0, x < 0 and 0 or 90)))
		h.box("Door", 0, 15, x < 0 and 46.2 or 55.2, x < 0 and 80 or 56, 30, 0.6, C.Dark, M.SmoothPlastic)
	end
	local tower = b.within("ControlTower", 0, 0, -285)
	tower.solid("Walls", 0, 24, 0, 20, 48, 20, C.Concrete, M.Concrete)
	tower.solid("Cabin", 0, 54, 0, 30, 12, 30, C.Dark, M.SmoothPlastic)
	tower.solid("Roof", 0, 61, 0, 33, 2, 33, C.ConcreteDark, M.Concrete)
	shed(b.within("Hangar", -380, 0, 120, turn(90)), 50, 24, 90, C.RustDark, C.Steel)
	shed(b.within("Barracks", 250, 0, 180), 40, 14, 60, C.Olive, C.RoofGreen)
	plane(b, -345, -200, 40)
	plane(b, 30, -200, 180)
	plane(b, 340, -36, 90)
	plane(b, 70, 190, 70)
	plane(b, -250, 280, 10)
	enclose(b, 446, 356, 34, { { "E", 180, 70 }, { "S", 0, 70 }, { "W", 120, 140 } }, concreteWall(14))
	for _, corner in ipairs({ { 420, -330 }, { 420, 90 }, { 420, 270 } }) do
		Kit.Watchtower(b.within("Watchtower", corner[1], 0, corner[2], turn(-90)), 22)
	end
end

function draw.PowerPlant(b)
	for _, tower in ipairs({ { -70, -60 }, { 62, -78 } }) do
		local t = b.within("CoolingTower", tower[1], 0, tower[2])
		local shape = { { 0, 52 }, { 34, 42 }, { 70, 34 }, { 104, 33 }, { 128, 37 } }
		for i = 1, #shape - 1 do
			local from, to = shape[i], shape[i + 1]
			ring(t, "Shell", from[1], from[2], to[1], to[2], 20, 2, i % 2 == 0 and C.Wall or C.Stone, M.Concrete, i == 1 and { [10] = true } or nil)
		end
		local mouth = t.box("Mouth", 0, 122, 0, 30, 1, 30, C.Dark, M.SmoothPlastic)
		mouth.Transparency = 1
		Kit.Smoke(mouth, 9)
	end
	b.solid("Reactor", 0, 30, 60, 120, 60, 66, C.ConcreteDark, M.Concrete)
	b.solid("Reactor", -24, 70, 60, 50, 22, 50, C.Concrete, M.Concrete)
	b.solid("Annex", 84, 16, 70, 60, 32, 50, C.Concrete, M.Concrete)
	Kit.MakeSolid(b.tube("Chimney", 40, 60, 50, 12, 120, C.Brick, M.Brick))
	for _, pole in ipairs({ { -150, 40 }, { -160, 110 }, { 150, -20 } }) do
		local p = b.within("Pylon", pole[1], 0, pole[2])
		for _, side in ipairs({ -1, 1 }) do
			Kit.MakeSolid(p.bar("Leg", v3(side * 8, -1, 0), v3(side * 2, 60, 0), 1.4, C.Rust, M.CorrodedMetal))
		end
		for _, height in ipairs({ 44, 54 }) do
			p.box("Arm", 0, height, 0, 30, 1.2, 1.2, C.Rust, M.CorrodedMetal)
		end
	end
end

function draw.ToxicLake(b)
	local water = b.box("ToxicWater", 0, -4.6, 0, 460, 1, 380, rgb(58, 132, 12), M.Neon)
	water.Transparency = 0.25
	water.CastShadow = false
	Kit.Seed(31)
	for _ = 1, 10 do
		local x, z = Kit.Random(-130, 130), Kit.Random(-80, 80)
		Kit.Barrel(b, x, -5.4, z, C.Mustard, turn(Kit.Random(0, 360), Kit.Random(20, 100)))
	end
end

function draw.Camp(b)
	enclose(b, 166, 156, 16, { { "W", 10, 34 }, { "S", -40, 30 } }, woodenWall(13))
	for _, x in ipairs({ -148, 148 }) do
		for _, z in ipairs({ -138, 138 }) do
			Kit.Watchtower(b.within("Watchtower", x, 0, z, turn(z > 0 and 180 or 0)), 18)
		end
	end
	for i, spot in ipairs({ { -80, -100 }, { -30, -105 }, { 30, -100 }, { 85, -95 }, { 95, -20 }, { 90, 60 }, { -85, 40 }, { -60, 100 }, { 40, 105 } }) do
		local t = b.within("Tent", spot[1], 0, spot[2], turn(i * 47))
		t.gableRoof("Canvas", 0, 0, 0, 17, 9, 20, shade(i % 2 == 0 and C.Olive or C.Sandbag, 0.1), M.Fabric, 0)
	end
	Kit.FireDrum(b, 0, 0)
	for i, spot in ipairs({ { -16, 10 }, { 18, -8 }, { 14, 22 }, { -30, -30 } }) do
		Kit.Crate(b, spot[1], 0, spot[2], 4, i * 31)
	end
	Kit.Pickup(b.within("Pickup", -110, 0, 10, turn(10)), C.Olive)
	Kit.Car(b.within("Car", 60, 0, 10, turn(60)), C.Teal)
end

function draw.RadioTower(b)
	local LEVELS, HEIGHT = 7, 190
	local function corner(level, i)
		local half = 16 - 13 * level / LEVELS
		local signs = { { -1, -1 }, { 1, -1 }, { 1, 1 }, { -1, 1 } }
		local s = signs[(i - 1) % 4 + 1]
		return v3(s[1] * half, HEIGHT * level / LEVELS, s[2] * half)
	end
	for level = 0, LEVELS - 1 do
		for i = 1, 4 do
			Kit.MakeSolid(b.bar("Leg", corner(level, i), corner(level + 1, i), 2, C.Rust, M.CorrodedMetal))
			b.bar("Beam", corner(level + 1, i), corner(level + 1, i + 1), 1, C.Steel, M.CorrodedMetal)
			b.bar("Brace", corner(level, i), corner(level + 1, i + 1), 0.9, C.Rust, M.CorrodedMetal)
		end
	end
	b.bar("Antenna", v3(0, HEIGHT, 0), v3(0, HEIGHT + 34, 0), 1.2, C.Steel, M.Metal)
	Kit.NightLight(b.ball("Beacon", 0, HEIGHT + 34, 0, 3.4, C.Red, M.SmoothPlastic), rgb(255, 60, 40), 60, 2)
	for i = 0, 5 do
		b.bar("Plate", v3(-2, 120 + i * 8, 7), v3(2, 124 + i * 8, 7), 4, C.ConcreteDark, M.Metal)
	end
	shed(b.within("Hut", 40, 0, 26, turn(-30)), 20, 10, 24, C.Steel, C.SteelDark)
end

-- The bunker, inside its mountain: its gate is in a cut at the foot, and from there a tunnel goes to a
-- hall with a room at each side. Along Z, from the middle of the place towards the north.
local GATE, TUNNEL, HALL, HALL_END = -150, -158, -330, -446
local WAY_HALF, WAY_HEIGHT = 17, 26 -- Of the gate and the tunnel.
local HALL_HALF, HALL_HEIGHT = 72, 44
local ROOM_FROM, ROOM_TO, ROOM_REACH, ROOM_HEIGHT = -352, -424, 136, 20
local DOOR_HALF, DOOR_HEIGHT = 9, 14 -- Of the rooms.
local BUNKER_FLOOR = 0.6

-- What is hollow: { from, to }, two corners.
local BUNKER_HOLES = {
	{ v3(-60, -2, -58), v3(60, 120, GATE - 4) },
	{ v3(-WAY_HALF - 2, -2, GATE), v3(WAY_HALF + 2, WAY_HEIGHT + 3, HALL - 2) },
	{ v3(-HALL_HALF - 2, -2, HALL), v3(HALL_HALF + 2, HALL_HEIGHT + 3, HALL_END) },
	{ v3(-ROOM_REACH, -2, ROOM_FROM), v3(ROOM_REACH, ROOM_HEIGHT + 3, ROOM_TO) },
}

local WARNING = rgb(196, 156, 58)

-- A lamp on a ceiling, always on.
local function strip(b, x, y, z, length, color, range, brightness)
	local lamp = b.box("Lamp", x, y, z, length, 0.4, 1.4, color, M.Neon)
	lamp.CastShadow = false
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness = color, range, brightness
	light.Parent = lamp
end

-- A lamp that is always on: the gate is in the shade of its mountain.
local function beam(part, color, range, brightness)
	part.Color, part.Material, part.CastShadow = color, M.Neon, false
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness = color, range, brightness
	light.Parent = part
end

-- A box of concrete between two corners.
local function block(b, name, x0, y0, z0, x1, y1, z1, color)
	return b.solid(name, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, math.abs(x1 - x0), math.abs(y1 - y0), math.abs(z1 - z0), color or C.Concrete, M.Concrete)
end

local function bunkerGate(b)
	block(b, "Apron", -56, -4, 32, 56, 0.5, GATE, C.ConcreteDark)
	for z = 20, GATE + 30, -24 do
		b.box("Mark", 0, 0.52, z, 1.6, 0.1, 12, WARNING, M.SmoothPlastic)
	end
	-- What holds the sides of the cut.
	for _, side in ipairs({ -1, 1 }) do
		Kit.MakeSolid(b.wedge("Wing", side * 59, 36, GATE + 36, 7, 74, 72, C.Concrete, M.Concrete, turn(180)))
		b.box("Curb", side * 55, 1, GATE + 44, 1.4, 1.2, 100, C.ConcreteDark, M.Concrete)
	end

	block(b, "Front", -62, -4, GATE, -WAY_HALF, 72, GATE - 9)
	block(b, "Front", WAY_HALF, -4, GATE, 62, 72, GATE - 9)
	block(b, "Front", -WAY_HALF, WAY_HEIGHT, GATE, WAY_HALF, 72, GATE - 9)
	block(b, "Eave", -66, 70, GATE + 13, 66, 75, GATE - 9, C.ConcreteDark)
	block(b, "Band", -62, 46, GATE + 1.6, 62, 49, GATE, C.ConcreteDark)
	for _, side in ipairs({ -1, 1 }) do
		-- The frame of the door, and the pillars beside it.
		block(b, "Frame", side * WAY_HALF, 0, GATE + 5, side * (WAY_HALF + 8), 36, GATE, C.ConcreteDark)
		block(b, "Pillar", side * 46, 0, GATE + 9, side * 54, 70, GATE, C.ConcreteDark)
		for _, x in ipairs({ 31, 38 }) do
			b.box("Slit", side * x, 58, GATE + 0.2, 5, 2.4, 0.6, C.Dark, M.SmoothPlastic)
		end
		beam(b.box("Flood", side * 30, 41, GATE + 6, 5, 2.4, 2.4, C.Glow, M.Neon, turn(0, -35)), rgb(255, 228, 188), 60, 1.6)
		b.bar("FloodArm", v3(side * 30, 43, GATE), v3(side * 30, 42, GATE + 6), 0.8, C.SteelDark, M.Metal)
		beam(b.ball("Beacon", side * (WAY_HALF + 4), 38, GATE + 4, 2, C.Red, M.Neon), rgb(255, 60, 40), 16, 1)
		b.bar("Pipe", v3(side * 42, 0, GATE + 2), v3(side * 42, 70, GATE + 2), 1.8, C.Rust, M.CorrodedMetal)

		-- A leaf of the door, stuck half open.
		local leaf = b.within("Door", side * 17.5, BUNKER_FLOOR, GATE - 11.5)
		leaf.solid("Leaf", 0, 12.8, 0, 17, 25.6, 3.4, C.SteelDark, M.DiamondPlate)
		for _, y in ipairs({ 3, 12.8, 22.6 }) do
			leaf.box("Rib", 0, y, 2, 17, 1.8, 1, C.Rust, M.CorrodedMetal)
		end
		for i = 0, 4 do
			leaf.box("Stripe", -side * 7.6, 2.6 + i * 5, 1.8, 1.6, 2.6, 0.4, i % 2 == 0 and WARNING or C.Dark, M.SmoothPlastic)
		end
	end
	block(b, "Frame", -WAY_HALF - 8, WAY_HEIGHT, GATE + 5, WAY_HALF + 8, 36, GATE, C.ConcreteDark)
	for i = -4, 4 do
		b.box("Stripe", i * 4.6, WAY_HEIGHT + 2.4, GATE + 5.1, 2.6, 3.4, 0.4, i % 2 == 0 and WARNING or C.Dark, M.SmoothPlastic, turn(0, 0, 20))
	end
	-- A star over it.
	for i = 0, 2 do
		b.box("Star", 0, 59, GATE + 0.6 + i * 0.15, 15, 5, 0.8, C.Rust, M.CorrodedMetal, turn(0, 0, i * 60))
	end
	b.tube("Star", 0, 59, GATE + 1, 6, 1.4, C.SteelDark, M.Metal, turn(0, 90))

	-- What guards it.
	for _, x in ipairs({ -86, -66, -46, 46, 66, 86 }) do
		Kit.ConcreteWall(b, x, 76, 20, 11, 0)
	end
	for _, side in ipairs({ -1, 1 }) do
		Kit.Watchtower(b.within("Watchtower", side * 88, 0, 52), 22, C.Olive)
		Kit.Sandbags(b, side * 28, 74, 14, 3, 0)
		Kit.Sandbags(b, side * 30, -80, 16, 3, side * 12, 0.5)
	end
	Kit.Container(b.within("Container", -78, 0, -40, turn(74)), C.Olive)
	Kit.Container(b.within("Container", -90, 0, -8, turn(12)), C.Rust)
	local pad = b.turned(80, 0, -14)
	disc(pad, "Helipad", 0.7, 26, C.ConcreteDark, M.Concrete)
	pad.tube("Mark", 0, 0.68, 0, 42, 0.1, WARNING, M.SmoothPlastic)
	pad.tube("Mark", 0, 0.72, 0, 37, 0.1, C.ConcreteDark, M.Concrete)
	Kit.Pickup(b.within("Pickup", -24, 0.5, 18, turn(160)), C.Olive)
	for i = 0, 3 do
		Kit.Crate(b, 42 + (i % 2) * 5, 0.5 + (i // 2) * 4, -60 - (i % 2) * 3, 4, i * 17, C.Olive)
	end
end

local function bunkerRoom(b, side)
	local near, far = side * HALL_HALF, side * ROOM_REACH
	block(b, "Floor", near, -4, ROOM_FROM, far, BUNKER_FLOOR, ROOM_TO, C.ConcreteDark)
	block(b, "Ceiling", near, ROOM_HEIGHT, ROOM_FROM, far, ROOM_HEIGHT + 6, ROOM_TO, C.ConcreteDark)
	block(b, "Wall", near, -4, ROOM_FROM + 4, far, ROOM_HEIGHT + 4, ROOM_FROM - 2)
	block(b, "Wall", near, -4, ROOM_TO + 2, far, ROOM_HEIGHT + 4, ROOM_TO - 4)
	block(b, "Wall", far - side * 2, -4, ROOM_FROM + 4, far + side * 4, ROOM_HEIGHT + 4, ROOM_TO - 4)
	local middle = (ROOM_FROM + ROOM_TO) / 2
	for _, z in ipairs({ middle - 18, middle + 18 }) do
		strip(b, (near + far) / 2, ROOM_HEIGHT - 0.3, z, 14, side < 0 and rgb(255, 214, 160) or rgb(196, 220, 232), 44, 0.7)
	end
	return b.turned((near + far) / 2, 0, middle)
end

local function bunkerInside(b)
	-- The tunnel.
	block(b, "Floor", -WAY_HALF - 6, -4, GATE, WAY_HALF + 6, BUNKER_FLOOR, HALL, C.ConcreteDark)
	block(b, "Ceiling", -WAY_HALF - 6, WAY_HEIGHT, TUNNEL, WAY_HALF + 6, WAY_HEIGHT + 6, HALL)
	for _, side in ipairs({ -1, 1 }) do
		block(b, "Wall", side * WAY_HALF, -4, TUNNEL - 5, side * (WAY_HALF + 6), WAY_HEIGHT + 4, HALL)
		b.bar("Pipe", v3(side * 15.6, 21, TUNNEL), v3(side * 15.6, 21, HALL), 1.4, C.Rust, M.CorrodedMetal)
		b.bar("Pipe", v3(side * 15.8, 18.6, TUNNEL), v3(side * 15.8, 18.6, HALL), 0.8, C.Steel, M.Metal)
		b.box("Line", side * 9, BUNKER_FLOOR + 0.02, (GATE + HALL) / 2, 0.8, 0.1, GATE - HALL, WARNING, M.SmoothPlastic)
	end
	for i, z in ipairs({ -178, -208, -238, -268, -298 }) do
		for _, side in ipairs({ -1, 1 }) do
			block(b, "Rib", side * WAY_HALF, 0, z + 2, side * (WAY_HALF - 2.4), WAY_HEIGHT, z - 2, C.ConcreteDark)
		end
		block(b, "Rib", -WAY_HALF, WAY_HEIGHT - 2, z + 2, WAY_HALF, WAY_HEIGHT, z - 2, C.ConcreteDark)
		strip(b, 0, WAY_HEIGHT - 0.4, z + 15, 8, i % 2 == 0 and rgb(255, 84, 60) or rgb(255, 214, 160), 36, i % 2 == 0 and 1 or 0.7)
	end
	Kit.Sandbags(b, -9, -262, 12, 3, 0, BUNKER_FLOOR)
	Kit.Crate(b, 12, BUNKER_FLOOR, -226, 3.6, 12, C.Olive)
	Kit.Barrel(b, 12.6, BUNKER_FLOOR, -231, C.Rust)

	-- The hall.
	block(b, "Floor", -HALL_HALF - 6, -4, HALL, HALL_HALF + 6, BUNKER_FLOOR, HALL_END, C.ConcreteDark)
	block(b, "Ceiling", -HALL_HALF - 6, HALL_HEIGHT, HALL + 4, HALL_HALF + 6, HALL_HEIGHT + 6, HALL_END - 4, C.ConcreteDark)
	for _, side in ipairs({ -1, 1 }) do
		block(b, "Wall", side * WAY_HALF, -4, HALL + 4, side * (HALL_HALF + 6), HALL_HEIGHT + 4, HALL - 2)
		-- With a doorway to the room there.
		local middle = (ROOM_FROM + ROOM_TO) / 2
		local near, far = side * HALL_HALF, side * (HALL_HALF + 6)
		block(b, "Wall", near, -4, HALL, far, HALL_HEIGHT + 4, middle + DOOR_HALF)
		block(b, "Wall", near, -4, middle - DOOR_HALF, far, HALL_HEIGHT + 4, HALL_END)
		block(b, "Wall", near, DOOR_HEIGHT, middle + DOOR_HALF, far, HALL_HEIGHT + 4, middle - DOOR_HALF)
		block(b, "Frame", near, DOOR_HEIGHT, middle + DOOR_HALF + 2, near - side, DOOR_HEIGHT + 2, middle - DOOR_HALF - 2, WARNING)
		for _, z in ipairs({ -358, -388, -418 }) do
			b.solid("Column", side * 38, HALL_HEIGHT / 2, z, 8, HALL_HEIGHT, 8, C.Concrete, M.Concrete)
			b.box("Band", side * 38, 5, z, 8.3, 3, 8.3, WARNING, M.SmoothPlastic)
		end
		for _, z in ipairs({ -362, -412 }) do
			strip(b, side * 18, HALL_HEIGHT - 0.4, z, 20, rgb(214, 226, 220), 60, 0.75)
		end
		-- Generators.
		for i = 0, 1 do
			local x = side * (52 + i * 12)
			Kit.MakeSolid(b.tube("Generator", x, 8, -437, 9, 15, C.Olive, M.Metal))
			b.tube("Hoop", x, 12, -437, 9.4, 1, C.SteelDark, M.Metal)
			b.bar("Pipe", v3(x, 15, -437), v3(x, HALL_HEIGHT, -437), 1.6, C.Rust, M.CorrodedMetal)
		end
	end
	block(b, "Wall", -WAY_HALF, WAY_HEIGHT, HALL + 4, WAY_HALF, HALL_HEIGHT + 4, HALL - 2)
	block(b, "Wall", -HALL_HALF - 6, -4, HALL_END + 2, HALL_HALF + 6, HALL_HEIGHT + 4, HALL_END - 5)

	-- Where the orders came from.
	block(b, "Dais", -32, 0, -424, 32, 2, HALL_END, C.SteelDark)
	block(b, "Step", -10, 0, -421, 10, 1.3, -424, C.SteelDark)
	b.box("ScreenFrame", 0, 22, HALL_END + 2.6, 56, 24, 1.4, C.Dark, M.Metal)
	for i, color in ipairs({ rgb(64, 128, 92), rgb(46, 84, 66), rgb(64, 128, 92) }) do
		b.box("Screen", (i - 2) * 18, 22, HALL_END + 3.4, 17, 21, 0.4, color, M.Neon).CastShadow = false
	end
	local desks = b.turned(0, 1.4, 0)
	for i = -1, 1 do
		local desk = Kit.Counter(desks, i * 19, -432, 14, 180, C.SteelDark)
		for k = -1, 1 do
			desk.box("Monitor", k * 4.4, 4.8, -0.2, 3, 2.2, 0.8, C.Dark, M.SmoothPlastic)
			desk.box("Picture", k * 4.4, 4.8, 0.24, 2.6, 1.8, 0.1, (i + k) % 2 == 0 and rgb(90, 190, 120) or rgb(40, 60, 50), M.Neon).CastShadow = false
		end
	end
	local map = b.turned(0, 0, -382)
	Kit.MakeSolid(map.tube("Table", 0, 2.2, 0, 18, 3.4, C.SteelDark, M.Metal))
	map.tube("TableTop", 0, 4, 0, 16, 0.4, rgb(70, 120, 100), M.Neon).CastShadow = false
	for _, at in ipairs({ { -56, -342, 5 }, { -50, -343, 4 }, { -56, -349, 4 }, { 60, -344, 5 }, { 54, -342, 3.4 } }) do
		Kit.Crate(b, at[1], BUNKER_FLOOR, at[2], at[3], at[1] * 7, C.Olive)
	end

	-- To the west, the weapons; to the east, the beds.
	local armory = bunkerRoom(b, -1)
	for _, z in ipairs({ -26, 26 }) do
		Kit.Shelves(armory, -4, z * 1.18, 34, z < 0 and 0 or 180, { C.Olive, C.SteelDark, C.Sandbag })
	end
	Kit.Lockers(armory, -28, 0, 14, 90, C.Olive)
	Kit.Counter(armory, 0, 0, 22, 90, C.SteelDark)
	for i = 0, 4 do
		Kit.Crate(armory, 18 + (i % 2) * 5, BUNKER_FLOOR, -22 + i * 3, 3.6, i * 23, C.Olive)
	end
	local barracks = bunkerRoom(b, 1)
	for i = 0, 3 do
		for _, side in ipairs({ -1, 1 }) do
			Kit.Bed(barracks, -20 + i * 13, side * 28, side < 0 and 0 or 180, C.Olive)
		end
	end
	Kit.Lockers(barracks, 28, 0, 12, -90, C.Blue)
	Kit.RoundTable(barracks, -6, 0)
	Kit.RoundTable(barracks, 10, 2)
end

function draw.Bunker(b)
	bunkerGate(b)
	bunkerInside(b)
end

-- The blocks between its streets, each with some buildings as big as they happen to be.
function draw.City(b)
	local half = Plan.PLACES.City.half
	local COLORS = { C.Concrete, C.ConcreteDark, C.Wall, C.Stone, C.Brick, C.Rose, C.Steel }
	local function limits(streets, reach)
		local list, from = {}, -reach + 16
		for _, street in ipairs(streets) do
			table.insert(list, { from, street - Ground.STREET_HALF - 8 })
			from = street + Ground.STREET_HALF + 8
		end
		table.insert(list, { from, reach - 16 })
		return list
	end
	local function building(x0, x1, z0, z1)
		local width, depth = x1 - x0, z1 - z0
		local x, z = (x0 + x1) / 2, (z0 + z1) / 2
		local centre = 1 - math.clamp(math.sqrt(x * x + z * z) / 520, 0, 1)
		local height = Kit.Random(14, 30) + Kit.Random(0, 1) ^ 2 * 90 * centre
		local c = b.within("Building", x, 0, z)
		local color = shade(Kit.Pick(COLORS), 0.1)
		c.solid("Walls", 0, height / 2 - 1, 0, width, height + 2, depth, color, M.Concrete)
		c.box("Plinth", 0, 1.4, 0, width + 0.8, 2.8, depth + 0.8, C.ConcreteDark, M.Concrete)
		for floorY = 12, height - 6, 12 do
			c.box("Windows", 0, floorY - 3, 0, width * 0.86, 4.4, depth + 0.3, C.Dark, M.SmoothPlastic)
			c.box("Windows", 0, floorY - 3, 0, width + 0.3, 4.4, depth * 0.86, C.Dark, M.SmoothPlastic)
		end
		c.box("Cornice", 0, height, 0, width + 1.6, 1.4, depth + 1.6, C.ConcreteDark, M.Concrete)
	end
	Kit.Seed(41)
	for _, across in ipairs(limits(Ground.STREETS_X, half.X)) do
		for _, down in ipairs(limits(Ground.STREETS_Z, half.Y)) do
			local x0, x1, z0, z1 = across[1], across[2], down[1], down[2]
			local roll = Kit.Random(0, 1)
			local midX, midZ = (x0 + x1) / 2 + Kit.Random(-14, 14), (z0 + z1) / 2 + Kit.Random(-12, 12)
			if x1 - x0 < 90 then
				building(x0, x1, z0, midZ - 4)
				building(x0, x1, midZ + 4, z1)
			elseif roll < 0.14 then -- A square, with nothing but what is left of it.
				Kit.Rubble(b, midX, midZ, 34, 14, C.Concrete)
				Kit.Bus(b.within("Bus", midX, 0, midZ, turn(Kit.Random(0, 360))), C.Mustard)
			elseif roll < 0.34 then
				building(x0 + 12, x1 - 12, z0 + 10, z1 - 10)
			elseif roll < 0.64 then
				building(x0, midX - 5, z0, z1)
				building(midX + 5, x1, z0, midZ - 5)
				building(midX + 5, x1, midZ + 5, z1)
			else
				building(x0, midX - 5, z0, midZ - 5)
				building(midX + 5, x1, z0, midZ - 5)
				building(x0, midX - 5, midZ + 5, z1)
				if roll < 0.86 then
					building(midX + 5, x1, midZ + 5, z1)
				end
			end
		end
	end
	for i = 1, 26 do
		local isAcross = i % 2 == 0
		local street = Kit.Pick(isAcross and Ground.STREETS_Z or Ground.STREETS_X)
		local along = Kit.Random(-0.92, 0.92) * (isAcross and half.X or half.Y)
		local aside = street + Kit.Pick({ -7, 7 })
		Kit.Car(b.within("Car", isAcross and along or aside, -0.4, isAcross and aside or along, turn((isAcross and 0 or 90) + Kit.Random(-24, 24))),
			Kit.Pick({ C.Rust, C.Teal, C.Mustard, C.Red, C.Steel, C.Blue }))
	end
	local gates = {}
	for _, street in ipairs(Ground.STREETS_X) do
		table.insert(gates, { "N", street, 46 })
		table.insert(gates, { "S", street, 46 })
	end
	for _, street in ipairs(Ground.STREETS_Z) do
		table.insert(gates, { "E", street, 46 })
		table.insert(gates, { "W", street, 46 })
	end
	enclose(b, half.X - 2, half.Y - 2, 40, gates, concreteWall(13))
end

function draw.Quarry(b)
	local pit = Ground.Sample(Plan.PLACES.Quarry.at.X, Plan.PLACES.Quarry.at.Y) - Plan.PLACES.Quarry.height
	local bottom = b.turned(0, pit, 0)
	shed(bottom.within("Shed", -18, 0, -14, turn(40)), 24, 13, 30, C.Rust, C.RustDark)
	Kit.Container(bottom.within("Container", 22, 0, 24, turn(-20)), C.Rust)
	shed(b.within("Office", 285, 0, -60, turn(-70)), 30, 14, 40, C.RustDark, C.Rust)
	local crane = b.within("Crane", 270, 0, 60, turn(20))
	crane.solid("Mast", 0, 36, 0, 6, 72, 6, C.Mustard, M.CorrodedMetal)
	crane.solid("Arm", -42, 70, 0, 130, 4, 4, C.Mustard, M.CorrodedMetal)
	crane.box("Weight", 18, 65, 0, 12, 10, 9, C.ConcreteDark, M.Concrete)
	crane.bar("Cable", v3(-92, 69, 0), v3(-92, 22, 0), 0.5, C.Dark, M.SmoothPlastic)
end

function draw.Ruins(b)
	Kit.Seed(51)
	enclose(b, 172, 172, 18, { { "N", -20, 34 }, { "W", 0, 38 }, { "S", 40, 30 } }, function(piece, length)
		local height = Kit.Random(7, 20)
		piece.solid("Wall", 0, height / 2 - 2, 0, length + 0.4, height + 4, 5, shade(C.StoneDark, 0.12), M.Cobblestone)
		if height > 15 then
			piece.box("Cap", 0, height + 0.6, 0, length + 1, 1.4, 6.4, C.Stone, M.Cobblestone)
		end
	end)
	for x = -100, 100, 50 do
		for _, z in ipairs({ -70, 70 }) do
			local height = Kit.Random(4, 26)
			Kit.MakeSolid(b.tube("Column", x, height / 2 - 8, z, 7, height + 16, shade(C.Stone, 0.1), M.Cobblestone, turn(0, Kit.Random(-4, 4))))
			b.box("Capital", x, height + 0.6, z, 9, 1.6, 9, C.StoneDark, M.Cobblestone)
		end
	end
	for i = 0, 4 do
		b.solid("Altar", 0, -5 + i * 2, 0, 46 - i * 8, 2.4, 40 - i * 7, shade(C.Stone, 0.06), M.Cobblestone)
	end
end

function draw.Pyramid(b)
	local STEPS, BASE, RISE = 14, 230, 10.5
	for i = 0, STEPS - 1 do
		local width = BASE * (1 - i / STEPS) + 6
		b.solid("Step", 0, (i + 0.5) * RISE - 1, 0, width, RISE + 2, width, shade(C.Wall, 0.05), M.Sandstone)
	end
	-- The stairs, steep, on its four sides. One is for going up.
	local height, length = STEPS * RISE * 0.94, BASE / 2
	for i = 0, 3 do
		local s = b.turned(0, 0, 0, turn(i * 90))
		Kit.MakeSolid(s.wedge("Stairs", 0, height / 2, -length / 2 - 9, 26, height, length + 6, C.Stone, M.Sandstone))
		s.solid("Door", 0, 8, -BASE / 2 - 6, 22, 18, 14, C.StoneDark, M.Sandstone)
		s.box("Dark", 0, 7, -BASE / 2 - 13.1, 11, 14, 0.4, C.Dark, M.SmoothPlastic)
	end
	b.solid("Top", 0, STEPS * RISE + 5, 0, 20, 14, 20, C.Stone, M.Sandstone)
	Kit.Seed(61)
	enclose(b, 226, 226, 22, { { "N", 0, 46 }, { "S", 0, 46 }, { "E", 0, 90 }, { "W", 60, 130 } }, function(piece, span)
		local tall = Kit.Random(3, 14)
		piece.solid("Wall", 0, tall / 2 - 2, 0, span + 0.4, tall + 4, 7, shade(C.Wall, 0.08), M.Sandstone)
	end)
	for _, side in ipairs({ -1, 1 }) do
		Kit.MakeSolid(b.tube("Pillar", side * 34, 15, -205, 11, 32, C.Wall, M.Sandstone))
		b.box("Cap", side * 34, 32, -205, 15, 3, 15, C.Stone, M.Sandstone)
	end
end

function draw.Coliseum(b)
	local SIDES = 24
	local gates = { [0] = true, [6] = true, [12] = true, [18] = true }
	disc(b, "Arena", 0.4, 92, rgb(168, 140, 104), M.Sand)
	ring(b, "Fence", 0, 92, 10, 92, SIDES, 3, C.StoneDark, M.Slate, gates)
	for step = 0, 4 do
		local radius = 102 + step * 18
		ring(b, "Seats", 0, radius, 8 + step * 8, radius, SIDES, 18, step % 2 == 0 and C.Stone or C.StoneDark, M.Slate, gates)
	end
	ring(b, "Wall", 0, 192, 58, 188, SIDES, 6, C.RustDark, M.CorrodedMetal, gates)
	for i = 0, SIDES - 1 do
		local angle = (i + 0.5) / SIDES * 2 * math.pi
		local x, z = math.sin(angle) * 193, -math.cos(angle) * 193
		Kit.MakeSolid(b.bar("Pillar", v3(x, -2, z), v3(x, 66, z), 8, C.Rust, M.CorrodedMetal))
	end
	for i = 0, 3 do
		local g = b.turned(0, 0, 0, turn(i * 90))
		g.solid("Lintel", 0, 47, -190, 52, 18, 10, C.Purple, M.CorrodedMetal)
	end
end

function draw.Junkyard(b)
	Kit.Seed(71)
	shed(b.within("Shed", -60, 0, -110, turn(20)), 62, 24, 84, C.RustDark, C.Rust)
	shed(b.within("Shed", 60, 0, -30, turn(-8)), 46, 22, 78, C.Purple:Lerp(C.Rust, 0.5), C.RustDark)
	shed(b.within("Shed", -80, 0, 80, turn(80)), 56, 22, 90, C.Rust, C.Rose:Lerp(C.Rust, 0.5))
	local taken = { { -60, -110, 60 }, { 60, -30, 52 }, { -80, 80, 60 } }
	local function spot(radius)
		for _ = 1, 60 do
			local angle, distance = Kit.Random(0, 2 * math.pi), 225 * math.sqrt(Kit.Random(0.02, 1))
			local x, z = math.cos(angle) * distance, math.sin(angle) * distance
			local isFree = true
			for _, other in ipairs(taken) do
				isFree = isFree and (x - other[1]) ^ 2 + (z - other[2]) ^ 2 > (radius + other[3]) ^ 2
			end
			if isFree then
				table.insert(taken, { x, z, radius })
				return x, z
			end
		end
	end
	local function scatter(count, radius, build)
		for _ = 1, count do
			local x, z = spot(radius)
			if x then
				build(x, z, turn(Kit.Random(0, 360)))
			end
		end
	end
	scatter(3, 22, function(x, z, turned)
		Kit.Bus(b.within("Bus", x, 0, z, turned), Kit.Pick({ C.Mustard, C.Teal }))
	end)
	scatter(9, 13, function(x, z, turned)
		local color = Kit.Pick({ C.Rust, C.Blue, C.Olive, C.Purple })
		Kit.Container(b.within("Container", x, 0, z, turned), color)
		if Kit.Random(0, 1) < 0.4 then
			Kit.Container(b.within("Container", x, 8.6, z, turned * turn(Kit.Random(-12, 12))), C.Rust)
		end
	end)
	scatter(14, 11, function(x, z, turned)
		Kit.Car(b.within("Car", x, -0.3, z, turned), Kit.Pick({ C.Rust, C.Teal, C.Red, C.Steel, C.Mustard }))
	end)
	scatter(8, 6, function(x, z)
		Kit.Tires(b, x, z, math.floor(Kit.Random(2, 6)))
	end)
	scatter(6, 5, function(x, z)
		Kit.Barrel(b, x, 0, z, Kit.Pick({ C.Rust, C.Olive }))
	end)
end

-- Its tunnel goes into the mountain, to the north. See Places.Dig.
function draw.Cave(b)
	for _, side in ipairs({ -1, 1 }) do
		Kit.MakeSolid(b.bar("Prop", v3(side * 13, -2, -34), v3(side * 12, 20, -34), 2.4, C.WoodDark, M.Wood))
	end
	b.bar("Prop", v3(-15, 20, -34), v3(15, 20, -34), 2.6, C.WoodDark, M.Wood)
	Kit.Crate(b, -20, 0, -20, 4, 20)
	Kit.Barrel(b, 20, 0, -22, C.Rust)
end

function draw.Outpost(b)
	enclose(b, 76, 86, 16, { { "W", 0, 34 }, { "E", -30, 34 } }, woodenWall(11))
	shed(b.within("House", 28, 0, 36, turn(-100)), 30, 14, 42, C.WoodDark, C.Rust)
	Kit.Watchtower(b.within("Watchtower", -54, 0, -64), 18)
	Kit.Pickup(b.within("Pickup", -20, 0, 50, turn(70)), C.Rust)
	Kit.FireDrum(b, -10, -10)
end

------------------------------------------------------------------------------- All of them

-- Hollows out of their mountains the cave and the bunker. origin: where the middle of the town is in the world.
function Places.Dig(origin)
	local terrain, cave = workspace.Terrain, Plan.PLACES.Cave
	local mouth = origin * CFrame.new(cave.at.X, cave.height, cave.at.Y)
	local RADIUS, LENGTH, HALL = 15, 190, 46
	for along = 20, LENGTH, 6 do
		local bend = math.sin(math.max(along - 70, 0) / 38) * 16
		terrain:FillBall((mouth * CFrame.new(bend, 9, -along)).Position, RADIUS, Enum.Material.Air)
	end
	local hall = mouth * CFrame.new(0, 0, -LENGTH - 10)
	terrain:FillBall((hall * CFrame.new(0, 20, 0)).Position, HALL, Enum.Material.Air)
	-- The floor.
	terrain:FillBlock(mouth * CFrame.new(0, -14, -LENGTH / 2 - 26), Vector3.new(64, 24, LENGTH - 10), Enum.Material.Rock)
	terrain:FillCylinder(hall * CFrame.new(0, -14, 0), 24, HALL + 4, Enum.Material.Rock)

	local bunker = Plan.PLACES.Bunker
	local gate = origin * CFrame.new(bunker.at.X, bunker.height, bunker.at.Y)
	for _, hole in ipairs(BUNKER_HOLES) do
		local size = hole[2] - hole[1]
		size = v3(math.abs(size.X), math.abs(size.Y), math.abs(size.Z))
		terrain:FillBlock(gate * CFrame.new((hole[1] + hole[2]) / 2), size, Enum.Material.Air)
	end
end

-- Yields.
function Places.Draw(parent, origin)
	local group = Kit.Group(parent, "Places")
	for name, place in pairs(Plan.PLACES) do
		local model = Kit.Group(nil, name)
		local height = place.height
		local b = Kit.Brush(model, origin * CFrame.new(place.at.X, height, place.at.Y))
		Kit.Seed(11)
		draw[name](b)
		if place.title then
			local out = Plan.Toward(place.sign, 1)
			-- To the right of who comes.
			local spot = Plan.EdgeOf(place, out) - place.at + out * 26 + Vector2.new(out.Y, -out.X) * 26
			local ground = Ground.Sample(place.at.X + spot.X, place.at.Y + spot.Y) - height
			sign(b.turned(0, ground, 0), spot.X, spot.Y, 180 - place.sign, place.title)
		end
		-- Seen from afar, as one thing (see SLIM in the documentation of Roblox).
		model.LevelOfDetail = Enum.ModelLevelOfDetail.SLIM
		model.Parent = group
		task.wait()
	end
end

return Places
