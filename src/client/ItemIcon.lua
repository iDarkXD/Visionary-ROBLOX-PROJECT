--[[
	ItemIcon (ModuleScript, client only)

	Draws an item inside a menu: its 3D model (see WeaponLook), or any other.

		ItemIcon.New(parent, itemId, entry?)    -> a GuiObject filling parent, or nil if it has no model.
			-- entry: as it is in an inventory, for weapons with accessories (see WeaponBuild).
		ItemIcon.NewWide(parent, itemId, shape, entry?) -> the same, lying down, for something that is
			-- wider than tall: `shape` times. If the item has a 2D picture (see ItemCatalog), that is it.
		ItemIcon.OfModel(parent, model, pose, shape?)

	A model with the attribute Picture (an image id) shows that image everywhere instead of itself. The
	Studio tool that sets up the models (ItemSetup) writes it.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local StarterPlayer = game:GetService("StarterPlayer")
local Body = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Body"))
local ItemCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ItemCatalog"))
local WeaponLook = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("WeaponLook"))

local ItemIcon = {}

local FIELD_OF_VIEW = 20
local MARGIN = 1.14 -- Empty space left around the model.
local WIDE_TURN, WIDE_TILT = 0.4, 7 -- Share of the turn of its icon, and degrees.
local WIDE_MARGIN = 1.07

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

-- Classic clothing is a texture on avatar meshes. The wearable model
-- contains only seams, pockets and other details. Give its preview just the
-- surfaces it needs, in Body.Join coordinates, without cloning a live rig.
local function dressPreview(model)
	local shirt = model:FindFirstChildOfClass("Shirt")
	if not shirt and not model:FindFirstChildOfClass("Pants") then return end
	local template = StarterPlayer:FindFirstChild("StarterCharacter") or game.Players.LocalPlayer.Character
		or StarterPlayer:WaitForChild("StarterCharacter", 5)
	if not template then return end

	local mannequin = Instance.new("Humanoid")
	mannequin.RigType = Enum.HumanoidRigType.R15
	mannequin.EvaluateStateMachine = false
	mannequin.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	mannequin.Parent = model

	local function surface(name)
		local original = template:FindFirstChild(name)
		if not original then return end
		local part = original:Clone()
		part:ClearAllChildren()
		part.Anchored = true
		part.CanCollide = false
		part.LocalTransparencyModifier = 0
		part.Color = Color3.fromRGB(49, 54, 62)
		part.CFrame = CFrame.new(Body.REST[name])
		part.Parent = model
	end

	surface("LowerTorso")
	if shirt then surface("UpperTorso") end
	local short = model:FindFirstChild("LeftSleeveHem") or model:FindFirstChild("LeftHem")
		or model.Name == "MinimalTee" or model.Name == "RippedShirt3"
	local limb = shirt and "Arm" or "Leg"
	for _, side in ipairs({ "Left", "Right" }) do
		surface(side .. "Upper" .. limb)
		if not short then surface(side .. "Lower" .. limb) end
	end
end

local function gearPose(model, slot)
	if slot == "Shirt" or slot == "Pants" then
		dressPreview(model)
		return Vector3.new(-10, 159, 0)
	elseif slot == "Backpack" then
		-- Show the outer face of the pack.
		return Vector3.new(14, -28, 0)
	elseif slot == "Gloves" then
		-- Bring the pair together instead of keeping the avatar's arm span.
		for _, part in ipairs(model:GetDescendants()) do
			if part:IsA("BasePart") then
				part.CFrame -= Vector3.xAxis * (math.sign(part.Position.X) * 0.86)
			end
		end
		return Vector3.new(-24, 162, 0)
	elseif slot == "Boots" then
		return Vector3.new(-21, 145, 0)
	end
	return WORN_POSE
end

-- A copy of the model of that item, and the pose of its icon; or nil.
local function newModel(itemId, entry)
	local model = WeaponLook.New(itemId, entry)
	if not model then
		return nil
	end
	local item = ItemCatalog.ITEMS[itemId]
	local folder = item.model and item.model.folder
	local pose = folder and WORN_FOLDERS[folder] and gearPose(model, item.slot) or DEFAULT_POSE
	return model, model:GetAttribute("IconAngles") or pose
end

-- The image that the model of that item asks to be shown as, or nil.
local function pictureOf(itemId)
	local where = ItemCatalog.ITEMS[itemId].model
	local folder = ReplicatedStorage:FindFirstChild(where and where.folder or "ItemModels")
	local template = folder and folder:FindFirstChild(where and where.name or itemId)
	local picture = template and template:GetAttribute("Picture")
	return picture ~= "" and picture or nil
end

local function showPicture(parent, picture)
	local image = Instance.new("ImageLabel")
	image.Name = "Icon"
	image.Size = UDim2.fromScale(1, 1)
	image.BackgroundTransparency = 1
	image.Image = picture
	image.ScaleType = Enum.ScaleType.Fit
	image.Parent = parent
	return image
end

function ItemIcon.New(parent, itemId, entry)
	local picture = pictureOf(itemId)
	if picture then
		return showPicture(parent, picture)
	end
	local model, pose = newModel(itemId, entry)
	return model and ItemIcon.OfModel(parent, model, pose)
end

function ItemIcon.NewWide(parent, itemId, shape, entry)
	local picture = ItemCatalog.ITEMS[itemId].picture or pictureOf(itemId)
	if picture then
		return showPicture(parent, picture)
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
	viewport.BorderSizePixel = 0
	viewport.Active = false
	viewport.Selectable = false
	viewport.Ambient = Color3.fromRGB(165, 165, 162)
	viewport.LightColor = Color3.fromRGB(255, 245, 226)
	viewport.LightDirection = Vector3.new(0.6, -1, -0.9)

	model:PivotTo(CFrame.fromOrientation(math.rad(pose.X), math.rad(pose.Y), math.rad(pose.Z)))
	if model:FindFirstChildOfClass("Humanoid") then
		model.Parent = Instance.new("WorldModel", viewport)
	else
		model.Parent = viewport
	end

	local camera = Instance.new("Camera")
	camera.FieldOfView = FIELD_OF_VIEW
	camera.Parent = viewport
	viewport.CurrentCamera = camera

	local center, size = bounds(model)
	-- Enlarge miniature props before framing so the near plane cannot cut
	-- through them even in wide slots. This only changes the preview clone.
	local span = math.max(size.X, size.Y, size.Z)
	if span > 0 and span < 1 then
		model:ScaleTo(model:GetScale() / span)
		center, size = bounds(model)
	end
	local zoom = (shape and WIDE_MARGIN or MARGIN) / math.tan(math.rad(FIELD_OF_VIEW / 2))
	-- Slots, cards and drag previews can all resize after the icon is built.
	-- Use their final aspect ratio, including the slot's internal padding.
	local function fit()
		local pixels = viewport.AbsoluteSize
		local ratio = pixels.X > 0 and pixels.Y > 0 and pixels.X / pixels.Y or (shape or 1)
		local distance = math.max(size.X / ratio, size.Y) * 0.5 * zoom
		camera.CFrame = CFrame.new(center + Vector3.zAxis * (math.max(0.6, distance) + size.Z / 2))
	end
	viewport:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	viewport.Parent = parent
	fit()
	return viewport
end

return ItemIcon
