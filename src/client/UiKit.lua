--[[
	UiKit (ModuleScript, client only)

	Pieces shared by the menus, so they all look alike: flat and simple, with square corners, over
	the game out of focus (see MenuShell). Little text, and small, but for the title of each one.
]]

local UiKit = {}

UiKit.DARK = Color3.fromRGB(11, 12, 14)
UiKit.GOLD = Color3.fromRGB(240, 196, 84)
UiKit.TEXT = Color3.fromRGB(244, 244, 239)
UiKit.TEXT_DIM = Color3.fromRGB(195, 204, 206)
UiKit.LINE = Color3.fromRGB(129, 141, 134)
UiKit.WARNING = Color3.fromRGB(255, 110, 90)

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
		TextColor3 = UiKit.TEXT,
		TextXAlignment = Enum.TextXAlignment.Left,
	})
end

-- The name of a whole screen, 32 pixels high, and the one of a part of it, 20 pixels high.
function UiKit.title(parent, text)
	local title = UiKit.label(parent, text, 26, Enum.Font.GothamBold)
	title.Size = UDim2.new(0.6, 0, 0, 32)
	return title
end

function UiKit.heading(parent, text)
	local heading = UiKit.label(parent, text, 14, Enum.Font.GothamBold)
	heading.Size = UDim2.new(1, 0, 0, 20)
	heading.TextColor3 = UiKit.TEXT_DIM
	return heading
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

-- The way a weight in grams is written: 3.6 kg.
function UiKit.kilos(grams)
	return ("%.1f kg"):format(grams / 1000)
end

-- A coin of one of the Currencies.
function UiKit.coin(parent, currency, size)
	local coin = UiKit.label(parent, currency.letter, size * 0.55, Enum.Font.GothamBlack)
	coin.Size = UDim2.fromOffset(size, size)
	coin.TextXAlignment = Enum.TextXAlignment.Center
	coin.TextColor3 = UiKit.DARK
	coin.BackgroundColor3 = currency.color
	coin.BackgroundTransparency = 0
	UiKit.create("UICorner", coin, { CornerRadius = UDim.new(1, 0) })
	return coin
end

-- Diagonal stripes all over something, more or less visible.
function UiKit.stripes(parent, transparency)
	local stripes = UiKit.create("Frame", parent, {
		Name = "Stripes",
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = UiKit.LINE,
		BorderSizePixel = 0,
	})
	local count = 9
	local keys = {}
	for i = 0, count * 2 do
		keys[i + 1] = NumberSequenceKeypoint.new(i / (count * 2), i % 2 == 0 and 1 or transparency)
	end
	UiKit.create("UIGradient", stripes, { Rotation = 45, Transparency = NumberSequence.new(keys) })
	return stripes
end

-- A small button with only an outline, and its text.
function UiKit.pill(parent, text, width, height)
	local pill = UiKit.create("TextButton", parent, {
		Name = text,
		Size = UDim2.fromOffset(width, height),
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.4,
		Text = text,
		TextSize = 11,
		Font = Enum.Font.GothamBold,
		TextColor3 = UiKit.TEXT,
		Modal = true,
	})
	UiKit.create("UICorner", pill, { CornerRadius = UDim.new(0.5, 0) })
	UiKit.outline(pill, UiKit.TEXT, 0.25)
	return pill
end

-- primary: the one that stands out. Returns it, and its title.
function UiKit.button(parent, title, subtitle, primary)
	local item = UiKit.create("TextButton", parent, {
		Name = title,
		Size = UDim2.new(1, -5, 0, 36),
		BackgroundColor3 = primary and UiKit.TEXT or UiKit.DARK,
		BackgroundTransparency = primary and 0.05 or 0.3,
		BorderSizePixel = 0,
		Modal = true,
		Text = "",
	})
	if not primary then
		UiKit.outline(item, UiKit.LINE, 0.75)
	end
	local titleLabel = UiKit.label(item, title, 14, Enum.Font.GothamBold)
	titleLabel.Position = UDim2.fromOffset(14, 0)
	titleLabel.Size = UDim2.new(1, -28, 1, 0)
	titleLabel.TextColor3 = primary and UiKit.DARK or UiKit.TEXT
	if subtitle then
		local hint = UiKit.label(item, subtitle, 12, Enum.Font.Gotham)
		hint.Size = UDim2.new(0.44, -14, 1, 0)
		hint.Position = UDim2.fromScale(0.56, 0)
		hint.TextXAlignment = Enum.TextXAlignment.Right
		hint.TextColor3 = primary and UiKit.DARK or UiKit.TEXT_DIM
		hint.TextTransparency = 0.25
		local function resizeText()
			hint.Visible = item.AbsoluteSize.X >= 310
			titleLabel.Size = hint.Visible and UDim2.new(0.56, -14, 1, 0) or UDim2.new(1, -28, 1, 0)
		end
		item:GetPropertyChangedSignal("AbsoluteSize"):Connect(resizeText)
		resizeText()
	end
	return item, titleLabel
end

-- A thin bar, and what fills it up.
function UiKit.bar(parent, color)
	local track = UiKit.create("Frame", parent, {
		BackgroundColor3 = UiKit.LINE,
		BackgroundTransparency = 0.75,
		BorderSizePixel = 0,
	})
	local fill = UiKit.create("Frame", track, {
		Size = UDim2.fromScale(0, 1),
		BackgroundColor3 = color,
		BorderSizePixel = 0,
	})
	return track, fill
end

-- A window that scrolls up and down.
function UiKit.scroller(parent, name)
	return UiKit.create("ScrollingFrame", parent, {
		Name = name,
		CanvasSize = UDim2.new(),
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		ScrollBarThickness = 3,
		ScrollBarImageColor3 = UiKit.LINE,
		ScrollingDirection = Enum.ScrollingDirection.Y,
		Selectable = false,
	})
end

return UiKit
