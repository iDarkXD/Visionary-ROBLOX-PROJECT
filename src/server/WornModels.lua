--[[
	WornModels (ModuleScript, server only)

	What things look like on the body of whoever wears or carries them (see Wardrobe).

		WornModels.Wear("Hoodie", withVest?)    -- A model, or nil if it would not be seen. withVest: for
		                                        -- backpacks, whether they go over a vest.
		WornModels.Stow("M4A1", place, build?)  -- A weapon put away: a name of PLACES. build: see WeaponBuild.
		WornModels.Attach(model, character)     -- Puts any of them on. The model is not parented.

	Clothes of the kit are a Shirt or Pants (the cloth, over the body) and a few parts (hood, cuffs...).
	Attach puts a copy of their Shirt or Pants in the character, which goes when the model does.

	The parts of these models are where they would be on a body that stands at the origin looking to
	-Z (see Body), and have the attribute "Limb": the part of the body that they go with, or a name
	of LIMBS, which is as many of them as it bends in.

	TODO: decision pending (the team's own models). These are blocks, to test with. To replace
	one, put in ReplicatedStorage.WornModels a model made like that, named as the item.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Body = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Body"))
local ItemCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ItemCatalog"))
local WeaponBuild = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("WeaponBuild"))
local WeaponLook = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("WeaponLook"))

local WornModels = {}

-- The middle of each limb on that body, and how big it is.
local LIMBS = {
	Head = CFrame.new(0, 1.5, 0),
	Torso = CFrame.identity,
	["Right Arm"] = CFrame.new(1.5, 0, 0),
	["Left Arm"] = CFrame.new(-1.5, 0, 0),
	["Right Leg"] = CFrame.new(0.5, -2, 0),
	["Left Leg"] = CFrame.new(-0.5, -2, 0),
}
local SIZES = { Torso = Vector3.new(2, 2, 1) }
local LIMB_SIZE = Vector3.new(1, 2, 1)

-- The parts that each limb has, from the top, and the joints between them.
local PIECES = { Head = { "Head" }, Torso = { "UpperTorso", "Waist", "LowerTorso" } }
for _, side in ipairs({ "Right", "Left" }) do
	PIECES[side .. " Arm"] = { side .. "UpperArm", side .. "Elbow", side .. "LowerArm", side .. "Wrist", side .. "Hand" }
	PIECES[side .. " Leg"] = { side .. "UpperLeg", side .. "Knee", side .. "LowerLeg", side .. "Ankle", side .. "Foot" }
end
-- Where clothes are cut, for the limb to bend; and where, besides, there is something round that
-- closes the cut.
local CUT = { Elbow = true, Knee = true, Ankle = true }
local ROUND = { Elbow = true, Knee = true }
local SMALLEST = 0.12 -- Anything shorter is not worth cutting.
local ROUND_SIZE = 0.99 -- Not seen while the limb is straight.

local function pieceAt(limb, height)
	local pieces = PIECES[limb]
	for i = 2, #pieces, 2 do
		if height > Body.JOINTS[pieces[i]].at.Y then
			return pieces[i - 1]
		end
	end
	return pieces[#pieces]
end

local M = Enum.Material
local rgb, v = Color3.fromRGB, Vector3.new

local BLACK, STEEL_EDGE, STEEL = rgb(40, 42, 46), rgb(66, 70, 78), rgb(96, 102, 112)
local BRASS, OLIVE, OLIVE_DARK = rgb(226, 172, 70), rgb(104, 110, 74), rgb(76, 82, 56)

local SIDES = { Right = 1, Left = -1 }

local function turn(x, y, z)
	return CFrame.Angles(math.rad(x), math.rad(y), math.rad(z))
end

------------------------------------------------------------------------------- Clothes

-- What clothes are made with. Positions are seen from the limb: x to the right, y up, -z ahead.
local function newKit(model)
	local kit = {}

	local function newPart(piece, cframe, size, color, material)
		local part = Instance.new("Part")
		part.Name = piece
		part.Size = size
		part.CFrame = cframe
		part.Color = color
		part.Material = material or M.Fabric
		part:SetAttribute("Limb", piece)
		part.Parent = model
		return part
	end

	-- If it is as straight as the limb, it is cut where this one bends.
	function kit.block(limb, position, size, color, material, rotation)
		local place = LIMBS[limb] * CFrame.new(position)
		if rotation then
			newPart(pieceAt(limb, place.Y), place * rotation, size, color, material)
			return
		end
		local pieces = PIECES[limb]
		local top, bottom = place.Y + size.Y / 2, place.Y - size.Y / 2
		local function add(low)
			local height = (top + low) / 2
			newPart(pieceAt(limb, height), CFrame.new(place.X, height, place.Z), v(size.X, top - low, size.Z), color, material)
		end
		for i = 2, #pieces, 2 do
			local y = Body.JOINTS[pieces[i]].at.Y
			if CUT[pieces[i]:match("%u%l+$")] and y < top - SMALLEST and y > bottom + SMALLEST then
				add(y)
				top = y
			end
		end
		add(bottom)
	end

	-- All around a limb, `thick` studs over it, from one height to another: 0 is the lowest part
	-- of the limb and 1 the highest.
	function kit.shell(limb, thick, from, to, color, material)
		local size = SIZES[limb] or LIMB_SIZE
		local low = (from - 0.5) * size.Y - (from == 0 and thick or 0)
		local high = (to - 0.5) * size.Y + (to == 1 and thick or 0)
		local width, depth = size.X + 2 * thick, size.Z + 2 * thick
		kit.block(limb, v(0, (low + high) / 2, 0), v(width, high - low, depth), color, material)
		local middle, pieces = LIMBS[limb].Position, PIECES[limb]
		for i = 2, #pieces, 2 do
			local y = Body.JOINTS[pieces[i]].at.Y
			if ROUND[pieces[i]:match("%u%l+$")] and y < middle.Y + high - SMALLEST and y > middle.Y + low + SMALLEST then
				local part = newPart(pieces[i + 1], CFrame.new(middle.X, y, middle.Z), v(width, depth, depth) * ROUND_SIZE, color, material)
				part.Shape = Enum.PartType.Cylinder
			end
		end
	end

	-- fn(limb, sign) for the limb of each side: "Arm" or "Leg".
	function kit.both(kind, fn)
		for side, sign in pairs(SIDES) do
			fn(side .. " " .. kind, sign)
		end
	end

	return kit
end

local CLOTHES = {}

function CLOTHES.FieldShirt(k)
	local cloth, dark = rgb(150, 128, 92), rgb(112, 94, 66)
	k.shell("Torso", 0.04, 0, 1, cloth)
	k.block("Torso", v(0, 0, -0.55), v(0.1, 1.9, 0.04), dark)
	k.both("Arm", function(arm, sign)
		k.shell(arm, 0.05, 0.3, 1, cloth)
		k.shell(arm, 0.07, 0.3, 0.38, dark)
		k.block("Torso", v(sign * 0.5, 0.35, -0.56), v(0.5, 0.5, 0.06), dark)
	end)
end

function CLOTHES.Hoodie(k)
	local cloth, dark, lace = rgb(92, 54, 60), rgb(68, 38, 44), rgb(226, 222, 214)
	k.shell("Torso", 0.07, 0, 1, cloth)
	k.shell("Torso", 0.09, 0, 0.08, dark)
	k.block("Torso", v(0, -0.5, -0.6), v(1.2, 0.6, 0.08), dark)
	k.block("Torso", v(0, 1.02, 0.42), v(1.3, 0.5, 0.5), dark, nil, turn(-14, 0, 0))
	k.both("Arm", function(arm, sign)
		k.shell(arm, 0.08, 0.14, 1, cloth)
		k.shell(arm, 0.1, 0.14, 0.22, dark)
		k.block("Torso", v(sign * 0.16, 0.6, -0.59), v(0.06, 0.6, 0.06), lace)
	end)
end

function CLOTHES.TacticalVest(k)
	k.shell("Torso", 0.12, 0.1, 0.9, OLIVE_DARK)
	k.shell("Torso", 0.14, 0.03, 0.11, BLACK)
	k.block("Torso", v(0, 0.1, 0.66), v(1.5, 1.2, 0.1), OLIVE)
	k.block("Torso", v(-0.62, 0.5, -0.7), v(0.26, 0.5, 0.2), BLACK, M.SmoothPlastic)
	for _, x in ipairs({ -0.62, 0, 0.62 }) do
		k.block("Torso", v(x, -0.42, -0.72), v(0.5, 0.62, 0.26), OLIVE)
		k.block("Torso", v(x, -0.18, -0.74), v(0.52, 0.2, 0.28), rgb(122, 128, 88))
	end
	for _, sign in pairs(SIDES) do
		k.block("Torso", v(sign * 0.62, 0.94, 0), v(0.4, 0.22, 1.24), BLACK)
	end
end

function CLOTHES.BulletproofVest(k)
	local cloth, plate = rgb(44, 48, 58), rgb(62, 68, 80)
	k.shell("Torso", 0.12, 0.08, 0.94, cloth)
	for _, z in ipairs({ -0.68, 0.68 }) do
		k.block("Torso", v(0, 0.1, z), v(1.5, 1.3, 0.14), plate)
		k.block("Torso", v(0, 0.46, z * 1.12), v(1.1, 0.28, 0.04), rgb(214, 216, 220), M.SmoothPlastic)
	end
	k.block("Torso", v(0, 1, 0), v(1.5, 0.24, 1.16), plate)
	k.both("Arm", function(arm)
		k.block(arm, v(0, 0.78, 0), v(1.18, 0.56, 1.18), plate)
	end)
end

function CLOTHES.TacticalGloves(k)
	k.both("Arm", function(arm)
		k.shell(arm, 0.06, 0, 0.24, OLIVE_DARK)
		k.shell(arm, 0.09, 0.22, 0.3, BLACK)
		k.block(arm, v(0, -0.82, -0.56), v(0.8, 0.24, 0.1), BLACK, M.Rubber)
	end)
end

-- What all pants have.
local function pants(k, cloth, dark)
	k.shell("Torso", 0.03, 0, 0.1, cloth)
	k.shell("Torso", 0.05, 0.06, 0.14, BLACK)
	k.block("Torso", v(0, -0.8, -0.56), v(0.3, 0.2, 0.06), BRASS, M.Metal)
	k.both("Leg", function(leg)
		k.shell(leg, 0.03, 0.1, 1, cloth)
		k.shell(leg, 0.05, 0.1, 0.16, dark)
	end)
end

function CLOTHES.Jeans(k)
	pants(k, rgb(64, 92, 134), rgb(46, 68, 102))
	k.both("Leg", function(leg, sign)
		k.block(leg, v(0, 0, -0.53), v(0.6, 0.45, 0.04), rgb(134, 160, 192))
		k.block(leg, v(sign * 0.53, 0, 0), v(0.04, 1.7, 0.1), rgb(46, 68, 102))
	end)
end

function CLOTHES.CamoPants(k)
	pants(k, OLIVE, OLIVE_DARK)
	local light = rgb(150, 144, 104)
	k.both("Leg", function(leg, sign)
		for i, spot in ipairs({ v(-0.2, 0.6, -0.53), v(0.22, 0.1, -0.53), v(-0.15, -0.4, -0.53), v(0.1, 0.4, 0.53), v(-0.2, -0.2, 0.53) }) do
			k.block(leg, spot, v(0.45, 0.3, 0.04), i % 2 == 0 and light or OLIVE_DARK, nil, turn(0, 0, i * 31))
		end
		k.block(leg, v(sign * 0.53, 0.3, 0.1), v(0.04, 0.4, 0.5), OLIVE_DARK, nil, turn(20, 0, 0))
		k.block(leg, v(sign * 0.53, -0.3, -0.1), v(0.04, 0.3, 0.45), light, nil, turn(-25, 0, 0))
	end)
end

function CLOTHES.CargoPants(k)
	local cloth, dark = rgb(96, 92, 70), rgb(72, 70, 54)
	pants(k, cloth, dark)
	k.both("Leg", function(leg, sign)
		k.block(leg, v(sign * 0.57, 0.2, 0.05), v(0.16, 0.6, 0.62), dark)
		k.block(leg, v(sign * 0.6, 0.44, 0.05), v(0.16, 0.2, 0.66), cloth)
		k.block(leg, v(0, -0.02, -0.54), v(0.8, 0.46, 0.08), BLACK, M.Rubber)
	end)
end

function CLOTHES.KneePads(k)
	k.both("Leg", function(leg)
		k.shell(leg, 0.06, 0.4, 0.45, BLACK)
		k.shell(leg, 0.06, 0.6, 0.65, BLACK)
		k.block(leg, v(0, 0.05, -0.58), v(0.84, 0.66, 0.14), OLIVE_DARK)
		k.block(leg, v(0, 0.05, -0.66), v(0.6, 0.5, 0.16), BLACK, M.Rubber)
	end)
end

function CLOTHES.LegPlates(k)
	k.both("Leg", function(leg)
		k.shell(leg, 0.06, 0.28, 0.33, BLACK)
		k.shell(leg, 0.06, 0.74, 0.79, BLACK)
		k.block(leg, v(0, 0.52, -0.6), v(0.9, 0.8, 0.16), STEEL, M.Metal)
		k.block(leg, v(0, 0.92, -0.62), v(0.92, 0.1, 0.16), BRASS, M.Metal)
		k.block(leg, v(0, 0.04, -0.64), v(0.74, 0.3, 0.2), STEEL_EDGE, M.Metal)
		k.block(leg, v(0, -0.42, -0.6), v(0.84, 0.64, 0.16), STEEL, M.Metal)
	end)
end

function CLOTHES.CombatBoots(k)
	local leather = rgb(82, 60, 44)
	k.both("Leg", function(leg)
		k.shell(leg, 0.07, 0, 0.32, leather, M.Leather)
		k.shell(leg, 0.1, 0.3, 0.36, BLACK)
		k.block(leg, v(0, -0.78, -0.64), v(1.04, 0.46, 0.3), leather, M.Leather)
		k.block(leg, v(0, -0.99, -0.12), v(1.18, 0.12, 1.5), BLACK, M.Rubber)
	end)
end

-- Not an item: what zombies have on.
function CLOTHES.Zombie(k)
	local shirt = ({ rgb(84, 82, 74), rgb(92, 74, 62), rgb(66, 78, 88) })[math.random(3)]
	local trousers = ({ rgb(52, 54, 60), rgb(70, 62, 50) })[math.random(2)]
	local blood, flesh = rgb(92, 16, 14), rgb(120, 34, 30)
	k.shell("Torso", 0.05, 0.12, 1, shirt)
	for _, rag in ipairs({ { -0.75, 0.5 }, { -0.2, 0.3 }, { 0.3, 0.55 }, { 0.8, 0.25 } }) do
		k.block("Torso", v(rag[1], -0.76 - rag[2] / 2, -0.53), v(0.42, rag[2], 0.05), shirt)
		k.block("Torso", v(rag[1], -0.76 - rag[2] / 3, 0.53), v(0.42, rag[2] * 0.7, 0.05), shirt)
	end
	k.shell("Right Arm", 0.06, 0.55, 1, shirt)
	k.shell("Left Arm", 0.06, 0.78, 1, shirt)
	k.shell("Right Leg", 0.04, 0.22, 1, trousers)
	k.shell("Left Leg", 0.04, 0.5, 1, trousers)
	k.shell("Torso", 0.03, 0, 0.14, trousers)
	-- Wounds.
	k.block("Torso", v(0.35, 0.2, -0.56), v(0.7, 0.5, 0.04), blood, M.SmoothPlastic, turn(0, 0, 24))
	k.block("Torso", v(0.35, 0.2, -0.58), v(0.4, 0.2, 0.04), flesh, M.SmoothPlastic, turn(0, 0, 24))
	k.block("Left Arm", v(-0.5, -0.1, 0), v(0.06, 0.6, 0.4), blood, M.SmoothPlastic, turn(18, 0, 0))
	k.block("Left Leg", v(0.1, -0.3, -0.5), v(0.5, 0.4, 0.06), blood, M.SmoothPlastic, turn(0, 0, -16))
	-- The face.
	k.block("Head", v(0, -0.26, -0.57), v(0.5, 0.18, 0.1), rgb(40, 12, 10), M.SmoothPlastic, turn(0, 0, 6))
	k.block("Head", v(0.42, 0.18, -0.46), v(0.3, 0.5, 0.2), flesh, M.SmoothPlastic, turn(0, -24, 14))
	for _, sign in pairs(SIDES) do
		k.block("Head", v(sign * 0.23, 0.12, -0.56), v(0.26, 0.24, 0.1), rgb(26, 20, 18), M.SmoothPlastic)
		k.block("Head", v(sign * 0.23, 0.12, -0.6), v(0.13, 0.1, 0.06), rgb(255, 196, 70), M.Neon)
	end
end

-- Nor this: what the Juggernaut has on, a suit against bombs with steel over it.
function CLOTHES.Juggernaut(k)
	local suit, suitDark, rust = rgb(74, 78, 66), rgb(52, 55, 47), rgb(104, 66, 46)
	local blood, hazard, eyes = rgb(92, 16, 14), rgb(206, 158, 46), rgb(255, 54, 34)
	k.shell("Torso", 0.22, 0, 1, suit)
	k.shell("Torso", 0.28, 0.02, 0.16, BLACK)
	k.block("Torso", v(0, 1.02, 0), v(1.7, 0.5, 1.5), suitDark) -- The collar.
	-- The plates, with a hazard stripe across the chest.
	k.block("Torso", v(0, 0.34, -0.8), v(2, 1.1, 0.26), STEEL_EDGE, M.CorrodedMetal)
	k.block("Torso", v(0, -0.46, -0.78), v(1.7, 0.5, 0.22), STEEL, M.Metal)
	for i = -2, 2 do
		k.block("Torso", v(i * 0.38, 0.62, -0.945), v(0.16, 0.36, 0.03), i % 2 == 0 and hazard or BLACK, M.SmoothPlastic, turn(0, 0, -32))
	end
	k.block("Torso", v(0.5, 0, -0.945), v(0.7, 0.5, 0.03), blood, M.SmoothPlastic, turn(0, 0, 28))
	k.block("Torso", v(0, 0.2, 0.82), v(1.9, 1.5, 0.3), STEEL_EDGE, M.CorrodedMetal)
	for _, x in ipairs({ -0.6, 0.6 }) do
		k.block("Torso", v(x, 0.3, 1.1), v(0.6, 1.5, 0.5), rust, M.CorrodedMetal)
		k.block("Torso", v(x, 1.1, 1.1), v(0.3, 0.2, 0.3), BLACK, M.Metal)
	end
	k.both("Arm", function(arm, sign)
		k.shell(arm, 0.16, 0.16, 1, suit)
		k.shell(arm, 0.22, 0.46, 0.54, suitDark)
		k.shell(arm, 0.2, 0, 0.2, BLACK)
		k.block(arm, v(sign * 0.22, 0.86, 0), v(1.6, 0.9, 1.7), STEEL_EDGE, M.CorrodedMetal, turn(0, 0, sign * -14))
		k.block(arm, v(sign * 0.3, 1.32, 0), v(1.3, 0.16, 1.4), rust, M.CorrodedMetal, turn(0, 0, sign * -14))
		for _, z in ipairs({ -0.45, 0.45 }) do
			k.block(arm, v(sign * 0.75, 1.36, z), v(0.2, 0.7, 0.2), STEEL, M.Metal, turn(0, 0, sign * -30))
		end
		k.block(arm, v(sign * 0.5, -0.3, 0), v(0.2, 0.7, 1.1), STEEL, M.Metal)
		k.block(arm, v(0, -0.9, -0.62), v(1, 0.3, 0.2), STEEL, M.Metal)
	end)
	k.both("Leg", function(leg, sign)
		k.shell(leg, 0.16, 0.1, 1, suit)
		k.shell(leg, 0.22, 0, 0.18, BLACK)
		k.block(leg, v(sign * 0.06, 0.5, -0.68), v(1, 0.9, 0.2), STEEL_EDGE, M.CorrodedMetal)
		k.block(leg, v(0, -0.1, -0.72), v(0.8, 0.36, 0.26), hazard, M.Metal)
		k.block(leg, v(0, -0.6, -0.66), v(0.9, 0.5, 0.18), STEEL, M.Metal)
		k.block(leg, v(0, -0.94, -0.2), v(1.36, 0.24, 1.9), BLACK, M.Metal)
	end)
	-- A helmet like a furnace, with the fire inside.
	k.block("Head", v(0, 0.06, 0), v(1.5, 1.4, 1.5), STEEL_EDGE, M.CorrodedMetal)
	k.block("Head", v(0, 0.78, 0), v(1.2, 0.2, 1.2), STEEL, M.Metal)
	k.block("Head", v(0, 0.14, -0.72), v(1.2, 0.36, 0.16), BLACK, M.SmoothPlastic)
	k.block("Head", v(0, -0.36, -0.8), v(1, 0.5, 0.2), STEEL, M.Metal)
	for i = -1, 1 do
		k.block("Head", v(i * 0.26, -0.36, -0.92), v(0.1, 0.36, 0.04), BLACK, M.SmoothPlastic)
	end
	for _, sign in pairs(SIDES) do
		k.block("Head", v(sign * 0.28, 0.14, -0.79), v(0.34, 0.12, 0.08), eyes, M.Neon)
		k.block("Head", v(sign * 0.82, -0.1, 0.1), v(0.26, 0.7, 0.7), rust, M.CorrodedMetal)
	end
end

------------------------------------------------------------------------------- Things with a model of their own

local ITEM_MODELS = "ItemModels"
-- Of what is worn: its size and where it goes. The models look to +Z.
local FACING = turn(0, 180, 0)
local AS_ITS_MODEL = {
	CombatHelmet = { scale = 0.8, limb = "Head", at = CFrame.new(0, 1.62, 0) * FACING },
	GasMask = { scale = 0.85, limb = "Head", at = CFrame.new(0, 1.5, 0) * FACING },
	NightVision = { scale = 0.5, limb = "Head", at = CFrame.new(0, 1.5, -0.75) * FACING },
	Backpack = { scale = 0.8, limb = "UpperTorso", at = CFrame.new(0, 0, 0.85) },
}

local WEAPON_SCALE = 0.62 -- As in the hands.
-- Where weapons go when they are not in the hands. The models point to +X.
local PLACES = { -- at: from the middle of the body.
	Back1 = { limb = "UpperTorso", at = CFrame.new(-0.1, 0.15, 0.82) * turn(0, 0, 130) * turn(180, 0, 0) },
	Back2 = { limb = "UpperTorso", at = CFrame.new(0.1, 0.15, 1.02) * turn(0, 0, 50) },
	-- On both sides of a backpack.
	Pack1 = { limb = "UpperTorso", at = CFrame.new(1, 0.45, 0.95) * turn(0, 180, 0) * turn(0, 0, 90) },
	Pack2 = { limb = "UpperTorso", at = CFrame.new(-1, 0.45, 0.95) * turn(0, 0, 90) },
	Thigh = { limb = "RightUpperLeg", at = CFrame.new(1.12, -1.5, -0.05) * turn(0, 90, 0) * turn(0, 0, -90) },
	Hip = { limb = "LowerTorso", at = CFrame.new(-1.08, -1.2, 0.25) * turn(0, -90, 0) * turn(0, 0, -55) },
}

local function fromItemModel(itemId, scale, limb, cframe, build)
	local folder = ReplicatedStorage:FindFirstChild(ITEM_MODELS)
	local template = folder and folder:FindFirstChild(itemId)
	if not template then
		return nil
	end
	local model = template:Clone()
	if ItemCatalog.ITEMS[itemId] and ItemCatalog.ITEMS[itemId].attack then
		WeaponLook.Dress(model, itemId, build or WeaponBuild.Of({ id = itemId }))
	end
	model:ScaleTo(model:GetScale() * scale) -- Times its own: see HeldItem.
	model:PivotTo(cframe)
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			part:SetAttribute("Limb", limb)
		end
	end
	return model
end

-------------------------------------------------------------------------------

-- Backpacks of the kit have two sets of straps: "Fit" = "Body" without a vest, "Vest" with one.
-- Over a vest, the pack also goes VestOffset studs further back (+Z: the body looks to -Z).
local function fitPack(model, withVest)
	local offset = model:GetAttribute("VestOffset")
	if not offset then
		return
	end
	local was = model:GetAttribute("WithVest") == true
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			local fit = part:GetAttribute("Fit")
			if fit and (fit == "Vest") ~= withVest then
				part:Destroy()
				continue
			end
			if fit then
				part.Transparency = 0
			end
			if was ~= withVest then
				part.CFrame += Vector3.new(0, 0, withVest and offset or -offset)
			end
		end
	end
	model:SetAttribute("WithVest", withVest)
end

function WornModels.Wear(itemId, withVest)
	local folder = ReplicatedStorage:FindFirstChild("WornModels")
	local own = folder and folder:FindFirstChild(itemId)
	if own then
		local model = own:Clone()
		fitPack(model, withVest == true)
		return model
	end
	local info = AS_ITS_MODEL[itemId]
	if info then
		return fromItemModel(itemId, info.scale, info.limb, info.at)
	elseif CLOTHES[itemId] then
		local model = Instance.new("Model")
		CLOTHES[itemId](newKit(model))
		return model
	end
	return nil
end

function WornModels.Stow(itemId, placeName, build)
	local place = PLACES[placeName]
	local item = ItemCatalog.ITEMS[itemId]
	return fromItemModel(itemId, WEAPON_SCALE * (item and item.scale or 1), place.limb, place.at, build)
end

local CLOTH = { Shirt = true, Pants = true, ShirtGraphic = true }

function WornModels.Attach(model, character)
	for _, layer in ipairs(model:GetChildren()) do
		if CLOTH[layer.ClassName] then
			local copy = layer:Clone()
			copy.Name = "Worn" .. layer.ClassName
			copy.Parent = character
			model.Destroying:Once(function()
				copy:Destroy()
			end)
		end
	end
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			local name = part:GetAttribute("Limb")
			if LIMBS[name] then
				name = pieceAt(name, part.Position.Y)
			end
			local limb, rest = character:FindFirstChild(name), Body.REST[name]
			if not limb or not rest then
				part:Destroy()
				continue
			end
			part.Anchored = false
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
			part.Massless = true
			local weld = Instance.new("Weld")
			weld.Part0, weld.Part1 = limb, part
			weld.C0 = CFrame.new(-rest) * part.CFrame
			weld.Parent = part
		end
	end
end

return WornModels
