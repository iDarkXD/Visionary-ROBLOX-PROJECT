local Theme = require(script.Parent.Parent:WaitForChild("Theme"))
local Kit = {}
local cf = CFrame.new
local metal = Enum.Material.Metal
local function stencil(part, face, text, color, font)
	local gui = Instance.new("SurfaceGui")
	gui.Name = "Stencil"
	gui.Face = face
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 100
	gui.LightInfluence = 0.55
	gui.MaxDistance = 65
	gui.Parent = part
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(0.94, 0.84)
	label.Position = UDim2.fromScale(0.03, 0.08)
	label.BackgroundTransparency = 1
	label.TextColor3 = color
	label.TextScaled = true
	label.Font = font or Theme.FONT_DISPLAY
	label.Text = text
	label.Parent = gui
end

local function block(parent, name, size, position, color, material, rotation)
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.CFrame = cf(position) * (rotation or CFrame.identity)
	part.Anchored = true
	part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
	part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	part.Color = color
	part.Material = material or metal
	part.Parent = parent
	return part
end

Kit.Block, Kit.Stencil = block, stencil
Kit.Dark = Color3.fromRGB(36, 42, 40)
Kit.Steel = Color3.fromRGB(142, 151, 138)
Kit.Cream = Color3.fromRGB(237, 232, 197)
Kit.Gold = Color3.fromRGB(247, 190, 60)

function Kit.New(kind, size, rarity)
	local model = Instance.new("Model")
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	model:SetAttribute("BoxKind", kind)
	model:SetAttribute("Rarity", rarity)
	local hit = block(model, "Hitbox", size, Vector3.new(0, size.Y / 2, 0), Kit.Dark)
	hit.Transparency, hit.CanCollide, hit.CanQuery = 1, true, true
	hit.PivotOffset = cf(0, -size.Y / 2, 0)
	model.PrimaryPart = hit
	model:AddTag("LootChest")
	return model
end

function Kit.Moving(model, pivot, angles, offset)
	local lid = Instance.new("Model")
	lid.Name = model:FindFirstChild("Lid") and "Drawer" or "Lid"
	lid.WorldPivot = cf(pivot)
	lid:SetAttribute("OpenAngles", angles)
	lid:SetAttribute("OpenOffset", offset)
	lid:AddTag("ChestLid")
	lid.Parent = model
	return lid
end

function Kit.Plate(parent, text, x, y, z, width, height, color, ink, font)
	local plate = block(parent, "Plate", Vector3.new(width, height, 0.026), Vector3.new(x, y, z), color)
	stencil(plate, Enum.NormalId.Front, text, ink or Kit.Cream, font)
	return plate
end

return Kit

