--[[
	WornModels (ModuleScript, server only)

	What things look like on the body of whoever wears or carries them (see Wardrobe).

		WornModels.Wear("Hoodie")               -- A model, or nil if it would not be seen.
		WornModels.Stow("AssaultRifle", place)  -- A weapon put away: a name of PLACES.
		WornModels.Attach(model, character)     -- Puts any of them on. The model is not parented.
		WornModels.COVERS[itemId]               -- Accessories of the avatar that it hides.

	The parts of these models have the attribute "Limb", the part of the body they go with, and
	are where they would be on a body that stands at the origin looking to -Z.

	TODO: decision pending (the team's own models). These are blocks, to test with. To replace
	one, put in ReplicatedStorage.WornModels a model made like that, named as the item.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local WornModels = {}

-- Where each limb is on that body, and how big.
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

WornModels.COVERS = {
	CombatHelmet = { Hat = true, Hair = true },
	GasMask = { Face = true, Hat = true },
	NightVision = { Face = true, Hat = true },
}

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

	function kit.block(limb, position, size, color, material, rotation)
		local part = Instance.new("Part")
		part.Name = limb
		part.Size = size
		part.CFrame = LIMBS[limb] * CFrame.new(position) * (rotation or CFrame.identity)
		part.Color = color
		part.Material = material or M.Fabric
		part:SetAttribute("Limb", limb)
		part.Parent = model
	end

	-- All around a limb, `thick` studs over it, from one height to another: 0 is the lowest part
	-- of the limb and 1 the highest.
	function kit.shell(limb, thick, from, to, color, material)
		local size = SIZES[limb] or LIMB_SIZE
		local low = (from - 0.5) * size.Y - (from == 0 and thick or 0)
		local high = (to - 0.5) * size.Y + (to == 1 and thick or 0)
		kit.block(limb, v(0, (low + high) / 2, 0), v(size.X + 2 * thick, high - low, size.Z + 2 * thick), color, material)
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

function CLOTHES.ChestPlate(k)
	k.block("Torso", v(0, 0.15, 0.72), v(1.8, 1.5, 0.16), STEEL, M.Metal)
	k.block("Torso", v(0, 0.2, -0.64), v(1.9, 1.5, 0.1), STEEL_EDGE, M.Metal)
	k.block("Torso", v(0, -0.42, -0.71), v(1.5, 0.4, 0.14), STEEL, M.Metal)
	k.block("Torso", v(0, 0.4, -0.84), v(0.14, 0.7, 0.06), BRASS, M.Metal)
	k.shell("Torso", 0.16, 0.02, 0.1, BLACK)
	k.both("Arm", function(arm, sign)
		k.block("Torso", v(sign * 0.47, 0.42, -0.74), v(0.88, 0.8, 0.18), STEEL, M.Metal, turn(0, sign * -8, 0))
		k.block(arm, v(sign * 0.06, 0.84, 0), v(1.24, 0.5, 1.24), STEEL, M.Metal)
		k.block(arm, v(sign * 0.06, 0.6, 0), v(1.28, 0.1, 1.28), BRASS, M.Metal)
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

------------------------------------------------------------------------------- Things with a model of their own

local ITEM_MODELS = "ItemModels"
-- Of what is worn: its size and where it goes. The models look to +Z.
local FACING = turn(0, 180, 0)
local AS_ITS_MODEL = {
	CombatHelmet = { scale = 0.8, limb = "Head", at = CFrame.new(0, 0.12, 0) * FACING },
	GasMask = { scale = 0.85, limb = "Head", at = FACING },
	NightVision = { scale = 0.5, limb = "Head", at = CFrame.new(0, 0, -0.75) * FACING },
	Backpack = { scale = 0.8, limb = "Torso", at = CFrame.new(0, 0, 0.85) },
}

local WEAPON_SCALE = 0.62 -- As in the hands.
-- Where weapons go when they are not in the hands. The models point to +X.
local PLACES = {
	Back1 = { limb = "Torso", at = CFrame.new(-0.1, 0.15, 0.82) * turn(0, 0, 130) * turn(180, 0, 0) },
	Back2 = { limb = "Torso", at = CFrame.new(0.1, 0.15, 1.02) * turn(0, 0, 50) },
	-- On both sides of a backpack.
	Pack1 = { limb = "Torso", at = CFrame.new(1, 0.45, 0.95) * turn(0, 180, 0) * turn(0, 0, 90) },
	Pack2 = { limb = "Torso", at = CFrame.new(-1, 0.45, 0.95) * turn(0, 0, 90) },
	Thigh = { limb = "Right Leg", at = CFrame.new(0.62, 0.5, -0.05) * turn(0, 90, 0) * turn(0, 0, -90) },
	Hip = { limb = "Torso", at = CFrame.new(-1.08, -1.2, 0.25) * turn(0, -90, 0) * turn(0, 0, -55) },
}

local function fromItemModel(itemId, scale, limb, cframe)
	local folder = ReplicatedStorage:FindFirstChild(ITEM_MODELS)
	local template = folder and folder:FindFirstChild(itemId)
	if not template then
		return nil
	end
	local model = template:Clone()
	model:ScaleTo(scale)
	model:PivotTo(LIMBS[limb] * cframe)
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			part:SetAttribute("Limb", limb)
		end
	end
	return model
end

-------------------------------------------------------------------------------

function WornModels.Wear(itemId)
	local folder = ReplicatedStorage:FindFirstChild("WornModels")
	local own = folder and folder:FindFirstChild(itemId)
	if own then
		return own:Clone()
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

function WornModels.Stow(itemId, placeName)
	local place = PLACES[placeName]
	return fromItemModel(itemId, WEAPON_SCALE, place.limb, place.at)
end

function WornModels.Attach(model, character)
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			local name = part:GetAttribute("Limb")
			local limb, rest = character:FindFirstChild(name), LIMBS[name]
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
			weld.C0 = rest:Inverse() * part.CFrame
			weld.Parent = part
		end
	end
end

return WornModels
