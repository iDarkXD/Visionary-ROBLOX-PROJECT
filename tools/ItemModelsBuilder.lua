--[[
	Rebuilds ReplicatedStorage.ItemModels: one model per item of src/shared/ItemCatalog.lua, with
	the item's id as its name. The stash draws its icons from them, and the same models can be
	used for loot in the world. Studio tool: the game does not run it, and running it again
	discards hand edits.

	To replace an item with a better model, delete the one here and give the new one the same
	name, facing +Z. Its IconAngles attribute (degrees) is how it is turned in the icon.

	To use (Studio, edit mode): put this file in a ModuleScript and run require(module).Install(),
	or Install("Crowbar") to rebuild just that one.
]]

local GeometryService = game:GetService("GeometryService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Builder = {}

local M = Enum.Material
local rgb = Color3.fromRGB

local GUN = rgb(92, 96, 102)
local GUN_DARK = rgb(58, 61, 66)
local BLACK = rgb(40, 42, 46)
local STEEL = rgb(168, 172, 178)
local TAN = rgb(176, 148, 106)
local OLIVE = rgb(104, 110, 74)
local OLIVE_DARK = rgb(76, 82, 56)
local WOOD = rgb(138, 88, 52)
local BRASS = rgb(226, 172, 70)
local COPPER = rgb(196, 112, 66)
local RED = rgb(176, 42, 40)
local WHITE = rgb(238, 236, 228)
local LENS = rgb(96, 200, 255)
local GREEN_GLASS = rgb(98, 190, 120)

-- Angles that suit long guns: muzzle up and to the right, a little turned.
local GUN_ANGLES = Vector3.new(8, -24, 34)

local function angles(x, y, z)
	return CFrame.Angles(math.rad(x or 0), math.rad(y or 0), math.rad(z or 0))
end

-- Pieces are added to the model around its origin: X to the right, Y up, Z towards the viewer.
local function newKit(model)
	local kit = {}

	local function part(className, size, cframe, color, material)
		local piece = Instance.new(className)
		piece.Anchored = true
		piece.CanCollide = false
		piece.CanTouch = false
		piece.CanQuery = false
		piece.TopSurface = Enum.SurfaceType.Smooth
		piece.BottomSurface = Enum.SurfaceType.Smooth
		piece.Size = size
		piece.CFrame = cframe
		piece.Color = color
		piece.Material = material or M.SmoothPlastic
		piece.Parent = model
		return piece
	end

	function kit.block(size, position, color, material, rx, ry, rz)
		return part("Part", size, CFrame.new(position) * angles(rx, ry, rz), color, material)
	end

	function kit.wedge(size, position, color, material, rx, ry, rz)
		return part("WedgePart", size, CFrame.new(position) * angles(rx, ry, rz), color, material)
	end

	-- A cylinder lies along X; "y" and "z" stand it along those axes before rx, ry, rz.
	function kit.cylinder(diameter, length, axis, position, color, material, rx, ry, rz)
		local turn = axis == "y" and angles(0, 0, 90) or axis == "z" and angles(0, 90, 0) or CFrame.identity
		local piece = part("Part", Vector3.new(length, diameter, diameter),
			CFrame.new(position) * angles(rx, ry, rz) * turn, color, material)
		piece.Shape = Enum.PartType.Cylinder
		return piece
	end

	function kit.ellipsoid(size, position, color, material, rx, ry, rz)
		local piece = kit.block(size, position, color, material, rx, ry, rz)
		local mesh = Instance.new("SpecialMesh")
		mesh.MeshType = Enum.MeshType.Sphere
		mesh.Parent = piece
		return piece
	end

	-- Half of an ellipsoid (its top), standing on the given position.
	function kit.dome(size, position, color, material)
		local ball = part("Part", Vector3.one * 4, CFrame.new(), color, material)
		ball.Shape = Enum.PartType.Ball
		local cut = part("Part", Vector3.one * 8, CFrame.new(0, -4, 0), color, material)
		local union = GeometryService:SubtractAsync(ball, { cut }, { SplitApart = false })[1]
		ball:Destroy()
		cut:Destroy()
		union.UsePartColor = true
		union.Color = color
		union.Material = material or M.SmoothPlastic
		union.Anchored = true
		union.CanCollide = false
		union.CanTouch = false
		union.CanQuery = false
		union.Size = size
		-- What is seen of it stands on the middle of the part, like the ball it was cut from.
		union.CFrame = CFrame.new(position)
		union.Parent = model
		return union
	end

	return kit
end

local v = Vector3.new

-- One upright cartridge: case, neck and bullet, standing on `base`.
local function cartridge(k, base, caseWidth, caseHeight, tipWidth, tipHeight, tilt)
	local turn = angles(0, 0, tilt or 0)
	local function up(y)
		return base + turn:VectorToWorldSpace(v(0, y, 0))
	end
	k.cylinder(caseWidth * 1.06, caseHeight * 0.07, "y", up(caseHeight * 0.035), BRASS, M.Metal, 0, 0, tilt)
	k.cylinder(caseWidth * 0.86, caseHeight * 0.06, "y", up(caseHeight * 0.1), rgb(150, 108, 40), M.Metal, 0, 0, tilt)
	k.cylinder(caseWidth, caseHeight * 0.88, "y", up(caseHeight * 0.56), BRASS, M.Metal, 0, 0, tilt)
	k.ellipsoid(v(caseWidth, caseHeight * 0.22, caseWidth), up(caseHeight), BRASS, M.Metal, 0, 0, tilt)
	k.cylinder(tipWidth * 1.1, tipHeight * 0.3, "y", up(caseHeight * 1.08 + tipHeight * 0.1), BRASS, M.Metal, 0, 0, tilt)
	k.ellipsoid(v(tipWidth, tipHeight * 1.6, tipWidth), up(caseHeight * 1.08 + tipHeight * 0.2), COPPER, M.Metal, 0, 0, tilt)
end

-- What a weapon is reloaded with (see HeldItem).
local function magazine(piece)
	piece.Name = "Magazine"
end

-- A frame with glass, to look through it, and a red dot in its middle: there goes the bullet.
local function holographicSight(k, middle)
	k.block(v(0.34, 0.06, 0.3), middle + v(0, -0.16, 0), BLACK)
	k.block(v(0.22, 0.03, 0.3), middle + v(0, 0.15, 0), BLACK)
	for _, side in ipairs({ -1, 1 }) do
		k.block(v(0.22, 0.32, 0.03), middle + v(0, 0, side * 0.15), BLACK)
	end
	local glass = k.block(v(0.02, 0.28, 0.28), middle, LENS)
	glass.Transparency = 0.85
	k.ellipsoid(v(0.05, 0.025, 0.025), middle - v(0.03, 0, 0), rgb(255, 40, 30), M.Neon)
end

-- id -> function(kit), returning the icon angles (or nil for the default ones).
local ITEMS = {}

------------------------------------------------------------------------------- Weapons

function ITEMS.AssaultRifle(k)
	k.block(v(1.5, 0.28, 0.26), v(0, 0.12, 0), GUN)
	k.block(v(1.2, 0.28, 0.22), v(-0.1, -0.14, 0), GUN_DARK)
	k.block(v(0.34, 0.14, 0.28), v(0.15, 0.12, 0), BLACK)
	k.block(v(2.5, 0.06, 0.16), v(0.45, 0.29, 0), BLACK)
	k.block(v(1.15, 0.32, 0.3), v(1.25, 0.1, 0), TAN)
	for i = 0, 3 do
		k.block(v(0.16, 0.07, 0.32), v(0.86 + i * 0.26, 0.12, 0), BLACK)
	end
	k.cylinder(0.11, 0.9, "x", v(2.15, 0.12, 0), BLACK, M.Metal)
	k.cylinder(0.18, 0.3, "x", v(2.6, 0.12, 0), GUN_DARK, M.Metal)
	k.block(v(0.06, 0.24, 0.06), v(1.72, 0.4, 0), BLACK)
	k.cylinder(0.16, 0.6, "x", v(-0.98, 0.1, 0), BLACK)
	k.block(v(0.72, 0.3, 0.2), v(-1.42, 0.06, 0), TAN)
	k.block(v(0.62, 0.12, 0.18), v(-1.44, -0.2, 0), TAN, nil, 0, 0, 14)
	k.block(v(0.12, 0.6, 0.24), v(-1.8, -0.06, 0), BLACK)
	k.block(v(0.26, 0.55, 0.2), v(-0.56, -0.5, 0), TAN, nil, 0, 0, -18)
	k.block(v(0.36, 0.04, 0.1), v(-0.24, -0.4, 0), BLACK)
	k.block(v(0.04, 0.18, 0.06), v(-0.26, -0.32, 0), BLACK)
	magazine(k.block(v(0.36, 0.45, 0.18), v(0.24, -0.45, 0), TAN, nil, 0, 0, 8))
	magazine(k.block(v(0.36, 0.42, 0.18), v(0.34, -0.82, 0), TAN, nil, 0, 0, 20))
	k.block(v(0.5, 0.12, 0.18), v(-0.05, 0.37, 0), BLACK)
	holographicSight(k, v(-0.05, 0.56, 0))
	return GUN_ANGLES
end

function ITEMS.PumpShotgun(k)
	k.block(v(1.1, 0.38, 0.26), v(-0.3, 0, 0), GUN)
	k.block(v(0.36, 0.14, 0.28), v(-0.2, 0.06, 0), BLACK)
	k.cylinder(0.18, 2.5, "x", v(1.45, 0.1, 0), GUN_DARK, M.Metal)
	k.cylinder(0.16, 2.1, "x", v(1.25, -0.1, 0), BLACK, M.Metal)
	k.block(v(0.08, 0.36, 0.2), v(2.2, 0, 0), GUN_DARK)
	k.block(v(0.8, 0.28, 0.32), v(1.1, -0.1, 0), WOOD, M.Wood)
	for i = 0, 4 do
		k.block(v(0.04, 0.29, 0.33), v(0.8 + i * 0.15, -0.1, 0), rgb(92, 56, 32), M.Wood)
	end
	k.block(v(0.55, 0.26, 0.22), v(-1.02, -0.1, 0), WOOD, M.Wood, 0, 0, 12)
	k.block(v(0.95, 0.4, 0.24), v(-1.62, -0.26, 0), WOOD, M.Wood, 0, 0, 12)
	k.block(v(0.1, 0.46, 0.26), v(-2.1, -0.36, 0), BLACK, nil, 0, 0, 12)
	k.block(v(0.34, 0.04, 0.1), v(-0.5, -0.32, 0), BLACK)
	k.block(v(0.04, 0.16, 0.06), v(-0.52, -0.24, 0), BLACK)
	k.cylinder(0.08, 0.08, "y", v(2.6, 0.22, 0), BRASS, M.Metal)
	for i = 0, 3 do
		k.cylinder(0.13, 0.28, "y", v(-0.66 + i * 0.17, 0.06, 0.18), RED)
		k.cylinder(0.14, 0.08, "y", v(-0.66 + i * 0.17, -0.1, 0.18), BRASS, M.Metal)
	end
	return GUN_ANGLES
end

function ITEMS.SniperRifle(k)
	k.block(v(2.2, 0.28, 0.24), v(-0.1, -0.06, 0), OLIVE)
	k.block(v(1.1, 0.22, 0.22), v(1.35, -0.04, 0), OLIVE)
	k.block(v(0.9, 0.34, 0.22), v(-1.6, -0.12, 0), OLIVE, nil, 0, 0, 6)
	k.block(v(0.55, 0.14, 0.18), v(-1.5, 0.12, 0), OLIVE_DARK)
	k.block(v(0.1, 0.5, 0.24), v(-2.06, -0.16, 0), BLACK)
	k.block(v(0.24, 0.45, 0.2), v(-0.95, -0.4, 0), OLIVE, nil, 0, 0, -22)
	k.cylinder(0.26, 1.3, "x", v(-0.1, 0.16, 0), GUN, M.Metal)
	k.cylinder(0.14, 2.7, "x", v(1.85, 0.16, 0), GUN_DARK, M.Metal)
	k.block(v(0.36, 0.2, 0.2), v(3.2, 0.16, 0), BLACK)
	k.cylinder(0.07, 0.3, "z", v(-0.5, 0.14, 0.22), STEEL, M.Metal)
	k.ellipsoid(Vector3.one * 0.15, v(-0.5, 0.12, 0.38), BLACK)
	magazine(k.block(v(0.36, 0.28, 0.18), v(0.1, -0.32, 0), BLACK))
	k.block(v(0.32, 0.04, 0.1), v(-0.56, -0.32, 0), BLACK)
	k.block(v(0.1, 0.24, 0.16), v(-0.4, 0.36, 0), BLACK)
	k.block(v(0.1, 0.24, 0.16), v(0.3, 0.36, 0), BLACK)
	k.cylinder(0.22, 1.3, "x", v(-0.05, 0.54, 0), GUN_DARK)
	k.cylinder(0.38, 0.4, "x", v(0.65, 0.54, 0), GUN_DARK)
	k.cylinder(0.3, 0.42, "x", v(0.66, 0.54, 0), LENS)
	k.cylinder(0.32, 0.34, "x", v(-0.72, 0.54, 0), GUN_DARK)
	k.cylinder(0.16, 0.2, "y", v(-0.05, 0.7, 0), BLACK)
	k.cylinder(0.16, 0.2, "z", v(-0.05, 0.54, 0.14), BLACK)
	k.cylinder(0.08, 0.85, "y", v(1.75, -0.5, 0.2), GUN_DARK, M.Metal, -24, 0, 8)
	k.cylinder(0.08, 0.85, "y", v(1.75, -0.5, -0.2), GUN_DARK, M.Metal, 24, 0, 8)
	return GUN_ANGLES
end

function ITEMS.Smg(k)
	k.block(v(1.5, 0.34, 0.28), v(0, 0.06, 0), GUN)
	k.block(v(1.0, 0.22, 0.22), v(-0.1, -0.16, 0), GUN_DARK)
	k.block(v(0.4, 0.12, 0.3), v(0.1, 0.1, 0), BLACK)
	k.block(v(0.5, 0.28, 0.26), v(0.95, 0.02, 0), GUN_DARK)
	k.cylinder(0.28, 0.95, "x", v(1.65, 0.08, 0), BLACK)
	k.cylinder(0.1, 0.1, "x", v(2.14, 0.08, 0), GUN)
	k.block(v(1.4, 0.06, 0.16), v(0, 0.26, 0), BLACK)
	k.block(v(0.24, 0.5, 0.2), v(-0.5, -0.46, 0), BLACK, nil, 0, 0, -14)
	k.block(v(0.36, 0.04, 0.1), v(-0.18, -0.36, 0), BLACK)
	magazine(k.block(v(0.24, 0.95, 0.16), v(0.3, -0.62, 0), GUN_DARK, nil, 0, 0, 5))
	magazine(k.block(v(0.28, 0.08, 0.2), v(0.34, -1.1, 0), BLACK, nil, 0, 0, 5))
	k.cylinder(0.07, 0.85, "x", v(-1.12, 0.14, 0.08), STEEL, M.Metal)
	k.cylinder(0.07, 0.85, "x", v(-1.12, 0.14, -0.08), STEEL, M.Metal)
	k.block(v(0.1, 0.5, 0.26), v(-1.56, 0, 0), BLACK)
	holographicSight(k, v(0.05, 0.46, 0))
	return GUN_ANGLES
end

function ITEMS.Pistol(k)
	k.block(v(1.35, 0.3, 0.24), v(0.1, 0.22, 0), GUN)
	for i = 0, 4 do
		k.block(v(0.04, 0.24, 0.26), v(-0.5 + i * 0.08, 0.22, 0), BLACK)
	end
	k.block(v(0.34, 0.12, 0.26), v(0.15, 0.29, 0), BLACK)
	k.block(v(1.2, 0.16, 0.22), v(0.12, 0, 0), BLACK)
	k.block(v(0.42, 0.82, 0.22), v(-0.34, -0.44, 0), TAN, nil, 0, 0, -14)
	k.block(v(0.3, 0.5, 0.24), v(-0.35, -0.44, 0), rgb(146, 120, 82), nil, 0, 0, -14)
	magazine(k.block(v(0.46, 0.08, 0.24), v(-0.45, -0.86, 0), BLACK, nil, 0, 0, -14))
	magazine(k.block(v(0.28, 0.74, 0.16), v(-0.35, -0.47, 0), GUN_DARK, nil, 0, 0, -14)) -- Inside the grip.
	k.block(v(0.34, 0.05, 0.1), v(0.1, -0.28, 0), BLACK)
	k.block(v(0.05, 0.24, 0.1), v(0.27, -0.17, 0), BLACK)
	k.block(v(0.05, 0.18, 0.06), v(0.06, -0.15, 0), GUN_DARK)
	k.cylinder(0.14, 0.1, "x", v(0.8, 0.24, 0), BLACK, M.Metal)
	k.block(v(0.06, 0.08, 0.06), v(0.68, 0.4, 0), BLACK)
	k.block(v(0.08, 0.08, 0.18), v(-0.5, 0.4, 0), BLACK)
	return v(8, -28, 24)
end

function ITEMS.Machete(k)
	k.block(v(2, 0.4, 0.07), v(0.9, 0.06, 0), STEEL, M.Metal)
	k.wedge(v(0.07, 0.4, 0.5), v(2.15, 0.06, 0), STEEL, M.Metal, 0, -90, 0)
	k.block(v(2.2, 0.07, 0.08), v(1, -0.14, 0), rgb(222, 226, 230), M.Metal)
	k.block(v(1.7, 0.05, 0.08), v(0.9, 0.14, 0), rgb(120, 124, 130), M.Metal)
	k.block(v(0.12, 0.6, 0.2), v(-0.14, 0, 0), GUN_DARK, M.Metal)
	k.block(v(0.9, 0.26, 0.18), v(-0.62, 0, 0), WOOD, M.Wood, 0, 0, 4)
	for i = 0, 2 do
		k.block(v(0.1, 0.29, 0.2), v(-0.4 - i * 0.24, -0.01 * i, 0), rgb(74, 46, 28), M.Fabric, 0, 0, 4)
	end
	k.block(v(0.14, 0.36, 0.22), v(-1.1, -0.05, 0), GUN_DARK, M.Metal, 0, 0, 4)
	return v(6, -20, 40)
end

function ITEMS.Flashlight(k)
	k.cylinder(0.3, 1.1, "x", v(-0.25, 0, 0), GUN_DARK, M.Metal)
	for i = 0, 4 do
		k.cylinder(0.32, 0.05, "x", v(-0.6 + i * 0.14, 0, 0), BLACK)
	end
	k.cylinder(0.34, 0.14, "x", v(-0.85, 0, 0), GUN, M.Metal)
	k.cylinder(0.4, 0.16, "x", v(0.36, 0, 0), GUN, M.Metal)
	k.cylinder(0.54, 0.36, "x", v(0.6, 0, 0), GUN_DARK, M.Metal)
	k.cylinder(0.58, 0.08, "x", v(0.76, 0, 0), BLACK, M.Metal)
	k.cylinder(0.46, 0.04, "x", v(0.8, 0, 0), rgb(255, 243, 220), M.Glass).Name = "Lens"
	k.block(v(0.18, 0.08, 0.12), v(0.1, 0.16, 0), RED)
	return v(8, -24, 34)
end

-- Not an item: what crates are broken open with (see HeldItem).
function ITEMS.Crowbar(k)
	local paint, worn = rgb(140, 40, 34), rgb(122, 112, 104)
	k.cylinder(0.17, 2.7, "x", v(-0.15, 0, 0), paint, M.Metal)
	k.cylinder(0.18, 0.5, "x", v(-1.05, 0, 0), rgb(96, 34, 30), M.CorrodedMetal)
	k.block(v(0.5, 0.07, 0.2), v(-1.68, 0.06, 0), worn, M.Metal, 0, 0, -14)
	-- The hook, bent down.
	local radius, steps = 0.3, 6
	for i = 1, steps do
		local turn = math.rad(90 - (i - 0.5) * 150 / steps)
		k.cylinder(0.17, 0.2, "x", v(1.2 + math.cos(turn) * radius, -radius + math.sin(turn) * radius, 0),
			i < steps and paint or worn, M.Metal, 0, 0, math.deg(turn) - 90)
	end
	-- And its two claws.
	for _, side in ipairs({ -1, 1 }) do
		k.block(v(0.34, 0.07, 0.07), v(1.23, -0.64, side * 0.06), worn, M.Metal, 0, 0, 24)
	end
	return v(6, -20, 40)
end

function ITEMS.Grenade(k)
	k.ellipsoid(v(0.95, 1.15, 0.95), v(0, 0, 0), OLIVE)
	for _, y in ipairs({ -0.26, 0, 0.26 }) do
		k.cylinder(0.97 - math.abs(y) * 0.5, 0.05, "y", v(0, y, 0), OLIVE_DARK)
	end
	for _, yaw in ipairs({ -50, 0, 50 }) do
		k.block(v(0.05, 0.8, 0.95), v(0, 0, 0), OLIVE_DARK, nil, 0, yaw, 0)
	end
	k.cylinder(0.42, 0.16, "y", v(0, 0.58, 0), GUN, M.Metal)
	k.cylinder(0.3, 0.22, "y", v(0, 0.74, 0), STEEL, M.Metal)
	k.block(v(0.5, 0.08, 0.2), v(0.18, 0.88, 0), STEEL, M.Metal, 0, 0, -8)
	k.block(v(0.08, 0.9, 0.2), v(0.53, 0.42, 0), STEEL, M.Metal, 0, 0, 8)
	for i = 0, 9 do
		local turn = math.rad(i * 36)
		k.block(v(0.06, 0.15, 0.06), v(-0.4 + math.cos(turn) * 0.22, 0.74 + math.sin(turn) * 0.22, 0),
			STEEL, M.Metal, 0, 0, i * 36)
	end
	return v(10, -20, 8)
end

------------------------------------------------------------------------------- Gear

function ITEMS.TacticalVest(k)
	k.block(v(1.8, 1.5, 0.6), v(0, -0.1, 0), OLIVE_DARK, M.Fabric)
	k.block(v(1.35, 0.5, 0.56), v(0, 0.8, 0), OLIVE_DARK, M.Fabric)
	for _, side in ipairs({ -1, 1 }) do
		k.block(v(0.42, 0.7, 0.5), v(side * 0.5, 1.2, -0.02), OLIVE_DARK, M.Fabric, 0, 0, side * 8)
		k.block(v(0.46, 0.16, 0.54), v(side * 0.5, 1.2, -0.02), BLACK, nil, 0, 0, side * 8)
		k.block(v(0.16, 1, 0.66), v(side * 0.94, -0.3, 0), BLACK, M.Fabric)
	end
	k.block(v(1.3, 0.85, 0.14), v(0, 0.5, 0.32), OLIVE, M.Fabric)
	for i = 0, 2 do
		k.block(v(1.32, 0.05, 0.04), v(0, 0.28 + i * 0.22, 0.4), OLIVE_DARK)
	end
	for i = -1, 1 do
		k.block(v(0.5, 0.62, 0.24), v(i * 0.57, -0.4, 0.4), OLIVE, M.Fabric)
		k.block(v(0.52, 0.22, 0.28), v(i * 0.57, -0.16, 0.42), rgb(122, 128, 88), M.Fabric)
		k.block(v(0.12, 0.1, 0.3), v(i * 0.57, -0.26, 0.43), BLACK)
	end
	k.block(v(0.26, 0.5, 0.2), v(-0.44, 0.62, 0.48), BLACK)
	k.cylinder(0.05, 0.55, "y", v(-0.5, 1.1, 0.48), BLACK)
	k.block(v(0.4, 0.24, 0.06), v(0.32, 0.72, 0.42), BRASS)
	k.block(v(1.84, 0.16, 0.64), v(0, -0.82, 0), BLACK, M.Fabric)
	return v(6, -22, 0)
end

function ITEMS.CombatHelmet(k)
	k.dome(v(1.8, 1.15, 2.1), v(0, 0, 0), OLIVE, M.Fabric)
	k.cylinder(1.8, 0.16, "y", v(0, -0.02, 0), OLIVE_DARK)
	k.block(v(1.5, 0.1, 0.4), v(0, 0.02, 0.86), OLIVE_DARK)
	for _, side in ipairs({ -1, 1 }) do
		k.block(v(0.12, 0.2, 1), v(side * 0.88, 0.2, 0), BLACK)
		k.block(v(0.18, 0.6, 1.1), v(side * 0.82, -0.24, -0.2), OLIVE, M.Fabric)
		k.cylinder(0.66, 0.26, "x", v(side * 0.92, -0.36, -0.1), BLACK)
		k.block(v(0.06, 0.75, 0.12), v(side * 0.62, -0.5, 0.45), BLACK, nil, 20, 0, side * -24)
	end
	k.block(v(0.6, 0.12, 0.2), v(0, -0.82, 0.58), BLACK)
	k.block(v(0.42, 0.38, 0.14), v(0, 0.44, 0.92), BLACK, nil, -24, 0, 0)
	k.block(v(0.5, 0.26, 0.06), v(0.02, 0.86, 0.62), BRASS, nil, -52, 0, 0)
	return v(10, 32, 0)
end

function ITEMS.GasMask(k)
	k.ellipsoid(v(1.5, 1.75, 1.3), v(0, 0, 0), rgb(54, 54, 54), M.Rubber)
	k.ellipsoid(v(1.1, 1, 1), v(0, -0.4, 0.28), rgb(46, 46, 46), M.Rubber)
	for _, side in ipairs({ -1, 1 }) do
		k.cylinder(0.64, 0.22, "z", v(side * 0.36, 0.28, 0.56), BLACK, nil, -8, side * 22, 0)
		k.cylinder(0.5, 0.26, "z", v(side * 0.36, 0.28, 0.57), GREEN_GLASS, M.Glass, -8, side * 22, 0)
		k.block(v(0.1, 0.16, 1), v(side * 0.72, 0.44, -0.2), BLACK, nil, 0, side * 4, 0)
	end
	k.cylinder(0.5, 0.3, "z", v(0, -0.36, 0.78), GUN_DARK, nil, 14)
	k.cylinder(0.34, 0.34, "z", v(0, -0.37, 0.8), BRASS, M.Metal, 14)
	k.cylinder(0.62, 0.42, "x", v(0.72, -0.48, 0.36), OLIVE, nil, 0, -34, -10)
	k.cylinder(0.5, 0.48, "x", v(0.76, -0.49, 0.4), OLIVE_DARK, nil, 0, -34, -10)
	k.block(v(0.14, 1.2, 0.9), v(0, 0.5, -0.24), BLACK)
	return v(4, -20, 0)
end

function ITEMS.NightVision(k)
	k.block(v(0.5, 0.8, 0.2), v(0, 0.75, 0.1), GUN_DARK)
	k.block(v(0.36, 0.3, 0.3), v(0, 1.2, 0), BLACK)
	k.block(v(0.36, 0.5, 0.36), v(0, 0.3, 0.2), BLACK)
	k.block(v(1.5, 0.22, 0.3), v(0, 0.14, 0), GUN)
	for _, tube in ipairs({ { -0.95, 30 }, { -0.34, 6 }, { 0.34, -6 }, { 0.95, -30 } }) do
		local x, yaw = tube[1], -tube[2]
		local outward = angles(0, yaw, 0).LookVector * -1
		local base = v(x, -0.16, math.abs(x) > 0.5 and -0.1 or 0.05)
		k.cylinder(0.56, 0.95, "z", base + outward * 0.3, GUN_DARK, nil, 0, yaw, 0)
		k.cylinder(0.64, 0.24, "z", base + outward * 0.72, BLACK, nil, 0, yaw, 0)
		k.cylinder(0.5, 0.06, "z", base + outward * 0.84, rgb(110, 255, 140), nil, 0, yaw, 0)
		k.cylinder(0.4, 0.3, "z", base - outward * 0.25, BLACK, nil, 0, yaw, 0)
	end
	return v(10, -24, 0)
end

function ITEMS.Backpack(k)
	k.block(v(1.5, 1.8, 0.8), v(0, 0, 0), OLIVE, M.Fabric)
	k.block(v(1.3, 0.3, 0.76), v(0, 1, 0), OLIVE, M.Fabric)
	k.block(v(1.58, 0.5, 0.9), v(0, 0.74, 0.02), OLIVE_DARK, M.Fabric)
	k.block(v(1.15, 0.8, 0.34), v(0, -0.36, 0.5), OLIVE_DARK, M.Fabric)
	k.block(v(1.19, 0.24, 0.38), v(0, -0.02, 0.5), OLIVE, M.Fabric)
	k.block(v(1.4, 0.08, 0.8), v(0, -0.92, 0.02), BLACK)
	for _, side in ipairs({ -1, 1 }) do
		k.block(v(0.26, 0.9, 0.6), v(side * 0.86, -0.4, 0), OLIVE_DARK, M.Fabric)
		k.block(v(0.14, 1.1, 0.06), v(side * 0.42, 0.4, 0.5), rgb(82, 58, 38), M.Fabric)
		k.block(v(0.2, 0.16, 0.1), v(side * 0.42, 0.22, 0.54), BRASS, M.Metal)
		k.block(v(0.16, 0.56, 0.6), v(side * 0.5, 1.28, 0), rgb(82, 58, 38), M.Fabric)
	end
	k.cylinder(0.56, 2, "x", v(0, 1.38, 0), rgb(146, 112, 74), M.Fabric)
	k.cylinder(0.3, 2.02, "x", v(0, 1.38, 0), rgb(108, 80, 52), M.Fabric)
	return v(8, -26, 0)
end

function ITEMS.ChestPlate(k)
	local plate, edge = rgb(96, 102, 112), rgb(66, 70, 78)
	k.block(v(1.7, 1.1, 0.6), v(0, 0.4, 0), edge)
	k.block(v(1.4, 1, 0.56), v(0, -0.6, 0), edge)
	for _, side in ipairs({ -1, 1 }) do
		k.block(v(0.8, 0.8, 0.2), v(side * 0.41, 0.42, 0.34), plate, M.Metal, -8, side * 12, 0)
		k.block(v(0.62, 0.34, 0.16), v(side * 0.33, -0.3, 0.32), plate, M.Metal, 0, side * 8, 0)
		k.block(v(0.56, 0.34, 0.16), v(side * 0.3, -0.7, 0.31), plate, M.Metal, 0, side * 8, 0)
		k.block(v(0.48, 0.28, 0.16), v(side * 0.26, -1.04, 0.3), plate, M.Metal, 0, side * 8, 0)
		k.ellipsoid(v(0.75, 0.7, 0.8), v(side * 1, 0.86, 0), plate, M.Metal)
		k.block(v(0.5, 0.1, 0.72), v(side * 1.06, 0.62, 0), BRASS, M.Metal, 0, 0, side * -14)
		k.block(v(0.36, 0.5, 0.5), v(side * 0.5, 1, -0.05), edge)
	end
	k.block(v(0.14, 0.7, 0.1), v(0, 0.44, 0.46), BRASS, M.Metal)
	k.block(v(1.5, 0.14, 0.62), v(0, -1.14, 0), BLACK)
	return v(6, -22, 0)
end

function ITEMS.FieldShirt(k)
	local cloth, dark = rgb(150, 128, 92), rgb(112, 94, 66)
	k.block(v(1.4, 1.8, 0.5), v(0, -0.1, 0), cloth, M.Fabric)
	for _, side in ipairs({ -1, 1 }) do
		k.block(v(0.52, 1, 0.46), v(side * 0.94, 0.4, 0), cloth, M.Fabric, 0, 0, side * 24)
		k.block(v(0.56, 0.16, 0.5), v(side * 1.12, -0.02, 0), dark, M.Fabric, 0, 0, side * 24)
		k.block(v(0.44, 0.46, 0.06), v(side * 0.38, 0.28, 0.27), dark, M.Fabric)
		k.block(v(0.46, 0.14, 0.08), v(side * 0.38, 0.46, 0.28), cloth, M.Fabric)
		k.block(v(0.4, 0.2, 0.2), v(side * 0.2, 0.82, 0.22), dark, M.Fabric, 0, 0, side * 28)
	end
	k.block(v(0.08, 1.5, 0.04), v(0, -0.2, 0.27), dark, M.Fabric)
	for i = 0, 3 do
		k.cylinder(0.1, 0.06, "z", v(0, 0.36 - i * 0.4, 0.29), WHITE)
	end
	k.block(v(1.44, 0.12, 0.54), v(0, -0.96, 0), dark, M.Fabric)
	return v(6, -20, 0)
end

function ITEMS.TacticalGloves(k)
	for _, side in ipairs({ -1, 1 }) do
		local x = side * 0.6
		k.block(v(0.8, 0.8, 0.34), v(x, -0.1, 0), OLIVE_DARK, M.Fabric)
		for i = 0, 3 do
			local height = i == 0 and 0.44 or i == 3 and 0.46 or 0.56
			k.block(v(0.17, height, 0.26), v(x - 0.3 + i * 0.2, 0.3 + height / 2, 0), OLIVE_DARK, M.Fabric)
			k.block(v(0.18, 0.12, 0.3), v(x - 0.3 + i * 0.2, 0.32, 0.03), BLACK)
		end
		k.block(v(0.2, 0.56, 0.26), v(x - side * 0.5, 0.04, 0), OLIVE_DARK, M.Fabric, 0, 0, side * 32)
		k.block(v(0.6, 0.34, 0.12), v(x, 0.02, 0.18), BLACK, M.Rubber)
		k.block(v(0.84, 0.3, 0.4), v(x, -0.6, 0), BLACK, M.Fabric)
		k.block(v(0.3, 0.16, 0.06), v(x, -0.6, 0.22), BRASS)
	end
	return v(8, -18, 0)
end

-- What all pants have: waist, belt and legs.
local function pants(k, cloth, dark, material)
	k.block(v(1.4, 0.6, 0.66), v(0, 0.9, 0), cloth, material)
	k.block(v(1.46, 0.2, 0.72), v(0, 1.18, 0), BLACK)
	k.block(v(0.3, 0.22, 0.1), v(0, 1.18, 0.36), BRASS, M.Metal)
	for _, side in ipairs({ -1, 1 }) do
		k.block(v(0.64, 1.9, 0.62), v(side * 0.4, -0.25, 0), cloth, material, 0, 0, side * 3)
		k.block(v(0.66, 0.16, 0.66), v(side * 0.46, -1.14, 0), dark, material)
	end
	return v(6, -22, 0)
end

function ITEMS.CargoPants(k)
	local cloth, dark = rgb(96, 92, 70), rgb(72, 70, 54)
	for _, side in ipairs({ -1, 1 }) do
		k.block(v(0.5, 0.44, 0.14), v(side * 0.44, -0.34, 0.32), BLACK, M.Rubber)
		k.block(v(0.2, 0.56, 0.5), v(side * 0.78, 0.18, 0), dark, M.Fabric)
		k.block(v(0.24, 0.18, 0.54), v(side * 0.78, 0.42, 0), cloth, M.Fabric)
	end
	return pants(k, cloth, dark, M.Fabric)
end

function ITEMS.Jeans(k)
	local cloth, dark, worn = rgb(64, 92, 134), rgb(46, 68, 102), rgb(134, 160, 192)
	for _, side in ipairs({ -1, 1 }) do
		k.block(v(0.34, 0.06, 0.04), v(side * 0.5, 0.8, 0.33), rgb(214, 160, 84), nil, 0, 0, side * 24)
		k.block(v(0.42, 0.34, 0.04), v(side * 0.42, -0.3, 0.31), worn, M.Fabric)
		k.block(v(0.06, 1.8, 0.04), v(side * 0.74, -0.25, 0.1), dark, M.Fabric, 0, 0, side * 3)
	end
	-- A tear in one knee.
	k.block(v(0.36, 0.07, 0.06), v(0.42, -0.26, 0.31), rgb(206, 172, 140), nil, 0, 0, 8)
	k.block(v(0.28, 0.06, 0.06), v(0.44, -0.4, 0.31), rgb(206, 172, 140), nil, 0, 0, -6)
	return pants(k, cloth, dark, M.Fabric)
end

function ITEMS.CamoPants(k)
	local dark, light = OLIVE_DARK, rgb(150, 144, 104)
	for i, spot in ipairs({
		{ -0.5, 0.5, 0.3, 0.26 }, { -0.28, -0.1, 0.34, 0.2 }, { -0.56, -0.7, 0.28, 0.24 }, { 0.3, 0.36, 0.36, 0.2 },
		{ 0.56, -0.2, 0.26, 0.3 }, { 0.34, -0.8, 0.34, 0.22 }, { 0.1, 0.92, 0.4, 0.2 }, { -0.44, 0.9, 0.24, 0.18 },
	}) do
		k.block(v(spot[3], spot[4], 0.04), v(spot[1], spot[2], 0.33), i % 2 == 0 and dark or light, M.Fabric, 0, 0, i * 31)
	end
	for _, side in ipairs({ -1, 1 }) do
		k.block(v(0.16, 0.46, 0.44), v(side * 0.76, 0.1, 0), dark, M.Fabric)
	end
	return pants(k, OLIVE, dark, M.Fabric)
end

function ITEMS.CombatBoots(k)
	local leather = rgb(82, 60, 44)
	for _, side in ipairs({ -1, 1 }) do
		local x, z = side * 0.46, side * -0.12
		k.block(v(0.62, 1, 0.66), v(x, 0.34, z - 0.16), leather)
		k.block(v(0.64, 0.44, 1.2), v(x, -0.3, z + 0.12), leather)
		k.ellipsoid(v(0.66, 0.56, 0.6), v(x, -0.3, z + 0.62), leather)
		k.block(v(0.7, 0.16, 1.56), v(x, -0.56, z + 0.16), BLACK, M.Rubber)
		k.block(v(0.66, 0.16, 0.7), v(x, 0.86, z - 0.16), BLACK, M.Fabric)
		for i = 0, 3 do
			k.block(v(0.44, 0.06, 0.08), v(x, 0.6 - i * 0.22, z + 0.2), rgb(222, 206, 170))
		end
	end
	return v(16, -42, 0)
end

function ITEMS.Hoodie(k)
	local cloth, dark, lace = rgb(92, 54, 60), rgb(68, 38, 44), rgb(226, 222, 214)
	k.block(v(1.5, 1.8, 0.6), v(0, -0.1, 0), cloth, M.Fabric)
	for _, side in ipairs({ -1, 1 }) do
		k.block(v(0.5, 1.6, 0.52), v(side * 0.98, 0.02, 0), cloth, M.Fabric, 0, 0, side * 14)
		k.block(v(0.54, 0.18, 0.56), v(side * 1.17, -0.76, 0), dark, M.Fabric, 0, 0, side * 14)
		k.cylinder(0.06, 0.6, "y", v(side * 0.16, 0.42, 0.33), lace)
		k.block(v(0.3, 0.5, 0.06), v(side * 0.36, -0.5, 0.32), dark, M.Fabric, 0, 0, side * 18)
	end
	k.block(v(0.8, 0.6, 0.08), v(0, -0.5, 0.31), dark, M.Fabric)
	k.ellipsoid(v(1.1, 0.9, 0.8), v(0, 0.96, -0.12), dark, M.Fabric)
	k.ellipsoid(v(0.7, 0.5, 0.5), v(0, 0.94, 0.16), BLACK, M.Fabric)
	k.block(v(1.54, 0.16, 0.64), v(0, -0.98, 0), dark, M.Fabric)
	return v(6, -20, 0)
end

function ITEMS.BulletproofVest(k)
	local cloth, plate = rgb(44, 48, 58), rgb(62, 68, 80)
	k.block(v(1.8, 1.7, 0.6), v(0, -0.1, 0), cloth, M.Fabric)
	k.block(v(1.3, 0.4, 0.56), v(0, 0.92, 0), cloth, M.Fabric)
	k.block(v(1.4, 1.3, 0.16), v(0, 0.12, 0.34), plate, M.Fabric)
	k.block(v(1.2, 0.36, 0.06), v(0, 0.48, 0.44), rgb(214, 216, 220))
	k.block(v(0.86, 0.1, 0.04), v(0, 0.48, 0.46), BLACK)
	k.ellipsoid(v(1, 0.5, 0.7), v(0, 1.12, -0.04), plate, M.Fabric)
	for _, side in ipairs({ -1, 1 }) do
		k.ellipsoid(v(0.66, 0.9, 0.8), v(side * 0.98, 0.5, 0), plate, M.Fabric)
		k.block(v(0.36, 0.36, 0.5), v(side * 0.5, 1.1, 0), cloth, M.Fabric, 0, 0, side * -20)
		k.block(v(0.2, 0.36, 0.66), v(side * 0.86, -0.4, 0), BLACK, M.Fabric)
		k.block(v(0.5, 0.3, 0.12), v(side * 0.4, -0.3, 0.44), cloth, M.Fabric)
	end
	k.block(v(0.8, 0.56, 0.34), v(0, -1.06, 0.14), plate, M.Fabric)
	k.block(v(0.5, 0.3, 0.24), v(0, -1.42, 0.14), plate, M.Fabric)
	return v(6, -22, 0)
end

function ITEMS.KneePads(k)
	for _, side in ipairs({ -1, 1 }) do
		local x = side * 0.62
		k.block(v(0.86, 1.2, 0.3), v(x, 0, 0), OLIVE_DARK, M.Fabric)
		k.ellipsoid(v(0.86, 1, 0.6), v(x, 0.06, 0.16), BLACK, M.Rubber)
		for _, y in ipairs({ -0.12, 0.1, 0.32 }) do
			k.block(v(0.5, 0.06, 0.08), v(x, y, 0.45), GUN, nil)
		end
		for _, y in ipairs({ -0.48, 0.48 }) do
			k.block(v(1, 0.14, 0.4), v(x, y, -0.06), BLACK, M.Fabric)
			k.block(v(0.16, 0.2, 0.1), v(x + side * 0.4, y, 0.16), BRASS, M.Metal)
		end
	end
	return v(8, -22, 0)
end

function ITEMS.LegPlates(k)
	local plate, edge = rgb(96, 102, 112), rgb(66, 70, 78)
	for _, side in ipairs({ -1, 1 }) do
		local x = side * 0.5
		k.block(v(0.7, 1, 0.5), v(x, 0.72, 0), edge)
		k.block(v(0.62, 0.9, 0.18), v(x, 0.74, 0.28), plate, M.Metal, -6, side * 6, 0)
		k.block(v(0.64, 0.1, 0.22), v(x, 1.16, 0.28), BRASS, M.Metal)
		k.ellipsoid(v(0.74, 0.56, 0.6), v(x, 0.08, 0.16), plate, M.Metal)
		k.block(v(0.6, 1.1, 0.46), v(x, -0.62, 0), edge)
		k.block(v(0.5, 1, 0.18), v(x, -0.6, 0.26), plate, M.Metal, 4, side * 6, 0)
		k.block(v(0.1, 0.9, 0.1), v(x, -0.6, 0.36), BRASS, M.Metal)
		for _, y in ipairs({ 0.5, -0.4, -0.86 }) do
			k.block(v(0.74, 0.1, 0.52), v(x, y, -0.04), BLACK, M.Fabric)
		end
	end
	return v(6, -24, 0)
end

------------------------------------------------------------------------------- Ammo

function ITEMS.RifleAmmo(k)
	cartridge(k, v(-0.52, 0, 0), 0.4, 1.35, 0.28, 0.55, 0)
	cartridge(k, v(0.02, -0.06, 0.12), 0.4, 1.35, 0.28, 0.55, 0)
	cartridge(k, v(0.56, 0, 0), 0.4, 1.35, 0.28, 0.55, 0)
	return v(10, -14, -22)
end

function ITEMS.PistolAmmo(k)
	cartridge(k, v(-0.6, 0, 0), 0.5, 0.75, 0.48, 0.34, 0)
	cartridge(k, v(0.02, -0.05, 0.3), 0.5, 0.75, 0.48, 0.34, 0)
	cartridge(k, v(0.64, 0, 0), 0.5, 0.75, 0.48, 0.34, 0)
	return v(16, -14, 0)
end

function ITEMS.ShotgunShells(k)
	for i = -1, 1 do
		local base = v(i * 0.6, 0, i == 0 and 0.24 or 0)
		k.cylinder(0.54, 0.1, "y", base + v(0, 0.05, 0), BRASS, M.Metal)
		k.cylinder(0.5, 0.36, "y", base + v(0, 0.24, 0), BRASS, M.Metal)
		k.cylinder(0.48, 0.9, "y", base + v(0, 0.86, 0), RED)
		k.cylinder(0.42, 0.06, "y", base + v(0, 1.33, 0), rgb(120, 26, 26))
	end
	return v(16, -14, -12)
end

------------------------------------------------------------------------------- Medical

function ITEMS.FirstAidKit(k)
	k.block(v(1.9, 1.3, 0.7), v(0, 0, 0), RED)
	k.block(v(1.94, 0.06, 0.74), v(0, 0.22, 0), rgb(110, 24, 24))
	for _, x in ipairs({ -0.95, 0.95 }) do
		k.block(v(0.16, 1.34, 0.74), v(x, 0, 0), rgb(134, 30, 30))
	end
	k.block(v(0.66, 0.2, 0.06), v(0, -0.14, 0.36), WHITE)
	k.block(v(0.2, 0.66, 0.06), v(0, -0.14, 0.36), WHITE)
	for _, x in ipairs({ -0.6, 0.6 }) do
		k.block(v(0.2, 0.26, 0.1), v(x, 0.2, 0.36), STEEL, M.Metal)
	end
	k.block(v(0.1, 0.22, 0.16), v(-0.36, 0.74, 0), BLACK)
	k.block(v(0.1, 0.22, 0.16), v(0.36, 0.74, 0), BLACK)
	k.block(v(0.84, 0.12, 0.2), v(0, 0.88, 0), BLACK)
	return v(16, -26, 0)
end

function ITEMS.Bandage(k)
	k.cylinder(1.3, 0.8, "z", v(0, 0, 0), WHITE, M.Fabric)
	k.cylinder(0.95, 0.82, "z", v(0, 0, 0), rgb(214, 210, 198), M.Fabric)
	k.cylinder(0.8, 0.84, "z", v(0, 0, 0), WHITE, M.Fabric)
	k.cylinder(0.36, 0.86, "z", v(0, 0, 0), rgb(120, 112, 100), M.Fabric)
	k.block(v(0.9, 0.06, 0.8), v(0.44, -0.62, 0), WHITE, M.Fabric)
	k.block(v(0.36, 0.06, 0.8), v(1, -0.55, 0), WHITE, M.Fabric, 0, 0, 22)
	k.block(v(0.46, 0.08, 0.16), v(0, 0.64, 0), RED)
	k.block(v(0.16, 0.08, 0.46), v(0, 0.64, 0), RED)
	return v(24, -32, 0)
end

function ITEMS.Antidote(k)
	k.cylinder(0.4, 1.4, "y", v(0, 0, 0), rgb(206, 224, 226), M.Glass)
	k.cylinder(0.42, 0.85, "y", v(0, -0.24, 0), rgb(110, 240, 120))
	for i = 0, 3 do
		k.block(v(0.16, 0.04, 0.44), v(0.1, -0.5 + i * 0.22, 0), BLACK)
	end
	k.cylinder(0.5, 0.12, "y", v(0, 0.72, 0), GUN_DARK)
	k.block(v(0.8, 0.1, 0.3), v(0, 0.8, 0), GUN_DARK)
	k.cylinder(0.14, 0.6, "y", v(0, 1.1, 0), STEEL, M.Metal)
	k.cylinder(0.44, 0.1, "y", v(0, 1.4, 0), GUN_DARK)
	k.cylinder(0.3, 0.2, "y", v(0, -0.78, 0), GUN_DARK)
	k.cylinder(0.07, 0.6, "y", v(0, -1.1, 0), STEEL, M.Metal)
	return v(8, -18, -42)
end

------------------------------------------------------------------------------- Supplies

function ITEMS.CannedFood(k)
	k.cylinder(1.1, 1.4, "y", v(0, 0, 0), STEEL, M.Metal)
	k.cylinder(1.13, 0.95, "y", v(0, 0, 0), rgb(186, 78, 40))
	k.cylinder(1.14, 0.14, "y", v(0, 0.3, 0), rgb(238, 206, 110))
	k.cylinder(1.14, 0.14, "y", v(0, -0.3, 0), rgb(238, 206, 110))
	for _, y in ipairs({ -0.68, 0.68 }) do
		k.cylinder(1.18, 0.1, "y", v(0, y, 0), STEEL, M.Metal)
	end
	k.cylinder(0.96, 0.04, "y", v(0, 0.73, 0), rgb(128, 132, 138), M.Metal)
	k.block(v(0.16, 0.06, 0.44), v(0, 0.78, 0.2), WHITE, M.Metal, -10, 0, 0)
	k.block(v(0.4, 0.4, 0.06), v(0, 0, 0.55), rgb(238, 206, 110), nil, 0, 0, 45)
	return v(22, -16, 0)
end

function ITEMS.WaterBottle(k)
	k.cylinder(0.9, 1.4, "y", v(0, -0.2, 0), rgb(84, 160, 220), M.Glass)
	k.dome(v(0.9, 0.42, 0.9), v(0, 0.5, 0), rgb(84, 160, 220), M.Glass)
	k.cylinder(0.34, 0.3, "y", v(0, 0.92, 0), rgb(120, 190, 240), M.Glass)
	k.cylinder(0.42, 0.24, "y", v(0, 1.1, 0), WHITE)
	k.cylinder(0.92, 0.52, "y", v(0, -0.2, 0), rgb(236, 240, 244))
	k.cylinder(0.93, 0.12, "y", v(0, -0.2, 0), rgb(40, 96, 170))
	for _, y in ipairs({ -0.62, -0.78 }) do
		k.cylinder(0.94, 0.06, "y", v(0, y, 0), rgb(120, 190, 240), M.Glass)
	end
	return v(10, 0, -16)
end

function ITEMS.WorldMap(k)
	local paper, line = rgb(220, 196, 148), rgb(150, 116, 74)
	for i = -1, 1 do
		local tilt = i == 0 and 0 or i * 20
		local center = v(i * 0.78, 0, i == 0 and 0 or 0.14)
		local face = CFrame.new(center) * angles(0, -tilt, 0)
		local function on(size, x, y, z, color, rz)
			local piece = k.block(size, v(), color)
			piece.CFrame = face * CFrame.new(x, y, z) * angles(0, 0, rz)
		end
		on(v(0.82, 1.5, 0.06), 0, 0, 0, i == 0 and paper or rgb(204, 178, 130))
		on(v(0.6, 0.06, 0.04), 0, 0.4 - i * 0.14, 0.03, line, 24 * i + 12)
		on(v(0.5, 0.06, 0.04), 0.05, -0.36 + i * 0.1, 0.03, line, -20)
		on(v(0.24, 0.24, 0.04), -0.16, 0.02, 0.03, rgb(118, 142, 84), 30)
	end
	for _, rz in ipairs({ 45, -45 }) do
		k.block(v(0.42, 0.09, 0.05), v(0.14, 0.08, 0.06), RED, nil, 0, 0, rz)
	end
	return v(10, -18, -8)
end

function ITEMS.CarKey(k)
	k.block(v(0.8, 1, 0.26), v(0, 0.5, 0), BLACK)
	k.cylinder(0.8, 0.26, "z", v(0, 1, 0), BLACK)
	for _, y in ipairs({ 0.4, 0.76 }) do
		k.block(v(0.4, 0.22, 0.04), v(0, y, 0.14), GUN)
	end
	k.cylinder(0.14, 0.04, "z", v(0, 1.08, 0.14), rgb(255, 90, 80))
	k.block(v(0.34, 0.16, 0.16), v(0, -0.06, 0), STEEL, M.Metal)
	k.block(v(0.24, 1.2, 0.1), v(0, -0.7, 0), STEEL, M.Metal)
	for i = 0, 3 do
		k.block(v(0.12, 0.12, 0.1), v(0.14, -0.4 - i * 0.24, 0), STEEL, M.Metal, 0, 0, 45)
	end
	for i = 0, 11 do
		local turn = math.rad(i * 30)
		k.block(v(0.08, 0.2, 0.08), v(math.cos(turn) * 0.34, 1.55 + math.sin(turn) * 0.34, 0), BRASS, M.Metal, 0, 0, i * 30)
	end
	return v(8, -24, -34)
end

function ITEMS.Radio(k)
	k.block(v(0.95, 1.7, 0.5), v(0, 0, 0), GUN_DARK)
	k.block(v(1, 0.3, 0.54), v(0, -0.8, 0), BLACK)
	k.block(v(0.7, 0.4, 0.06), v(0, 0.48, 0.25), rgb(120, 230, 140))
	for i = 0, 3 do
		k.block(v(0.7, 0.07, 0.06), v(0, 0.08 - i * 0.16, 0.25), BLACK)
	end
	k.block(v(0.1, 0.5, 0.3), v(-0.52, 0.3, 0), RED)
	k.cylinder(0.14, 1.3, "y", v(-0.3, 1.4, 0), BLACK)
	k.cylinder(0.2, 0.24, "y", v(-0.3, 0.92, 0), BLACK)
	k.cylinder(0.24, 0.2, "y", v(0.26, 0.92, 0), GUN)
	return v(8, -26, -10)
end

-- A dark medal with a star.
function ITEMS.BranchSpin(k)
	local night, glow = rgb(24, 34, 66), rgb(120, 190, 255)
	k.cylinder(1.8, 0.2, "z", v(0, 0, 0), STEEL, M.Metal)
	k.cylinder(1.56, 0.24, "z", v(0, 0, 0), glow, M.Neon)
	k.cylinder(1.46, 0.28, "z", v(0, 0, 0), night)
	for _, turn in ipairs({ 0, 90 }) do
		k.block(v(0.16, 1.1, 0.12), v(0, 0, 0.16), WHITE, M.Neon, 0, 0, turn)
	end
	k.block(v(0.36, 0.36, 0.14), v(0, 0, 0.16), WHITE, M.Neon, 0, 0, 45)
	for _, place in ipairs({ v(0.4, 0.42, 0.14), v(-0.42, 0.36, 0.14), v(-0.36, -0.42, 0.14), v(0.44, -0.34, 0.14) }) do
		k.block(v(0.1, 0.1, 0.06), place, glow, M.Neon, 0, 0, 45)
	end
	return v(4, -24, 6)
end

function ITEMS.DeathToken(k)
	k.cylinder(1.8, 0.2, "z", v(0, 0, 0), rgb(160, 118, 42), M.Metal)
	k.cylinder(1.6, 0.24, "z", v(0, 0, 0), BRASS, M.Metal)
	k.cylinder(1.4, 0.26, "z", v(0, 0, 0), rgb(120, 84, 30), M.Metal)
	local bone = rgb(244, 224, 170)
	k.ellipsoid(v(0.86, 0.8, 0.3), v(0, 0.14, 0.16), bone)
	k.block(v(0.5, 0.36, 0.16), v(0, -0.28, 0.16), bone)
	for _, x in ipairs({ -0.19, 0.19 }) do
		k.cylinder(0.24, 0.1, "z", v(x, 0.1, 0.28), BLACK)
	end
	k.block(v(0.1, 0.14, 0.1), v(0, -0.1, 0.28), BLACK, nil, 0, 0, 45)
	for _, x in ipairs({ -0.12, 0, 0.12 }) do
		k.block(v(0.03, 0.22, 0.04), v(x, -0.36, 0.24), BLACK)
	end
	return v(4, -24, 6)
end

-------------------------------------------------------------------------------

local function replace(parent, instance)
	local previous = parent:FindFirstChild(instance.Name)
	if previous then
		previous:Destroy()
	end
	instance.Parent = parent
end

local function buildModel(id)
	local model = Instance.new("Model")
	model.Name = id
	model:SetAttribute("IconAngles", ITEMS[id](newKit(model)))
	model.WorldPivot = CFrame.new()
	return model
end

-- All of them, or only the one with that id.
function Builder.Install(onlyId)
	if onlyId then
		replace(ReplicatedStorage.ItemModels, buildModel(onlyId))
		return
	end
	local folder = Instance.new("Folder")
	folder.Name = "ItemModels"
	for id in pairs(ITEMS) do
		buildModel(id).Parent = folder
	end
	-- The models that are not made here are kept.
	local previous = ReplicatedStorage:FindFirstChild(folder.Name)
	for _, model in ipairs(previous and previous:GetChildren() or {}) do
		if not folder:FindFirstChild(model.Name) then
			model.Parent = folder
		end
	end
	replace(ReplicatedStorage, folder)
end

return Builder
