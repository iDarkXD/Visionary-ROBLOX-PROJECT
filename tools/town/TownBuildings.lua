--[[
	The buildings of the town (see TownBuilder). Studio tool: the game does not run it.

	The brush of each one is in the middle of its plot, on the ground: X goes to the right of whoever
	looks at it from the square, and Z towards the square.
]]

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Kit = require(script.Parent.TownKit)

local Buildings = {}

local C, M = Kit.Colors, Enum.Material
local rgb, v3, turn, shade = Color3.fromRGB, Vector3.new, Kit.Turn, Kit.Shade
local LYING = turn(0, 90) -- A tube across Z.

-- Where somebody stands, looking at the square (see Townsfolk).
local function spotFor(b, tag, x, z)
	local spot = b.box(tag .. "Spot", x, 0.5, z, 2, 1, 2, C.Dark, M.SmoothPlastic, turn(180))
	spot.Transparency = 1
	spot.CanCollide = false
	spot.CanQuery = false
	spot.CanTouch = false
	spot.CastShadow = false
	CollectionService:AddTag(spot, tag)
end

------------------------------------------------------------------------------- Town hall

-- It stopped when everything did.
local function clock(b, y)
	b.tube("ClockRim", 0, y, 0.1, 9.4, 0.8, C.Bronze, M.Metal, LYING)
	Kit.NightLight(b.tube("Dial", 0, y, 0.25, 8.4, 0.8, rgb(214, 202, 172), M.SmoothPlastic, LYING), rgb(255, 156, 96))
	for hour = 0, 9, 3 do
		local angle = math.rad(hour * 30)
		b.box("Mark", math.sin(angle) * 3.4, y + math.cos(angle) * 3.4, 0.62, 0.45, 1.1, 0.2, C.Dark, M.SmoothPlastic, turn(0, 0, -hour * 30))
	end
	for _, hand in ipairs({ { -62, 2.2, 0.5 }, { 48, 3, 0.36 } }) do
		local angle = math.rad(hand[1])
		b.box("Hand", math.sin(angle) * hand[2] / 2, y + math.cos(angle) * hand[2] / 2, 0.75, hand[3], hand[2], 0.2, C.Dark, M.SmoothPlastic, turn(0, 0, -hand[1]))
	end
end

function Buildings.TownHall(b)
	local style = { wall = C.Cream, material = M.Plaster, trim = C.Stone, trimMaterial = M.Concrete }

	local middle = b.within("Middle", 0, 0, -7.5)
	Kit.Bulk(middle, 32, 26, 31, style)
	Kit.Parapet(middle, 26.3, 33, 32, 1.8, C.Cream, M.Plaster, C.Stone)
	local faces = Kit.Faces(middle, 32, 31)
	for _, x in ipairs({ -9.6, 0, 9.6 }) do
		Kit.Window(faces.front, x, 15.4, 4, 6, "lit", C.Stone)
		Kit.Window(faces.back, x, 8, 4, 6, "boarded")
		Kit.Window(faces.back, x, 18, 4, 6, "dark")
	end
	local entrance = faces.front.turned(0, 1.1, 0)
	for _, x in ipairs({ -10.4, 10.4 }) do
		Kit.Door(entrance, x, 4, 7.4, C.WoodDark)
		Kit.WallLamp(entrance, x * 0.66, 8.4, 20)
	end

	-- The porch, where the vault is.
	local porch = b.within("Porch", 0, 0, 15)
	porch.solid("Floor", 0, 0.55, 0, 32, 1.1, 14, C.Stone, M.Slate)
	porch.solid("Step", 0, 0.37, 8, 33.4, 0.75, 2.6, C.StoneDark, M.Slate)
	for _, x in ipairs({ -14.3, -7.8, 7.8, 14.3 }) do
		porch.solid("ColumnBase", x, 1.6, 5.2, 3, 1, 3, C.Stone, M.Concrete)
		porch.tube("Column", x, 9.8, 5.2, 2.2, 15.6, C.Cream, M.Plaster)
		porch.box("Capital", x, 17.9, 5.2, 3, 0.9, 3, C.Stone, M.Concrete)
	end
	porch.box("Beam", 0, 19.8, 5.2, 33.6, 3, 3, C.Cream, M.Plaster)
	porch.box("Cornice", 0, 21.4, 5.2, 34.8, 0.7, 4, C.Stone, M.Concrete)
	porch.box("Ceiling", 0, 20.8, -1.6, 32, 0.6, 11, C.Stone, M.Concrete)
	porch.gable("Pediment", 0, 21.6, 5.4, 33, 5.6, 2, C.Cream, M.Plaster)
	porch.gableRoof("Roof", 0, 21.7, 0, 34, 5.8, 15, C.RoofGreen, M.RoofShingles, 1)
	porch.tube("Emblem", 0, 23.9, 6.4, 3.4, 0.5, C.Bronze, M.Metal, LYING)
	Kit.Sign(porch, 0, 19.8, 6.8, 18, 2.2, "TOWN HALL", C.Cream, C.WoodDark, { bare = true, material = M.Plaster })
	for _, side in ipairs({ -1, 1 }) do
		porch.solid("Planter", side * 11, 1.1, 10.6, 4.6, 1.6, 2.6, C.StoneDark, M.Slate)
		Kit.Plant(porch.model, "Bush", porch.at(side * 11, 1.7, 10.6, turn(Kit.Random(0, 360))), 0.8)
	end
	local template = ReplicatedStorage:FindFirstChild("Vault")
	if template then
		local vault = template:Clone()
		vault:PivotTo(porch.at(0, 1.1, -3.4, turn(180)))
		CollectionService:AddTag(vault, "Vault")
		vault.Parent = porch.model
	else
		warn("TownBuildings: ReplicatedStorage has no Vault model (see tools/VaultBuilder.lua).")
	end

	local tower = b.within("ClockTower", 0, 26, -9)
	Kit.Bulk(tower, 14, 20, 14, style)
	for _, face in pairs(Kit.Faces(tower, 14, 14)) do
		clock(face, 13)
		Kit.Window(face, 0, 5, 2.4, 4, "dark", C.Stone)
	end
	tower.box("Cornice", 0, 20.6, 0, 16.4, 0.8, 16.4, C.Stone, M.Concrete)
	for _, x in ipairs({ -1, 1 }) do
		for _, z in ipairs({ -1, 1 }) do
			tower.box("Pillar", x * 5.9, 24.4, z * 5.9, 1.9, 7, 1.9, C.Cream, M.Plaster)
		end
		tower.box("Railing", x * 6.2, 21.9, 0, 0.5, 1.8, 10, C.Stone, M.Concrete)
		tower.box("Railing", 0, 21.9, x * 6.2, 10, 1.8, 0.5, C.Stone, M.Concrete)
	end
	tower.box("Cornice", 0, 28.2, 0, 15.2, 1, 15.2, C.Stone, M.Concrete)
	tower.box("BellYoke", 0, 27.2, 0, 11, 0.7, 0.7, C.WoodDark, M.Wood)
	tower.tube("Bell", 0, 25.6, 0, 2.6, 1.8, C.Bronze, M.Metal)
	tower.tube("Bell", 0, 24.5, 0, 3.8, 1.2, C.Bronze, M.Metal)
	tower.pyramid("Roof", 0, 28.7, 0, 18, 11, C.RoofGreen, M.RoofShingles)
	tower.bar("Finial", v3(0, 39, 0), v3(0, 43.5, 0), 0.4, C.SteelDark, M.Metal)

	-- The wing that still has its roof.
	local west = b.within("WestWing", -29, 0, 0)
	Kit.Bulk(west, 26, 21, 46, style)
	faces = Kit.Faces(west, 26, 46)
	for _, z in ipairs({ -22.6, 22.6 }) do
		west.gable("Gable", 0, 21.2, z, 26, 9, 0.8, C.Cream, M.Plaster)
	end
	west.gableRoof("Roof", 0, 21.4, 0, 27, 9.4, 49, C.RoofGreen, M.RoofShingles)
	west.box("Ridge", 0, 31, 0, 1.2, 0.7, 49.2, C.StoneDark, M.Concrete)
	west.tube("Emblem", 0, 24.6, 23.1, 3, 0.4, C.Dark, M.SmoothPlastic, LYING)
	west.box("Chimney", 7, 28, -12, 2.8, 8, 2.8, C.Brick, M.Brick)
	Kit.Smoke(west.box("ChimneyTop", 7, 32.1, -12, 3.4, 0.6, 3.4, C.ConcreteDark, M.Concrete), 0.8)
	for i, x in ipairs({ -8.2, 8.2 }) do
		Kit.Window(faces.front, x, 6.6, 4, 5.4, i == 1 and "boarded" or "lit", C.Wood)
		Kit.Window(faces.front, x, 15.4, 4, 5.4, i == 1 and "lit" or "dark", C.Wood)
		Kit.Window(faces.back, x, 11, 4, 5.4, "boarded")
	end
	Kit.Banner(faces.front, 0, 18.4, 5.2, 12, C.Purple)
	for _, x in ipairs({ -14, 2, 15 }) do
		Kit.Window(faces.left, x, 12, 4, 5.4, "boarded")
	end
	Kit.Window(faces.right, -15.4, 8, 4, 5.4, "dark", C.Wood)
	Kit.Window(faces.right, -15.4, 16, 4, 5.4, "lit", C.Wood)
	Kit.Ivy(faces.front, -11.4, 20, 4, 17)
	Kit.Ivy(faces.left, 18, 19, 7, 15)
	Kit.BareBricks(faces.front, 10.4, 10.8, 3.4, 2.4)
	Kit.BareBricks(faces.right, -20, 10, 3, 4)
	Kit.Pipe(faces.front, 12.2, 1, 20, 0.6)

	-- The one that does not.
	local east = b.within("EastWing", 29, 0, 0)
	Kit.Bulk(east, 26, 13, 46, style)
	faces = Kit.Faces(east, 26, 46)
	east.box("Floor", 0, 13.4, 0, 25, 0.2, 45, C.ConcreteDark, M.Concrete)
	local top = 13.3
	Kit.BrokenWall(east, -13, top, 22.2, 1.6, { { 3, 9 }, { 3.6, 6.5 }, { 3.4, 2.4 }, { 5, 0.8 }, { 4, 2 }, { 3.6, 5.6 }, { 3.4, 8 } }, C.Cream, M.Plaster)
	Kit.BrokenWall(east.turned(-12.2, top, 0, turn(90)), -21.4, 0, 0, 1.6, { { 4, 7 }, { 5, 3.6 }, { 5, 1.4 }, { 6, 4.4 }, { 9, 8.6 }, { 14, 10.6 } }, C.Cream, M.Plaster)
	Kit.BrokenWall(east.turned(12.2, top, 0, turn(90)), -21.4, 0, 0, 1.6, { { 5, 5.4 }, { 5, 1.6 }, { 7, 3 }, { 8, 6.4 }, { 18, 10 } }, C.Cream, M.Plaster)
	Kit.BrokenWall(east, -13, top, -22.2, 1.6, { { 7, 10.6 }, { 6, 8 }, { 6, 10 }, { 7, 9.4 } }, C.Cream, M.Plaster)
	for i, z in ipairs({ -18, -11, -4 }) do
		east.bar("Beam", v3(-12, top + 9.6, z), v3(12, top + 9.6 - i, z + Kit.Random(-1, 1)), 0.9, C.WoodDark, M.Wood)
	end
	east.bar("Beam", v3(-9, top + 0.6, 10), v3(6, top + 8, -2), 0.9, C.WoodDark, M.Wood)
	east.box("Tarp", -0.5, top + 8.6, -11, 23, 0.16, 17, shade(C.Purple, 0.05), M.Fabric, turn(0, 7, 2))
	east.box("Tarp", 3, top + 6.2, 4, 15, 0.16, 14.6, shade(C.Teal, 0.05), M.Fabric, turn(-6, 17, -4))
	for _, x in ipairs({ -3.4, 9.6 }) do
		east.bar("Pole", v3(x, top, 10.4), v3(x, top + 5, 10.4), 0.4, C.Wood, M.Wood)
	end
	Kit.Rubble(east.turned(0, top, 0), 1, 6, 8, 12, C.Stone)
	for i, x in ipairs({ -8, 0, 8 }) do
		Kit.Window(faces.front, x, 7, 4, 5.4, i == 2 and "lit" or "boarded", C.Wood)
	end
	Kit.Window(faces.left, 15.4, 7, 4, 5.4, "dark", C.Wood)
	for _, x in ipairs({ -15, -5 }) do
		Kit.Window(faces.right, x, 7, 4, 5.4, "boarded")
		Kit.Window(faces.back, x + 10, 7, 4, 5.4, "boarded")
	end
	Kit.Ivy(faces.front, 12, 20, 4.6, 16)
	Kit.Ivy(faces.right, -19, 17, 7, 13)
	Kit.BareBricks(faces.front, 4, 11, 4.4, 2.2)
	Kit.BareBricks(faces.left, 19.6, 9, 3, 4)
	Kit.AirConditioner(faces.right, 6, 8)
	Kit.Rubble(b, 35, 26.4, 4.4, 9, C.Stone)
end

------------------------------------------------------------------------------- Shooting range

function Buildings.ShootingRange(b)
	local brick, bricks = C.Brick, M.Brick
	b.solid("Floor", 0, 0.2, 0, 58, 0.7, 40, C.ConcreteDark, M.Concrete)
	b.box("Sand", 0, 0.56, -6, 54, 0.12, 25, C.Sandbag, M.Sand)

	b.wall("Walls", -30, -20, 30, -20, 0, 17, 2, brick, bricks)
	b.box("Coping", 0, 17.2, -20, 60.8, 0.5, 2.8, C.ConcreteDark, M.Concrete)
	b.box("Plinth", 0, 0.8, -20, 61, 1.8, 2.8, C.ConcreteDark, M.Concrete)
	Kit.BrokenWall(b.turned(-29, 0, 0, turn(90)), -20, 0, 0, 1.8, { { 6, 6 }, { 5, 8 }, { 6, 6.6 }, { 7, 11 }, { 8, 14 }, { 8, 16.4 } }, brick, bricks)
	Kit.BrokenWall(b.turned(29, 0, 0, turn(90)), -20, 0, 0, 1.8, { { 6, 9 }, { 5, 5 }, { 7, 9 }, { 8, 12.6 }, { 14, 16 } }, brick, bricks)
	Kit.BrokenWall(b, -30, 0, 20, 1.8, { { 5, 8 }, { 4, 5.2 }, { 5, 3.6 }, { 4, 2.4 } }, brick, bricks)
	Kit.BrokenWall(b, 12, 0, 20, 1.8, { { 4, 2.4 }, { 5, 4 }, { 4, 6.6 }, { 5, 9 } }, brick, bricks)

	-- What stops the bullets.
	for i = 1, 5 do
		Kit.Sheet(b, -24 + (i - 1) * 12, 15.6, -14, 12.3, 13, shade(C.Steel, 0.14), turn(0, -79, Kit.Random(-1, 1)))
	end
	for i = 0, 4 do
		b.solid("Post", -28 + i * 14, 7.2, -8.4, 0.9, 14.4, 0.9, C.WoodDark, M.Wood)
	end
	b.box("Beam", 0, 14.2, -8.4, 58, 0.9, 0.7, C.WoodDark, M.Wood)
	for i = 0, 3 do
		local x = -20.2 + i * 13.5
		Kit.Sandbags(b, x, -17.6, 12, 4, 0, 0.5)
		b.box("TargetPost", x, 3, -14, 0.5, 5, 0.5, C.WoodDark, M.Wood)
		if i % 2 == 0 then
			for ring, diameter in ipairs({ 4.8, 3.2, 1.5 }) do
				b.tube("Target", x, 5.4, -13.6 + ring * 0.12, diameter, 0.3, ring == 2 and C.Cream or C.Red, M.Wood, LYING)
			end
		else
			b.box("Target", x, 4.6, -13.6, 3, 4, 0.3, C.Cream, M.Cardboard)
			b.box("Figure", x, 4.2, -13.4, 2, 3, 0.2, C.Dark, M.Cardboard)
			b.tube("Figure", x, 6.4, -13.4, 1.4, 0.2, C.Dark, M.Cardboard, LYING)
		end
		Kit.NightLight(b.box("Lamp", x, 13.4, -9.2, 2, 0.4, 0.7, rgb(214, 196, 160), M.SmoothPlastic), C.Glow, i % 2 == 0 and 24 or nil, 1.2)
	end

	-- Where people shoot from.
	b.solid("Counter", 0, 2, 7, 54, 2.8, 1.6, C.Wood, M.WoodPlanks)
	b.box("CounterTop", 0, 3.5, 7, 54.4, 0.3, 2.6, C.WoodLight, M.Wood)
	for i = 0, 4 do
		local x = -27 + i * 13.5
		b.solid("Partition", x, 4, 6, 0.5, 7, 4.6, shade(C.WoodLight, 0.12), M.WoodPlanks)
		b.solid("Post", x, 6.4, 3.4, 0.7, 12.8, 0.7, C.WoodDark, M.Wood)
		b.solid("Post", x, 5.6, 17, 0.7, 11.2, 0.7, C.WoodDark, M.Wood)
	end
	b.box("Beam", 0, 12.8, 3.4, 56, 0.7, 0.6, C.WoodDark, M.Wood)
	b.box("Beam", 0, 11.2, 17, 56, 0.7, 0.6, C.WoodDark, M.Wood)
	for i = 0, 8 do
		b.box("Plank", -26.4 + i * 3, 12.4 + Kit.Random(-0.1, 0.1), 10.4, Kit.Random(1.2, 2.2), 0.3, 16.6, shade(C.WoodLight, 0.2), M.WoodPlanks, turn(Kit.Random(-2, 2), 6.6))
	end
	for i = 0, 2 do
		local x, color = 4.6 + i * 9.2, shade(C.Red, 0.08)
		b.box("Awning", x, 12.5, 10.4, 9.2, 0.16, 16.8, color, M.Fabric, turn(0, 6.6, Kit.Random(-2, 2)))
		b.box("Awning", x, 10.4 - i * 0.3, 18.7, 9, 2 + i * 0.6, 0.14, color, M.Fabric)
	end

	for _, x in ipairs({ -11, 11 }) do
		b.solid("Post", x, 7, 20.4, 1, 14, 1, C.WoodDark, M.Wood)
		b.bar("Brace", v3(x, 10, 20.4), v3(x * 0.72, 13.2, 20.4), 0.5, C.Wood, M.Wood)
	end
	b.box("Beam", 0, 13.6, 20.4, 24.6, 1, 0.9, C.WoodDark, M.Wood)
	Kit.Sign(b, 0, 11.2, 20.8, 17, 3, "SHOOTING RANGE", C.Wood, C.Cream)
	for _, x in ipairs({ -6, 6 }) do
		b.box("Chain", x, 12.9, 20.6, 0.2, 1, 0.2, C.SteelDark, M.Metal)
	end

	Kit.Table(b, -21, 14, 0, 0.5)
	Kit.Crate(b, 22, 0.5, 14.4, 3.4, 14)
	Kit.Crate(b, 25.4, 0.5, 13, 2.6, 40)
	Kit.Crate(b, 22.4, 3.9, 14.2, 2.2, 50, C.Olive)
	Kit.Barrel(b, 18.4, 0.5, 15.6, C.Olive)
	Kit.Sandbags(b, -20, 23, 12, 3, 4)
	Kit.Ivy(b.turned(0, 0, 21), 24, 8, 6, 6)
	Kit.Rubble(b, 14, 22.6, 3, 6, C.Brick)
end

------------------------------------------------------------------------------- General store

function Buildings.GeneralStore(b)
	local shop = b.within("Shop", 0, 0, -8)
	Kit.Bulk(shop, 36, 15, 30, { wall = C.Rose, material = M.Plaster, trim = C.WoodDark, trimMaterial = M.Wood })
	Kit.Parapet(shop, 15.3, 37, 31, 2.8, C.Rose, M.Plaster, C.StoneDark)
	shop.box("RoofPaint", 0, 15.5, 1, 34, 0.12, 24, shade(C.Rose, 0.1), M.Concrete)
	shop.box("RoofPaint", 0, 15.6, -12, 35, 0.2, 5, C.Purple, M.Concrete)
	shop.solid("Hatch", 9, 16.4, -4, 6, 2, 6, C.SteelDark, M.Metal)
	shop.box("HatchGlass", 9, 17.45, -4, 4.6, 0.2, 4.6, C.Dark, M.SmoothPlastic)

	local faces = Kit.Faces(shop, 36, 30)
	local front = faces.front
	for _, x in ipairs({ -10.6, 10.6 }) do
		local glass = Kit.Window(front, x, 5.2, 9.4, 5.8, "lit", C.Wood)
		glass.Name = "ShopWindow"
		for i = -1, 1 do
			front.box("Shelf", x + i * 3, 3.2, 0.5, 2.2, Kit.Random(1, 1.8), 0.5, shade(Kit.Pick({ C.Red, C.Teal, C.Mustard }), 0.15), M.SmoothPlastic)
		end
	end
	Kit.Door(front, 0, 5, 8, C.Teal)
	Kit.Sign(front, 0, 16.7, 0.7, 24, 3.4, "GENERAL STORE", C.Wood, C.Cream)
	Kit.Awning(front, 0, 12.6, 35, 13.6, C.Red, C.Cream)
	for _, x in ipairs({ -17, -6, 6, 17 }) do
		front.solid("Post", x, 3.8, 13.2, 0.5, 7.6, 0.5, C.WoodDark, M.Wood)
	end
	Kit.WallLamp(front, -3.8, 8.6, 18)
	Kit.WallLamp(front, 3.8, 8.6)

	spotFor(front, "Shop", 0, 3)

	-- What is on sale today.
	for side = -1, 1, 2 do
		local stand = front.within("Stand", side * 11, 0, 8.6)
		stand.solid("Table", 0, 1.3, 0, 9, 2.6, 3.4, C.Wood, M.WoodPlanks)
		for i = -1, 1 do
			local tray, color = stand.turned(i * 2.9, 3, 0.2, turn(0, 18)), Kit.Pick({ C.Red, C.Olive, C.Mustard, C.Rust })
			tray.box("Tray", 0, 0, 0, 2.7, 0.8, 3.2, C.WoodLight, M.Wood)
			tray.box("Goods", 0, 0.5, 0, 2.3, 0.5, 2.8, shade(color, 0.12), M.Pebble)
		end
	end
	Kit.Crate(front, -15.2, 0, 4, 3, 8)
	Kit.Crate(front, -15, 3, 4, 2.2, 30, C.WoodLight)
	Kit.Barrel(front, 15.4, 0, 3.6, C.Teal)
	Kit.Barrel(front, 14.2, 0, 6.2, C.Rust)
	local machine = front.within("VendingMachine", 5.2, 0, 1.8)
	machine.solid("Body", 0, 3.6, 0, 3, 7.2, 2.4, C.Red, M.Metal)
	Kit.NightLight(machine.box("Front", -0.3, 4.2, 1.2, 2, 4.6, 0.14, rgb(58, 72, 84), M.SmoothPlastic), rgb(170, 214, 230))

	Kit.Window(faces.left, -8, 8, 4, 5, "boarded")
	Kit.Window(faces.right, 8, 8, 4, 5, "dark")
	Kit.Window(faces.back, -8, 8, 4, 5, "boarded")
	Kit.Window(faces.back, 8, 8, 4, 5, "boarded")
	Kit.AirConditioner(faces.right, -4, 11)
	Kit.AirConditioner(faces.left, 4, 11)
	Kit.Pipe(faces.right, -12, 1, 15)
	Kit.BareBricks(faces.left, -13, 4.6, 4, 4)
	Kit.BareBricks(faces.right, -8, 4, 4, 3)
	Kit.Ivy(faces.right, -13.5, 14, 3, 12)
	Kit.Ivy(front, 16.4, 17, 3, 5)
	shop.bar("Antenna", v3(-13, 15, -8), v3(-13, 27, -8), 0.3, C.Steel, M.Metal)
	for _, y in ipairs({ 23, 24.6, 26.2 }) do
		shop.box("Antenna", -13, y, -8, 5 - (y - 23) * 0.8, 0.18, 0.18, C.Steel, M.Metal)
	end
end

------------------------------------------------------------------------------- Missions

function Buildings.Missions(b)
	local main = b.within("Main", -10, 0, -2)
	Kit.Bulk(main, 42, 14, 44, { wall = C.Rose, material = M.Plaster, trim = C.StoneDark, trimMaterial = M.Concrete })
	local faces = Kit.Faces(main, 42, 44)

	-- The terrace, that people go up to by the stairs on the right.
	main.box("RoofFloor", 0, 14.36, 0, 41, 0.14, 43, C.Teal, M.Concrete)
	main.box("RoofPaint", 12, 14.44, 12, 16, 0.08, 18, C.Rose, M.Concrete)
	for _, run in ipairs({
		{ -21, 21.8, 21, 21.8 }, { -21, -21.8, 21, -21.8 }, { -20.8, -21, -20.8, 21 }, { 20.8, 21, 20.8, -1 }, { 20.8, -11, 20.8, -21 },
	}) do
		main.wall("Parapet", run[1], run[2], run[3], run[4], 14.2, 2.6, 1, C.Rose, M.Plaster)
		main.wall("Coping", run[1], run[2], run[3], run[4], 16.8, 0.35, 1.5, C.StoneDark, M.Concrete)
	end
	main.solid("Planter", 13, 15.4, -14, 9, 2.2, 9, C.StoneDark, M.Slate)
	main.box("Soil", 13, 16.55, -14, 7.8, 0.2, 7.8, C.WoodDark, M.Ground)
	for i = 0, 3 do
		local angle = math.rad(45 + i * 90)
		Kit.Plant(main.model, "Bush", main.at(13 + math.cos(angle) * 2, 16.4, -14 + math.sin(angle) * 2, turn(i * 80)), Kit.Random(1.1, 1.5))
	end
	Kit.Table(main, -2, 12, 24, 14.4)
	main.bar("Parasol", v3(-2, 14.4, 12), v3(-2, 23.4, 12), 0.35, C.WoodLight, M.Wood)
	main.pyramid("Parasol", -2, 21.8, 12, 11, 2, C.Mustard, M.Fabric, turn(24))
	Kit.Crate(main, 17.4, 14.4, 17.6, 3, 12)
	Kit.Barrel(main, 17.8, 14.4, 13.4, C.Blue)

	local upper = b.within("Upper", -19, 14, -12)
	Kit.Bulk(upper, 23, 11, 23, { wall = C.Teal, material = M.Plaster, trim = C.StoneDark, trimMaterial = M.Concrete })
	Kit.Parapet(upper, 11.3, 24, 24, 1.8, C.Teal, M.Plaster, C.StoneDark)
	local upperFaces = Kit.Faces(upper, 23, 23)
	Kit.Window(upperFaces.front, -6, 6, 4.4, 5, "lit", C.Wood)
	Kit.Door(upperFaces.front, 4, 4, 7.4, C.Wood)
	Kit.Window(upperFaces.right, 2, 6, 5, 4.6, "lit", C.Wood)
	Kit.Window(upperFaces.back, 0, 6, 5, 4.6, "boarded")
	Kit.Ivy(upperFaces.front, 10, 12, 4, 9)
	upper.bar("Mast", v3(-6, 11, -4), v3(-6, 32, -4), 0.5, C.Steel, M.Metal)
	for _, y in ipairs({ 18, 22.5, 27 }) do
		upper.box("Antenna", -6, y, -4, 6 - (y - 18) * 0.36, 0.25, 0.25, C.Steel, M.Metal, turn(y * 11))
	end
	Kit.NightLight(upper.ball("Beacon", -6, 32.3, -4, 0.9, C.Red, M.SmoothPlastic), rgb(255, 60, 40))
	upper.tube("Dish", 4, 15.4, -4, 7, 0.4, rgb(168, 164, 154), M.Metal, turn(20, 62))
	upper.bar("DishArm", v3(4, 11.4, -4), v3(4, 15.2, -4.2), 0.6, C.SteelDark, M.Metal)

	-- The front.
	local front = faces.front
	Kit.Door(front, 4, 5, 8, C.Blue)
	Kit.Sign(front, 4, 12, 0.5, 15, 2.8, "MISSIONS", C.WoodDark, C.Cream)
	Kit.WallLamp(front, 8.8, 8.4, 18)
	Kit.Window(front, 13.4, 6.6, 4.6, 5, "lit", C.Wood)
	spotFor(front, "Missions", 0, 4)
	local board = front.turned(-9.4, 0, 0)
	board.solid("Board", 0, 6, 0.5, 15, 7, 0.5, rgb(150, 112, 74), M.WoodPlanks)
	for _, y in ipairs({ 2.6, 9.6 }) do
		board.box("BoardFrame", 0, y, 0.7, 15.8, 0.7, 0.7, C.WoodDark, M.Wood)
	end
	for _, x in ipairs({ -7.6, 7.6 }) do
		board.box("BoardFrame", x, 6, 0.7, 0.7, 7.6, 0.7, C.WoodDark, M.Wood)
	end
	for i = 0, 9 do
		local color = Kit.Pick({ C.Cream, C.Cream, rgb(222, 212, 186), C.Mustard, C.Rose })
		board.box("Paper", -5.8 + (i % 5) * 2.9 + Kit.Random(-0.3, 0.3), (i < 5 and 7.7 or 4.6) + Kit.Random(-0.4, 0.4), 0.82, Kit.Random(1.5, 2.1), Kit.Random(1.9, 2.5), 0.08,
			shade(color, 0.06), M.Cardboard, turn(0, 0, Kit.Random(-7, 7)))
	end
	board.box("BoardRoof", 0, 10.6, 1.2, 17, 0.3, 3, C.RoofGreen, M.WoodPlanks, turn(0, 16))
	Kit.WallLamp(board, 0, 11.6)
	Kit.Banner(front, -18.6, 12.6, 2.8, 8, C.Blue)
	Kit.BareBricks(front, 18.4, 3.6, 3, 4)
	Kit.Ivy(front, 18.6, 17, 4, 9)
	Kit.Window(faces.left, -8, 7, 4.4, 5, "dark", C.Wood)
	Kit.Window(faces.left, 8, 7, 4.4, 5, "boarded")
	for _, x in ipairs({ -12, 0, 12 }) do
		Kit.Window(faces.back, x, 7.4, 4, 5, "boarded")
	end
	Kit.Pipe(faces.left, -16, 1, 14)
	Kit.AirConditioner(faces.left, 0, 9.4)

	-- The stairs.
	Kit.Stair(b, 17.4, 0.2, 20, 8, 14, 21, C.WoodLight)
	b.solid("Landing", 17, 13.9, -6.6, 12, 0.6, 11.4, C.WoodLight, M.WoodPlanks)
	for _, x in ipairs({ 13.4, 22.4 }) do
		for _, z in ipairs({ -1.6, -11.8 }) do
			b.solid("Post", x, 7.4, z, 0.9, 14.8, 0.9, C.WoodDark, M.Wood)
		end
		b.box("Railing", x, 16.8, -6.6, 0.4, 0.4, 11, C.WoodDark, M.Wood)
	end
	b.bar("Brace", v3(22.4, 2, -1.6), v3(22.4, 13, -11.8), 0.6, C.Wood, M.Wood)
	b.bar("Brace", v3(22.4, 13, -1.6), v3(22.4, 2, -11.8), 0.6, C.Wood, M.Wood)
	b.wall("Railing", 11.6, -12, 22.6, -12, 14.2, 2.8, 0.4, C.Wood, M.WoodPlanks)
	for _, x in ipairs({ 13.1, 21.7 }) do
		b.bar("Railing", v3(x, 3.4, 19.4), v3(x, 17, -0.6), 0.4, C.WoodDark, M.Wood)
		for i = 0, 3 do
			b.box("RailingPost", x, 2 + i * 4.3, 18.6 - i * 6.2, 0.4, 3, 0.4, C.WoodDark, M.Wood)
		end
	end
	Kit.PlankPanel(b, 21, -16, 20, 12, 0)
	Kit.PlankPanel(b, 31, -7, 18, 12, -90)
	Kit.Crate(b, 18.6, 0, -7, 4, 20)
	Kit.Crate(b, 15, 0, -9, 3, -8)
	Kit.Crate(b, 18, 4, -7.4, 2.6, 48)
	Kit.Barrel(b, 26, 0, -10, C.Rust)
	Kit.Barrel(b, 28.4, 0, -8.4, C.Blue)
	Kit.Tires(b, 27, -3, 3)
end

------------------------------------------------------------------------------- Arcade

local function cabinet(b, x, z, yaw, color, glow)
	local c = b.within("Cabinet", x, 0.6, z, turn(yaw))
	c.solid("Body", 0, 1.9, 0, 2.6, 3.8, 2.8, color, M.SmoothPlastic)
	c.solid("Body", 0, 5.2, -0.7, 2.6, 3, 1.4, color, M.SmoothPlastic)
	c.box("Panel", 0, 3.9, 0.7, 2.5, 0.3, 1.5, C.Dark, M.SmoothPlastic, turn(0, 14))
	c.box("Screen", 0, 5, 0.06, 2, 1.8, 0.16, glow, M.Neon, turn(0, -10)).CastShadow = false
	c.box("Marquee", 0, 6.4, 0.2, 2.6, 0.8, 0.6, glow:Lerp(Color3.new(1, 1, 1), 0.25), M.Neon).CastShadow = false
end

function Buildings.Arcade(b)
	local purple, plaster = C.Purple, M.Plaster
	b.solid("Floor", 0, 0.3, 0, 70, 0.6, 46, rgb(64, 56, 70), M.Concrete)
	for i = -3, 3 do
		b.box("FloorStripe", i * 9, 0.64, 1, 3, 0.1, 43, i % 2 == 0 and C.Teal or C.Purple, M.SmoothPlastic)
	end
	b.wall("Walls", -35, -22, 35, -22, 0, 15, 2, purple, plaster)
	b.wall("Walls", -35, -22, -35, 22, 0, 15, 2, purple, plaster)
	b.wall("Walls", 35, -22, 35, 22, 0, 15, 2, purple, plaster)
	b.solid("Roof", 0, 15.4, 0, 73, 1, 47.4, C.ConcreteDark, M.Concrete)
	Kit.Parapet(b, 15.9, 73, 47.4, 2.6, C.Blue, plaster, C.StoneDark)
	b.box("RoofPaint", -14, 16.1, -2, 40, 0.1, 40, C.Blue, M.Concrete)
	b.box("RoofPaint", 18, 16.1, 3, 32, 0.12, 34, C.Teal, M.Concrete)
	b.box("RoofPaint", -22, 16.14, -10, 18, 0.14, 18, C.Purple, M.Concrete)
	b.box("Skylight", 12, 17, -6, 14, 1.8, 10, C.SteelDark, M.Metal)
	b.box("SkylightGlass", 12, 17.95, -6, 13, 0.2, 9, C.Dark, M.SmoothPlastic)
	b.box("Plinth", 0, 0.9, -22, 72.6, 1.8, 2.8, C.ConcreteDark, M.Concrete)

	-- The front, open in the middle.
	local front = b.turned(0, 0, 22)
	front.solid("Header", 0, 13.4, 0, 72, 4, 2, purple, plaster)
	for _, side in ipairs({ -1, 1 }) do
		front.solid("Walls", side * 29, 6, 0, 14, 12, 2, purple, plaster)
		front.box("Plinth", side * 29, 0.9, 0, 14.6, 1.8, 2.8, C.ConcreteDark, M.Concrete)
		front.box("Corner", side * 35.4, 8, 0, 2.6, 16, 2.6, C.Blue, plaster)
		for _, x in ipairs({ 21.2, 10.6 }) do
			front.solid("Pillar", side * x, 6, 0, 1.6, 12, 1.6, C.Blue, plaster)
		end
		local wall = front.turned(side * 28.6, 0, 1)
		for i, color in ipairs({ C.Teal, C.Mustard, C.Rose }) do
			wall.box("Poster", -4 + (i - 1) * 3.9, 6.4 + Kit.Random(-0.3, 0.3), 0.1, 3, 4.4, 0.12, shade(color, 0.1), M.Cardboard, turn(0, 0, Kit.Random(-3, 3)))
			wall.box("Poster", -4 + (i - 1) * 3.9, 6.6, 0.18, 2, 1.6, 0.1, color:Lerp(C.Dark, 0.6), M.Cardboard)
		end
		Kit.WallLamp(wall, 0, 10.2, side == 1 and 18 or nil)
	end
	front.box("Marquee", 0, 12, 3, 44, 1.4, 6, C.Dark, M.Metal)
	for i = -8, 8 do
		Kit.NightLight(front.ball("Bulb", i * 2.6, 11.2, 5.4, 0.7, rgb(206, 186, 150), M.SmoothPlastic), i % 2 == 0 and rgb(255, 120, 200) or rgb(90, 220, 230))
	end
	for _, side in ipairs({ -1, 1 }) do
		front.bar("MarqueeRod", v3(side * 18, 12.4, 5.6), v3(side * 18, 17.6, 0.6), 0.25, C.SteelDark, M.Metal)
	end
	front.box("SignBack", 0, 18, 1.9, 29, 7.4, 1.4, C.Dark, M.Metal)
	Kit.Sign(front, 0, 18, 2.6, 27, 6, "ARCADE", rgb(30, 24, 38), rgb(255, 130, 205), { bare = true, neon = true, font = Enum.Font.Arcade, material = M.SmoothPlastic, pixels = 14 })
	for _, side in ipairs({ -1, 1 }) do
		Kit.NightLight(front.box("SignTube", 0, 18 + side * 3.5, 2.7, 28.4, 0.3, 0.3, C.Teal, M.SmoothPlastic), rgb(90, 220, 230))
		Kit.NightLight(front.box("SignTube", side * 14.2, 18, 2.7, 0.3, 7, 0.3, C.Teal, M.SmoothPlastic), rgb(90, 220, 230))
	end

	-- The machines: some still work.
	local glows = { rgb(90, 220, 230), rgb(255, 120, 200), rgb(140, 230, 120), rgb(255, 190, 90) }
	local bodies = { C.Dark, rgb(52, 44, 70), rgb(70, 36, 40), rgb(34, 58, 62) }
	for i = 0, 7 do
		cabinet(b, -26 + i * 7.4, -18.6, 0, bodies[i % 4 + 1], glows[(i * 3) % 4 + 1])
	end
	for i = 0, 2 do
		cabinet(b, -31.4, -10 + i * 8, 90, bodies[(i + 1) % 4 + 1], glows[(i + 2) % 4 + 1])
		cabinet(b, 31.4, -10 + i * 8, -90, bodies[(i + 2) % 4 + 1], glows[i % 4 + 1])
	end
	for _, x in ipairs({ -12, 12 }) do
		local c = b.within("GameTable", x, 0.6, -1)
		c.solid("Table", 0, 2.6, 0, 12, 1, 6.4, C.WoodDark, M.WoodPlanks)
		c.box("Cloth", 0, 3.12, 0, 11, 0.1, 5.4, x < 0 and rgb(58, 104, 70) or rgb(64, 92, 128), M.Fabric)
		for _, px in ipairs({ -1, 1 }) do
			c.box("Leg", px * 4.6, 1.1, 0, 1, 2.2, 5, C.WoodDark, M.Wood)
			c.box("Edge", 0, 3.2, px * 3, 12.2, 0.4, 0.6, C.Wood, M.Wood)
		end
	end
	for _, x in ipairs({ -12, 12 }) do
		Kit.NightLight(b.box("CeilingLamp", x, 14.2, -2, 10, 0.3, 1, rgb(190, 176, 204), M.SmoothPlastic), rgb(200, 150, 255), 30, 1.3)
	end
	Kit.Window(b.turned(-36, 0, 0, turn(-90)), 4, 8, 4, 5, "boarded")
	Kit.Window(b.turned(36, 0, 0, turn(90)), -6, 8, 4, 5, "boarded")
	Kit.AirConditioner(b.turned(36, 0, 0, turn(90)), 8, 10)
	Kit.Ivy(b.turned(0, 0, 23.2), -33, 15, 4, 12)
	Kit.BareBricks(b.turned(0, 0, 23.2), 33, 4, 3.4, 4)
	Kit.Ivy(b.turned(-36, 0, 0, turn(-90)), -12, 15, 8, 12)
end

------------------------------------------------------------------------------- Refuge

local function tent(b, x, z, yaw, color)
	local c = b.within("Tent", x, 0.4, z, turn(yaw))
	c.gableRoof("Cloth", 0, 0, 0, 9, 6.4, 11, color, M.Fabric, 0.4)
	c.gable("Cloth", 0, 0, -5, 8.6, 6.2, 0.2, color:Lerp(C.Dark, 0.2), M.Fabric)
	c.box("Mattress", -0.4, 0.4, 0, 3.4, 0.6, 7.6, C.Cream, M.Fabric)
	c.box("Pillow", -0.4, 0.9, -3, 2.4, 0.5, 1.4, C.Rose, M.Fabric)
end

-- A ruin without a roof, around an old oak.
function Buildings.Refuge(b)
	local wall, plaster = C.Wall, M.Plaster
	b.solid("Floor", 0, 0.1, 0, 56, 0.6, 54, C.StoneDark, M.Slate)
	Kit.BrokenWall(b, -29, 0, -27, 2, { { 8, 15 }, { 6, 11 }, { 5, 7.4 }, { 7, 12 }, { 8, 14.4 }, { 9, 10 }, { 7, 13 }, { 8, 16 } }, wall, plaster)
	Kit.BrokenWall(b.turned(-28, 0, 0, turn(90)), -27, 0, 0, 2, { { 5, 8 }, { 6, 4.6 }, { 6, 2.6 }, { 8, 7.6 }, { 9, 11 }, { 8, 8.4 }, { 12, 13.4 } }, wall, plaster)
	Kit.BrokenWall(b.turned(28, 0, 0, turn(90)), -27, 0, 0, 2, { { 6, 12 }, { 8, 13.4 }, { 5, 9 }, { 7, 6 }, { 9, 11 }, { 8, 14 }, { 11, 15 } }, wall, plaster)
	Kit.BrokenWall(b, -29, 0, 27, 2, { { 6, 9.6 }, { 5, 5.4 }, { 5, 3 }, { 4, 1.6 } }, wall, plaster)
	Kit.BrokenWall(b, 3, 0, 27, 2, { { 3, 11 }, { 4, 13 } }, wall, plaster)
	for _, at in ipairs({ { -20, -25.9, "dark" }, { 8, -25.9, "boarded" }, { 22, -25.9, "dark" } }) do
		Kit.Window(b.turned(0, 0, at[2]), at[1], 6.4, 4, 5, at[3])
	end
	Kit.Ivy(b.turned(0, 0, -25.9), -8, 13, 8, 9)
	Kit.Ivy(b.turned(0, 0, 28.1), -26, 10, 5, 9)
	Kit.BareBricks(b.turned(0, 0, -25.9), 0, 9, 5, 4)
	Kit.BareBricks(b.turned(-26.9, 0, 0, turn(90)), 12, 7, 4, 3.4)

	-- The oak.
	b.solid("Planter", -11, 0.9, -11, 16, 1.6, 16, C.Stone, M.Slate, turn(12))
	b.box("Soil", -11, 1.72, -11, 14.4, 0.2, 14.4, C.WoodDark, M.Ground, turn(12))
	Kit.Plant(b.model, "Oak", b.at(-11, 1.4, -11, turn(130)), 0.86)
	Kit.Plant(b.model, "Bush", b.at(-16, 1.7, -8), 0.9)
	Kit.Plant(b.model, "Bush", b.at(-7, 1.7, -15.4), 1.1)

	-- The shelter: what is left of the rooms, with a cloth for a roof.
	local shelter = b.within("Shelter", 16, 0, 12)
	shelter.solid("Deck", 0, 0.5, 0, 22, 0.8, 28, shade(C.Rose, 0.05), M.WoodPlanks)
	for _, x in ipairs({ -10.4, 10.4 }) do
		for _, z in ipairs({ -13, 0, 13 }) do
			shelter.solid("Post", x, 6 + (x < 0 and -0.6 or 0.4), z, 0.8, 11 + (x < 0 and -1 or 1), 0.8, C.WoodDark, M.Wood)
		end
		shelter.box("Beam", x, 11.6 + (x < 0 and -1.2 or 0.8), 0, 0.7, 0.7, 28.6, C.WoodDark, M.Wood)
	end
	for i = 0, 3 do
		local color = shade(i % 2 == 0 and C.Purple or C.Rose, 0.06)
		shelter.box("Awning", 0, 12.1, -10.6 + i * 7.1, 23.4, 0.18, 7.1, color, M.Fabric, turn(0, 0, 5.4))
		shelter.box("Awning", -11.7, 9.9, -10.6 + i * 7.1, 0.14, Kit.Random(1.6, 2.6), 6.8, color, M.Fabric)
	end
	for _, z in ipairs({ -8, 1.6 }) do
		local sofa = shelter.within("Sofa", 7.4, 0.9, z, turn(-90))
		sofa.solid("Seat", 0, 1, 0, 8, 1.4, 3, C.Teal, M.Fabric)
		sofa.solid("Back", 0, 2.4, -1.6, 8, 3.4, 1, C.Teal, M.Fabric)
		sofa.box("Arm", -3.8, 1.8, 0, 0.9, 1.4, 3, C.Teal, M.Fabric)
		sofa.box("Arm", 3.8, 1.8, 0, 0.9, 1.4, 3, C.Teal, M.Fabric)
	end
	shelter.box("Rug", 0, 0.94, -3, 8, 0.1, 14, C.Mustard, M.Fabric)
	shelter.solid("Table", 1, 1.8, -3, 3.4, 1.6, 6, C.Wood, M.WoodPlanks)
	Kit.Crate(shelter, 7, 0.9, 9.6, 3, 10)
	Kit.NightLight(shelter.box("Lantern", 0, 9.8, -3, 0.8, 1, 0.8, rgb(214, 196, 160), M.SmoothPlastic), C.Glow, 22, 1)

	-- The fire.
	local fire = b.within("Campfire", -11, 0.4, 13)
	for i = 0, 7 do
		local angle = math.rad(i * 45)
		fire.box("Stone", math.cos(angle) * 2, 0.3, math.sin(angle) * 2, 1.3, 0.9, 1, shade(C.ConcreteDark, 0.15), M.Slate, turn(-i * 45 + 90, 0, Kit.Random(-10, 10)))
	end
	for i = 0, 2 do
		fire.box("Log", 0, 0.7, 0, 0.6, 0.6, 3.2, C.WoodDark, M.Wood, turn(i * 60, 18))
	end
	local embers = fire.box("Embers", 0, 0.3, 0, 2, 0.3, 2, rgb(255, 110, 40), M.Neon)
	embers.CastShadow = false
	Kit.Fire(embers, 1.4)
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness = rgb(255, 150, 70), 24, 1.3
	light.Parent = embers
	for i = 0, 3 do
		local angle = math.rad(20 + i * 90)
		fire.solid("Bench", math.cos(angle) * 6.4, 0.8, math.sin(angle) * 6.4, 5.4, 1.4, 1.6, C.Bark, M.Wood, turn(-math.deg(angle) + 90))
	end

	tent(b, 13, -15, -24, C.Teal)
	tent(b, 22, -16, 14, C.Mustard)
	for _, x in ipairs({ -9, 2.4 }) do
		b.solid("Post", x, 5.6, 27, 1, 11.2, 1, C.WoodDark, M.Wood)
	end
	b.box("Beam", -3.3, 11, 27, 13.4, 1, 0.9, C.WoodDark, M.Wood)
	Kit.Sign(b, -3.3, 8.9, 27.2, 10, 2.6, "REFUGE", C.Wood, C.Cream)
	Kit.Cable(b, v3(-27, 12, -24), v3(5, 11, 26), 4, 7, 8)
end

------------------------------------------------------------------------------- Workshop

function Buildings.Workshop(b)
	b.solid("Floor", 0, 0.2, 0, 26, 0.6, 26, C.ConcreteDark, M.Concrete)
	for i = -1, 1 do
		Kit.Sheet(b, i * 8.6, 6.2, -12, 8.7, 12.4, shade(C.Rust, 0.16))
		for _, side in ipairs({ -1, 1 }) do
			Kit.Sheet(b, side * 12.6, 6, i * 8.2, 8.3, 12, shade(side == 1 and C.Teal or C.Steel, 0.14), turn(90))
		end
		Kit.Sheet(b, i * 9.4, 13.4, 0.4, 9.6, 30, shade(i == 0 and C.Rust or C.RustDark, 0.14), turn(0, -95))
	end
	for _, x in ipairs({ -12.4, 12.4 }) do
		b.solid("Post", x, 7, 12.4, 1.1, 14, 1.1, C.WoodDark, M.Wood)
		b.solid("Post", x, 6.4, -12, 1.1, 12.8, 1.1, C.WoodDark, M.Wood)
	end
	b.box("Header", 0, 12.6, 12.4, 25, 2.4, 0.8, C.Wood, M.WoodPlanks)
	Kit.Sign(b, 0, 12.6, 13, 14, 2.2, "WORKSHOP", C.WoodDark, C.Mustard)

	b.solid("Bench", 0, 2.2, -9.6, 18, 3.4, 3, C.Wood, M.WoodPlanks)
	b.box("BenchTop", 0, 4, -9.6, 18.6, 0.4, 3.6, C.Steel, M.Metal)
	b.box("ToolBoard", 0, 7.4, -11.6, 16, 4.4, 0.3, C.WoodLight, M.WoodPlanks)
	for i = 0, 6 do
		b.box("Tool", -6.6 + i * 2.2, 7.4, -11.35, 0.4, Kit.Random(1.6, 3), 0.2, Kit.Pick({ C.SteelDark, C.Red, C.Steel }), M.Metal, turn(0, 0, Kit.Random(-12, 12)))
	end
	b.box("Engine", -4.4, 5.2, -9.4, 3.4, 2, 2.2, C.SteelDark, M.CorrodedMetal)
	b.box("Vise", 5, 4.8, -8.6, 1.4, 1.2, 1.6, C.Blue, M.Metal)
	Kit.NightLight(b.box("Lamp", 0, 10.8, -6, 5, 0.3, 0.8, rgb(214, 196, 160), M.SmoothPlastic), C.Glow, 24, 1.2)
	Kit.Tires(b, 9.4, -6, 4)
	Kit.Tires(b, 9.8, -1.8, 2)
	Kit.Barrel(b, -9.8, 0.4, -5, C.Rust)
	Kit.Barrel(b, -10, 0.4, -1.8, C.Olive)
	Kit.Crate(b, -9.6, 0.4, 5, 3.4, 12)
	Kit.Pallet(b, 8.6, 0.4, 6, turn(10))
	Kit.Crate(b, 8.6, 1.2, 6, 2.8, 22)
	Kit.Pallet(b, 14.4, 0.4, 13.4, turn(0, 76))
end

function Buildings.WaterTower(b)
	local height, corners = 24, { v3(-1, 0, -1), v3(1, 0, -1), v3(1, 0, 1), v3(-1, 0, 1) }
	local function leg(corner, y)
		return corner * (8 - 2.4 * y / height) + Vector3.yAxis * y
	end
	for i, corner in ipairs(corners) do
		local nextCorner = corners[i % 4 + 1]
		Kit.MakeSolid(b.bar("Leg", leg(corner, 0), leg(corner, height), 1.1, C.RustDark, M.CorrodedMetal))
		for _, span in ipairs({ { 1, 12 }, { 12, 23 } }) do
			b.bar("Brace", leg(corner, span[1]), leg(nextCorner, span[2]), 0.4, C.RustDark, M.CorrodedMetal)
			b.bar("Brace", leg(nextCorner, span[1]), leg(corner, span[2]), 0.4, C.RustDark, M.CorrodedMetal)
		end
		b.bar("Beam", leg(corner, 12), leg(nextCorner, 12), 0.6, C.RustDark, M.CorrodedMetal)
	end
	b.tube("Deck", 0, height + 0.3, 0, 19, 0.7, C.Wood, M.WoodPlanks)
	b.tube("Tank", 0, height + 6.4, 0, 15, 11.6, shade(C.Rust, 0.05), M.CorrodedMetal)
	for _, y in ipairs({ 2, 6.4, 10.8 }) do
		b.tube("Hoop", 0, height + y, 0, 15.4, 0.5, C.SteelDark, M.Metal)
	end
	for i, diameter in ipairs({ 16.4, 12, 7.4, 2.6 }) do
		b.tube("Roof", 0, height + 11.9 + i * 0.75, 0, diameter, 0.8, C.RustDark, M.CorrodedMetal)
	end
	b.tube("Pipe", 0, height / 2, 0, 1.4, height, C.RustDark, M.CorrodedMetal)
	Kit.Ladder(b, 0, 10.4, height + 4)
end

return Buildings
