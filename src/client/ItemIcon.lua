--[[
	ItemIcon (ModuleScript, client only)

	Draws an item inside a menu: its 3D model (see WeaponLook), or any other.

		ItemIcon.New(parent, itemId, entry?)    -> a GuiObject filling parent, or nil if it has no model.
			-- entry: as it is in an inventory, for weapons with accessories (see WeaponBuild).
		ItemIcon.NewWide(parent, itemId, shape, entry?) -> the same, lying down, for something that is
			-- wider than tall: `shape` times. If the item has a 2D picture (see ItemCatalog), that is it.
		ItemIcon.OfModel(parent, model, pose, shape?)
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ItemCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ItemCatalog"))
local WeaponLook = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("WeaponLook"))

local ItemIcon = {}

local FIELD_OF_VIEW = 20
local MARGIN = 1.14 -- Empty space left around the model.
local WIDE_TURN, WIDE_TILT = 0.4, 7 -- Share of the turn of its icon, and degrees.
local WIDE_MARGIN = 0.96

-- The middle and the size of everything that is seen in the model.
local function bounds(model)
	local low, high = Vector3.one * math.huge, Vector3.one * -math.huge
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") and part.Transparency < 1 then
			for corner = 0, 7 do
				local sign = Vector3.new(corner % 2, corner // 2 % 2, corner // 4) - Vector3.one / 2
				local position = part.CFrame * (part.Size * sign)
				low, high = low:Min(position), high:Max(position)
			end
		end
	end
	return (low + high) / 2, high - low
end

local DEFAULT_POSE = Vector3.new(20, -25, 0) -- Of the models that do not say.
-- Of what is worn: those models look to -Z, as the body.
local WORN_POSE = Vector3.new(10, 155, 0)
local WORN_FOLDERS = { WornModels = true, GearUpgrades = true }

-- A copy of the model of that item, and the pose of its icon; or nil.
local function newModel(itemId, entry)
	local model = WeaponLook.New(itemId, entry)
	if not model then
		return nil
	end
	local where = ItemCatalog.ITEMS[itemId].model
	return model, model:GetAttribute("IconAngles") or (where and WORN_FOLDERS[where.folder] and WORN_POSE or DEFAULT_POSE)
end

function ItemIcon.New(parent, itemId, entry)
	local model, pose = newModel(itemId, entry)
	return model and ItemIcon.OfModel(parent, model, pose)
end

function ItemIcon.NewWide(parent, itemId, shape, entry)
	local picture = ItemCatalog.ITEMS[itemId].picture
	if picture then
		local image = Instance.new("ImageLabel")
		image.Name = "Icon"
		image.Size = UDim2.fromScale(1, 1)
		image.BackgroundTransparency = 1
		image.Image = picture
		image.ScaleType = Enum.ScaleType.Fit
		image.Parent = parent
		return image
	end
	local model, pose = newModel(itemId, entry)
	return model and ItemIcon.OfModel(parent, model, Vector3.new(pose.X, pose.Y * WIDE_TURN, WIDE_TILT), shape)
end

-- It keeps the model, turned those degrees (a Vector3).
function ItemIcon.OfModel(parent, model, pose, shape)
	local viewport = Instance.new("ViewportFrame")
	viewport.Name = "Icon"
	viewport.Size = UDim2.fromScale(1, 1)
	viewport.BackgroundTransparency = 1
	viewport.Ambient = Color3.fromRGB(150, 150, 155)
	viewport.LightColor = Color3.fromRGB(255, 244, 224)
	viewport.LightDirection = Vector3.new(0.6, -1, -0.9)

	model:PivotTo(CFrame.fromOrientation(math.rad(pose.X), math.rad(pose.Y), math.rad(pose.Z)))
	model.Parent = viewport

	local camera = Instance.new("Camera")
	camera.FieldOfView = FIELD_OF_VIEW
	camera.Parent = viewport
	viewport.CurrentCamera = camera

	local center, size = bounds(model)
	local zoom = (shape and WIDE_MARGIN or MARGIN) / math.tan(math.rad(FIELD_OF_VIEW / 2))
	local distance = math.max(size.X / (shape or 1), size.Y) / 2 * zoom + size.Z / 2
	camera.CFrame = CFrame.new(center + Vector3.new(0, 0, distance))

	viewport.Parent = parent
	return viewport
end

return ItemIcon
