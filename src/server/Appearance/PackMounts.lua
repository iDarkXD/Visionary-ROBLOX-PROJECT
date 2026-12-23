-- Cosmetic side mounts. All coordinates are relative to the standing torso.
local Layout = require(script.Parent.EquipmentLayout)
local PackMounts = {}
local pockets = { AssaultPack = "PackSidePocketR", MulePack = "MuleSidePocketR" }
local EDGE_HEIGHT = 0.1
local heavy = { Lmg = true, AntiMateriel = true, Launcher = true }
local sides = { Pack1 = -1, Pack2 = 1 }
local webbing = Color3.fromRGB(45, 47, 42)
local buckle = Color3.fromRGB(29, 31, 32)

-- Capture the fitted pocket before the pack is welded to a moving character. Its attribute Edges is how far
-- it goes to each side (X: left, Y: right) at the height where blades are strapped to it (see Sheaths).
function PackMounts.Anchor(pack, id)
	local low, high = Layout.VisibleBounds(pack, EDGE_HEIGHT)
	pack:SetAttribute("Edges", low and Vector2.new(low.X, high.X))
	local name = pockets[id]
	local pocket = name and pack:FindFirstChild(name, true)
	if not pocket or not pocket:IsA("BasePart") then return nil end
	local half = pocket.Size * 0.5
	local frame = pocket.CFrame
	local edge = frame.Position.X + math.abs(frame.XVector.X) * half.X
		+ math.abs(frame.YVector.X) * half.Y + math.abs(frame.ZVector.X) * half.Z
	return Vector3.new(edge, pocket.Position.Y, pocket.Position.Z)
end

local function trim(model, name, frame, size, color)
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.CFrame = frame
	part.Color = color
	part.Material = color == webbing and Enum.Material.Fabric or Enum.Material.SmoothPlastic
	part:SetAttribute("Limb", "UpperTorso")
	part.Parent = model
end

local function band(model, anchor, side, y, low, high)
	local outer = math.max(math.abs(low.X), math.abs(high.X)) + 0.022
	local front, back = low.Z - 0.025, high.Z + 0.025
	local mid = (front + back) / 2
	local base = Vector3.new(side * outer, y, mid)
	trim(model, "Webbing", CFrame.new(base), Vector3.new(0.045, 0.11, back - front + 0.04), webbing)
	for _, z in { front, back } do
		local tip = Vector3.new(side * outer, y, z)
		local root = Vector3.new(side * (anchor.X - 0.33), y, math.clamp(z, anchor.Z - 0.28, anchor.Z + 0.28))
		trim(model, "Webbing", CFrame.lookAt((root + tip) / 2, tip),
			Vector3.new(0.045, 0.11, (tip - root).Magnitude + 0.04), webbing)
	end
	trim(model, "Clasp", CFrame.new(base), Vector3.new(0.075, 0.15, 0.18), buckle)
	trim(model, "Tab", CFrame.new(base + Vector3.new(side * 0.04, 0, 0)),
		Vector3.new(0.02, 0.075, 0.095), Color3.fromRGB(99, 101, 91))
end

-- Whether the guns of that class go on the side of the pack.
function PackMounts.IsHeavy(class)
	return heavy[class] == true
end

function PackMounts.Place(model, slot, anchor, class)
	local side = sides[slot]
	if not side or not anchor or not heavy[class] then return false end
	model:PivotTo(CFrame.fromMatrix(Vector3.zero, Vector3.yAxis, -Vector3.zAxis))
	local low, high = Layout.VisibleBounds(model)
	if not low then return false end
	local center = (low + high) / 2
	local x = side * (anchor.X + 0.018) - (side > 0 and low.X or high.X)
	local z = anchor.Z + math.max(0.16, (high.Z - low.Z) / 2 - 0.36)
	local shift = Vector3.new(x, 0.08 - center.Y, z - center.Z)
	model:PivotTo(model:GetPivot() + shift)
	local span = math.min(0.71, (high.Y - low.Y) * 0.28)
	for _, y in { -span, span } do
		local a, b = Layout.VisibleBounds(model, y)
		if a then band(model, anchor, side, y, a, b) end
	end
	return true
end

return PackMounts
