--[[
	ItemIcon (ModuleScript, client only)

	Draws an item's 3D model (ReplicatedStorage.ItemModels), or any other, inside a menu.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local ItemIcon = {}

local FOLDER_NAME = "ItemModels"
local FIELD_OF_VIEW = 20
local MARGIN = 1.14 -- Empty space left around the model.
local SPIN_SPEED = math.rad(45) -- Radians per second.
local SPIN_TILT = math.rad(12)
local SPIN_START = math.rad(-30)

local ZOOM = MARGIN / math.tan(math.rad(FIELD_OF_VIEW / 2))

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

-- Returns a ViewportFrame filling `parent`, or nil if the item has no model.
-- With `spinning`, the model turns around instead of holding the pose of its icon.
function ItemIcon.New(parent, itemId, spinning)
	local folder = ReplicatedStorage:FindFirstChild(FOLDER_NAME)
	local template = folder and folder:FindFirstChild(itemId)
	if not (template and template:IsA("Model")) then
		return nil
	end
	return ItemIcon.OfModel(parent, template:Clone(), template:GetAttribute("IconAngles"), spinning)
end

-- The same with any model, which it keeps, turned those degrees (a Vector3).
function ItemIcon.OfModel(parent, model, pose, spinning)
	local viewport = Instance.new("ViewportFrame")
	viewport.Name = "Icon"
	viewport.Size = UDim2.fromScale(1, 1)
	viewport.BackgroundTransparency = 1
	viewport.Ambient = Color3.fromRGB(150, 150, 155)
	viewport.LightColor = Color3.fromRGB(255, 244, 224)
	viewport.LightDirection = Vector3.new(0.6, -1, -0.9)

	if spinning or typeof(pose) ~= "Vector3" then
		pose = Vector3.zero
	end
	model:PivotTo(CFrame.fromOrientation(math.rad(pose.X), math.rad(pose.Y), math.rad(pose.Z)))
	model.Parent = viewport

	local camera = Instance.new("Camera")
	camera.FieldOfView = FIELD_OF_VIEW
	camera.Parent = viewport
	viewport.CurrentCamera = camera

	local center, size = bounds(model)
	if spinning then
		-- Far enough for the model to fit whichever way it faces.
		local radius = Vector3.new(size.X, 0, size.Z).Magnitude / 2
		camera.CFrame = CFrame.new(0, 0, math.max(radius, size.Y / 2) * ZOOM + radius)
		local started = os.clock()
		local connection = RunService.RenderStepped:Connect(function()
			local turn = SPIN_START + (os.clock() - started) * SPIN_SPEED
			model:PivotTo(CFrame.Angles(SPIN_TILT, 0, 0) * CFrame.Angles(0, turn, 0) * CFrame.new(-center))
		end)
		viewport.Destroying:Once(function()
			connection:Disconnect()
		end)
	else
		local distance = math.max(size.X, size.Y) / 2 * ZOOM + size.Z / 2
		camera.CFrame = CFrame.new(center + Vector3.new(0, 0, distance))
	end

	viewport.Parent = parent
	return viewport
end

return ItemIcon
