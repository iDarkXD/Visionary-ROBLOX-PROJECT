--[[
	What is in the square of the town (see TownBuilder): the fountain, the gardens, the market, the
	bandstand, the ring, the pond, the monument, the lamps... Studio tool: the game does not run it.

	In town space: X to the east and Z to the south, with the brush in the middle of the square, on
	its flagstones. Between the main gate and the town hall there is nothing in the way but the
	fountain.
]]

local CollectionService = game:GetService("CollectionService")

local Kit = require(script.Parent.TownKit)

local Plaza = {}

local C, M = Kit.Colors, Enum.Material
local rgb, v3, turn, shade = Color3.fromRGB, Vector3.new, Kit.Turn, Kit.Shade

local WEEDS = { rgb(134, 122, 74), rgb(112, 112, 62), rgb(96, 104, 56) }
local FLOWERS = { rgb(196, 84, 92), rgb(214, 168, 72), rgb(206, 206, 214), rgb(142, 108, 176) }
local WATER = rgb(72, 128, 136)

-- A spot by its direction (degrees from the north, clockwise) and its distance to the middle, and the
-- turn that makes something there look at the middle.
local function spot(direction, distance)
	local angle = math.rad(direction)
	return math.sin(angle) * distance, -math.cos(angle) * distance, -direction
end

------------------------------------------------------------------------------- The fountain

local SCALE = 2.1 -- Of all of it.
local MAST = 14.6

local function water(part, transparency)
	part.Transparency = transparency
	part.CastShadow = false
	return part
end

-- Drops that jump out of a part. They are few: they cost little even on a phone.
local function splash(part, rate, speed)
	local drops = Instance.new("ParticleEmitter")
	drops.Name = "Drops"
	drops.Color = ColorSequence.new(rgb(206, 230, 236))
	drops.LightEmission = 0.3
	drops.Size = NumberSequence.new(0.28, 0.1)
	drops.Transparency = NumberSequence.new(0.3, 0.9)
	drops.Lifetime = NumberRange.new(0.6, 0.9)
	drops.Rate = rate
	drops.Speed = NumberRange.new(speed * 0.7, speed)
	drops.SpreadAngle = Vector2.new(40, 40)
	drops.Acceleration = v3(0, -22, 0)
	drops.EmissionDirection = Enum.NormalId.Top
	drops.Parent = part
end

-- The lights of the square hang from its mast.
local function fountain(b)
	local sides = 12
	for i = 0, sides - 1 do
		local angle = i / sides * 2 * math.pi
		local placed = turn(-math.deg(angle) + 90)
		local x, z = math.cos(angle), math.sin(angle)
		b.solid("Rim", x * 9, 1, z * 9, 5, 2.2, 1.4, shade(C.Stone, 0.07), M.Slate, placed)
		b.box("RimTop", x * 9, 2.25, z * 9, 5.4, 0.5, 2.2, shade(C.StoneDark, 0.07), M.Slate, placed)
	end
	b.tube("Step", 0, 0.16, 0, 23, 0.5, C.StoneDark, M.Slate)
	b.tube("Basin", 0, 0.5, 0, 17.4, 0.3, C.ConcreteDark, M.Concrete)
	water(b.tube("Water", 0, 1.1, 0, 17, 0.9, WATER, M.Glass), 0.45)
	Kit.MakeSolid(b.tube("Pedestal", 0, 2, 0, 4.4, 3.4, C.Stone, M.Slate))
	b.tube("Pedestal", 0, 3.9, 0, 5.2, 0.6, C.StoneDark, M.Slate)
	b.tube("Pedestal", 0, 6, 0, 2, 4, C.Stone, M.Slate)
	b.tube("Bowl", 0, 8.1, 0, 8.4, 0.7, C.Stone, M.Slate)
	b.tube("Bowl", 0, 7.5, 0, 5.4, 0.7, C.StoneDark, M.Slate)
	water(b.tube("Water", 0, 8.5, 0, 7.6, 0.2, WATER, M.Glass), 0.35)
	for i = 0, 7 do -- What falls from the bowl.
		local angle = math.rad(i * 45)
		local x, z = math.cos(angle) * 4.4, math.sin(angle) * 4.4
		water(b.tube("Stream", x, 4.9, z, 0.5, 7.2, rgb(176, 208, 214), M.Glass), 0.45)
		if i % 2 == 0 then
			splash(water(b.box("Splash", x, 1.6, z, 0.6, 0.1, 0.6, WATER, M.Glass), 1), 14, 6)
		end
	end
	b.tube("Mast", 0, (8 + MAST) / 2, 0, 0.6, MAST - 8, C.Iron, M.Metal)
	b.ball("MastTop", 0, MAST + 0.3, 0, 1.2, C.Bronze, M.Metal)
	for i = 0, 3 do
		local angle = math.rad(45 + i * 90)
		local x, z = math.cos(angle), math.sin(angle)
		b.bar("Arm", v3(0, 11.6, 0), v3(x * 2.4, 12.6, z * 2.4), 0.25, C.Iron, M.Metal)
		Kit.NightLight(b.ball("Globe", x * 2.4, 11.8, z * 2.4, 1.4, rgb(206, 186, 150), M.SmoothPlastic), C.Glow, i == 0 and 36 or nil, 1.4)
	end
	b.model.WorldPivot = b.base
	b.model:ScaleTo(SCALE)
end

-- Cables with light bulbs, from the mast to the posts of the square, and between them.
local function lights(b)
	local posts = {}
	for i, direction in ipairs({ 30, 78, 126, 154, 206, 234, 282, 330 }) do
		local x, z = spot(direction, 100)
		b.solid("Post", x, 7, z, 0.7, 14, 0.7, C.WoodDark, M.Wood)
		b.box("PostFoot", x, 0.5, z, 2, 1, 2, C.ConcreteDark, M.Concrete)
		posts[i] = v3(x, 13.6, z)
		if i % 2 == 0 then
			Kit.Cable(b, v3(0, (MAST - 0.6) * SCALE, 0), posts[i], 5, 9, 13)
		end
	end
	for _, pair in ipairs({ { 1, 2 }, { 2, 3 }, { 3, 4 }, { 5, 6 }, { 6, 7 }, { 7, 8 } }) do
		Kit.Cable(b, posts[pair[1]], posts[pair[2]], 3, 8, 10)
	end
end

------------------------------------------------------------------------------- The gardens

local function planter(b, x, z, scale)
	local p = b.within("Planter", x, 0, z, turn(Kit.Random(0, 90)))
	for i = 0, 3 do
		local side = p.turned(0, 0, 0, turn(i * 90))
		side.solid("Rim", 0, 0.9, 5.2, 11.6, 1.8, 1.2, shade(C.Stone, 0.06), M.Slate)
		side.box("Seat", 0, 1.95, 5.2, 12, 0.3, 2, C.WoodLight, M.WoodPlanks)
	end
	p.box("Soil", 0, 1.2, 0, 9.4, 0.4, 9.4, C.WoodDark, M.Ground)
	Kit.Plant(p.model, "Oak", p.at(0, 1, 0, turn(Kit.Random(0, 360))), scale)
	Kit.Plant(p.model, "Bush", p.at(2.8, 1.3, 2.4, turn(Kit.Random(0, 360))), 0.7)
	Kit.Plant(p.model, "Bush", p.at(-2.6, 1.3, -2.8, turn(Kit.Random(0, 360))), 0.6)
end

-- A bed of grass and flowers in the shape of a piece of a ring, around the fountain.
local function garden(b, from, to)
	local INNER, OUTER, COUNT = 50, 80, 7
	local g = b.within("Garden")
	local step = (to - from) / COUNT
	for i = 0, COUNT - 1 do
		local direction = from + (i + 0.5) * step
		local x, z, yaw = spot(direction, (INNER + OUTER) / 2)
		local piece = g.turned(x, 0, z, turn(yaw))
		local half = math.rad(step / 2)
		local near, far = 2 * INNER * math.tan(half), 2 * OUTER * math.tan(half)
		piece.box("Grass", 0, 0.35 + i * 0.004, 0, (near + far) / 2 + 2, 0.7, OUTER - INNER, shade(C.Leaf, 0.05), M.Grass)
		piece.solid("Edge", 0, 0.6, (OUTER - INNER) / 2, near + 0.6, 1.2, 1, shade(C.Stone, 0.06), M.Slate)
		piece.solid("Edge", 0, 0.6, -(OUTER - INNER) / 2, far + 0.6, 1.2, 1, shade(C.Stone, 0.06), M.Slate)
		for _ = 1, 14 do
			local flower = piece.within("Flower", Kit.Random(-near / 2, near / 2), 0.6, Kit.Random(-13, 13))
			local tall = Kit.Random(0.7, 1.3)
			flower.box("Stem", 0, tall / 2, 0, 0.12, tall, 0.12, C.Leaf, M.Grass)
			flower.box("Petals", 0, tall, 0, 0.55, 0.22, 0.55, Kit.Pick(FLOWERS), M.SmoothPlastic, turn(Kit.Random(0, 90), 12))
		end
		Kit.Plant(g.model, "Bush", piece.at(Kit.Random(-3, 3), 0.5, Kit.Random(-11, 9), turn(Kit.Random(0, 360))), Kit.Random(0.6, 1))
	end
	for _, direction in ipairs({ from, to }) do
		local x, z, yaw = spot(direction, (INNER + OUTER) / 2)
		g.solid("Edge", x, 0.6, z, 1, 1.2, OUTER - INNER + 1, shade(C.Stone, 0.06), M.Slate, turn(yaw))
	end
	local x, z = spot((from + to) / 2, (INNER + OUTER) / 2)
	Kit.Plant(g.model, "Oak", b.at(x, 0.4, z, turn(Kit.Random(0, 360))), 0.9)
	for _, share in ipairs({ 0.2, 0.8 }) do
		local px, pz = spot(from + (to - from) * share, OUTER - 9)
		Kit.Plant(g.model, "Oak", b.at(px, 0.4, pz, turn(Kit.Random(0, 360))), Kit.Random(0.5, 0.62))
	end
	local bx, bz, yaw = spot((from + to) / 2, INNER - 4)
	Kit.Bench(g, bx, bz, yaw)
end

------------------------------------------------------------------------------- The rest

-- Cloth on a pole, along the way from the gate to the town hall.
local function flag(b, x, z, color)
	local f = b.within("Flag", x, 0, z)
	f.solid("Foot", 0, 0.8, 0, 2.2, 1.6, 2.2, C.Stone, M.Slate)
	f.tube("Pole", 0, 9, 0, 0.5, 17, C.Iron, M.Metal)
	f.ball("Tip", 0, 17.8, 0, 0.9, C.Bronze, M.Metal)
	f.box("Arm", 0, 16.2, 0, 4.4, 0.3, 0.3, C.Iron, M.Metal)
	f = f.turned(0, 0, 0.36)
	f.box("Cloth", 0, 12, 0, 3.8, 8, 0.14, color, M.Fabric)
	f.box("Band", 0, 14.6, 0, 3.84, 0.5, 0.18, color:Lerp(C.Cream, 0.6), M.Fabric)
	f.box("Mark", 0, 11.8, 0, 1.7, 1.7, 0.18, color:Lerp(C.Cream, 0.6), M.Fabric, turn(0, 0, 45))
	for i = -1, 1, 2 do
		f.box("Tail", i * 0.95, 7.4, 0, 1.8, 1.6, 0.14, color, M.Fabric)
	end
end

-- A roof on columns, with a floor to go up to.
local function bandstand(b, x, z, yaw)
	local s = b.within("Bandstand", x, 0, z, turn(yaw))
	for i = 0, 5 do -- Twelve sides.
		s.solid("Floor", 0, 1, 0, 26, 2, 26 * math.tan(math.pi / 12), C.WoodLight, M.WoodPlanks, turn(i * 30))
		s.solid("Step", 0, 0.5, 0, 30, 1, 30 * math.tan(math.pi / 12), C.Stone, M.Slate, turn(i * 30))
	end
	for i = 0, 7 do
		local angle = math.rad(22.5 + i * 45)
		local px, pz = math.cos(angle) * 11.6, math.sin(angle) * 11.6
		s.solid("Column", px, 7, pz, 1, 10, 1, C.Cream, M.Wood)
		s.box("Capital", px, 11.6, pz, 1.8, 0.8, 1.8, C.Wood, M.Wood)
		if i ~= 1 and i ~= 2 then -- In front it is open.
			local next = math.rad(67.5 + i * 45)
			s.bar("Rail", v3(px, 4.6, pz), v3(math.cos(next) * 11.6, 4.6, math.sin(next) * 11.6), 0.4, C.Wood, M.Wood)
			s.bar("Rail", v3(px, 3.2, pz), v3(math.cos(next) * 11.6, 3.2, math.sin(next) * 11.6), 0.3, C.Wood, M.Wood)
		end
	end
	s.pyramid("Roof", 0, 12, 0, 30, 7, C.RoofGreen, M.RoofShingles)
	s.box("Eave", 0, 12, 0, 29, 0.6, 29, C.WoodDark, M.WoodPlanks)
	s.ball("Finial", 0, 19.4, 0, 1.4, C.Bronze, M.Metal)
	Kit.NightLight(s.box("Lamp", 0, 11.4, 0, 2.4, 0.5, 2.4, rgb(214, 196, 160), M.SmoothPlastic), C.Glow, 34, 1.3)
	Kit.Crate(s, -6, 2, -5, 2.6, 20)
	Kit.Barrel(s, 6.4, 2, -5, C.Teal)
	local seat = s.box("MusicianSpot", 0, 3, -2, 2, 1, 2, C.Dark, M.SmoothPlastic, turn(180))
	seat.Transparency, seat.CastShadow = 1, false
	CollectionService:AddTag(seat, "Musician")
end

-- A ring to fight in.
local function ring(b, x, z, yaw)
	local r = b.within("Ring", x, 0, z, turn(yaw))
	r.solid("Base", 0, 1.2, 0, 26, 2.4, 26, C.Dark, M.WoodPlanks)
	r.box("Skirt", 0, 1.2, 0, 26.2, 1.6, 26.2, C.Red, M.Fabric)
	r.solid("Canvas", 0, 2.5, 0, 25, 0.2, 25, rgb(196, 188, 170), M.Fabric)
	r.box("Mark", 0, 2.62, 0, 8, 0.06, 8, C.Red, M.Fabric, turn(45))
	for _, px in ipairs({ -1, 1 }) do
		for _, pz in ipairs({ -1, 1 }) do
			r.solid("Post", px * 12, 5, pz * 12, 0.9, 5.6, 0.9, px == pz and C.Red or C.Blue, M.Metal)
		end
		for _, y in ipairs({ 4.2, 5.6, 7 }) do
			r.bar("Rope", v3(px * 12, y, -12), v3(px * 12, y, 12), 0.28, C.Cream, M.Fabric)
			r.bar("Rope", v3(-12, y, px * 12), v3(px == 1 and 4 or 12, y, px * 12), 0.28, C.Cream, M.Fabric)
		end
	end
	for i = 1, 2 do
		r.solid("Step", 8, i * 0.8 - 0.4, 15.4 - i * 1.2, 5, 1.6 * i * 0.5, 1.2, C.Wood, M.WoodPlanks)
	end
	for i = -1, 1 do
		Kit.Bench(r, i * 8 - 4, 19, 0)
	end
end

-- A pond with a bridge over it, along X.
local function pond(b, x, z, yaw)
	local p = b.within("Pond", x, 0, z, turn(yaw))
	local RADIUS, SIDES = 24, 18
	for i = 0, SIDES - 1 do
		local angle = i / SIDES * 2 * math.pi
		local tall = Kit.Random(1.5, 2.1)
		p.solid("Rim", math.cos(angle) * RADIUS, tall / 2, math.sin(angle) * RADIUS, 2 * RADIUS * math.tan(math.pi / SIDES) + 0.8, tall, 2.2,
			shade(C.Stone, 0.1), M.Slate, turn(-math.deg(angle) + 90))
	end
	p.tube("Bed", 0, 0.1, 0, RADIUS * 2 - 1, 0.3, rgb(58, 70, 58), M.Ground)
	water(p.tube("Water", 0, 0.6, 0, RADIUS * 2 - 1, 0.9, WATER, M.Glass), 0.4)
	for _ = 1, 12 do
		local angle, away = Kit.Random(0, 2 * math.pi), Kit.Random(8, 20)
		local lx, lz = math.cos(angle) * away, math.sin(angle) * away
		p.tube("Lily", lx, 1.1, lz, Kit.Random(1.2, 2.2), 0.1, shade(C.Leaf, 0.15), M.SmoothPlastic)
		if Kit.Random(0, 1) < 0.4 then
			p.ball("Blossom", lx, 1.3, lz, 0.6, Kit.Pick(FLOWERS), M.SmoothPlastic)
		end
	end
	for _ = 1, 9 do
		local angle = Kit.Random(0.5, math.pi - 0.5) + (Kit.Random(0, 1) < 0.5 and math.pi or 0)
		Kit.Plant(p.model, "Weed", p.at(math.cos(angle) * 21.4, 0.4, math.sin(angle) * 21.4, turn(Kit.Random(0, 360))), Kit.Random(1.6, 2.6), Kit.Pick(WEEDS))
	end

	-- The bridge: up, across and down.
	local HALF, FLAT, HIGH = 34, 14, 4
	local rise = math.deg(math.atan2(HIGH, HALF - FLAT))
	for _, side in ipairs({ -1, 1 }) do
		local slope = (HALF - FLAT) / math.cos(math.rad(rise))
		local ramp = p.turned(side * (HALF + FLAT) / 2, HIGH / 2 - 0.3, 0, turn(0, 0, side * -rise))
		ramp.solid("Ramp", 0, 0, 0, slope, 0.6, 7, C.Wood, M.WoodPlanks)
		for i = -5, 5 do
			ramp.box("Cleat", i * slope / 11, 0.34, 0, 0.5, 0.2, 7, C.WoodDark, M.Wood)
		end
		for _, edge in ipairs({ -1, 1 }) do
			local low, high = v3(side * HALF, 3, edge * 3.3), v3(side * FLAT, HIGH + 3, edge * 3.3)
			p.bar("Railing", low, high, 0.4, C.Wood, M.Wood)
			for _, at in ipairs({ low, low:Lerp(high, 0.5), high }) do
				p.solid("Post", at.X, at.Y - 1.4, at.Z, 0.5, 3.4, 0.5, C.WoodDark, M.Wood)
			end
			p.bar("Railing", v3(-FLAT, HIGH + 3, edge * 3.3), v3(FLAT, HIGH + 3, edge * 3.3), 0.4, C.Wood, M.Wood)
			p.box("Pile", side * FLAT, HIGH / 2, edge * 2.8, 0.9, HIGH, 0.9, C.WoodDark, M.Wood)
		end
		Kit.Bench(p, 0, side * 29, side < 0 and 0 or 180)
	end
	p.solid("Deck", 0, HIGH - 0.3, 0, FLAT * 2, 0.6, 7, C.Wood, M.WoodPlanks)
end

-- To those who fell: a soldier of bronze, with a fire at each side.
local function monument(b, x, z, yaw)
	local m = b.within("Monument", x, 0, z, turn(yaw))
	for i, radius in ipairs({ 15, 12, 9 }) do
		Kit.MakeSolid(m.tube("Step", 0, i * 0.8 - 0.4, 0, radius * 2, 0.8, i % 2 == 0 and C.Stone or C.StoneDark, M.Slate))
	end
	m.solid("Pedestal", 0, 6, 0, 8, 7.4, 8, C.Stone, M.Limestone)
	m.box("Cornice", 0, 9.9, 0, 9.2, 0.8, 9.2, C.StoneDark, M.Concrete)
	m.box("Base", 0, 2.9, 0, 9.4, 1.2, 9.4, C.StoneDark, M.Concrete)
	for i = 0, 3 do
		m.turned(0, 0, 0, turn(i * 90)).box("Plaque", 0, 6, 4.1, 4.4, 3.4, 0.2, C.Bronze, M.Metal)
	end
	local s = m.within("Soldier", 0, 10.3, 0)
	local function part(name, px, py, pz, sx, sy, sz, turned)
		s.box(name, px, py, pz, sx, sy, sz, C.Bronze, M.Metal, turned)
	end
	part("Leg", -1.1, 2.2, 0.3, 1.8, 4.4, 1.9, turn(0, 6))
	part("Leg", 1.1, 2.2, -0.4, 1.8, 4.4, 1.9, turn(0, -8))
	part("Body", 0, 6.4, 0, 4, 4.2, 2.2)
	part("Vest", 0, 6.6, 0, 4.3, 3, 2.6)
	part("Pack", 0, 6.8, -1.7, 3, 3.2, 1.4)
	part("Head", 0, 9.5, 0, 1.9, 1.9, 1.9)
	part("Helmet", 0, 10.2, 0, 2.4, 1.1, 2.4)
	part("Arm", -2.7, 8.6, 0.4, 1.3, 4, 1.4, turn(0, 160, 10))
	part("Arm", 2.6, 6.2, 0.8, 1.3, 4, 1.4, turn(0, -28))
	part("Rifle", 2.7, 4.4, 2.2, 0.6, 1, 7, turn(0, -18))
	for _, side in ipairs({ -1, 1 }) do
		m.solid("Bowl", side * 10.4, 2.4, 4, 2.2, 1.6, 2.2, C.StoneDark, M.Slate)
		local embers = m.box("Embers", side * 10.4, 3.3, 4, 1.5, 0.3, 1.5, rgb(255, 120, 40), M.Neon)
		embers.CastShadow = false
		Kit.Fire(embers, 1)
		local light = Instance.new("PointLight")
		light.Color, light.Range, light.Brightness = rgb(255, 150, 70), 18, 1
		light.Parent = embers
	end
end

-- joints: where its flagstones meet (see TownGround).
function Plaza.Draw(b, joints)
	fountain(b.within("Fountain"))
	lights(b.within("Lights"))

	local gardens = b.within("Gardens")
	for _, middle in ipairs({ 45, 135, 225, 315 }) do
		garden(gardens, middle - 27, middle + 27)
	end
	for _, at in ipairs({
		{ 24, 168, 0.9 }, { 64, 190, 0.8 }, { 130, 196, 0.8 }, { 158, 160, 0.86 }, { 202, 160, 0.9 }, { 240, 192, 0.8 }, { 262, 190, 0.7 }, { 300, 186, 0.84 }, { 344, 176, 0.8 },
	}) do
		local x, z = spot(at[1], at[2])
		planter(gardens, x, z, at[3])
	end

	local market = b.within("Market")
	for _, stall in ipairs({ -- The way to each side gate goes between them.
		{ 66, 128, C.Red, C.Cream }, { 79, 126, C.Blue, C.Cream }, { 103, 126, C.Teal, C.Cream }, { 116, 128, C.Mustard, C.Cream },
		{ 71, 160, C.Purple, C.Cream }, { 81, 162, C.Mustard, C.Cream }, { 101, 162, C.Red, C.Cream }, { 111, 160, C.Blue, C.Cream }, { 121, 156, C.Rose, C.Cream },
		{ 244, 128, C.Purple, C.Cream }, { 257, 126, C.Mustard, C.Cream }, { 279, 126, C.Red, C.Cream }, { 292, 128, C.Blue, C.Cream },
		{ 248, 160, C.Teal, C.Cream }, { 258, 162, C.Rose, C.Cream }, { 278, 162, C.Teal, C.Cream }, { 288, 160, C.Mustard, C.Cream },
	}) do
		local x, z, yaw = spot(stall[1], stall[2])
		Kit.Stall(market, x, z, yaw + Kit.Random(-8, 8), stall[3], stall[4])
	end

	local x, z, yaw = spot(45, 158)
	bandstand(b, x, z, yaw)
	x, z, yaw = spot(222, 168)
	ring(b, x, z, yaw)
	x, z, yaw = spot(320, 152)
	pond(b, x, z, yaw)
	x, z, yaw = spot(141, 156)
	monument(b, x, z, yaw)

	local flags = b.within("Flags")
	for i, distance in ipairs({ 100, 128, 156, 184 }) do
		for _, side in ipairs({ -1, 1 }) do
			flag(flags, side * 20, distance, (i + side) % 4 < 2 and C.Purple or C.Teal)
			flag(flags, side * 20, -distance, (i + side) % 4 < 2 and C.Teal or C.Purple)
		end
	end

	local lamps = b.within("Lamps")
	for _, circle in ipairs({
		{ 206, { 14, 30, 46, 62, 78, 104, 120, 136, 152, 166, 194, 208, 224, 240, 254, 282, 298, 314, 330, 346 } },
		{ 108, { 22, 60, 120, 158, 202, 240, 300, 338 } },
	}) do
		for _, direction in ipairs(circle[2]) do
			local lx, lz, turned = spot(direction, circle[1])
			Kit.LampPost(lamps, lx, lz, turned)
		end
	end

	local props = b.within("Props")
	for _, distance in ipairs({ 88, 140, 198 }) do
		for _, direction in ipairs({ 12, 72, 108, 168, 192, 252, 288, 348 }) do
			local px, pz, turned = spot(direction, distance)
			Kit.Bench(props, px, pz, turned)
		end
	end
	for _, at in ipairs({ { 76, 146, 3.6 }, { 77.4, 148, 2.8 }, { 106, 146, 3.2 }, { 252, 146, 3.4 }, { 253.4, 148, 2.6 }, { 284, 146, 3 }, { 116, 190, 3.8 }, { 232, 196, 3 } }) do
		local px, pz = spot(at[1], at[2])
		Kit.Crate(props, px, 0, pz, at[3], Kit.Random(0, 90), Kit.Pick({ C.WoodLight, C.WoodLight, C.Olive }))
	end
	for _, at in ipairs({ { 78.8, 147 }, { 107.4, 145 }, { 250.4, 147 }, { 233, 199 }, { 148, 198 } }) do
		local px, pz = spot(at[1], at[2])
		Kit.Barrel(props, px, 0, pz, Kit.Pick({ C.Rust, C.Teal, C.Olive, C.Blue }))
	end
	for _, at in ipairs({ { 86, 148 }, { 264, 146 } }) do
		local px, pz = spot(at[1], at[2])
		Kit.Pallet(props, px, 0, pz, turn(Kit.Random(0, 90)))
	end
	for _, at in ipairs({ { 108, 104 }, { 252, 104 }, { 196, 190 }, { 206, 194 }, { 30, 198 }, { 54, 200 }, { 310, 196 } }) do
		local px, pz, turned = spot(at[1], at[2])
		Kit.Table(props, px, pz, turned + 14)
	end
	for _, at in ipairs({ { 132, 118 }, { 304, 116 }, { 210, 178 }, { 66, 176 } }) do
		local px, pz = spot(at[1], at[2])
		Kit.FireDrum(props, px, pz)
	end
	Kit.Dust(props, 0, 8, 10, 260, 14, 260)

	local weeds = b.within("Weeds")
	local function weed(px, pz)
		Kit.Plant(weeds.model, "Weed", b.at(px, -0.35, pz, turn(Kit.Random(0, 360))), Kit.Random(0.7, 1.7), Kit.Pick(WEEDS))
	end
	for _, joint in ipairs(joints) do
		if Kit.Random(0, 1) < 0.6 then
			weed(joint.X + Kit.Random(-0.5, 0.5), joint.Y + Kit.Random(-0.5, 0.5))
		end
	end
	for _ = 1, 80 do -- At the edge, where nobody treads.
		local px, pz = spot(Kit.Random(0, 360), Kit.Random(220, 226))
		weed(px, pz)
	end
end

return Plaza
