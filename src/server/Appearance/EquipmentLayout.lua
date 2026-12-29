-- Rest-space placement for worn equipment. No character or inventory state.
local EquipmentLayout = {}

local function turn(x, y, z)
	return CFrame.Angles(math.rad(x), math.rad(y), math.rad(z))
end

-- Of what is worn: its size and where it goes. The models look to +Z.
local FACING = turn(0, 180, 0)
EquipmentLayout.Wearables = {
	CombatHelmet = { scale = 0.8, limb = "Head", at = CFrame.new(0, 1.62, 0) * FACING },
	GasMask = { scale = 0.85, limb = "Head", at = CFrame.new(0, 1.5, 0) * FACING },
	NightVision = { scale = 0.5, limb = "Head", at = CFrame.new(0, 1.5, -0.75) * FACING },
	Backpack = { scale = 0.8, limb = "UpperTorso", at = CFrame.new(0, 0, 0.85) },
}

-- Where weapons go when they are not in the hands. The models point to +X.
local left = { limb = "UpperTorso", at = turn(0, 0, 130) * turn(180, 0, 0) }
local right = { limb = "UpperTorso", at = turn(0, 0, 50) }
EquipmentLayout.Places = {
	Back1 = left, Back2 = right,
	Pack1 = left, Pack2 = right,
	-- At belt height, to be at hand. The arms hang down to the hips at both sides, and hide what is there: a
	-- pistol, on the right, has its grip behind the hand; what is long, on the left, its handle in front of it.
	-- out: to where it moves to go over the hem of the shirt.
	RightHip = { limb = "LowerTorso", out = Vector3.xAxis, at = CFrame.new(1.17, -0.84, 0.28) * turn(0, 90, 0) * turn(0, 0, -105) },
	Hip = { limb = "LowerTorso", out = -Vector3.xAxis, at = CFrame.new(-1.1, -0.97, -0.54) * turn(0, -90, 0) * turn(0, 0, -45) },
}

-- That much deeper, with its front where it is.
local function stretchBack(part, by)
	local frame = part.CFrame
	part.Size += Vector3.new(math.abs(frame.XVector.Z), math.abs(frame.YVector.Z), math.abs(frame.ZVector.Z)) * by
	part.CFrame = frame + Vector3.new(0, 0, by / 2)
end

-- Backpacks of the kit have two sets of straps: "Fit" = "Body" without a vest, "Vest" with one.
-- Over a vest, the pack also goes VestOffset studs further back (+Z: the body looks to -Z). That is
-- for a vest that ends at VEST_REAR; if it has more behind (rear: where it ends), as a plate or a
-- pouch, the pack goes that much further, and its straps reach it. Its belt always goes from the
-- front of the waist to the pack.
local VEST_REAR = 0.69
local BELT = "Hip"
function EquipmentLayout.FitPack(model, withVest, rear)
	local offset = model:GetAttribute("VestOffset")
	if not offset then
		return
	end
	local was = model:GetAttribute("WithVest") == true
	local extra = withVest and math.max(0, (rear or 0) - VEST_REAR) or 0
	local back = withVest and offset + extra or -(model:GetAttribute("MovedBack") or offset)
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
			if was == withVest then
				continue
			elseif part.Name == BELT then
				stretchBack(part, back)
			elseif fit then
				part.CFrame += Vector3.new(0, 0, back - extra)
				stretchBack(part, extra)
			else
				part.CFrame += Vector3.new(0, 0, back)
			end
		end
	end
	model:SetAttribute("WithVest", withVest)
	model:SetAttribute("MovedBack", withVest and back or nil)
end

-- Measure in the resting body's axes, after dressing and rotation. A model's
-- pivot can be far from its visual center, and hidden variants must not count.
local function visibleBounds(model, height)
	local low, high
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") and part.Transparency < 1 then
			local frame, half = part.CFrame, part.Size * 0.5
			local extent = frame.XVector:Abs() * half.X
				+ frame.YVector:Abs() * half.Y + frame.ZVector:Abs() * half.Z
			local a, b = frame.Position - extent, frame.Position + extent
			if height and (a.Y > height + 0.055 or b.Y < height - 0.055) then continue end
			low = low and low:Min(a) or a
			high = high and high:Max(b) or b
		end
	end
	return low, high
end

EquipmentLayout.VisibleBounds = visibleBounds

function EquipmentLayout.Rear(model)
	local _, high = visibleBounds(model)
	return high and high.Z
end

function EquipmentLayout.CenterOnBack(model, rear)
	local low, high = visibleBounds(model)
	if not low then return end
	local center = (low + high) * 0.5
	local shift = Vector3.new(-center.X, 0.05 - center.Y, (rear or 0.55) + 0.025 - low.Z)
	model:PivotTo(model:GetPivot() + shift)
	model:SetAttribute("Rear", high.Z + shift.Z)
end

return EquipmentLayout
