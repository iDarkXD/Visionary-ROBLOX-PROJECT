-- Field cases. Pivot at floor level, front on -Z, hinge on +Z.
-- Build creates a clean master. New also supports artist-edited storage copies.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Theme = require(script.Parent:WaitForChild("Theme"))
local FieldBoxes = {}
local rgb, v, cf = Color3.fromRGB, Vector3.new, CFrame.new
local metal, paint = Enum.Material.Metal, Enum.Material.SmoothPlastic
local steel, silver = rgb(101, 109, 100), rgb(171, 174, 150)
local rubber, shadow = rgb(31, 36, 31), rgb(51, 57, 45)
local yellow, ivory = rgb(249, 200, 72), rgb(229, 226, 189)
local names = { Supply = "Supply Box", Ammo = "Ammo Box" }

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

function FieldBoxes.Build(kind)
	assert(names[kind], "Unknown case")
	local ammo = kind == "Ammo"
	local olive = ammo and rgb(80, 89, 58) or rgb(104, 124, 93)
	local edge = ammo and rgb(111, 118, 77) or rgb(137, 153, 113)
	local dark = ammo and rgb(57, 65, 42) or rgb(66, 85, 66)
	local ink = ammo and yellow or ivory
	local box = Instance.new("Model")
	box.Name = kind .. "Box"
	box.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	box:SetAttribute("BoxKind", kind)
	box:SetAttribute("Rarity", "Common")
	local lid = Instance.new("Model")
	lid.Name = "Lid"
	lid.Parent = box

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

	local hit = block(box, "Hitbox", v(5.12, 1.96, 2.55), v(0, 0.98, 0), shadow)
	hit.Transparency, hit.CanCollide, hit.CanQuery = 1, true, true
	hit.PivotOffset = cf(0, -0.98, 0)
	box.PrimaryPart = hit

	-- Hollow hull with a dark liner and a split tray under the lid.
	block(box, "Skid", v(4.9, 0.14, 2.34), v(0, 0.07, 0), shadow)
	block(box, "Floor", v(4.94, 0.16, 2.36), v(0, 0.19, 0), dark)
	block(box, "Liner", v(4.67, 0.07, 2.08), v(0, 0.30, 0), rubber, paint)
	block(box, "Divider", v(0.08, 0.86, 2.07), v(0.72, 0.72, 0), dark)
	for _, s in ipairs({-1, 1}) do
		block(box, "Wall", v(4.96, 1.31, 0.16), v(0, 0.82, s*1.12), olive)
		block(box, "End", v(0.16, 1.32, 2.1), v(s*2.4, 0.82, 0), olive)
		block(box, "Seal", v(5, 0.07, 0.18), v(0, 1.49, s*1.12), rubber, paint)
		block(box, "Seal", v(0.2, 0.07, 2.08), v(s*2.4, 1.49, 0), rubber, paint)
		block(box, "BottomRail", v(5, 0.09, 0.09), v(0, 0.22, s*1.21), dark)
		for _, z in ipairs({-1, 1}) do
			block(box, "CornerGuard", v(0.21, 1.42, 0.23), v(s*2.4, 0.79, z*1.12), dark)
			block(box, "Foot", v(0.37, 0.23, 0.36), v(s*2.34, 0.115, z*1.07), rubber, paint)
		end
		-- Recessed folding handles on both ends.
		block(box, "HandleWell", v(0.06, 0.66, 1.25), v(s*2.49, 0.96, 0), dark)
		for _, z in ipairs({-0.46, 0.46}) do
			block(box, "HandleArm", v(0.095, 0.36, 0.085), v(s*2.57, 0.99, z), steel)
			block(box, "Pivot", v(0.13, 0.16, 0.18), v(s*2.56, 1.17, z), silver)
		end
		block(box, "Handgrip", v(0.16, 0.15, 1.04), v(s*2.58, 0.79, 0), rubber, paint)
		block(box, "Hinge", v(0.73, 0.17, 0.17), v(s*1.55, 1.51, 1.23), steel).Shape = Enum.PartType.Cylinder
	end

	block(lid, "Lip", v(5.08, 0.12, 2.49), v(0, 1.57, 0), edge)
	block(lid, "Shell", v(5, 0.25, 2.4), v(0, 1.735, 0), olive)
	block(lid, "Inset", v(4.61, 0.045, 2.02), v(0, 1.495, 0), dark)
	for i = -4, 4 do
		if i ~= 0 then
			local x = i * 0.555
			local color = math.abs(i) == 3 and ink or edge
			block(lid, "PressedRib", v(0.155, 0.105, 2.17), v(x, 1.90, 0), color)
			for _, s in ipairs({-1, 1}) do
				block(lid, "Bevel", v(0.155, 0.105, 0.16), v(x, 1.855, s*1.125), color, metal, CFrame.Angles(s*0.62, 0, 0))
			end
		end
	end

	for _, x in ipairs({-1.53, 0, 1.53}) do
		block(box, "Reinforcement", v(0.34, 1.26, 0.085), v(x, 0.87, -1.23), dark)
		block(box, "Catch", v(0.275, 0.23, 0.09), v(x, 1.27, -1.30), steel)
		block(lid, "Latch", v(0.215, 0.48, 0.095), v(x, 1.53, -1.365), silver)
		block(lid, "Clasp", v(0.29, 0.115, 0.115), v(x, 1.70, -1.365), steel).Shape = Enum.PartType.Cylinder
		block(lid, "Notch", v(0.12, 0.045, 0.02), v(x, 1.39, -1.42), shadow)
		if x ~= 0 then
			block(box, "Arrow", v(0.065, 0.43, 0.024), v(x, 0.645, -1.282), yellow, paint)
			for _, s in ipairs({-1, 1}) do
				block(box, "ArrowHead", v(0.066, 0.205, 0.024), v(x+s*0.054, 0.866, -1.282), yellow, paint, CFrame.Angles(0, 0, s*0.68))
			end
		end
	end
	local front = Enum.NormalId.Front
	local badge = block(box, "TypePlate", v(1.08, 0.38, 0.026), v(0.77, 0.9, -1.21), dark)
	stencil(badge, front, ammo and "AMMO" or "SUPPLY", ink)
	local serial = block(box, "Serial", v(1.03, 0.18, 0.025), v(0.77, 0.57, -1.21), olive)
	stencil(serial, front, ammo and "NV  /  A-07" or "NV  /  S-04", ink, Theme.FONT_TECH)
	-- Three diagonal bars and a cross remain legible without text at icon size.
	local function symbol(parent, pos, rot)
		local function mark(x, size, angle)
			local at = cf(pos) * rot * cf(x, 0, 0)
			block(parent, "Insignia", size, at.Position, ink, paint, at.Rotation*CFrame.Angles(0,0,angle))
		end
		if ammo then
			for i = -1, 1 do mark(i*0.19, v(0.115, 0.50, 0.025), -0.32) end
		else
			mark(0, v(0.18, 0.57, 0.025), 0)
			mark(0, v(0.57, 0.18, 0.028), 0)
		end
	end
	symbol(box, v(-0.76, 0.84, -1.213), CFrame.identity)
	symbol(lid, v(0, 1.868, 0), CFrame.Angles(math.pi/2, 0, 0))
	for _, s in ipairs({-1, 1}) do
		for i=0,2 do
			block(box, "StencilStripe", v(0.38-i*0.065, 0.042, 0.024), v(s*2, 1.12-i*0.10, -1.21), yellow, paint)
		end
	end
	lid.WorldPivot = cf(0, 1.51, 1.23)
	lid:SetAttribute("OpenAngles", v(105, 0, 0))
	lid:AddTag("ChestLid")
	box:AddTag("LootChest")
	if ammo then box:ScaleTo(0.84) end
	return box
end

function FieldBoxes.New(kind)
	local folder = ReplicatedStorage:FindFirstChild("FieldBoxes")
	local source = folder and folder:FindFirstChild(kind .. "Box")
	return source and source:Clone() or FieldBoxes.Build(kind)
end

FieldBoxes.Names = names
return FieldBoxes
