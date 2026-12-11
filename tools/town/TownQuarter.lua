--[[
	Where the people of the town live (see TownBuilder): their houses, the library, the chapel and the
	farm. Studio tool: the game does not run it.

	As with the other buildings (see TownBuildings), the brush is in the middle of the plot, on the
	ground: X goes to the right of whoever looks at it from the square, and Z towards the square.
]]

local Kit = require(script.Parent.TownKit)

local Quarter = {}

local C, M = Kit.Colors, Enum.Material
local rgb, v3, turn, shade = Color3.fromRGB, Vector3.new, Kit.Turn, Kit.Shade
local LYING = turn(0, 90) -- A tube across Z.

-- A ring of bulbs that hangs from the ceiling, always on.
local function chandelier(b, y, z)
	b.bar("Chain", v3(0, y + 6, z), v3(0, y, z), 0.2, C.Iron, M.Metal)
	local hoop = b.tube("Chandelier", 0, y, z, 1.4, 0.8, C.Iron, M.Metal)
	b.box("Arm", 0, y, z, 5.6, 0.35, 0.35, C.Iron, M.Metal)
	b.box("Arm", 0, y, z, 0.35, 0.35, 5.6, C.Iron, M.Metal)
	for i = 0, 3 do
		local angle = math.rad(i * 90)
		b.ball("Bulb", math.cos(angle) * 2.6, y + 0.6, z + math.sin(angle) * 2.6, 0.7, rgb(255, 214, 160), M.Neon).CastShadow = false
	end
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness = C.RoomLight, 32, 0.6
	light.Parent = hoop
end

------------------------------------------------------------------------------- Houses

local HOUSES = {
	{ wall = C.Cream, material = M.Plaster, trim = C.WoodDark, roof = C.RoofGreen, door = C.Red, bed = C.Blue },
	{ wall = C.Rose, material = M.Plaster, trim = C.Wood, roof = C.RustDark, door = C.Teal, bed = C.Mustard },
	{ wall = C.Wood, material = M.WoodPlanks, trim = C.WoodDark, roof = C.Rust, door = C.Mustard, bed = C.Red },
	{ wall = C.Brick, material = M.Brick, trim = C.StoneDark, roof = C.RoofGreen, door = C.Blue, bed = C.Purple },
	{ wall = C.Wall, material = M.Plaster, trim = C.WoodDark, roof = C.Purple, door = C.Olive, bed = C.Teal },
}

-- kind: one of HOUSES. hasNeighbor: whether somebody is at the door.
function Quarter.House(b, kind, hasNeighbor)
	local WIDTH, HEIGHT, DEPTH = 26, 11.6, 24
	local style = HOUSES[kind]
	local faces = Kit.Room(b, WIDTH, HEIGHT, DEPTH, { wall = style.wall, material = style.material, trim = style.trim, trimMaterial = M.Wood }, {
		front = { { -5, 5.6, 0, 8.4 }, { 5.6, 7, 3.4, 7.8 } },
		left = { { 0, 5, 3.6, 7.8 } },
		right = { { 4, 5, 3.6, 7.8 } },
	}, { C.Wood, M.WoodPlanks })
	for _, side in ipairs({ -1, 1 }) do
		b.gable("Gable", 0, HEIGHT + 0.2, side * (DEPTH / 2 - 0.4), WIDTH, 9, 0.8, style.wall, style.material)
	end
	b.gableRoof("Roof", 0, HEIGHT + 0.4, 0, WIDTH + 1, 9.4, DEPTH + 3, style.roof, M.RoofShingles)
	b.box("Ridge", 0, HEIGHT + 10.1, 0, 1, 0.6, DEPTH + 3.2, C.WoodDark, M.Wood)
	b.box("Chimney", 7, HEIGHT + 6, -6, 2.6, 9, 2.6, C.Brick, M.Brick)
	if kind % 2 == 1 then
		Kit.Smoke(b.box("ChimneyTop", 7, HEIGHT + 10.7, -6, 3.2, 0.5, 3.2, C.ConcreteDark, M.Concrete), 0.6)
	end

	local front = faces.front
	Kit.OpenDoor(front, -5, 5.6, 8.4, style.door, -1)
	Kit.OpenWindow(front, 5.6, 5.6, 7, 4.4, style.trim)
	Kit.OpenWindow(faces.left, 0, 5.7, 5, 4.2, style.trim)
	Kit.OpenWindow(faces.right, 4, 5.7, 5, 4.2, style.trim)
	Kit.Window(front, 0, HEIGHT + 3.6, 3, 3.4, "lit", style.trim)
	Kit.WallLamp(front, -0.8, 7.6, 16)
	front.solid("Step", -5, 0.3, 1.4, 8, 0.6, 2.8, C.Stone, M.Slate)
	front.box("Canopy", -5, 9.6, 2, 8.4, 0.3, 4.4, style.roof, M.RoofShingles, turn(0, 10))
	for _, x in ipairs({ -8.6, -1.4 }) do
		front.box("Post", x, 4.8, 3.8, 0.4, 9.4, 0.4, C.WoodDark, M.Wood)
	end
	front.solid("Flowerbed", 5.6, 0.8, 1.8, 9, 1.6, 2, C.StoneDark, M.Slate)
	for i = -1, 1 do
		Kit.Plant(front.model, "Bush", front.at(5.6 + i * 2.8, 1.3, 1.8, turn(Kit.Random(0, 360))), 0.5)
	end
	Kit.Ivy(faces.right, -8, 11, 5, 9)
	Kit.Barrel(b, -WIDTH / 2 - 1.8, 0, 6, C.Blue)
	Kit.Crate(b, WIDTH / 2 + 2, 0, 7, 2.6, 18)

	local inside = b.within("Inside")
	Kit.Bed(inside, -10, -7.2, 0, style.bed)
	Kit.Bed(inside, -5, -7.2, 0, style.bed)
	Kit.Rug(inside, 2, 1, 9, 7, style.bed, 6)
	Kit.RoundTable(inside, 2, 1, C.WoodLight)
	Kit.Shelves(inside, 5.6, -10, 9, 0)
	Kit.Lockers(inside, 11, -4, 2, -90, style.trim)
	Kit.Counter(inside, 9.8, 8, 4, -90, style.trim)
	inside.solid("Chest", -10.6, 1.5, 2, 2.4, 1.8, 4, C.WoodDark, M.WoodPlanks)
	Kit.CeilingLamp(inside, 1, 10.6, 0, 24, 1)
	if hasNeighbor then
		Kit.Spot(b, "Villager", 1.4, DEPTH / 2 + 5, -14)
	end
end

------------------------------------------------------------------------------- Library

function Quarter.Library(b)
	local faces = Kit.Room(b, 40, 16, 32, { wall = C.Brick, material = M.Brick, trim = C.Cream, trimMaterial = M.Concrete }, {
		front = { { 0, 8, 0, 10 }, { -13, 8, 3, 11 }, { 13, 8, 3, 11 } },
	}, { C.WoodDark, M.WoodPlanks })
	for _, z in ipairs({ -15.6, 15.6 }) do
		b.gable("Gable", 0, 16.2, z, 40, 8, 0.8, C.Brick, M.Brick)
	end
	b.gableRoof("Roof", 0, 16.4, 0, 41, 8.4, 35, C.RoofGreen, M.RoofShingles)
	local front = faces.front
	Kit.OpenDoor(front, 0, 8, 10, C.WoodDark, 1)
	for _, side in ipairs({ -1, 1 }) do
		Kit.OpenWindow(front, side * 13, 7, 8, 8, C.Cream)
		Kit.MakeSolid(front.tube("Column", side * 6.6, 7, 3, 1.8, 14, C.Cream, M.Plaster))
		front.box("Capital", side * 6.6, 14, 3, 2.6, 0.9, 2.6, C.Cream, M.Concrete)
		Kit.Plant(front.model, "Bush", front.at(side * 13, 0.2, 3, turn(Kit.Random(0, 360))), 0.9)
		Kit.WallLamp(front, side * 5, 9, side < 0 and 20 or nil)
	end
	front.solid("Step", 0, 0.3, 3, 18, 0.6, 6, C.Stone, M.Slate)
	front.box("Lintel", 0, 15, 3, 17, 1.4, 3, C.Cream, M.Concrete)
	Kit.Emblem(front, 0, 20, 0.5, { -- An open book.
		".www.www.",
		"wwwwkwwww",
		"wwwwkwwww",
		"wwwwkwwww",
		"oooookooo",
	}, { w = C.Cream, k = C.WoodDark, o = C.Mustard })
	Kit.Ivy(faces.left, 8, 14, 8, 12)

	local inside = b.within("Inside")
	local BOOKS = { C.Red, C.Blue, C.Olive, C.Mustard, C.Purple, C.Teal }
	for _, side in ipairs({ -1, 1 }) do
		Kit.Shelves(inside, side * 9, -13.6, 18, 0, BOOKS)
		Kit.Shelves(inside, side * 18.2, 0, 20, side * -90, BOOKS)
		Kit.Shelves(inside, side * 10, -4.4, 9, 0, BOOKS)
		Kit.Shelves(inside, side * 10, -6.2, 9, 180, BOOKS)
		Kit.RoundTable(inside, side * 10, 5)
	end
	Kit.Rug(inside, 0, 4, 7, 18, C.Red)
	local counter = Kit.Counter(inside, 0, -5, 7, 0, C.WoodDark)
	for i = -1, 1 do
		counter.box("Books", i * 2.2, 3.9, 0, 1.2, 0.8, 1.6, Kit.Pick(BOOKS), M.Fabric, turn(Kit.Random(-20, 20)))
	end
	chandelier(inside, 11, 2)
	Kit.Spot(inside, "Librarian", 0, -8)
end

------------------------------------------------------------------------------- Chapel

function Quarter.Chapel(b)
	local WIDTH, HEIGHT, DEPTH = 32, 16, 42
	local GLASS = { rgb(196, 92, 82), rgb(92, 128, 190), rgb(214, 176, 82), rgb(112, 168, 108) }
	local holes = { { -12, 4, 4, 12 }, { 0, 4, 4, 12 }, { 12, 4, 4, 12 } }
	local faces = Kit.Room(b, WIDTH, HEIGHT, DEPTH, { wall = C.Stone, material = M.Limestone, trim = C.StoneDark, trimMaterial = M.Concrete }, {
		front = { { 0, 9, 0, 11 } }, left = holes, right = holes,
	}, { C.StoneDark, M.Slate })
	for _, side in ipairs({ -1, 1 }) do
		b.gable("Gable", 0, HEIGHT + 0.2, side * (DEPTH / 2 - 0.4), WIDTH, 13, 0.8, C.Stone, M.Limestone)
	end
	b.gableRoof("Roof", 0, HEIGHT + 0.4, 0, WIDTH + 1, 13.4, DEPTH + 2.6, C.RustDark, M.RoofShingles)
	for _, face in ipairs({ faces.left, faces.right }) do
		for i, hole in ipairs(holes) do -- Stained glass.
			Kit.OpenWindow(face, hole[1], 8, 4, 8, C.StoneDark)
			for k = 0, 3 do
				local color = GLASS[(k + i) % #GLASS + 1]
				local glass = face.box("Glass", hole[1] + (k % 2 == 0 and -1 or 1), 6 + (k // 2) * 4, -0.4, 1.8, 3.8, 0.1, color, M.SmoothPlastic)
				glass.Transparency = 0.35
				Kit.NightLight(glass, color)
			end
		end
		for _, x in ipairs({ -18, -6, 6, 18 }) do
			face.solid("Buttress", x, 6, 1, 1.8, 12, 2, C.StoneDark, M.Limestone)
		end
	end
	local front = faces.front
	Kit.OpenDoor(front, 0, 9, 11, C.WoodDark)
	front.solid("Step", 0, 0.3, 2.4, 16, 0.6, 5, C.Stone, M.Slate)
	local rose = front.turned(0, 20, 0)
	rose.tube("Rose", 0, 0, 0.1, 8, 0.6, C.StoneDark, M.Concrete, LYING)
	for i = 0, 8 do -- One in the middle, and the rest around it.
		local angle, away = math.rad(i * 45), i == 8 and 0 or 2.5
		local color = GLASS[i % #GLASS + 1]
		Kit.NightLight(rose.tube("Petal", math.cos(angle) * away, math.sin(angle) * away, 0.4, i == 8 and 2.2 or 1.7, 0.3, color, M.SmoothPlastic, LYING), color)
	end
	for _, x in ipairs({ -7, 7 }) do
		Kit.WallLamp(front, x, 9, x < 0 and 20 or nil)
	end

	-- The bell tower, on the roof.
	local tower = b.within("Tower", 0, HEIGHT + 12, 12)
	tower.box("Walls", 0, 3, 0, 9, 8, 9, C.Stone, M.Limestone)
	for _, x in ipairs({ -1, 1 }) do
		for _, z in ipairs({ -1, 1 }) do
			tower.box("Pillar", x * 3.7, 10.4, z * 3.7, 1.5, 7, 1.5, C.Stone, M.Limestone)
		end
	end
	tower.tube("Bell", 0, 11, 0, 2.2, 1.4, C.Bronze, M.Metal)
	tower.tube("Bell", 0, 10, 0, 3.2, 1.1, C.Bronze, M.Metal)
	tower.box("Yoke", 0, 12.6, 0, 8, 0.6, 0.6, C.WoodDark, M.Wood)
	tower.box("Cornice", 0, 14.2, 0, 10.4, 0.8, 10.4, C.StoneDark, M.Concrete)
	tower.pyramid("Roof", 0, 14.6, 0, 12, 13, C.RustDark, M.RoofShingles)
	tower.bar("Finial", v3(0, 27, 0), v3(0, 31, 0), 0.4, C.Bronze, M.Metal)

	local inside = b.within("Inside")
	inside.box("Carpet", 0, 0.66, 2, 5, 0.1, 34, C.Purple, M.Fabric)
	for row = 0, 3 do
		for _, side in ipairs({ -1, 1 }) do
			local pew = inside.within("Pew", side * 8.4, 0.6, -4 + row * 5.6)
			pew.solid("Seat", 0, 1.4, 0, 9, 0.5, 2, C.Wood, M.WoodPlanks)
			pew.solid("Back", 0, 2.6, 1.2, 9, 3.2, 0.4, C.Wood, M.WoodPlanks)
			for _, x in ipairs({ -4.3, 4.3 }) do
				pew.box("Leg", x, 0.7, 0, 0.4, 1.4, 2, C.WoodDark, M.Wood)
			end
		end
	end
	inside.solid("Dais", 0, 0.9, -15.4, 28, 0.8, 9, C.Stone, M.Slate)
	inside.solid("Altar", 0, 2.9, -15, 8, 3.2, 2.6, C.Cream, M.Marble)
	inside.box("Cloth", 0, 4.6, -15, 4, 0.2, 2.9, C.Purple, M.Fabric)
	for _, x in ipairs({ -3.2, -2.5, 2.5, 3.2 }) do
		inside.tube("Candle", x, 5.1, -15, 0.4, 1.2, C.Cream, M.SmoothPlastic)
		inside.ball("Flame", x, 6, -15, 0.4, rgb(255, 170, 70), M.Neon).CastShadow = false
	end
	for _, x in ipairs({ -8, 8 }) do
		Kit.Banner(inside.turned(0, 0, -19.7), x, 13, 4, 9, x < 0 and C.Purple or C.Teal)
	end
	chandelier(inside, 10, 0)
	Kit.Spot(inside, "Caretaker", 0, -18, 0, 0.7)
end

------------------------------------------------------------------------------- Farm

function Quarter.Farm(b)
	b.box("Field", 0, 0.12, 0, 52, 0.4, 46, C.Wood, M.Ground)
	-- The fence, open to the square.
	local function rail(x1, z1, x2, z2)
		local count = math.round((v3(x2, 0, z2) - v3(x1, 0, z1)).Magnitude / 6)
		for i = 0, count do
			b.solid("Post", x1 + (x2 - x1) * i / count, 2, z1 + (z2 - z1) * i / count, 0.6, 4, 0.6, shade(C.WoodDark, 0.15), M.Wood)
		end
		for _, y in ipairs({ 1.4, 3 }) do
			Kit.MakeSolid(b.bar("Rail", v3(x1, y, z1), v3(x2, y, z2), 0.4, shade(C.Wood, 0.15), M.Wood))
		end
	end
	rail(-26, 23, -5, 23)
	rail(5, 23, 26, 23)
	rail(-26, -23, -26, 23)
	rail(26, -23, 26, 23)
	rail(-26, -23, 26, -23)

	-- The crops.
	local CROPS = { rgb(112, 138, 60), rgb(150, 150, 70), rgb(84, 122, 62), rgb(160, 120, 60) }
	for row = 0, 4 do
		local x = 7 + row * 4.2
		b.box("Row", x, 0.5, 0, 2.6, 0.7, 34, C.WoodDark, M.Ground)
		for i = 0, 7 do
			Kit.Plant(b.model, row % 2 == 0 and "Bush" or "Weed", b.at(x, 0.7, -15 + i * 4.3, turn(Kit.Random(0, 360))), row % 2 == 0 and 0.36 or 1.5, CROPS[row % 4 + 1])
		end
	end
	local crow = b.within("Scarecrow", 1, 0, -4)
	crow.box("Pole", 0, 3.4, 0, 0.5, 6.8, 0.5, C.WoodDark, M.Wood)
	crow.box("Arms", 0, 5, 0, 5.4, 0.5, 0.5, C.WoodDark, M.Wood)
	crow.box("Coat", 0, 4.4, 0, 2.2, 2.6, 1, C.Rust, M.Fabric)
	crow.ball("Head", 0, 6.6, 0, 1.6, C.Sandbag, M.Fabric)
	crow.tube("Hat", 0, 7.3, 0, 2.6, 0.2, C.Mustard, M.Fabric)
	crow.tube("Hat", 0, 7.7, 0, 1.4, 0.8, C.Mustard, M.Fabric)

	-- The greenhouse.
	local house = b.within("Greenhouse", -13, 0, -9)
	house.solid("Floor", 0, 0.2, 0, 20, 0.7, 22, C.Stone, M.Slate)
	local function pane(x, y, z, sizeX, sizeY, sizeZ, turned)
		local glass = house.solid("Pane", x, y, z, sizeX, sizeY, sizeZ, rgb(164, 190, 186), M.SmoothPlastic, turned)
		glass.Transparency, glass.CastShadow = 0.72, false
	end
	for _, side in ipairs({ -1, 1 }) do
		pane(side * 10, 5, 0, 0.3, 8, 22)
		house.solid("Base", side * 10, 1, 0, 0.8, 1.4, 22, C.Brick, M.Brick)
		pane(side * 5, 11.2, 0, 11.2, 0.3, 22, turn(0, 0, side * -24))
		for i = -2, 2 do
			house.box("Rib", side * 10, 5, i * 5.4, 0.5, 8.4, 0.5, C.Cream, M.Wood)
			house.box("Rib", side * 5, 11.4, i * 5.4, 11.2, 0.5, 0.5, C.Cream, M.Wood, turn(0, 0, side * -24))
		end
		house.box("Rib", side * 10, 9.1, 0, 0.7, 0.5, 22.4, C.Cream, M.Wood)
		pane(side * 6.6, 5, 11, 6.6, 8, 0.3)
		for k = 0, 2 do
			house.solid("Planter", side * 7, 1.6, -7 + k * 6, 4, 2, 5, C.WoodDark, M.WoodPlanks)
			Kit.Plant(house.model, "Bush", house.at(side * 7, 2.4, -7 + k * 6, turn(Kit.Random(0, 360))), 0.7, CROPS[k + 1])
		end
	end
	pane(0, 5, -11, 20, 8, 0.3)
	house.box("Ridge", 0, 13.5, 0, 0.8, 0.5, 22.4, C.Cream, M.Wood)
	Kit.CeilingLamp(house, 0, 13, 0, 24, 0.8)

	-- The well.
	local well = b.within("Well", -14, 0, 13)
	for i = 0, 7 do
		local angle = math.rad(i * 45)
		well.solid("Stone", math.cos(angle) * 2.6, 1.2, math.sin(angle) * 2.6, 2.3, 2.4, 0.9, shade(C.Stone, 0.1), M.Slate, turn(-i * 45 + 90))
	end
	well.tube("Water", 0, 1.2, 0, 4.6, 0.4, rgb(60, 96, 104), M.Glass)
	for _, side in ipairs({ -1, 1 }) do
		well.box("Post", side * 2.8, 4, 0, 0.5, 6, 0.5, C.WoodDark, M.Wood)
	end
	well.bar("Axle", v3(-3, 5.6, 0), v3(3, 5.6, 0), 0.6, C.Wood, M.Wood)
	well.gableRoof("Roof", 0, 6.8, 0, 5, 2, 7, C.RoofGreen, M.RoofShingles, 1)
	Kit.Barrel(b, -21, 0.3, 18, C.Blue)
	Kit.Crate(b, -22, 0.3, 14, 2.8, 20)
	Kit.Crate(b, -7, 0.3, 19, 2.4, 40)
	Kit.Spot(b, "Farmer", -3, 14)
end

return Quarter
