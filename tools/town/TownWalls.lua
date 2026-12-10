--[[
	What closes the town between the buildings (see TownBuilder): its gates and its barricades.
	Studio tool: the game does not run it.

	As with the buildings, the brush is on the ground: X goes to the right of whoever looks at it
	from the square, and Z towards the square.
]]

local Kit = require(script.Parent.TownKit)

local Walls = {}

local C, M = Kit.Colors, Enum.Material
local rgb, v3, turn, shade = Color3.fromRGB, Vector3.new, Kit.Turn, Kit.Shade

local LOGO = "rbxassetid://106379048234575" -- The one of the menu (see StartMenu).
local WARNING = rgb(222, 178, 72)

local function picture(part, face, image)
	local gui = Instance.new("SurfaceGui")
	gui.Face = face
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 24
	gui.LightInfluence = 0.6
	gui.MaxDistance = 320
	gui.Parent = part
	local label = Instance.new("ImageLabel")
	label.BackgroundTransparency = 1
	label.Size = UDim2.fromScale(1, 1)
	label.ScaleType = Enum.ScaleType.Fit
	label.Image = image
	label.Parent = gui
end

------------------------------------------------------------------------------- Main gate

-- Two strongholds with a raised way between them.
function Walls.MainGate(b)
	for _, side in ipairs({ -1, 1 }) do
		local fort = b.within(side < 0 and "EastFort" or "WestFort", side * 30, 0, 0)
		Kit.Bulk(fort, 34, 18, 36, { wall = C.Stone, material = M.Limestone, trim = C.StoneDark, trimMaterial = M.Concrete })
		Kit.Parapet(fort, 18.3, 35, 37, 2.8, C.Stone, M.Limestone, C.StoneDark)
		fort.box("RoofPaint", 0, 18.5, 0, 32, 0.12, 34, side < 0 and C.Purple or C.Blue, M.Concrete)
		fort.box("RoofPaint", side * -5, 18.56, 4, 18, 0.12, 22, side < 0 and C.Blue or C.Rose, M.Concrete)
		for _, x in ipairs({ -1, 1 }) do
			for _, z in ipairs({ -1, 1 }) do
				fort.box("Merlon", x * 16, 22.4, z * 17, 3, 2.6, 3, C.StoneDark, M.Limestone)
			end
		end
		local faces = Kit.Faces(fort, 34, 36)
		Kit.Banner(faces.front, -side * 10, 16, 5, 10, side < 0 and C.Purple or C.Teal)
		Kit.Window(faces.front, -side * 1.5, 10, 3, 4.6, "lit", C.StoneDark)
		Kit.Door(faces.front, -side * 2, 4.6, 7.4, C.WoodDark)
		Kit.WallLamp(faces.front, -side * 5.4, 8, 20)
		Kit.Ivy(faces.front, side * 14, 16, 5, 14)
		Kit.BareBricks(faces.front, side * 4, 13.2, 4, 3)
		for _, x in ipairs({ -10, 0, 10 }) do
			Kit.Window(faces.back, x, 11, 1.6, 4.6, "dark", C.StoneDark)
		end
		Kit.Ivy(faces.back, 12, 17, 6, 13)
		local outer = side < 0 and faces.left or faces.right
		Kit.Window(outer, 0, 10, 1.6, 4.6, "dark", C.StoneDark)
		Kit.Ivy(outer, -8, 16, 7, 12)

		-- Up there.
		Kit.Ladder(fort, side * 13, 19.2, 22)
		Kit.Sandbags(fort, side * 4, -15.6, 14, 3, 0, 18.6)
		Kit.Crate(fort, side * 12, 18.6, -8, 3.4, 16)
		Kit.Crate(fort, side * 11.6, 18.6, -3.6, 2.6, 46, C.Olive)
		Kit.Barrel(fort, side * 13, 18.6, 2, C.Rust)
		local canopy = fort.within("Canopy", 0, 18.6, -10)
		for _, x in ipairs({ -5, 5 }) do
			for _, z in ipairs({ -4, 4 }) do
				canopy.box("Post", x, 4, z, 0.6, 8, 0.6, C.WoodDark, M.Wood)
			end
		end
		canopy.box("Roof", 0, 8.2, 0, 12.6, 0.2, 11, side < 0 and C.Rose or C.Purple, M.Fabric, turn(0, 5, 2))
	end

	-- The way in: a ramp, a causeway under the arch and some stairs down to the square.
	b.solid("Causeway", 0, 3, -4, 22, 6, 44, C.StoneDark, M.Slate)
	Kit.MakeSolid(b.wedge("Ramp", 0, 2.75, -38, 22, 6.5, 24, C.StoneDark, M.Slate))
	for _, side in ipairs({ -1, 1 }) do
		b.solid("LowWall", side * 12, 4.5, -4, 2, 9, 44, C.Stone, M.Limestone)
		b.box("Coping", side * 12, 9.2, -4, 2.6, 0.5, 44.6, C.StoneDark, M.Concrete)
		b.solid("RampWall", side * 11.6, 1.5, -37.6, 1.6, 5, 22.8, C.Stone, M.Limestone, turn(0, -9))
		b.solid("RampPost", side * 11.6, 2, -49.4, 3, 5.4, 3, C.Stone, M.Limestone)
		b.box("Coping", side * 11.6, 4.9, -49.4, 3.6, 0.6, 3.6, C.StoneDark, M.Concrete)
	end
	b.solid("StairTop", 0, 6.1, 17, 20, 0.4, 3, C.WoodLight, M.WoodPlanks)
	Kit.Stair(b, 0, 0.35, 34.5, 18, 5.9, 16, C.WoodLight)
	for _, side in ipairs({ -1, 1 }) do
		b.solid("Newel", side * 9.8, 2.6, 34, 0.9, 5.2, 0.9, C.WoodDark, M.Wood)
		b.solid("Newel", side * 9.8, 8, 18.6, 0.9, 4.4, 0.9, C.WoodDark, M.Wood)
		b.bar("Railing", v3(side * 9.8, 4.6, 34), v3(side * 9.8, 9.8, 18.6), 0.5, C.WoodDark, M.Wood)
		b.bar("Railing", v3(side * 9.8, 2.8, 34), v3(side * 9.8, 8, 18.6), 0.4, C.WoodDark, M.Wood)
	end

	-- The arch.
	for _, side in ipairs({ -1, 1 }) do
		b.solid("Pillar", side * 11.6, 13, -15, 3.6, 26, 7, C.Stone, M.Limestone)
		b.box("PillarBase", side * 11.6, 7.4, -15, 4.4, 2.8, 7.8, C.StoneDark, M.Limestone)
		b.box("PillarTop", side * 11.6, 26.4, -15, 5, 1.2, 8.4, C.StoneDark, M.Concrete)
		b.pyramid("PillarTop", side * 11.6, 27, -15, 5.4, 2.6, C.RoofGreen, M.RoofShingles)
		b.wedge("Haunch", side * 8, 17.6, -15, 5.6, 2.4, 3.6, C.Stone, M.Limestone, turn(side * 90, 0, 180))

		-- One of the doors, open.
		local door = b.within("Door", side * 9.6, 6, -11.6, turn(side * -80))
		local leaf = -side
		door.solid("Planks", leaf * 4.6, 6.4, 0, 9.2, 12.4, 0.7, C.Wood, M.WoodPlanks)
		for _, y in ipairs({ 1.6, 6.4, 11.2 }) do
			door.box("Iron", leaf * 4.6, y, 0, 9.3, 0.7, 0.9, C.SteelDark, M.CorrodedMetal)
		end
		door.box("Iron", leaf * 4.6, 6.4, 0, 0.7, 11, 0.86, C.SteelDark, M.CorrodedMetal, turn(0, 0, leaf * -34))

		local torch = b.within("Torch", side * 9, 13, -11.2)
		torch.bar("Bracket", v3(side * 0.8, -1, 0), v3(0, 0, 0.6), 0.3, C.SteelDark, M.Metal)
		local bowl = torch.tube("Bowl", 0, 0.2, 0.6, 1.2, 0.7, C.SteelDark, M.Metal)
		Kit.NightLight(bowl, rgb(255, 130, 50), side < 0 and 26 or nil, 1.3)
	end
	b.solid("Lintel", 0, 21.4, -15, 20, 5.4, 5.4, C.Stone, M.Limestone)
	b.box("Cornice", 0, 24.4, -15, 20.4, 0.8, 6.6, C.StoneDark, M.Concrete)
	local board = b.box("LogoBoard", 0, 21.4, -18, 17, 4.6, 0.5, C.WoodDark, M.WoodPlanks)
	picture(board, Enum.NormalId.Front, LOGO)
	Kit.Sign(b, 0, 21.4, -12, 17, 2.4, "YOU ARE LEAVING THE SAFE ZONE", C.WoodDark, WARNING)

	-- From a stronghold to the other.
	b.solid("Catwalk", 0, 18.3, 3, 27, 0.6, 6, C.WoodLight, M.WoodPlanks)
	for _, z in ipairs({ 0.2, 5.8 }) do
		b.box("Beam", 0, 17.7, z, 27, 0.8, 0.8, C.WoodDark, M.Wood)
		for _, y in ipairs({ 20.2, 21.6 }) do
			b.box("Railing", 0, y, z, 26, 0.35, 0.35, C.Wood, M.Wood)
		end
		for i = -2, 2 do
			b.box("RailingPost", i * 6, 20, z, 0.5, 3.4, 0.5, C.WoodDark, M.Wood)
		end
	end
	Kit.Cable(b, v3(-13, 20, 18), v3(13, 20, 18), 2.4, 6, 7)
	Kit.Crate(b, 16, 0.35, 21.4, 3.4, 12)
	Kit.Crate(b, 19.4, 0.35, 21, 2.6, 50)
	Kit.Barrel(b, -15.4, 0.35, 21, C.RustDark)
	Kit.Sandbags(b, -19.6, 22, 9, 3, -10)
end

------------------------------------------------------------------------------- Side gates

-- A wooden portal. height: of what may pass under it.
local function portal(b, width, height, text)
	for _, side in ipairs({ -1, 1 }) do
		local x = side * (width / 2 + 0.8)
		b.solid("Post", x, (height + 4) / 2, 0, 1.5, height + 4, 1.5, C.WoodDark, M.Wood)
		b.bar("Brace", v3(x, height - 3, 0), v3(x - side * 3.4, height + 0.6, 0), 0.7, C.Wood, M.Wood)
		b.bar("Prop", v3(x + side * 0.2, height * 0.7, 0), v3(x + side * 4, 0, 0), 0.8, C.Wood, M.Wood)
		local lamp = b.within("Lamp", x, height - 1, 1.2)
		lamp.bar("Arm", v3(0, 1.2, -0.6), v3(0, 1.2, 0.6), 0.25, C.SteelDark, M.Metal)
		Kit.NightLight(lamp.box("Bulb", 0, 0.4, 0.6, 0.8, 1, 0.8, rgb(214, 196, 160), M.SmoothPlastic), C.Glow, side < 0 and 24 or nil, 1.2)
	end
	b.box("Beam", 0, height + 1.2, 0, width + 6, 1.2, 1.2, C.WoodDark, M.Wood)
	b.box("Beam", 0, height + 3.4, 0, width + 4, 0.9, 1, C.Wood, M.Wood)
	Kit.Sign(b, 0, height + 2.3, 0.9, width - 1, 2.4, text, C.Wood, C.Cream)
	Kit.Sign(b, 0, height - 0.9, -0.8, width * 0.7, 1.6, "SAFE ZONE", C.WoodDark, WARNING, { turned = turn(180), bare = true })
end

-- Containers, towards the coliseum.
function Walls.EastGate(b)
	portal(b, 15, 11, "COLISEUM")
	for _, side in ipairs({ -1, 1 }) do
		Kit.Container(b.within("Container", side * 13.4, 0, -1, turn(side * 90)), side < 0 and C.Teal or C.Rust)
	end
	Kit.Container(b.within("Container", -13.8, 8.8, -2.6, turn(82)), C.Olive)
	Kit.Sandbags(b, 13.4, 6, 8, 3, 0, 8.8)
	b.solid("Deck", 13.4, 8.95, -1, 9, 0.3, 19, C.WoodLight, M.WoodPlanks)
	Kit.Crate(b, 12, 9.1, -6, 3.2, 20)
	Kit.Barrel(b, 15.6, 9.1, -4, C.Teal)
	Kit.SheetWall(b, -20, -2, 7, 11, 8, C.Rust)
	Kit.SheetWall(b, 22, -1, 11, 11, -10, C.Steel)
	Kit.Tires(b, 19.4, 8, 3)
	Kit.Tires(b, 22.6, 7, 4)
	Kit.Crate(b, -19, 0, 6.4, 3.4, 30)
	Kit.Barrel(b, -20, 0, 10.6, C.Mustard)
	Kit.FireDrum(b, 10, 12)
end

-- Vehicles, towards the military base.
function Walls.WestGate(b)
	portal(b, 14, 11, "MILITARY BASE")
	Kit.SheetWall(b, -12, 0, 8, 12, 4, C.Steel)
	Kit.Bus(b.within("Bus", 30, 0, 0, turn(4)), C.Mustard)
	Kit.SheetWall(b, 10.4, 0.6, 5, 10, 0, C.Rust)
	Kit.Sandbags(b, 12, 8, 10, 3, 20)
	Kit.Pickup(b.within("Pickup", 27, 0, 13, turn(-166)), C.Blue)
	Kit.Tires(b, 16, 7.4, 3)
	Kit.Crate(b, 40, 0, 9.6, 3.6, 24)
	Kit.Crate(b, 43.6, 0, 8.4, 2.8, 5)
	Kit.Barrel(b, -12.8, 0, 5, C.Olive)
	Kit.Barrel(b, -10.2, 0, 4.2, C.Rust)
	-- On top of the bus, a lookout.
	b.solid("Lookout", 24, 10.6, -0.4, 11, 0.4, 7, C.WoodLight, M.WoodPlanks, turn(4))
	Kit.Sandbags(b, 24, -3.4, 10, 2, 4, 10.8)
end

-- The small way out to the forest.
function Walls.NorthGate(b)
	portal(b, 8, 8, "FOREST")
	Kit.PlankPanel(b, -8.2, 0, 7, 11, 6)
	Kit.Crate(b, -8, 0, 4.4, 3.2, 14)
	Kit.Barrel(b, -5.2, 0, 4.6, C.Rust)
end

------------------------------------------------------------------------------- Barricades

function Walls.Containers(b)
	Kit.Container(b.within("Container", 0, 0, 0, turn(3)), C.Rust)
	Kit.Container(b.within("Container", 3, 8.8, -0.6, turn(-5)), C.Blue)
	Kit.Crate(b, -7, 0, 6.8, 4, 10)
	Kit.Crate(b, -2.8, 0, 6.4, 3, 34)
	Kit.Crate(b, -6.6, 4, 6.8, 2.6, 50)
	Kit.Pallet(b, 3.6, 0, 6.4, turn(8, -12))
	Kit.Tires(b, 8, 6.2, 4)
	Kit.Ladder(b, -11, 1, 9)
	Kit.SheetWall(b, 14, -1, 9, 10, -12, C.Steel)
end

function Walls.Palisade(b, width)
	Kit.PlankPanel(b, 0, 0, width, 11, 0)
	for _, side in ipairs({ -1, 1 }) do
		b.solid("Post", side * width / 2, 6.4, 0.2, 1.4, 12.8, 1.4, C.WoodDark, M.Wood)
	end
	b.bar("Prop", v3(0, 0, 5.4), v3(0, 7.6, 0.8), 0.8, C.Wood, M.Wood)
	b.box("Walkway", 0, 6.2, 2, width, 0.4, 3, C.WoodLight, M.WoodPlanks)
end

function Walls.Concrete(b, count, width)
	for i = 1, count do
		Kit.ConcreteWall(b, (i - (count + 1) / 2) * width, Kit.Random(-0.3, 0.3), width, 11 + Kit.Random(-0.6, 0.4), Kit.Random(-2, 2))
	end
end

return Walls
