-- Build clothing pieces in the character's rest pose and resolve limb names.
local Body = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Body"))
local ClothingKit = {}
local M, v = Enum.Material, Vector3.new
local SIDES = { Right = 1, Left = -1 }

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

function ClothingKit.Resolve(limb, height)
	return LIMBS[limb] and pieceAt(limb, height) or limb
end

-- What clothes are made with. Positions are seen from the limb: x to the right, y up, -z ahead.
function ClothingKit.New(model)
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

return ClothingKit
