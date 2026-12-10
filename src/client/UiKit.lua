--[[
	UiKit (ModuleScript, client only)

	Pieces shared by the menus, so they all look alike.
]]

local UiKit = {}

UiKit.DARK = Color3.fromRGB(15, 21, 22)
UiKit.GOLD = Color3.fromRGB(240, 196, 84)
UiKit.TEXT = Color3.fromRGB(244, 244, 239)
UiKit.TEXT_DIM = Color3.fromRGB(195, 204, 206)
UiKit.LINE = Color3.fromRGB(129, 141, 134)

function UiKit.create(className, parent, properties)
	local instance = Instance.new(className)
	for name, value in pairs(properties) do
		instance[name] = value
	end
	instance.Parent = parent
	return instance
end

function UiKit.label(parent, content, size, font)
	return UiKit.create("TextLabel", parent, {
		BackgroundTransparency = 1,
		Text = content,
		TextSize = size,
		Font = font,
		TextColor3 = Color3.fromRGB(244, 244, 239),
		TextXAlignment = Enum.TextXAlignment.Left,
	})
end

function UiKit.round(instance, radius)
	return UiKit.create("UICorner", instance, { CornerRadius = UDim.new(0, radius) })
end

function UiKit.outline(instance, color, transparency)
	return UiKit.create("UIStroke", instance, {
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		Color = color,
		Transparency = transparency,
	})
end

function UiKit.button(parent, title, subtitle, primary)
	local fill = primary and Color3.fromRGB(24, 64, 113) or Color3.fromRGB(15, 21, 22)
	local item = UiKit.create("TextButton", parent, {
		Name = title,
		Size = UDim2.new(1, -5, 0, 36),
		BackgroundColor3 = fill,
		BackgroundTransparency = primary and 0.08 or 0.18,
		Modal = true,
		Text = "",
	})
	UiKit.create("UICorner", item, { CornerRadius = UDim.new(0, 26) })
	UiKit.create("UIStroke", item, {
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		Color = primary and Color3.fromRGB(111, 162, 225) or Color3.fromRGB(129, 141, 134),
		Transparency = 0.35,
	})
	local titleLabel = UiKit.label(item, title, 15, Enum.Font.GothamBold)
	titleLabel.Position = UDim2.fromOffset(19, 0)
	titleLabel.Size = UDim2.new(1, -38, 1, 0)
	if subtitle then
		local hint = UiKit.label(item, subtitle, 12, Enum.Font.Gotham)
		hint.Size = UDim2.new(0.44, -19, 1, 0)
		hint.Position = UDim2.fromScale(0.56, 0)
		hint.TextXAlignment = Enum.TextXAlignment.Right
		hint.TextColor3 = Color3.fromRGB(195, 204, 206)
		local function resizeText()
			hint.Visible = item.AbsoluteSize.X >= 310
			titleLabel.Size = hint.Visible and UDim2.new(0.56, -19, 1, 0) or UDim2.new(1, -38, 1, 0)
		end
		item:GetPropertyChangedSignal("AbsoluteSize"):Connect(resizeText)
		resizeText()
	end
	return item, titleLabel
end

return UiKit
