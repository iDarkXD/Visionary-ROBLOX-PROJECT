--[[
	Rebuilds ReplicatedStorage.Vault, the rusty vault where players keep their stash (see Vault,
	on the server). Studio tool: the game does not run it, and running it again discards hand
	edits to the model.

	It faces -Z and its pivot is at the bottom centre. Inside there are:
		Hitbox   what players bump into, and where the prompt to open it goes
		Door     a model tagged "VaultDoor" that turns around its pivot, the hinge, the degrees of
		         its attribute OpenAngle
		Wheel    in the door, what is turned to open it

	To use (Studio, edit mode): put this file in a ModuleScript and run require(module).Install()
]]

local CollectionService = game:GetService("CollectionService")
local GeometryService = game:GetService("GeometryService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Builder = {}

local M = Enum.Material
local rgb, v = Color3.fromRGB, Vector3.new

local RUST, RUST_DARK, RUST_LIGHT = rgb(112, 80, 58), rgb(78, 58, 46), rgb(150, 104, 70)
local IRON, IRON_DARK = rgb(104, 98, 92), rgb(58, 54, 52)
local STEEL, PAINT = rgb(112, 108, 104), rgb(142, 52, 40)
local CONCRETE = rgb(112, 106, 98)
local YELLOW, BLACK = rgb(188, 150, 52), rgb(34, 32, 30)
local WOOD = rgb(96, 70, 48)
local GOLD = rgb(220, 170, 70)

local SIZE = v(9.6, 8.9, 4.4)
local CENTER = 4.5 -- Height of the middle of the door.
local HOLE = 5.3 -- Diameter.
local FRONT = -2.2
local HINGE = CFrame.new(3.3, CENTER, FRONT - 0.5)

local function turn(x, y, z)
	return CFrame.Angles(math.rad(x or 0), math.rad(y or 0), math.rad(z or 0))
end

local function part(parent, size, cframe, color, material)
	local piece = Instance.new("Part")
	piece.Anchored = true
	piece.CanCollide = false
	piece.CanTouch = false
	piece.CanQuery = false
	piece.TopSurface = Enum.SurfaceType.Smooth
	piece.BottomSurface = Enum.SurfaceType.Smooth
	piece.Size = size
	piece.CFrame = cframe
	piece.Color = color
	piece.Material = material
	piece.Parent = parent
	return piece
end

local function block(parent, x, y, z, size, color, material, rotation)
	return part(parent, size, CFrame.new(x, y, z) * (rotation or CFrame.identity), color, material)
end

-- A cylinder along Z, towards the viewer, unless it is given a rotation.
local function cylinder(parent, x, y, z, diameter, length, color, material, rotation)
	local piece = part(parent, v(length, diameter, diameter),
		CFrame.new(x, y, z) * (rotation or turn(0, 90, 0)), color, material)
	piece.Shape = Enum.PartType.Cylinder
	return piece
end

-- fn(x, y, degrees) for that many points around the middle of the door.
local function around(count, radius, fn)
	for i = 1, count do
		local angle = (i - 0.5) / count * 2 * math.pi
		fn(math.cos(angle) * radius, CENTER + math.sin(angle) * radius, math.deg(angle))
	end
end

-- Cuts a round hole, the one of the door, through a piece.
local function pierce(piece, diameter)
	local hole = cylinder(piece.Parent, 0, CENTER, piece.Position.Z, diameter, 4, piece.Color, piece.Material)
	local result = GeometryService:SubtractAsync(piece, { hole }, { SplitApart = false })[1]
	for _, property in ipairs({ "Anchored", "CanCollide", "CanTouch", "CanQuery", "Color", "Material" }) do
		result[property] = piece[property]
	end
	result.UsePartColor = true
	result.Parent = piece.Parent
	piece:Destroy()
	hole:Destroy()
	return result
end

local function addBody(model)
	block(model, 0, 0.3, 0, v(11, 0.6, 6.6), CONCRETE, M.Concrete).CanCollide = true
	for _, side in ipairs({ -1, 1 }) do
		block(model, side * 4.3, 4.6, 0, v(1, 8, 4.4), RUST, M.CorrodedMetal)
		block(model, side * 4.3, 4.6, 0, v(1.08, 7.4, 0.5), RUST_DARK, M.CorrodedMetal)
		-- Plates on the corners, held with rivets.
		for _, y in ipairs({ 1.1, 8 }) do
			block(model, side * 4, y, FRONT - 0.06, v(1.5, 1, 0.2), IRON, M.DiamondPlate)
			for _, x in ipairs({ -0.5, 0.5 }) do
				cylinder(model, side * 4 + x, y, FRONT - 0.2, 0.24, 0.16, IRON_DARK, M.Metal)
			end
		end
	end
	block(model, 0, 8.45, 0, v(9.6, 0.9, 4.4), RUST, M.CorrodedMetal)
	block(model, 0, 8.95, 0.1, v(9, 0.2, 3.8), RUST_DARK, M.CorrodedMetal)
	block(model, 0, 4.4, 1.95, v(8, 7.4, 0.5), IRON_DARK, M.CorrodedMetal)
	block(model, 0, 0.75, 0, v(7.8, 0.4, 4), IRON, M.DiamondPlate)

	pierce(block(model, 0, 4.4, FRONT + 0.4, v(7.8, 7.4, 0.8), RUST, M.CorrodedMetal), HOLE)
	pierce(cylinder(model, 0, CENTER, FRONT - 0.15, HOLE + 1, 0.5, IRON_DARK, M.Metal), HOLE - 0.1)
	around(16, HOLE / 2 + 0.28, function(x, y)
		cylinder(model, x, y, FRONT - 0.42, 0.24, 0.14, RUST_LIGHT, M.CorrodedMetal)
	end)

	-- Patches, put there to hold it together.
	block(model, -3.3, 2.6, FRONT - 0.04, v(1, 1.3, 0.12), RUST_LIGHT, M.CorrodedMetal, turn(0, 0, 9))
	block(model, 3.3, 6.6, FRONT - 0.04, v(1.1, 0.8, 0.12), RUST_LIGHT, M.CorrodedMetal, turn(0, 0, -14))
	block(model, -4.82, 5.2, 0.6, v(0.12, 1.6, 1.2), RUST_LIGHT, M.CorrodedMetal, turn(7, 0, 0))
	block(model, 2.2, 1, FRONT - 0.04, v(1.4, 0.6, 0.12), IRON_DARK, M.DiamondPlate, turn(0, 0, 4))

	-- Pipes.
	for _, pipe in ipairs({ { 5.05, -0.9, 0.5, RUST_DARK }, { 5, 0.2, 0.34, RUST_LIGHT }, { -5.05, 0.9, 0.5, RUST_DARK } }) do
		local x, z, diameter, color = pipe[1], pipe[2], pipe[3], pipe[4]
		cylinder(model, x, 4.3, z, diameter, 7.4, color, M.CorrodedMetal, turn(0, 0, 90))
		for _, y in ipairs({ 2, 6.4 }) do
			cylinder(model, x, y, z, diameter + 0.16, 0.3, IRON_DARK, M.Metal, turn(0, 0, 90))
		end
	end

	-- Worn warning stripes on the floor.
	for i = 0, 9 do
		block(model, -4.5 + i, 0.61, FRONT - 0.75, v(1, 0.04, 0.5), i % 2 == 0 and YELLOW or BLACK, M.Concrete)
	end

	local sign = block(model, 0, 8.35, FRONT - 0.1, v(4.2, 1, 0.3), RUST_DARK, M.CorrodedMetal)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 60
	gui.LightInfluence = 0.8
	gui.Parent = sign
	local text = Instance.new("TextLabel")
	text.Size = UDim2.fromScale(1, 1)
	text.BackgroundTransparency = 1
	text.Font = Enum.Font.SpecialElite
	text.Text = "VAULT"
	text.TextColor3 = rgb(214, 190, 140)
	text.TextSize = 54
	text.Parent = gui

	local lamp = block(model, 0, 9.2, FRONT + 0.2, v(0.8, 0.4, 0.5), rgb(255, 176, 84), M.Neon)
	block(model, 0, 9.46, FRONT + 0.2, v(1, 0.14, 0.7), IRON_DARK, M.Metal)
	local light = Instance.new("PointLight")
	light.Color = rgb(255, 176, 84)
	light.Range = 16
	light.Brightness = 1.2
	light.Parent = lamp
end

local function addInside(model)
	for _, y in ipairs({ 2.7, 4.9 }) do
		block(model, 0, y, 1, v(7.4, 0.22, 1.4), WOOD, M.WoodPlanks)
	end
	for i, x in ipairs({ -2, -1.3, -0.6, -1.65, -0.95 }) do
		block(model, x, i <= 3 and 2.95 or 3.2, 0.9, v(0.6, 0.24, 0.9), GOLD, M.Metal)
	end
	block(model, 1.4, 3.2, 0.9, v(1.3, 0.8, 0.9), rgb(76, 82, 56), M.Metal, turn(0, 12, 0))
	block(model, -1.2, 5.4, 0.9, v(1.1, 0.8, 0.8), WOOD, M.WoodPlanks, turn(0, -8, 0))
	cylinder(model, 1, 5.5, 0.9, 0.7, 1, rgb(120, 46, 38), M.CorrodedMetal, turn(0, 0, 90))
	local lamp = block(model, 0, 7.6, 0.4, v(1.6, 0.16, 0.4), rgb(255, 214, 150), M.Neon)
	local light = Instance.new("PointLight")
	light.Color = rgb(255, 206, 130)
	light.Range = 12
	light.Brightness = 2
	light.Shadows = true
	light.Parent = lamp
end

local function addDoor(model)
	local door = Instance.new("Model")
	door.Name = "Door"
	cylinder(door, 0, CENTER, FRONT - 0.2, HOLE - 0.12, 1, RUST_DARK, M.CorrodedMetal)
	cylinder(door, 0, CENTER, FRONT - 0.6, HOLE + 0.3, 0.36, STEEL, M.Metal)
	cylinder(door, 0, CENTER, FRONT - 0.8, HOLE - 1, 0.2, RUST_LIGHT, M.CorrodedMetal)
	cylinder(door, 0, CENTER, FRONT - 0.9, HOLE - 1.5, 0.2, IRON, M.DiamondPlate)
	cylinder(door, 0, CENTER, FRONT - 1.05, 1.3, 0.5, RUST_DARK, M.CorrodedMetal)
	around(14, HOLE / 2 - 0.16, function(x, y)
		cylinder(door, x, y, FRONT - 0.84, 0.3, 0.2, IRON_DARK, M.Metal)
	end)
	around(4, 1.75, function(x, y, degrees)
		block(door, x, y, FRONT - 1.04, v(1.3, 0.36, 0.3), IRON, M.CorrodedMetal, turn(0, 0, degrees))
		block(door, x, y, FRONT - 1.1, v(0.3, 0.6, 0.36), IRON_DARK, M.Metal, turn(0, 0, degrees))
	end)
	for _, y in ipairs({ -1.5, 1.5 }) do
		block(door, 2.7, CENTER + y, FRONT - 0.85, v(1.5, 0.5, 0.26), IRON_DARK, M.CorrodedMetal)
		cylinder(door, HINGE.X, CENTER + y, HINGE.Z, 0.5, 1.1, IRON, M.Metal, turn(0, 0, 90))
	end

	local wheel = Instance.new("Model")
	wheel.Name = "Wheel"
	local z = FRONT - 1.5
	around(16, 1.15, function(x, y, degrees)
		block(wheel, x, y, z, v(0.3, 0.5, 0.3), PAINT, M.Metal, turn(0, 0, degrees))
	end)
	for _, degrees in ipairs({ 30, 90, 150 }) do
		block(wheel, 0, CENTER, z, v(2.3, 0.22, 0.22), PAINT, M.Metal, turn(0, 0, degrees))
	end
	cylinder(wheel, 0, CENTER, z + 0.1, 0.55, 0.8, IRON_DARK, M.Metal)
	wheel.WorldPivot = CFrame.new(0, CENTER, z)
	wheel.Parent = door

	door.WorldPivot = HINGE
	door:SetAttribute("OpenAngle", -115)
	CollectionService:AddTag(door, "VaultDoor")
	door.Parent = model
end

local function addHitbox(model)
	local hitbox = part(model, SIZE, CFrame.new(0, SIZE.Y / 2, 0), RUST, M.Metal)
	hitbox.Name = "Hitbox"
	hitbox.Transparency = 1
	hitbox.CastShadow = false
	hitbox.CanCollide = true
	hitbox.CanQuery = true
	hitbox.PivotOffset = CFrame.new(0, -SIZE.Y / 2, 0)
	model.PrimaryPart = hitbox
end

function Builder.Install()
	local model = Instance.new("Model")
	model.Name = "Vault"
	addHitbox(model)
	addBody(model)
	addInside(model)
	addDoor(model)
	local previous = ReplicatedStorage:FindFirstChild("Vault")
	if previous then
		previous:Destroy()
	end
	model.Parent = ReplicatedStorage
	return model
end

return Builder
