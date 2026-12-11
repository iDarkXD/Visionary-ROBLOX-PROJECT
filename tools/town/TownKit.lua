--[[
	The pieces the town is made of (see TownBuilder). Studio tool: the game does not run it.

	Things are drawn with a brush, Kit.Brush(model, base): it puts them in that model, placed from
	the CFrame `base`. In its space X goes to the right, Y up and Z towards whoever looks at the
	front, and the sizes go in that order too. Turns are in degrees: yaw, pitch, roll.

	To be light on every device:
		- All the materials are Roblox's own, and few: parts with the same one are drawn together.
		- Only what is big casts a shadow, and only Solid parts collide. Nothing moves.
		- What is repeated a lot (trees, bushes) is joined once and copied.
		- Lights do not cast shadows, and are on only at night (see src/client/NightLights.lua).
]]

local CollectionService = game:GetService("CollectionService")
local GeometryService = game:GetService("GeometryService")

local Kit = {}

local M = Enum.Material
local rgb, v3 = Color3.fromRGB, Vector3.new

-- The first ones are those of the menu scene (see MenuSceneBuilder).
local C = {
	RoofGreen = rgb(84, 100, 64),
	Leaf = rgb(84, 104, 54),
	Pine = rgb(70, 92, 56),
	Bark = rgb(78, 54, 38),
	Concrete = rgb(128, 124, 116),
	Wall = rgb(176, 156, 122),
	Dark = rgb(34, 30, 27),

	Wood = rgb(104, 82, 62),
	WoodDark = rgb(82, 66, 51),
	WoodLight = rgb(140, 112, 82),
	Iron = rgb(80, 72, 64),
	ConcreteDark = rgb(96, 92, 86),
	Cream = rgb(206, 188, 154),
	Stone = rgb(152, 134, 106),
	StoneDark = rgb(122, 106, 84),
	Brick = rgb(136, 88, 68),
	Rust = rgb(128, 86, 60),
	RustDark = rgb(86, 64, 50),
	Steel = rgb(106, 102, 96),
	SteelDark = rgb(60, 58, 56),
	Rubber = rgb(38, 36, 35),
	Sandbag = rgb(156, 138, 102),
	Bronze = rgb(120, 92, 54),
	Teal = rgb(78, 112, 106),
	Purple = rgb(92, 78, 112),
	Blue = rgb(70, 92, 122),
	Rose = rgb(152, 106, 94),
	Mustard = rgb(180, 142, 74),
	Red = rgb(138, 60, 50),
	Olive = rgb(92, 96, 64),
	-- The lamps, and what they cast. Neon shines more than its colour says, and at night all is tinted
	-- blue (see DayNight): if it was as yellow as the light, it would look green.
	Glow = rgb(255, 126, 54),
	GlowLight = rgb(255, 190, 110),
	RoomLight = rgb(255, 211, 158),
}
Kit.Colors = C

local NIGHT_TAG = "NightLight"
-- What is thinner than this in two directions, or shorter than this in all of them, casts no shadow.
local SHADOW_THICKNESS, SHADOW_LENGTH = 1.5, 3.2

local random = Random.new(1)

-- So that each thing comes out the same whatever is built before it.
function Kit.Seed(seed)
	random = Random.new(seed)
end

function Kit.Random(low, high)
	return random:NextNumber(low, high)
end

function Kit.Pick(list)
	return list[random:NextInteger(1, #list)]
end

-- The same colour, a little lighter or darker.
function Kit.Shade(color, amount)
	local k = 1 + random:NextNumber(-1, 1) * amount
	return Color3.new(math.clamp(color.R * k, 0, 1), math.clamp(color.G * k, 0, 1), math.clamp(color.B * k, 0, 1))
end

function Kit.Turn(yaw, pitch, roll)
	return CFrame.fromOrientation(math.rad(pitch or 0), math.rad(yaw or 0), math.rad(roll or 0))
end

local shade, turn = Kit.Shade, Kit.Turn

function Kit.Group(parent, name)
	local model = Instance.new("Model")
	model.Name = name
	model.Parent = parent
	return model
end

local function newPart(className, parent, name, size, cframe, color, material)
	local part = Instance.new(className)
	part.Name = name
	part.Anchored = true
	part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
	part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	part.Size = size
	part.CFrame = cframe
	part.Color = color
	part.Material = material
	local longest = math.max(size.X, size.Y, size.Z)
	local middle = size.X + size.Y + size.Z - longest - math.min(size.X, size.Y, size.Z)
	part.CastShadow = middle >= SHADOW_THICKNESS and longest >= SHADOW_LENGTH
	part.Parent = parent
	return part
end

local function makeSolid(part)
	part.CanCollide, part.CanQuery = true, true
	return part
end
Kit.MakeSolid = makeSolid

function Kit.Brush(model, base)
	local b = { model = model, base = base }

	function b.at(x, y, z, turned)
		return base * CFrame.new(x, y, z) * (turned or CFrame.identity)
	end

	-- Another brush, placed from this one: in the same model, or in a new one inside it.
	function b.turned(x, y, z, turned)
		return Kit.Brush(model, b.at(x, y, z, turned))
	end

	function b.within(name, x, y, z, turned)
		return Kit.Brush(Kit.Group(model, name), b.at(x or 0, y or 0, z or 0, turned))
	end

	function b.box(name, x, y, z, sizeX, sizeY, sizeZ, color, material, turned)
		return newPart("Part", model, name, v3(sizeX, sizeY, sizeZ), b.at(x, y, z, turned), color, material)
	end

	-- What players bump into.
	function b.solid(...)
		return makeSolid(b.box(...))
	end

	-- Its high side faces Z.
	function b.wedge(name, x, y, z, sizeX, sizeY, sizeZ, color, material, turned)
		return newPart("WedgePart", model, name, v3(sizeX, sizeY, sizeZ), b.at(x, y, z, turned), color, material)
	end

	-- A cylinder, upright unless it is turned.
	function b.tube(name, x, y, z, diameter, height, color, material, turned)
		local part = newPart("Part", model, name, v3(height, diameter, diameter),
			b.at(x, y, z, (turned or CFrame.identity) * CFrame.Angles(0, 0, math.pi / 2)), color, material)
		part.Shape = Enum.PartType.Cylinder
		return part
	end

	function b.ball(name, x, y, z, diameter, color, material)
		local part = newPart("Part", model, name, Vector3.one * diameter, b.at(x, y, z), color, material)
		part.Shape = Enum.PartType.Ball
		return part
	end

	-- From one point to another.
	function b.bar(name, from, to, thickness, color, material)
		local start, finish = base:PointToWorldSpace(from), base:PointToWorldSpace(to)
		return newPart("Part", model, name, v3(thickness, thickness, (finish - start).Magnitude),
			CFrame.lookAt((start + finish) / 2, finish), color, material)
	end

	-- Four corners whose tips meet in the middle. y: of the base.
	function b.pyramid(name, x, y, z, width, height, color, material, turned)
		for i = 0, 3 do
			newPart("CornerWedgePart", model, name, v3(width / 2, height, width / 2),
				b.at(x, y, z, turned) * CFrame.Angles(0, i * math.pi / 2, 0) * CFrame.new(-width / 4, height / 2, width / 4),
				color, material)
		end
	end

	-- A triangular wall, facing Z. y: of the base.
	function b.gable(name, x, y, z, width, height, thickness, color, material)
		for _, side in ipairs({ -1, 1 }) do
			newPart("WedgePart", model, name, v3(thickness, height, width / 2),
				b.at(x + side * width / 4, y + height / 2, z, turn(side * -90)), color, material)
		end
	end

	-- Its ridge goes along Z. y: of the top of the walls.
	function b.gableRoof(name, x, y, z, width, height, length, color, material, overhang)
		overhang = overhang or 2.2
		local slope = math.deg(math.atan2(height, width / 2))
		local slab = math.sqrt(height * height + width * width / 4) + overhang
		for _, side in ipairs({ -1, 1 }) do
			local placed = b.at(x + side * width / 4, y + height / 2, z) * turn(0, 0, side * -slope) * CFrame.new(side * overhang / 2, 0.3, 0)
			newPart("Part", model, name, v3(slab, 0.7, length), placed, color, material)
		end
	end

	-- A wall from one point of the ground to another. y: of its foot.
	function b.wall(name, x1, z1, x2, z2, y, height, thickness, color, material)
		local from, to = base * v3(x1, y + height / 2, z1), base * v3(x2, y + height / 2, z2)
		return makeSolid(newPart("Part", model, name, v3(thickness, height, (to - from).Magnitude),
			CFrame.lookAt((from + to) / 2, to), color, material))
	end

	-- For people to go up a slope: a wedge nobody sees.
	function b.ramp(x, y, z, width, height, length, turned)
		local part = makeSolid(b.wedge("Ramp", x, y, z, width, height, length, C.Wood, M.Wood, turned))
		part.Transparency = 1
		part.CastShadow = false
		return part
	end

	return b
end

-- Where somebody stands (see Townsfolk), looking at Z unless it is turned.
function Kit.Spot(b, tag, x, z, yaw, y)
	local spot = b.box(tag .. "Spot", x, (y or 0) + 1.1, z, 2, 1, 2, C.Dark, M.SmoothPlastic, turn(180 + (yaw or 0)))
	spot.Transparency = 1
	spot.CastShadow = false
	CollectionService:AddTag(spot, tag)
end

------------------------------------------------------------------------------- Light and writing

-- Lit at night only. With a range, it lights what is around.
function Kit.NightLight(part, color, range, brightness)
	part:SetAttribute("NightColor", color)
	part.CastShadow = false
	CollectionService:AddTag(part, NIGHT_TAG)
	if range then
		local light = Instance.new("PointLight")
		light.Color = color == C.Glow and C.GlowLight or color
		light.Range = range
		light.Brightness = brightness or 1
		light.Enabled = false
		light.Parent = part
	end
	return part
end

-- The same, for what hangs from the ceiling of a room: it is always on.
function Kit.CeilingLamp(b, x, y, z, range, brightness)
	b.bar("LampCord", v3(x, y, z), v3(x, y - 1.6, z), 0.12, C.Dark, M.SmoothPlastic)
	b.tube("LampShade", x, y - 1.8, z, 2.4, 0.6, C.SteelDark, M.Metal)
	local bulb = b.ball("Bulb", x, y - 2.1, z, 0.9, rgb(255, 214, 160), M.Neon)
	bulb.CastShadow = false
	local light = Instance.new("PointLight")
	light.Color = C.RoomLight
	light.Range, light.Brightness = range or 26, 0.6 * (brightness or 1)
	light.Parent = bulb
end

-- A board with something written on it, facing Z.
function Kit.Sign(b, x, y, z, width, height, text, board, ink, options)
	options = options or {}
	if not options.bare then
		b.box("SignFrame", x, y, z - 0.1, width + 0.5, height + 0.5, 0.3, C.WoodDark, M.Wood, options.turned)
	end
	local part = b.box("Sign", x, y, z, width, height, 0.4, board, options.material or M.WoodPlanks, options.turned)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Back
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = options.pixels or 24
	gui.LightInfluence = options.neon and 0 or 1
	gui.Brightness = options.neon and 1.6 or 1
	gui.MaxDistance = 260
	gui.Parent = part
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(0.94, 0.82)
	label.Position = UDim2.fromScale(0.03, 0.09)
	label.BackgroundTransparency = 1
	label.Font = options.font or Enum.Font.SpecialElite
	label.Text = text
	label.TextColor3 = ink
	label.TextScaled = true
	label.Parent = gui
	return part
end

------------------------------------------------------------------------------- Parts of buildings

-- The bulk of a building, centred on the brush: walls, plinth, cornice and corners.
-- style: { wall, material, trim, trimMaterial }
function Kit.Bulk(b, width, height, depth, style)
	b.solid("Walls", 0, height / 2, 0, width, height, depth, style.wall, style.material)
	b.box("Dirt", 0, 2.6, 0, width + 0.12, 2.6, depth + 0.12, style.wall:Lerp(C.Wood, 0.3), style.material)
	b.box("Plinth", 0, 0.75, 0, width + 0.8, 1.5, depth + 0.8, C.ConcreteDark, M.Concrete)
	b.box("Cornice", 0, height - 0.1, 0, width + 1.4, 0.9, depth + 1.4, style.trim, style.trimMaterial)
	b.box("Cornice", 0, height - 0.9, 0, width + 0.7, 0.8, depth + 0.7, style.trim, style.trimMaterial)
	for _, x in ipairs({ -1, 1 }) do
		for _, z in ipairs({ -1, 1 }) do
			b.box("Corner", x * (width / 2 - 0.8), height / 2, z * (depth / 2 - 0.8), 2.1, height - 1, 2.1, style.trim, style.trimMaterial)
		end
	end
end

-- Brushes on the outside of its four walls: Z goes out of the wall, and Y = 0 is the ground.
function Kit.Faces(b, width, depth)
	return {
		front = b.turned(0, 0, depth / 2),
		back = b.turned(0, 0, -depth / 2, turn(180)),
		left = b.turned(-width / 2, 0, 0, turn(-90)),
		right = b.turned(width / 2, 0, 0, turn(90)),
	}
end

-- A low wall around a flat roof.
function Kit.Parapet(b, y, width, depth, height, color, material, coping)
	for _, side in ipairs({ -1, 1 }) do
		b.solid("Parapet", 0, y + height / 2, side * (depth / 2 - 0.5), width, height, 1, color, material)
		b.solid("Parapet", side * (width / 2 - 0.5), y + height / 2, 0, 1, height, depth - 2, color, material)
		b.box("Coping", 0, y + height + 0.15, side * (depth / 2 - 0.5), width + 0.5, 0.35, 1.5, coping or C.ConcreteDark, M.Concrete)
		b.box("Coping", side * (width / 2 - 0.5), y + height + 0.15, 0, 1.5, 0.35, depth - 2, coping or C.ConcreteDark, M.Concrete)
	end
	b.box("RoofFloor", 0, y + 0.06, 0, width - 1.8, 0.12, depth - 1.8, C.ConcreteDark, M.Concrete)
end

local WALL = 1.2 -- How thick those of a room are.

-- A wall along X, with its outside at Z = 0. holes: { { x, width, from what height, to what height }... }.
local function wallWithHoles(b, length, height, holes, color, material)
	holes = table.clone(holes or {})
	table.sort(holes, function(one, other)
		return one[1] < other[1]
	end)
	local from = -length / 2
	local function piece(left, right, low, high)
		if right - left > 0.05 and high - low > 0.05 then
			b.solid("Walls", (left + right) / 2, (low + high) / 2, -WALL / 2, right - left, high - low, WALL, color, material)
		end
	end
	for _, hole in ipairs(holes) do
		local left, right = hole[1] - hole[2] / 2, hole[1] + hole[2] / 2
		piece(from, left, 0, height)
		piece(left, right, 0, hole[3])
		piece(left, right, hole[4], height)
		from = right
	end
	piece(from, length / 2, 0, height)
end

-- The frame of the hole of a window, and its glass. On a wall; x, y: its middle.
function Kit.OpenWindow(b, x, y, width, height, trim)
	trim = trim or C.WoodDark
	local glass = b.solid("Pane", x, y, -WALL / 2, width, height, 0.2, rgb(150, 168, 172), M.SmoothPlastic)
	glass.Transparency = 0.72
	glass.CastShadow = false
	for _, side in ipairs({ -1, 1 }) do
		b.box("Frame", x + side * (width / 2 + 0.1), y, -WALL / 2, 0.5, height + 0.8, WALL + 0.5, trim, M.Wood)
		b.box("Sill", x, y + side * (height / 2 + 0.1), -WALL / 2, width + 1.2, 0.45, WALL + 0.9, trim, M.Wood)
	end
	b.box("Bar", x, y, -WALL / 2, 0.22, height, 0.4, trim, M.Wood)
	b.box("Bar", x, y + height * 0.16, -WALL / 2, width, 0.22, 0.4, trim, M.Wood)
end

-- The frame of a doorway, and its door, open. On a wall; x: its middle. side: 1 if the door is at the
-- right.
function Kit.OpenDoor(b, x, width, height, color, side)
	for _, edge in ipairs({ -1, 1 }) do
		b.box("Frame", x + edge * (width / 2 + 0.15), height / 2, -WALL / 2, 0.6, height, WALL + 0.5, C.WoodDark, M.Wood)
	end
	b.box("Frame", x, height + 0.25, -WALL / 2, width + 1.4, 0.6, WALL + 0.5, C.WoodDark, M.Wood)
	if side then
		local leaf = b.turned(x + side * (width / 2 - 0.1), 0, 0.2, turn(side * -100))
		leaf.box("Door", side * -width / 2, height / 2, 0, width - 0.4, height - 0.3, 0.35, color, M.WoodPlanks)
		leaf.box("Handle", side * (-width + 0.9), height * 0.44, 0, 0.25, 0.8, 0.9, C.Bronze, M.Metal)
	end
end

-- A building that one can go into, centred on the brush. It looks like Kit.Bulk.
-- holes: those of its walls, by the name of the face (see Kit.Faces): { front = { { x, width, from,
-- to }... }... }. Those that start at 0 are doorways. floor: { color, material }.
function Kit.Room(b, width, height, depth, style, holes, floor)
	local faces = Kit.Faces(b, width, depth)
	for name, length in pairs({ front = width, back = width, left = depth - 2 * WALL, right = depth - 2 * WALL }) do
		wallWithHoles(faces[name], length, height, holes[name], style.wall, style.material)
	end
	b.solid("Floor", 0, 0.1, 0, width - 0.2, 1, depth - 0.2, floor[1], floor[2])
	b.solid("Ceiling", 0, height - 0.5, 0, width - 0.4, 1, depth - 0.4, style.wall:Lerp(C.Dark, 0.25), M.Concrete)
	b.box("Cornice", 0, height - 0.1, 0, width + 1.4, 0.9, depth + 1.4, style.trim, style.trimMaterial)
	b.box("Cornice", 0, height - 0.9, 0, width + 0.7, 0.8, depth + 0.7, style.trim, style.trimMaterial)
	for _, x in ipairs({ -1, 1 }) do
		for _, z in ipairs({ -1, 1 }) do
			b.box("Corner", x * (width / 2 - 0.4), height / 2, z * (depth / 2 - 0.4), 1.4, height - 1, 1.4, style.trim, style.trimMaterial)
		end
	end
	-- The plinth, between the doorways.
	for name, length in pairs({ front = width, back = width, left = depth, right = depth }) do
		local doors, from = {}, -length / 2
		for _, hole in ipairs(holes[name] or {}) do
			if hole[3] == 0 then
				table.insert(doors, hole)
			end
		end
		table.sort(doors, function(one, other)
			return one[1] < other[1]
		end)
		table.insert(doors, { length / 2, 0 })
		for _, door in ipairs(doors) do
			local to = door[1] - door[2] / 2
			if to - from > 0.1 then
				faces[name].box("Plinth", (from + to) / 2, 0.75, 0.1, to - from, 1.5, 0.6, C.ConcreteDark, M.Concrete)
			end
			from = door[1] + door[2] / 2
		end
	end
	return faces
end

------------------------------------------------------------------------------- Furniture

-- A counter along X, whose front faces Z.
function Kit.Counter(b, x, z, length, yaw, color)
	local c = b.within("Counter", x, 0.6, z, turn(yaw))
	c.solid("Counter", 0, 1.6, 0, length, 3.2, 1.8, color or C.Wood, M.WoodPlanks)
	c.box("CounterTop", 0, 3.35, 0.1, length + 0.6, 0.3, 2.6, C.WoodLight, M.Wood)
	c.box("CounterFoot", 0, 0.25, 0.1, length + 0.1, 0.5, 2, C.WoodDark, M.Wood)
	return c
end

local GOODS = { C.Red, C.Olive, C.Mustard, C.Blue, C.Rust, C.Cream, C.Teal }

-- Shelves along X, full of things, against what is behind them.
function Kit.Shelves(b, x, z, length, yaw, colors)
	local c = b.within("Shelves", x, 0.6, z, turn(yaw))
	c.solid("Back", 0, 4.2, -0.8, length, 8.4, 0.4, C.WoodDark, M.WoodPlanks)
	for _, side in ipairs({ -1, 1 }) do
		c.box("Side", side * (length / 2 - 0.15), 4.2, 0, 0.3, 8.4, 2, C.Wood, M.Wood)
	end
	local block = c.solid("Block", 0, 4.2, 0, length, 8.4, 1.6, C.Wood, M.Wood)
	block.Transparency = 1
	block.CastShadow = false
	for level = 0, 3 do
		local y = 0.5 + level * 2.2
		c.box("Board", 0, y, 0.1, length - 0.4, 0.25, 2, shade(C.WoodLight, 0.1), M.Wood)
		local along = -length / 2 + 0.9
		while along < length / 2 - 0.9 do
			local wide, tall = random:NextNumber(0.6, 1.3), random:NextNumber(0.6, 1.5)
			if random:NextNumber() < 0.8 then
				c.box("Goods", along + wide / 2, y + 0.13 + tall / 2, random:NextNumber(-0.1, 0.3), wide, tall, random:NextNumber(0.7, 1.2),
					shade(Kit.Pick(colors or GOODS), 0.12), random:NextNumber() < 0.5 and M.Cardboard or M.SmoothPlastic)
			end
			along += wide + random:NextNumber(0.15, 0.5)
		end
	end
end

function Kit.Rug(b, x, z, width, depth, color, yaw)
	local c = b.within("Rug", x, 0.6, z, turn(yaw))
	c.box("Rug", 0, 0.05, 0, width, 0.1, depth, color, M.Fabric)
	c.box("Rug", 0, 0.08, 0, width - 1.2, 0.1, depth - 1.2, color:Lerp(C.Cream, 0.35), M.Fabric)
	c.box("Rug", 0, 0.11, 0, width - 1.8, 0.1, depth - 1.8, color, M.Fabric)
end

-- Along Z, with the pillow at -Z.
function Kit.Bed(b, x, z, yaw, color, y)
	local c = b.within("Bed", x, y or 0.6, z, turn(yaw))
	c.solid("Frame", 0, 0.9, 0, 3.8, 0.6, 7.6, C.SteelDark, M.Metal)
	c.box("Mattress", 0, 1.5, 0, 3.6, 0.7, 7.4, C.Cream, M.Fabric)
	c.box("Blanket", 0, 1.62, 1.3, 3.8, 0.7, 4.8, color, M.Fabric)
	c.box("Pillow", 0, 2, -2.8, 2.6, 0.5, 1.4, rgb(222, 216, 202), M.Fabric)
	for _, side in ipairs({ -1, 1 }) do
		c.box("Head", 0, side < 0 and 1.9 or 1.3, side * 3.8, 3.8, side < 0 and 2.6 or 1.6, 0.3, C.Steel, M.Metal)
	end
end

function Kit.RoundTable(b, x, z, color)
	local c = b.within("RoundTable", x, 0.6, z, turn(Kit.Random(0, 90)))
	Kit.MakeSolid(c.tube("Top", 0, 2.9, 0, 5, 0.35, color or C.Wood, M.WoodPlanks))
	c.tube("Leg", 0, 1.4, 0, 0.7, 2.8, C.WoodDark, M.Wood)
	c.tube("Foot", 0, 0.15, 0, 2.4, 0.3, C.WoodDark, M.Wood)
	for i = 0, 2 do
		local angle = math.rad(i * 120)
		c.tube("Stool", math.cos(angle) * 3.6, 1.7, math.sin(angle) * 3.6, 1.7, 0.4, C.WoodLight, M.Wood)
		c.tube("StoolLeg", math.cos(angle) * 3.6, 0.8, math.sin(angle) * 3.6, 0.8, 1.6, C.WoodDark, M.Wood)
	end
end

function Kit.Stool(b, x, z)
	local c = b.within("Stool", x, 0.6, z)
	c.tube("Seat", 0, 2.1, 0, 1.7, 0.4, C.Red, M.Fabric)
	c.tube("Leg", 0, 1, 0, 0.5, 2, C.Steel, M.Metal)
	c.tube("Foot", 0, 0.1, 0, 1.4, 0.2, C.Steel, M.Metal)
end

-- Doors of metal side by side, along X.
function Kit.Lockers(b, x, z, count, yaw, color)
	local c = b.within("Lockers", x, 0.6, z, turn(yaw))
	c.solid("Body", 0, 3.6, 0, count * 2, 7.2, 1.8, color, M.Metal)
	for i = 1, count do
		local along = (i - (count + 1) / 2) * 2
		c.box("Door", along, 3.6, 0.92, 1.84, 6.9, 0.1, color:Lerp(C.Cream, 0.12), M.Metal)
		c.box("Slots", along, 6, 0.96, 1.1, 0.9, 0.1, C.Dark, M.SmoothPlastic)
		c.box("Handle", along + 0.6, 3.4, 1, 0.2, 0.7, 0.2, C.SteelDark, M.Metal)
	end
end

-- A shape over a door, instead of a name: made of squares. rows: strings, with a letter of `colors`
-- in each square. On a wall; x, y: its middle.
function Kit.Emblem(b, x, y, size, rows, colors)
	local c = b.within("Emblem", x, y, 0.6)
	local columns = #rows[1]
	c.box("Board", 0, 0, 0, (columns + 1.6) * size, (#rows + 1.6) * size, 0.4, C.WoodDark, M.WoodPlanks)
	for r, row in ipairs(rows) do
		local column = 1
		while column <= columns do
			local letter = row:sub(column, column)
			local last = column
			while last < columns and row:sub(last + 1, last + 1) == letter do
				last += 1
			end
			if colors[letter] then
				local tile = c.box("Tile", ((column + last) / 2 - (columns + 1) / 2) * size, ((#rows + 1) / 2 - r) * size, 0.3, (last - column + 1) * size, size, 0.4, colors[letter], M.SmoothPlastic)
				Kit.NightLight(tile, colors[letter])
			end
			column = last + 1
		end
	end
	return c
end

-- On a wall: b is a brush of Kit.Faces. x, y: its middle.
-- style: "lit" (at night), "boarded" or "dark".
function Kit.Window(b, x, y, width, height, style, trim)
	trim = trim or C.WoodDark
	local glass = b.box("Glass", x, y, 0.02, width, height, 0.14, C.Dark, M.SmoothPlastic)
	for _, side in ipairs({ -1, 1 }) do
		b.box("Frame", x + side * (width / 2 + 0.2), y, 0.2, 0.45, height + 0.8, 0.5, trim, M.Wood)
	end
	b.box("Frame", x, y + height / 2 + 0.25, 0.25, width + 1.1, 0.5, 0.6, trim, M.Wood)
	b.box("Sill", x, y - height / 2 - 0.2, 0.4, width + 1.4, 0.4, 1, trim, M.Wood)
	if style == "boarded" then
		for i = -1, 1 do
			b.box("Board", x + random:NextNumber(-0.2, 0.2), y + i * height * 0.31, 0.5, width + 0.8, height * 0.19, 0.2,
				shade(C.WoodLight, 0.18), M.Wood, turn(0, 0, random:NextNumber(-10, 10)))
		end
	else
		b.box("Bar", x, y, 0.14, 0.24, height, 0.24, trim, M.Wood)
		b.box("Bar", x, y + height * 0.14, 0.14, width, 0.24, 0.24, trim, M.Wood)
		if style == "lit" then
			Kit.NightLight(glass, rgb(224, 112, 44))
		end
	end
	return glass
end

-- On a wall. x: its middle.
function Kit.Door(b, x, width, height, color, material)
	for _, side in ipairs({ -1, 1 }) do
		b.box("Frame", x + side * (width / 2 + 0.3), height / 2, 0.25, 0.6, height, 0.6, C.WoodDark, M.Wood)
	end
	b.box("Frame", x, height + 0.3, 0.25, width + 1.6, 0.6, 0.7, C.WoodDark, M.Wood)
	b.box("Door", x, height / 2, 0.08, width, height, 0.3, color, material or M.WoodPlanks)
	b.box("Handle", x + width * 0.34, height * 0.44, 0.34, 0.25, 0.8, 0.3, C.Bronze, M.Metal)
	b.box("Step", x, 0.2, 1, width + 2, 0.4, 2, C.ConcreteDark, M.Concrete)
end

-- A cloth awning in stripes, hanging from a wall. x, y: the middle of where it hangs from.
function Kit.Awning(b, x, y, width, depth, colorA, colorB)
	local count = math.max(3, math.round(width / 2.6))
	local stripe = width / count
	local drop = depth * 0.36
	local slope = math.deg(math.atan2(drop, depth))
	local length = math.sqrt(depth * depth + drop * drop)
	for i = 1, count do
		local along = x + (i - (count + 1) / 2) * stripe
		local color = shade(i % 2 == 1 and colorA or colorB, 0.04)
		b.box("Awning", along, y - drop / 2, depth / 2, stripe, 0.18, length, color, M.Fabric, turn(0, slope))
		b.box("Awning", along, y - drop - 0.5, depth - 0.05, stripe - 0.12, random:NextNumber(0.8, 1.2), 0.14, color, M.Fabric)
	end
	for _, side in ipairs({ -1, 1 }) do
		local edge = x + side * (width / 2 - 0.3)
		b.bar("AwningArm", v3(edge, y - drop - 2.4, 0), v3(edge, y - drop - 0.1, depth - 0.3), 0.25, C.SteelDark, M.Metal)
	end
end

-- Where the plaster came off and the bricks show. On a wall; x, y: its middle.
function Kit.BareBricks(b, x, y, width, height)
	b.box("Bricks", x, y, 0, width, height, 0.14, shade(C.Brick, 0.06), M.Brick)
	for _ = 1, 3 do
		local side, w, h = Kit.Pick({ -1, 1 }), width * random:NextNumber(0.3, 0.5), height * random:NextNumber(0.3, 0.5)
		b.box("Bricks", x + side * width * 0.5, y + random:NextNumber(-0.3, 0.3) * height, 0, w, h, 0.12, shade(C.Brick, 0.06), M.Brick)
	end
	b.box("Bricks", x + width * random:NextNumber(-0.2, 0.2), y + height * 0.55, 0, width * 0.5, height * 0.3, 0.12, shade(C.Brick, 0.06), M.Brick)
end

-- Climbing plants. On a wall; x: its middle, y: its top.
function Kit.Ivy(b, x, y, width, height)
	local count = math.clamp(math.round(width * height / 7), 6, 11)
	for i = 1, count do
		local down = (i - 1) / (count - 1)
		local size = random:NextNumber(1.5, 2.6)
		local reach = math.max(0, width - size) / 2 * (1 - 0.6 * down)
		b.box("Ivy", x + random:NextNumber(-reach, reach), y - size / 2 - down * (height - size), 0.1, size, size * random:NextNumber(0.8, 1.2), random:NextNumber(0.5, 1.1),
			shade(C.Leaf, 0.18), M.Grass, turn(random:NextNumber(-14, 14), random:NextNumber(-14, 14), random:NextNumber(0, 90)))
	end
end

function Kit.Pipe(b, x, low, high, diameter)
	b.tube("Pipe", x, (low + high) / 2, 0.45, diameter or 0.6, high - low, C.RustDark, M.CorrodedMetal)
	for _, share in ipairs({ 0.2, 0.8 }) do
		b.box("PipeClamp", x, low + (high - low) * share, 0.3, (diameter or 0.6) + 0.4, 0.3, 0.8, C.SteelDark, M.Metal)
	end
end

-- The box of an air conditioner, on a wall.
function Kit.AirConditioner(b, x, y)
	b.box("AirConditioner", x, y, 0.9, 3, 2.1, 1.8, rgb(150, 146, 136), M.Metal)
	b.tube("Fan", x - 0.4, y, 1.82, 1.6, 0.1, C.SteelDark, M.Metal, turn(0, 90))
	b.box("Stain", x, y - 2.6, 0.02, 1.8, 3, 0.1, C.RustDark, M.Plaster)
end

-- A lantern on a wall.
function Kit.WallLamp(b, x, y, range)
	b.bar("LampArm", v3(x, y + 0.9, 0), v3(x, y + 0.9, 1.3), 0.2, C.SteelDark, M.Metal)
	b.box("LampCap", x, y + 0.55, 1.3, 1, 0.25, 1, C.SteelDark, M.Metal)
	Kit.NightLight(b.box("Lamp", x, y, 1.3, 0.7, 0.9, 0.7, rgb(214, 196, 160), M.SmoothPlastic), C.Glow, range or 18, 1)
end

-- Jagged pieces of wall, side by side along X from x, on top of y: heights, one for each width.
function Kit.BrokenWall(b, x, y, z, thickness, pieces, color, material)
	for _, piece in ipairs(pieces) do
		local width, height = piece[1], piece[2]
		if height > 0 then
			b.solid("Walls", x + width / 2, y + height / 2, z, width, height, thickness, color, material)
			b.box("Bricks", x + width / 2, y + height + 0.2, z, width * random:NextNumber(0.5, 0.9), random:NextNumber(0.5, 1.1), thickness * 0.8,
				shade(C.Brick, 0.08), M.Brick, turn(0, 0, random:NextNumber(-3, 3)))
		end
		x += width
	end
end

function Kit.Rubble(b, x, z, radius, count, color)
	for _ = 1, count do
		local angle, distance = random:NextNumber(0, 2 * math.pi), radius * math.sqrt(random:NextNumber())
		local size = random:NextNumber(0.6, 2.2) * (1 - 0.4 * distance / radius)
		b.box("Rubble", x + math.cos(angle) * distance, size * 0.25, z + math.sin(angle) * distance,
			size, size * random:NextNumber(0.5, 0.9), size * random:NextNumber(0.7, 1.3),
			shade(color or C.Stone, 0.12), M.Concrete, turn(random:NextNumber(0, 360), random:NextNumber(-25, 25), random:NextNumber(-25, 25)))
	end
end

-- A metal sheet with ribs. x, y, z: its middle.
function Kit.Sheet(b, x, y, z, width, height, color, turned)
	local s = b.turned(x, y, z, turned)
	s.solid("Sheet", 0, 0, 0, width, height, 0.25, color, M.CorrodedMetal)
	local ribs = math.max(2, math.round(width / 1.8))
	for i = 1, ribs do
		s.box("Rib", (i - (ribs + 1) / 2) * width / ribs, 0, 0, 0.5, height, 0.55, color, M.CorrodedMetal)
	end
end

-- A wooden stair that goes up towards -Z. y, z: of its foot.
function Kit.Stair(b, x, y, z, width, height, length, color)
	local steps = math.round(height / 1)
	for i = 1, steps do
		b.box("Step", x, y + i / steps * height - 0.2, z - (i - 0.5) / steps * length, width, 0.4, length / steps + 0.3, shade(color, 0.12), M.WoodPlanks)
	end
	for _, side in ipairs({ -1, 1 }) do
		local edge = x + side * (width / 2 + 0.2)
		b.bar("Stringer", v3(edge, y - 0.4, z), v3(edge, y + height - 0.6, z - length), 0.8, C.WoodDark, M.Wood)
	end
	b.ramp(x, y + height / 2, z - length / 2, width, height, length, turn(180))
end

-- What players can climb.
function Kit.Ladder(b, x, z, height)
	local ladder = Instance.new("TrussPart")
	ladder.Name = "Ladder"
	ladder.Anchored = true
	ladder.Style = Enum.Style.NoSupports
	ladder.Size = v3(2, math.ceil(height / 2) * 2, 2)
	ladder.CFrame = b.at(x, ladder.Size.Y / 2, z)
	ladder.Color = C.WoodDark
	ladder.Material = M.Wood
	ladder.Parent = b.model
end

-- Cloth that hangs on a wall. x: its middle, y: its top.
function Kit.Banner(b, x, y, width, height, color)
	b.box("Rod", x, y, 0.55, width + 0.8, 0.3, 0.3, C.SteelDark, M.Metal)
	b.box("Banner", x, y - height / 2, 0.5, width, height, 0.12, color, M.Fabric)
	b.box("Stripe", x, y - height * 0.16, 0.52, width + 0.02, height * 0.05, 0.14, color:Lerp(C.Cream, 0.6), M.Fabric)
	b.box("Emblem", x, y - height * 0.45, 0.52, width * 0.42, width * 0.42, 0.14, color:Lerp(C.Cream, 0.6), M.Fabric, turn(0, 0, 45))
	for i = -1, 1 do
		local long = random:NextNumber(0.6, 2.2)
		b.box("Banner", x + i * width / 3, y - height - long / 2, 0.5, width / 3 - 0.12, long, 0.12, color, M.Fabric)
	end
end

------------------------------------------------------------------------------- Things

function Kit.Crate(b, x, y, z, size, yaw, color)
	local c = b.within("Crate", x, y, z, turn(yaw))
	c.solid("Box", 0, size / 2, 0, size, size, size, shade(color or C.WoodLight, 0.12), M.WoodPlanks)
	for _, height in ipairs({ 0.22, size - 0.22 }) do
		c.box("Band", 0, height, 0, size + 0.2, 0.44, size + 0.2, C.Wood, M.Wood)
	end
	c.box("Brace", 0, size / 2, 0, size * 1.1, 0.4, size + 0.14, C.Wood, M.Wood, turn(0, 0, 42))
end

function Kit.Barrel(b, x, y, z, color, turned)
	local c = b.within("Barrel", x, y, z, turned)
	makeSolid(c.tube("Drum", 0, 1.8, 0, 2.5, 3.6, color, M.CorrodedMetal))
	for _, height in ipairs({ 0.14, 1.25, 2.35, 3.5 }) do
		c.tube("Ring", 0, height, 0, 2.66, 0.18, color, M.CorrodedMetal)
	end
	c.tube("Lid", 0, 3.58, 0, 2.2, 0.1, C.SteelDark, M.Metal)
end

function Kit.Tires(b, x, z, count)
	local c = b.within("Tires", x, 0, z)
	for i = 1, count do
		local px, pz = random:NextNumber(-0.15, 0.15), random:NextNumber(-0.15, 0.15)
		makeSolid(c.tube("Tire", px, (i - 0.5) * 0.95, pz, 3.1, 0.92, shade(C.Rubber, 0.15), M.Rubber))
		if i == count then
			c.tube("Hole", px, i * 0.95 - 0.02, pz, 1.6, 0.06, Color3.new(0.04, 0.04, 0.04), M.SmoothPlastic)
		end
	end
end

function Kit.Pallet(b, x, y, z, turned)
	local c = b.within("Pallet", x, y, z, turned)
	for i = -1, 1 do
		c.box("Runner", i * 1.9, 0.2, 0, 0.5, 0.4, 4.4, C.Wood, M.Wood)
	end
	for i = -2, 2 do
		c.box("Slat", 0, 0.5, i * 0.95, 4.4, 0.2, 0.75, shade(C.WoodLight, 0.15), M.Wood)
	end
end

-- A wall of them along X.
function Kit.Sandbags(b, x, z, length, rows, yaw, y)
	local c = b.within("Sandbags", x, y or 0, z, turn(yaw))
	for row = 1, rows do
		local count = math.floor(length / 2.3) - (row - 1) % 2
		for i = 1, count do
			c.box("Bag", (i - (count + 1) / 2) * 2.3, (row - 0.5) * 0.8, random:NextNumber(-0.1, 0.1), 2.35, 0.85, 1.4,
				shade(C.Sandbag, 0.1), M.Fabric, turn(random:NextNumber(-6, 6), 0, random:NextNumber(-3, 3)))
		end
	end
	local wall = c.solid("Block", 0, rows * 0.4, 0, length, rows * 0.8, 1.2, C.Sandbag, M.Fabric)
	wall.Transparency = 1
	wall.CastShadow = false
end

function Kit.Bench(b, x, z, yaw, y)
	local c = b.within("Bench", x, y or 0, z, turn(yaw))
	c.solid("Seat", 0, 1.7, 0, 7, 0.4, 1.8, shade(C.WoodLight, 0.1), M.WoodPlanks)
	for _, side in ipairs({ -1, 1 }) do
		c.box("Leg", side * 2.6, 0.8, 0, 0.8, 1.6, 1.5, C.ConcreteDark, M.Concrete)
	end
end

function Kit.Table(b, x, z, yaw, y)
	local c = b.within("Table", x, y or 0, z, turn(yaw))
	c.solid("Top", 0, 3, 0, 7, 0.4, 3.4, shade(C.Wood, 0.1), M.WoodPlanks)
	for _, side in ipairs({ -1, 1 }) do
		c.box("Leg", side * 2.6, 1.5, 0, 0.5, 2.8, 2.6, C.WoodDark, M.Wood)
		c.solid("Seat", 0, 1.7, side * 3, 7, 0.35, 1.2, shade(C.Wood, 0.1), M.WoodPlanks)
		c.box("SeatLeg", 0, 0.8, side * 3, 5, 1.5, 0.4, C.WoodDark, M.Wood)
	end
end

-- A street lamp; its arm goes towards Z.
function Kit.LampPost(b, x, z, yaw, y)
	local c = b.within("LampPost", x, y or 0, z, turn(yaw))
	c.solid("Base", 0, 0.6, 0, 1.8, 1.2, 1.8, C.ConcreteDark, M.Concrete)
	c.tube("Pole", 0, 7, 0, 0.5, 13, C.Iron, M.Metal)
	c.bar("Arm", v3(0, 13.2, -0.3), v3(0, 13.6, 2.8), 0.35, C.Iron, M.Metal)
	c.bar("Arm", v3(0, 11.6, 0), v3(0, 13.4, 1.6), 0.22, C.Iron, M.Metal)
	c.box("Head", 0, 13.5, 3, 1.3, 0.5, 2.2, C.SteelDark, M.Metal)
	Kit.NightLight(c.box("Bulb", 0, 13.2, 3, 0.9, 0.2, 1.7, rgb(214, 196, 160), M.SmoothPlastic), C.Glow, 30, 1.3)
end

-- Fire, always lit. It is small: it costs little even on a phone.
function Kit.Fire(part, size)
	local fire = Instance.new("ParticleEmitter")
	fire.Name = "Fire"
	fire.Texture = "rbxasset://textures/particles/fire_main.dds"
	fire.Color = ColorSequence.new(rgb(255, 190, 90), rgb(220, 70, 20))
	fire.LightEmission = 0.9
	fire.LightInfluence = 0
	fire.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.1 * size), NumberSequenceKeypoint.new(1, 0.2 * size) })
	fire.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(0.6, 0.6), NumberSequenceKeypoint.new(1, 1) })
	fire.Lifetime = NumberRange.new(0.5, 0.9)
	fire.Rate = 14
	fire.Speed = NumberRange.new(1.6 * size, 2.6 * size)
	fire.SpreadAngle = Vector2.new(12, 12)
	fire.Rotation = NumberRange.new(0, 360)
	fire.EmissionDirection = Enum.NormalId.Top
	fire.Parent = part
end

function Kit.Smoke(part, size)
	local smoke = Instance.new("ParticleEmitter")
	smoke.Name = "Smoke"
	smoke.Texture = "rbxasset://textures/particles/smoke_main.dds"
	smoke.Color = ColorSequence.new(rgb(96, 90, 84))
	smoke.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1 * size), NumberSequenceKeypoint.new(1, 4.5 * size) })
	smoke.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.15, 0.6), NumberSequenceKeypoint.new(1, 1) })
	smoke.Lifetime = NumberRange.new(4, 6)
	smoke.Rate = 4
	smoke.Speed = NumberRange.new(3, 4.5)
	smoke.SpreadAngle = Vector2.new(8, 8)
	smoke.Acceleration = v3(0.7, 0, 0.3)
	smoke.Rotation = NumberRange.new(0, 360)
	smoke.RotSpeed = NumberRange.new(-15, 15)
	smoke.EmissionDirection = Enum.NormalId.Top
	smoke.Parent = part
end

-- Dust that floats in the light, as in the menu. x, y, z: the middle of where it is.
function Kit.Dust(b, x, y, z, sizeX, sizeY, sizeZ)
	local air = b.box("DustMotes", x, y, z, sizeX, sizeY, sizeZ, C.Cream, M.SmoothPlastic)
	air.Transparency = 1
	air.CastShadow = false
	local motes = Instance.new("ParticleEmitter")
	motes.Name = "Motes"
	motes.Shape = Enum.ParticleEmitterShape.Box
	motes.Color = ColorSequence.new(rgb(255, 226, 180))
	motes.LightEmission = 0.8
	motes.LightInfluence = 0.2
	motes.Size = NumberSequence.new(0.07)
	motes.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, 0.45),
		NumberSequenceKeypoint.new(0.7, 0.45), NumberSequenceKeypoint.new(1, 1),
	})
	motes.Lifetime = NumberRange.new(5, 9)
	motes.Rate = 40
	motes.Speed = NumberRange.new(0.2, 0.9)
	motes.SpreadAngle = Vector2.new(180, 180)
	motes.Acceleration = v3(0.12, 0.03, 0)
	motes.Parent = air
end

-- A drum with a fire in it.
function Kit.FireDrum(b, x, z)
	Kit.Barrel(b, x, 0, z, C.RustDark)
	local embers = b.box("Embers", x, 3.5, z, 1.4, 0.3, 1.4, rgb(255, 120, 40), M.Neon)
	embers.CastShadow = false
	Kit.Fire(embers, 1)
	local light = Instance.new("PointLight")
	light.Color = rgb(255, 150, 70)
	light.Range, light.Brightness = 16, 1.2
	light.Parent = embers
end

-- A market stall. Its counter faces Z.
function Kit.Stall(b, x, z, yaw, colorA, colorB)
	local c = b.within("Stall", x, 0, z, turn(yaw))
	for _, side in ipairs({ -1, 1 }) do
		c.solid("Post", side * 6, 4.1, 3, 0.5, 8.2, 0.5, C.WoodDark, M.Wood)
		c.solid("Post", side * 6, 5.1, -3.4, 0.5, 10.2, 0.5, C.WoodDark, M.Wood)
	end
	c.solid("Counter", 0, 1.6, 2.2, 11.4, 3.2, 1.8, shade(C.Wood, 0.1), M.WoodPlanks)
	c.box("CounterTop", 0, 3.35, 2.3, 12.2, 0.3, 2.6, shade(C.WoodLight, 0.1), M.Wood)
	c.solid("Shelf", 0, 2.4, -3, 10.6, 4.8, 1.6, shade(C.Wood, 0.1), M.WoodPlanks)
	for _, height in ipairs({ 2.4, 4.9 }) do
		c.box("Board", 0, height, -2.6, 11, 0.25, 2.6, shade(C.WoodLight, 0.1), M.Wood)
	end
	local count = 5
	for i = 1, count do
		local color = shade(i % 2 == 1 and colorA or colorB, 0.05)
		local along = (i - 3) * 2.7
		c.box("Awning", along, 9.2, 0.3, 2.7, 0.18, 9.8, color, M.Fabric, turn(0, 13))
		c.box("Awning", along, 7.6, 5.05, 2.55, random:NextNumber(0.9, 1.3), 0.14, color, M.Fabric)
	end
	-- What it sells.
	local goods = { C.Red, C.Olive, C.Mustard, C.Blue, C.Rust, C.Cream }
	for i = 1, 5 do
		local size = random:NextNumber(0.6, 1.1)
		c.box("Goods", -4.4 + (i - 1) * 2.2 + random:NextNumber(-0.4, 0.4), 3.5 + size / 2, 2.2 + random:NextNumber(-0.3, 0.3), size, size, size,
			shade(Kit.Pick(goods), 0.1), M.SmoothPlastic, turn(random:NextNumber(0, 90)))
	end
	for i = 1, 4 do
		local size = random:NextNumber(0.9, 1.4)
		c.box("Goods", -3.6 + (i - 1) * 2.4, 5 + size / 2, -2.6, size, size, size, shade(Kit.Pick(goods), 0.1), M.Cardboard, turn(random:NextNumber(-20, 20)))
	end
	Kit.Crate(c, 8, 0, 2, 2.6, random:NextNumber(0, 40))
	Kit.NightLight(c.box("Lantern", 0, 7.4, 2.6, 0.6, 0.8, 0.6, rgb(214, 196, 160), M.SmoothPlastic), C.Glow)
end

-- A shipping container along X, with its doors at the right end.
function Kit.Container(b, color)
	b.solid("Walls", 0, 4.5, 0, 19.4, 8.2, 7.6, color, M.CorrodedMetal)
	for i = -4, 4 do
		b.box("Rib", i * 2, 4.5, 0, 0.8, 7.8, 7.95, color, M.CorrodedMetal)
	end
	for _, height in ipairs({ 0.6, 8.5 }) do
		b.box("Rail", 0, height, 0, 20, 0.7, 8.2, color:Lerp(C.SteelDark, 0.4), M.CorrodedMetal)
	end
	for _, side in ipairs({ -1, 1 }) do
		b.box("Post", side * 9.75, 4.5, 0, 0.6, 8.4, 8.2, color:Lerp(C.SteelDark, 0.4), M.CorrodedMetal)
		b.tube("Lock", 10.1, 4.5, side * 1, 0.25, 7.4, C.Steel, M.Metal)
		b.tube("Lock", 10.1, 4.5, side * 2.8, 0.25, 7.4, C.Steel, M.Metal)
	end
end

local LYING = turn(0, 90) -- A tube across Z.

-- A wrecked pick-up along X, with its front at the right.
function Kit.Pickup(b, color)
	local rusty = color:Lerp(C.Rust, 0.45)
	b.solid("Body", 0, 2.8, 0, 17, 1.8, 6.6, color, M.CorrodedMetal)
	b.solid("Hood", 6, 4.2, 0, 4.8, 1.1, 6.2, rusty, M.CorrodedMetal)
	b.solid("Cabin", 0.8, 4.6, 0, 5.4, 1.9, 6.4, color, M.CorrodedMetal)
	b.box("Glass", 0.6, 6.4, 0, 4.6, 1.8, 5.7, C.Dark, M.SmoothPlastic)
	b.wedge("Windscreen", 3.5, 6.4, 0, 5.7, 1.8, 1.3, C.Dark, M.SmoothPlastic, turn(-90))
	b.solid("Roof", 0.5, 7.5, 0, 4.6, 0.5, 6.1, rusty, M.CorrodedMetal)
	for _, x in ipairs({ -1.7, 0.6, 2.7 }) do
		b.box("Pillar", x, 6.4, 0, 0.4, 1.8, 5.95, color, M.CorrodedMetal)
	end
	for _, side in ipairs({ -1, 1 }) do
		b.solid("Bed", -5.3, 4.4, side * 3.1, 6.4, 1.5, 0.4, color, M.CorrodedMetal)
		b.box("Light", 8.5, 3.6, side * 2.5, 0.3, 0.8, 1, C.Cream, M.SmoothPlastic)
		for _, x in ipairs({ -5.2, 5.4 }) do
			b.box("Arch", x, 2.5, side * 3.2, 3.8, 2.2, 0.3, C.Dark, M.SmoothPlastic)
			b.tube("Wheel", x, 1.5, side * 3, 3, 1.3, C.Rubber, M.Rubber, LYING)
			b.tube("Hub", x, 1.5, side * 3.1, 1.4, 1.2, C.Steel, M.CorrodedMetal, LYING)
		end
	end
	b.box("Bed", -8.3, 4.4, 0, 0.4, 1.5, 6.4, rusty, M.CorrodedMetal)
	b.box("Grille", 8.45, 3.4, 0, 0.3, 1.1, 3.8, C.SteelDark, M.Metal)
	for _, x in ipairs({ -8.7, 8.8 }) do
		b.box("Bumper", x, 2.1, 0, 0.6, 0.8, 6.8, C.Steel, M.CorrodedMetal)
	end
end

-- A saloon car along X, with its front at the right, on the ground: somebody took the wheels.
function Kit.Car(b, color)
	local rusty = color:Lerp(C.Rust, 0.5)
	b.solid("Body", 0, 1.7, 0, 15, 1.9, 6.2, color, M.CorrodedMetal)
	b.box("Hood", 5.1, 2.8, 0, 4.4, 0.4, 5.8, rusty, M.CorrodedMetal)
	b.box("Trunk", -5.6, 2.8, 0, 3.4, 0.4, 5.8, color, M.CorrodedMetal)
	b.solid("Glass", -0.5, 3.6, 0, 5.2, 1.9, 5.3, C.Dark, M.SmoothPlastic)
	b.wedge("Windscreen", 2.9, 3.6, 0, 5.3, 1.9, 1.6, C.Dark, M.SmoothPlastic, turn(-90))
	b.wedge("Windscreen", -3.8, 3.6, 0, 5.3, 1.9, 1.4, C.Dark, M.SmoothPlastic, turn(90))
	b.solid("Roof", -0.5, 4.7, 0, 5.2, 0.4, 5.5, rusty, M.CorrodedMetal)
	for _, x in ipairs({ -2.9, -0.3, 1.9 }) do
		b.box("Pillar", x, 3.6, 0, 0.35, 1.9, 5.45, color, M.CorrodedMetal)
	end
	for _, side in ipairs({ -1, 1 }) do
		b.box("Light", 7.5, 2.1, side * 2.3, 0.3, 0.6, 1, C.Cream, M.SmoothPlastic)
		for _, x in ipairs({ -4.6, 4.6 }) do
			b.box("Arch", x, 1.4, side * 3, 3.2, 1.6, 0.3, C.Dark, M.SmoothPlastic)
		end
	end
	for _, x in ipairs({ -7.6, 7.7 }) do
		b.box("Bumper", x, 1.4, 0, 0.6, 0.7, 6.4, C.Steel, M.CorrodedMetal)
	end
end

-- A school bus along X, with its front at the right, turned into a piece of the wall.
function Kit.Bus(b, color)
	local rusty = color:Lerp(C.Rust, 0.4)
	b.solid("Body", 0, 4, 0, 34, 4.2, 8.4, color, M.CorrodedMetal)
	b.solid("Windows", -0.4, 7.1, 0, 32.6, 2.2, 7.9, C.Dark, M.SmoothPlastic)
	for i = 0, 8 do
		b.box("Pillar", -16 + i * 3.9, 7.1, 0, 0.7, 2.2, 8.25, color, M.CorrodedMetal)
	end
	b.solid("Roof", -0.4, 8.9, 0, 33.2, 1.5, 8.2, rusty, M.CorrodedMetal)
	b.box("Roof", -0.4, 9.9, 0, 32, 0.6, 6.8, rusty, M.CorrodedMetal)
	b.solid("Hood", 19, 3.9, 0, 4.8, 3.6, 7, rusty, M.CorrodedMetal)
	b.box("Windscreen", 16.1, 7.2, 0, 0.6, 2.4, 7, C.Dark, M.SmoothPlastic)
	for _, height in ipairs({ 3, 5.2 }) do
		b.box("Stripe", 0, height, 0, 34.1, 0.4, 8.52, C.Dark, M.SmoothPlastic)
	end
	for _, x in ipairs({ -10.5, 12 }) do
		b.box("Arch", x, 2.8, 0, 4.6, 2.4, 8.5, C.Dark, M.SmoothPlastic)
		b.tube("Wheel", x, 1.6, 0, 3.4, 8.7, C.Rubber, M.Rubber, LYING)
		b.tube("Hub", x, 1.6, 0, 1.6, 8.85, C.Steel, M.CorrodedMetal, LYING)
	end
	b.box("Bumper", 21.6, 2.4, 0, 0.6, 0.9, 7.6, C.SteelDark, M.CorrodedMetal)
	b.box("Grille", 21.45, 4.1, 0, 0.2, 1.8, 3.6, C.SteelDark, M.Metal)
	for _, side in ipairs({ -1, 1 }) do
		b.box("Light", 21.4, 4.4, side * 2.6, 0.3, 1, 1, C.Cream, M.SmoothPlastic)
		for i, x in ipairs({ -12, -3.5, 6 }) do
			b.box("Armor", x, 7 + i * 0.1, side * 4.2, 6.4, 2.9, 0.25, shade(C.RustDark, 0.15), M.CorrodedMetal, turn(0, 0, random:NextNumber(-3, 3)))
		end
	end
end

-- A wooden watchtower like those of the menu, facing Z.
function Kit.Watchtower(b, height, canopy)
	local wood, planks = M.Wood, M.WoodPlanks
	local r = 5.2
	local corners = { v3(-r, 0, -r), v3(r, 0, -r), v3(r, 0, r), v3(-r, 0, r) }
	local up = Vector3.yAxis
	for i, corner in ipairs(corners) do
		local nextCorner = corners[i % 4 + 1]
		makeSolid(b.bar("Leg", corner * 1.12, corner + up * height, 1.1, C.WoodDark, wood))
		b.bar("RoofPost", corner + up * height, corner + up * (height + 9.5), 0.8, C.WoodDark, wood)
		local mid = height / 2
		for _, span in ipairs({ { 1, mid }, { mid, height - 0.5 } }) do
			b.bar("Brace", corner + up * span[1], nextCorner + up * span[2], 0.55, C.Wood, wood)
			b.bar("Brace", nextCorner + up * span[1], corner + up * span[2], 0.55, C.Wood, wood)
		end
		b.bar("Beam", corner + up * mid, nextCorner + up * mid, 0.7, C.Wood, wood)
		local from, to = corner * 1.45, nextCorner * 1.45
		for _, h in ipairs({ 1.5, 3.2 }) do
			b.bar("Rail", from + up * (height + h), to + up * (height + h), 0.35, C.Wood, wood)
		end
		for step = 0, 3 do
			local p = from:Lerp(to, step / 4)
			b.bar("RailPost", p + up * height, p + up * (height + 3.3), 0.4, C.Wood, wood)
		end
	end
	b.solid("Deck", 0, height, 0, r * 3, 0.8, r * 3, C.Wood, planks)
	b.box("Eave", 0, height + 9.4, 0, r * 2 + 5, 0.5, r * 2 + 5, C.WoodDark, planks)
	b.pyramid("Roof", 0, height + 9.6, 0, r * 2 + 6, 3.6, canopy or C.RoofGreen, M.Slate)
	Kit.Ladder(b, 0, r * 1.5 + 1.2, height + 3.5)
end

-- A cable that sags, along which there may be light bulbs. The points are of the brush.
function Kit.Cable(b, from, to, sag, segments, bulbs)
	local function point(t)
		return from:Lerp(to, t) - Vector3.yAxis * (4 * sag * t * (1 - t))
	end
	for i = 1, segments do
		b.bar("Cable", point((i - 1) / segments), point(i / segments), 0.14, C.Dark, M.SmoothPlastic)
	end
	for i = 1, bulbs or 0 do
		local p = point((i - 0.5) / bulbs)
		Kit.NightLight(b.ball("Bulb", p.X, p.Y - 0.4, p.Z, 0.7, rgb(206, 186, 150), M.SmoothPlastic), C.Glow)
	end
end

-- Planks of different lengths side by side along X, with the rails behind.
function Kit.PlankPanel(b, x, z, width, height, yaw)
	local c = b.within("Planks", x, 0, z, turn(yaw))
	local count = math.round(width / 1.5)
	for i = 1, count do
		local tall = height * random:NextNumber(0.86, 1.08)
		c.box("Plank", (i - (count + 1) / 2) * width / count, tall / 2, random:NextNumber(-0.08, 0.08), width / count - 0.08, tall, 0.5,
			shade(C.Wood, 0.2), M.Wood, turn(0, 0, random:NextNumber(-1.5, 1.5)))
	end
	for _, share in ipairs({ 0.25, 0.75 }) do
		c.box("Rail", 0, height * share, 0.5, width, 0.8, 0.5, C.WoodDark, M.Wood)
	end
	local wall = c.solid("Block", 0, height / 2, 0, width, height, 0.8, C.Wood, M.Wood)
	wall.Transparency = 1
	wall.CastShadow = false
end

-- A tall concrete barrier along X.
function Kit.ConcreteWall(b, x, z, width, height, yaw)
	local c = b.within("ConcreteWall", x, 0, z, turn(yaw))
	local color = shade(C.Concrete, 0.07)
	c.solid("Slab", 0, height / 2, 0, width - 0.2, height, 1.3, color, M.Concrete)
	c.solid("Foot", 0, 0.6, 0, width - 0.2, 1.2, 4.4, color, M.Concrete)
	for _, side in ipairs({ -1, 1 }) do
		c.wedge("Chamfer", 0, 2, side * 1.2, width - 0.2, 1.6, 1.3, color, M.Concrete, turn(side == 1 and 180 or 0))
	end
end

-- A wall of metal sheets along X, on wooden posts.
function Kit.SheetWall(b, x, z, width, height, yaw, color)
	local c = b.within("SheetWall", x, 0, z, turn(yaw))
	local half = width / 2
	Kit.Sheet(c, -half / 2, height * 0.48, 0, half + 0.3, height * random:NextNumber(0.92, 1.04), shade(color, 0.12), turn(0, 0, random:NextNumber(-1.2, 1.2)))
	Kit.Sheet(c, half / 2, height * 0.48, 0.15, half + 0.3, height * random:NextNumber(0.86, 1.02), shade(color, 0.16), turn(0, 0, random:NextNumber(-1.2, 1.2)))
	for _, side in ipairs({ -1, 0, 1 }) do
		c.box("Post", side * (half - 0.4), height * 0.53, 0.6, 0.8, height * 1.06, 0.8, C.WoodDark, M.Wood)
	end
	c.box("Rail", 0, height * 0.72, 0.6, width, 0.7, 0.5, C.Wood, M.Wood)
	c.bar("Prop", v3(half * 0.5, 0, 5), v3(half * 0.5, height * 0.7, 0.8), 0.7, C.Wood, M.Wood)
end

------------------------------------------------------------------------------- Plants

-- Canopy of the trees of the menu: centre, size, then pitch, yaw and roll in degrees.
local OAK_LEAVES = {
	{ v3(0.3, 23.6, 4.5), v3(15, 8, 11), 4, -4, 0 },
	{ v3(-11.5, 19.6, 1), v3(11, 8.5, 14), 0, 8, 20 },
	{ v3(-9, 24.6, -2), v3(9, 5, 10), 0, -6, 20 },
	{ v3(-3.6, 28.2, -1), v3(12, 6, 12), 4, 5, 16 },
	{ v3(5, 29, -1.5), v3(13, 5.6, 13), 8, -8, -3 },
	{ v3(11.5, 22.2, 0.5), v3(12, 10, 14), 0, -10, -10 },
	{ v3(11, 27, -2), v3(7, 4.5, 8), 0, 6, -4 },
	{ v3(-1, 18.8, -1), v3(21, 4.6, 14), -4, 0, 2 },
	{ v3(0, 23.5, -6), v3(21, 9, 10), 0, 4, 3 },
}
local PINE_TIERS = {
	{ 0.15, 0.6, 0.32, 0 }, { 0.32, 0.5, 0.3, 33 }, { 0.49, 0.39, 0.28, 12 }, { 0.66, 0.27, 0.34, 40 },
}

local templates

-- One object instead of many, that copies share.
local function join(model, name, fidelity)
	local parts = model:GetChildren()
	local first = table.remove(parts, 1)
	local joined = GeometryService:UnionAsync(first, parts, {
		CollisionFidelity = Enum.CollisionFidelity.Box,
		RenderFidelity = fidelity or Enum.RenderFidelity.Automatic,
		SplitApart = false,
	})[1]
	joined.Name = name
	joined.UsePartColor = true
	joined.Color = first.Color
	joined.Material = first.Material
	joined.Anchored = true
	joined.CanCollide, joined.CanTouch, joined.CanQuery = false, false, false
	joined.CastShadow = true
	return joined
end
Kit.Join = join

local function newTemplate(build)
	local model = Instance.new("Model")
	build(model)
	model.WorldPivot = CFrame.identity
	return model
end

-- Yields. To be called before planting anything.
function Kit.Prepare()
	if templates then
		return
	end
	templates = {}
	templates.Oak = newTemplate(function(model)
		local trunk, leaves = Instance.new("Model"), Instance.new("Model")
		local t, l = Kit.Brush(trunk, CFrame.identity), Kit.Brush(leaves, CFrame.identity)
		t.bar("Trunk", v3(0.2, -1, 0), v3(0.1, 4, 0), 4, C.Bark, M.Wood)
		t.bar("Trunk", v3(0.2, 2, 0), v3(0, 8.6, 0), 3.3, C.Bark, M.Wood)
		t.bar("Trunk", v3(0.1, 7.6, 0), v3(-1.8, 19, 0), 2.7, C.Bark, M.Wood)
		t.bar("Trunk", v3(-0.8, 13.4, 0), v3(-8, 17, 0), 1.5, C.Bark, M.Wood)
		t.bar("Trunk", v3(0, 10.4, 0), v3(6, 17.5, 0), 1.8, C.Bark, M.Wood)
		for _, leaf in ipairs(OAK_LEAVES) do
			l.box("Leaves", leaf[1].X, leaf[1].Y, leaf[1].Z, leaf[2].X, leaf[2].Y, leaf[2].Z, C.Leaf, M.Grass, turn(leaf[4], leaf[3], leaf[5]))
		end
		join(trunk, "Trunk").Parent = model
		join(leaves, "Leaves").Parent = model
		local block = Kit.Brush(model, CFrame.identity).solid("Block", 0.1, 7, 0, 3.2, 16, 3.2, C.Bark, M.Wood)
		block.Transparency = 1
		block.CastShadow = false
	end)
	templates.Pine = newTemplate(function(model) -- 20 studs tall.
		local needles = Instance.new("Model")
		local n = Kit.Brush(needles, CFrame.identity)
		for _, tier in ipairs(PINE_TIERS) do
			n.pyramid("Needles", 0, 20 * tier[1], 0, 20 * tier[2], 20 * tier[3], C.Pine, M.Grass, turn(tier[4]))
		end
		Kit.Brush(model, CFrame.identity).solid("Trunk", 0, 2, 0, 1.5, 6.4, 1.5, C.WoodDark, M.Wood)
		join(needles, "Leaves").Parent = model
	end)
	templates.Bush = newTemplate(function(model)
		local leaves = Instance.new("Model")
		local l = Kit.Brush(leaves, CFrame.identity)
		l.box("Leaves", 0, 1.2, 0, 3.4, 2.6, 3, C.Leaf, M.Grass, turn(20, 6, 4))
		l.box("Leaves", 1.7, 0.9, 0.5, 2.6, 2, 2.4, C.Leaf, M.Grass, turn(-25, 0, -12))
		l.box("Leaves", -1.6, 0.8, 0.8, 2.4, 1.8, 2.6, C.Leaf, M.Grass, turn(50, 8, 10))
		l.box("Leaves", 0.2, 0.7, -1.7, 2.6, 1.7, 2.2, C.Leaf, M.Grass, turn(10, -12, 0))
		join(leaves, "Leaves").Parent = model
	end)
	templates.Weed = newTemplate(function(model)
		local blades = Instance.new("Model")
		local b = Kit.Brush(blades, CFrame.identity)
		for i = 1, 10 do
			local height = 1.5 - (i % 4) * 0.22
			b.wedge("Blade", 0, 0, 0, 0.09, height, 0.34, C.Leaf, M.Grass,
				turn(i * 137) * CFrame.new(0, -0.1, 0.12) * CFrame.Angles(math.rad(12 + (i % 3) * 15), 0, 0) * CFrame.new(0, height / 2, 0))
		end
		join(blades, "Leaves").Parent = model
	end)
	templates.Rock = newTemplate(function(model)
		local rock = Instance.new("Model")
		local r = Kit.Brush(rock, CFrame.identity)
		r.box("Rock", 0, 1.4, 0, 6, 4.4, 5, C.Stone, M.Slate, turn(20, 14, 9))
		r.box("Rock", 2.4, 0.8, 1.2, 4.6, 3.4, 4.4, C.Stone, M.Slate, turn(-32, -16, 18))
		r.box("Rock", -2.2, 0.6, -1, 4.4, 3, 4, C.Stone, M.Slate, turn(58, 12, -22))
		Kit.MakeSolid(join(rock, "Leaves")).Parent = model
	end)
	templates.DeadTree = newTemplate(function(model) -- 16 studs tall.
		local wood = Instance.new("Model")
		local w = Kit.Brush(wood, CFrame.identity)
		w.bar("Trunk", v3(0, -1.5, 0), v3(0.3, 6, 0.2), 1.7, C.Bark, M.Wood)
		w.bar("Trunk", v3(0.2, 5.4, 0.2), v3(1, 11, -0.4), 1.2, C.Bark, M.Wood)
		w.bar("Trunk", v3(0.9, 10.4, -0.4), v3(0.4, 16, 0), 0.7, C.Bark, M.Wood)
		for i = 0, 4 do
			local angle, from = math.rad(i * 138), 4.6 + i * 1.9
			local reach = 5.6 - i * 0.7
			local tip = v3(math.cos(angle) * reach, from + 2.6, math.sin(angle) * reach)
			w.bar("Branch", v3(0.4, from, 0), tip, 0.6, C.Bark, M.Wood)
			w.bar("Branch", tip, tip + v3(math.cos(angle + 0.7) * 2, 2, math.sin(angle + 0.7) * 2), 0.35, C.Bark, M.Wood)
		end
		join(wood, "Leaves").Parent = model
		local block = Kit.Brush(model, CFrame.identity).solid("Block", 0.2, 3, 0, 1.6, 8, 1.6, C.Bark, M.Wood)
		block.Transparency = 1
		block.CastShadow = false
	end)
	templates.Cactus = newTemplate(function(model) -- 10 studs tall.
		local flesh = Instance.new("Model")
		local f = Kit.Brush(flesh, CFrame.identity)
		f.tube("Flesh", 0, 4, 0, 2, 11, C.Pine, M.Grass)
		f.ball("Flesh", 0, 9.5, 0, 2, C.Pine, M.Grass)
		for _, arm in ipairs({ { 1, 4.2, 4 }, { -1, 5.6, 3 } }) do
			f.tube("Flesh", arm[1] * 1.5, arm[2], 0, 1.3, 2.6, C.Pine, M.Grass, turn(0, 0, 90))
			f.ball("Flesh", arm[1] * 2.7, arm[2], 0, 1.3, C.Pine, M.Grass)
			f.tube("Flesh", arm[1] * 2.7, arm[2] + arm[3] / 2, 0, 1.3, arm[3], C.Pine, M.Grass)
			f.ball("Flesh", arm[1] * 2.7, arm[2] + arm[3], 0, 1.3, C.Pine, M.Grass)
		end
		join(flesh, "Leaves").Parent = model
		local block = Kit.Brush(model, CFrame.identity).solid("Block", 0, 4, 0, 1.6, 11, 1.6, C.Pine, M.Grass)
		block.Transparency = 1
		block.CastShadow = false
	end)
	templates.Acacia = newTemplate(function(model) -- 17 studs tall.
		local trunk, leaves = Instance.new("Model"), Instance.new("Model")
		local t, l = Kit.Brush(trunk, CFrame.identity), Kit.Brush(leaves, CFrame.identity)
		t.bar("Trunk", v3(0, -1.5, 0), v3(1.2, 7, 0.4), 1.8, C.Bark, M.Wood)
		t.bar("Trunk", v3(1.1, 6.6, 0.4), v3(5.4, 13.6, 1.4), 1.1, C.Bark, M.Wood)
		t.bar("Trunk", v3(1.1, 6.6, 0.4), v3(-4, 13, -1.6), 1.2, C.Bark, M.Wood)
		l.box("Leaves", 5.6, 14.6, 1.4, 14, 2, 12, C.Olive, M.Grass, turn(16, 3, 4))
		l.box("Leaves", -5, 14, -2, 12, 1.9, 13, C.Olive, M.Grass, turn(-24, -4, -3))
		l.box("Leaves", 0.6, 16, 0.4, 13, 1.7, 11, C.Olive, M.Grass, turn(40, 0, 2))
		join(trunk, "Trunk").Parent = model
		join(leaves, "Leaves").Parent = model
		local block = Kit.Brush(model, CFrame.identity).solid("Block", 0.5, 3, 0.2, 1.8, 9, 1.8, C.Bark, M.Wood)
		block.Transparency = 1
		block.CastShadow = false
	end)
	templates.Palm = newTemplate(function(model) -- 18 studs tall.
		local trunk, leaves = Instance.new("Model"), Instance.new("Model")
		local t, l = Kit.Brush(trunk, CFrame.identity), Kit.Brush(leaves, CFrame.identity)
		local points = { v3(0, -1.5, 0), v3(0.5, 5, 0), v3(1.6, 11, 0), v3(3.4, 17, 0) }
		for i = 1, 3 do
			t.bar("Trunk", points[i], points[i + 1] + (points[i + 1] - points[i]).Unit * 0.4, 1.7 - i * 0.25, C.WoodLight, M.Wood)
		end
		local top = points[4]
		for i = 0, 7 do
			local angle = math.rad(i * 45 + (i % 2) * 10)
			local out = v3(math.cos(angle), 0, math.sin(angle))
			local bend, tip = top + out * 4.4 + Vector3.yAxis * 1.3, top + out * 8 - Vector3.yAxis * 2.6
			for _, span in ipairs({ { top, bend, 1.7 }, { bend, tip, 1.3 } }) do
				local length = (span[2] - span[1]).Magnitude
				local middle = CFrame.lookAt((span[1] + span[2]) / 2, span[2])
				local frond = l.box("Leaves", 0, 0, 0, span[3], 0.3, length + 0.4, C.Leaf, M.Grass)
				frond.CFrame = middle
			end
		end
		join(trunk, "Trunk").Parent = model
		join(leaves, "Leaves").Parent = model
		local block = Kit.Brush(model, CFrame.identity).solid("Block", 0.4, 4, 0, 1.5, 11, 1.5, C.Bark, M.Wood)
		block.Transparency = 1
		block.CastShadow = false
	end)
end

local PLANT_COLORS = {
	Oak = C.Leaf, Pine = C.Pine, Bush = C.Leaf, Weed = C.Leaf, Rock = C.StoneDark,
	DeadTree = C.Bark:Lerp(C.Stone, 0.35), Cactus = rgb(82, 104, 60), Acacia = rgb(112, 116, 56), Palm = rgb(88, 112, 52),
}

-- kind: "Oak", "Pine" (20 studs tall), "Bush", "Weed", "Rock", "DeadTree", "Cactus", "Acacia" or "Palm".
function Kit.Plant(parent, kind, cframe, scale, color)
	local model = templates[kind]:Clone()
	model.Name = kind
	model:ScaleTo(scale or 1)
	model:PivotTo(cframe)
	model.Leaves.Color = shade(color or PLANT_COLORS[kind], 0.12)
	model.Leaves.CastShadow = kind == "Oak" -- The rest are too small, or too far.
	model.Parent = parent
	return model
end

return Kit
