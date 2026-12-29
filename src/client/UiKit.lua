--[[
	UiKit (ModuleScript, client only)

	Shared Tactical Decay UI primitives built on Theme.lua: chamfered dark panels (with automatic
	9-slice support when assets/ui/chamfer_*.png are uploaded, and crisp zero-corner Frame fallback),
	3-font hierarchy (Oswald, Michroma, RobotoCondensed), rarity bars, keycaps, and coins.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Theme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Theme"))

local UiKit = {}

UiKit.Theme = Theme
UiKit.DARK = Theme.CHARCOAL
UiKit.PANEL = Theme.PANEL
UiKit.SLOT = Theme.SLOT
UiKit.GOLD = Theme.AMBER
UiKit.TEXT = Theme.BONE
UiKit.TEXT_DIM = Theme.MUTED
UiKit.LINE = Theme.BORDER
UiKit.GUNMETAL = Theme.GUNMETAL
UiKit.WARNING = Theme.RED
UiKit.GREEN = Theme.GREEN
UiKit.CYAN = Theme.CYAN

UiKit.FONT_DISPLAY = Theme.FONT_DISPLAY
UiKit.FONT_TECH = Theme.FONT_TECH
UiKit.FONT_BODY = Theme.FONT_BODY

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
		Font = font or Theme.FONT_BODY,
		TextColor3 = Theme.BONE,
		TextXAlignment = Enum.TextXAlignment.Left,
	})
end

-- Screen title (Oswald Display) and section header (Michroma Tech).
function UiKit.title(parent, text)
	local title = UiKit.label(parent, string.upper(text), 28, Theme.FONT_DISPLAY)
	title.Size = UDim2.new(0.6, 0, 0, 32)
	return title
end

function UiKit.heading(parent, text)
	local heading = UiKit.label(parent, string.upper(text), 12, Theme.FONT_TECH)
	heading.Size = UDim2.new(1, 0, 0, 20)
	heading.TextColor3 = Theme.MUTED
	return heading
end

function UiKit.round(instance, radius)
	return UiKit.create("UICorner", instance, { CornerRadius = UDim.new(0, radius) })
end

function UiKit.outline(instance, color, transparency, thickness)
	return UiKit.create("UIStroke", instance, {
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		Color = color or Theme.BORDER,
		Transparency = transparency or 0,
		Thickness = thickness or 1,
	})
end

-- Tactical Decay panel surface: Charcoal/Panel fill, Gunmetal/Border 1px outline, optional 2px top
-- accent bar (e.g. Theme.AMBER for active/brand panels or Theme.RED for combat warnings).
-- Automatically renders 45-degree 9-slice chamfers when Theme.ASSETS.CHAMFER_PANEL is populated.
function UiKit.panel(parent, accentColor, options)
	options = options or {}
	local bgColor = options.backgroundColor or Theme.CHARCOAL
	local bgTransparency = options.backgroundTransparency
	if bgTransparency == nil then
		bgTransparency = Theme.HUD_TRANSPARENCY
	end
	local borderColor = options.borderColor or Theme.BORDER
	local borderTransparency = options.borderTransparency or 0.15
	local sliceAsset = Theme.ASSETS.CHAMFER_PANEL
	local borderAsset = Theme.ASSETS.CHAMFER_BORDER

	local root
	if sliceAsset ~= "" then
		root = UiKit.create("ImageLabel", parent, {
			Name = options.name or "Panel",
			BackgroundTransparency = 1,
			Image = sliceAsset,
			ImageColor3 = bgColor,
			ImageTransparency = bgTransparency,
			ScaleType = Enum.ScaleType.Slice,
			SliceCenter = Theme.SLICE_CENTER,
			SliceScale = options.sliceScale or Theme.SLICE_SCALE,
		})
		if borderAsset ~= "" then
			UiKit.create("ImageLabel", root, {
				Name = "ChamferBorder",
				Size = UDim2.fromScale(1, 1),
				BackgroundTransparency = 1,
				Image = borderAsset,
				ImageColor3 = borderColor,
				ImageTransparency = borderTransparency,
				ScaleType = Enum.ScaleType.Slice,
				SliceCenter = Theme.SLICE_CENTER,
				SliceScale = options.sliceScale or Theme.SLICE_SCALE,
				ZIndex = 4,
			})
		end
	else
		root = UiKit.create("Frame", parent, {
			Name = options.name or "Panel",
			BackgroundColor3 = bgColor,
			BackgroundTransparency = bgTransparency,
			BorderSizePixel = 0,
		})
		UiKit.outline(root, borderColor, borderTransparency, options.borderThickness or 1)
	end

	local topBar
	if accentColor then
		topBar = UiKit.create("Frame", root, {
			Name = "TopAccent",
			Size = UDim2.new(1, 0, 0, 2),
			BackgroundColor3 = accentColor,
			BorderSizePixel = 0,
			ZIndex = 5,
		})
	end
	return root, topBar
end

-- Compact Michroma keycap badge for HUD keyboard hints (e.g. TAB, R, L-SHIFT, V).
function UiKit.keycap(parent, keyText)
	local cap = UiKit.create("Frame", parent, {
		Name = "Key_" .. keyText,
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, 18),
		BackgroundColor3 = Theme.PANEL,
		BackgroundTransparency = 0.12,
		BorderSizePixel = 0,
	})
	UiKit.outline(cap, Theme.BORDER, 0.15, 1)
	UiKit.create("UIPadding", cap, {
		PaddingLeft = UDim.new(0, 5),
		PaddingRight = UDim.new(0, 5),
	})
	local text = UiKit.label(cap, string.upper(keyText), 10, Theme.FONT_TECH)
	text.AutomaticSize = Enum.AutomaticSize.X
	text.Size = UDim2.fromScale(0, 1)
	text.TextColor3 = Theme.BONE
	text.TextXAlignment = Enum.TextXAlignment.Center
	return cap, text
end

-- Military left-edge rarity bar (3px) + progressive bottom glow (only for Rare+ where glowStrength > 0).
function UiKit.rarityBar(parent, color, glowStrength, accentColor)
	local bar = UiKit.create("Frame", parent, {
		Name = "RarityBar",
		Size = UDim2.new(0, 3, 1, 0),
		BackgroundColor3 = color,
		BorderSizePixel = 0,
		ZIndex = 3,
	})
	if accentColor then
		UiKit.create("UIGradient", bar, {
			Rotation = 90,
			Color = ColorSequence.new(color, accentColor),
		})
	end

	local glow
	if glowStrength and glowStrength > 0 then
		local baseTrans = math.clamp(1 - glowStrength, 0.25, 0.92)
		local midTrans = math.clamp(baseTrans + (1 - baseTrans) * 0.6, 0.55, 0.97)
		glow = UiKit.create("Frame", parent, {
			Name = "RarityGlow",
			Size = UDim2.fromScale(1, 1),
			BackgroundColor3 = Color3.new(1, 1, 1),
			BorderSizePixel = 0,
			ZIndex = 1,
		})
		UiKit.create("UIGradient", glow, {
			Rotation = -90, -- Glow rises from bottom edge
			Color = ColorSequence.new(accentColor or color, color),
			Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, baseTrans),
				NumberSequenceKeypoint.new(0.45, midTrans),
				NumberSequenceKeypoint.new(1, 1),
			}),
		})
	end
	return bar, glow
end

-- Diagonal Hazard Amber bar (pure UIGradient, zero texture overhead).
function UiKit.hazardStripe(parent, height)
	local bar = UiKit.create("Frame", parent, {
		Name = "HazardStripe",
		Size = UDim2.new(1, 0, 0, height or 6),
		BackgroundColor3 = Theme.AMBER,
		BorderSizePixel = 0,
	})
	local segments = 9 -- Two intervals per stripe plus one endpoint must fit in 20 keypoints.
	local keys = {}
	for i = 0, segments * 2 do
		keys[i + 1] = NumberSequenceKeypoint.new(i / (segments * 2), i % 2 == 0 and 0.05 or 0.92)
	end
	UiKit.create("UIGradient", bar, {
		Rotation = -45,
		Transparency = NumberSequence.new(keys),
	})
	return bar
end

-- Weight in grams formatted as "3.6 kg".
function UiKit.kilos(grams)
	return ("%.1f kg"):format(grams / 1000)
end

-- Currency emblem: uses uploaded custom icon when available, otherwise clean tactical emblem.
function UiKit.coin(parent, currency, size)
	if currency.icon and currency.icon ~= "" then
		return UiKit.create("ImageLabel", parent, {
			Name = currency.id,
			Size = UDim2.fromOffset(size, size),
			BackgroundTransparency = 1,
			Image = currency.icon,
			ScaleType = Enum.ScaleType.Fit,
		})
	end
	local coin = UiKit.label(parent, currency.letter, math.max(10, math.round(size * 0.5)), Theme.FONT_TECH)
	coin.Name = currency.id
	coin.Size = UDim2.fromOffset(size, size)
	coin.TextXAlignment = Enum.TextXAlignment.Center
	coin.TextColor3 = Theme.CHARCOAL
	coin.BackgroundColor3 = currency.color
	coin.BackgroundTransparency = 0
	UiKit.outline(coin, Theme.CHARCOAL, 0.35, 1)
	return coin
end

-- Diagonal stripes for empty or locked slots.
function UiKit.stripes(parent, transparency)
	local stripes = UiKit.create("Frame", parent, {
		Name = "Stripes",
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Theme.GUNMETAL,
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

-- Compact tactical action button (sharp edges, Michroma uppercase, no rounded pill corners).
function UiKit.pill(parent, text, width, height)
	local pill = UiKit.create("TextButton", parent, {
		Name = text,
		Size = UDim2.fromOffset(width, height),
		BackgroundColor3 = Theme.SLOT,
		BackgroundTransparency = 0.15,
		BorderSizePixel = 0,
		Text = text,
		TextSize = 11,
		Font = Theme.FONT_TECH,
		TextColor3 = Theme.BONE,
		Modal = true,
	})
	UiKit.outline(pill, Theme.BORDER, 0.1, 1)
	return pill
end

-- Tactical button: primary uses Hazard Amber fill + Charcoal text; secondary uses Slot dark +
-- Gunmetal/Amber left accent bar and Bone text. Returns button and title label.
function UiKit.button(parent, title, subtitle, primary)
	local item = UiKit.create("TextButton", parent, {
		Name = title,
		Size = UDim2.new(1, -5, 0, 38),
		BackgroundColor3 = primary and Theme.AMBER or Theme.SLOT,
		BackgroundTransparency = primary and 0 or 0.12,
		BorderSizePixel = 0,
		AutoButtonColor = false,
		Modal = true,
		Text = "",
	})
	local stroke
	if not primary then
		stroke = UiKit.outline(item, Theme.BORDER, 0.25, 1)
	end
	local accentBar = UiKit.create("Frame", item, {
		Name = "AccentBar",
		Position = UDim2.fromOffset(0, 0),
		Size = UDim2.new(0, 3, 1, 0),
		BackgroundColor3 = primary and Theme.CHARCOAL or Theme.GUNMETAL,
		BackgroundTransparency = primary and 0.65 or 0,
		BorderSizePixel = 0,
	})

	local titleLabel = UiKit.label(item, string.upper(title), primary and 14 or 15, primary and Theme.FONT_TECH or Theme.FONT_DISPLAY)
	titleLabel.Position = UDim2.fromOffset(14, 0)
	titleLabel.Size = UDim2.new(1, -28, 1, 0)
	titleLabel.TextColor3 = primary and Theme.CHARCOAL or Theme.BONE

	if subtitle then
		local hint = UiKit.label(item, subtitle, 13, Theme.FONT_BODY)
		hint.Size = UDim2.new(0.44, -14, 1, 0)
		hint.Position = UDim2.fromScale(0.56, 0)
		hint.TextXAlignment = Enum.TextXAlignment.Right
		hint.TextColor3 = primary and Theme.CHARCOAL or Theme.MUTED
		hint.TextTransparency = primary and 0.18 or 0.1
		local function resizeText()
			hint.Visible = item.AbsoluteSize.X >= 310
			titleLabel.Size = hint.Visible and UDim2.new(0.56, -14, 1, 0) or UDim2.new(1, -28, 1, 0)
		end
		item:GetPropertyChangedSignal("AbsoluteSize"):Connect(resizeText)
		resizeText()
	end

	item.MouseEnter:Connect(function()
		if primary then
			item.BackgroundColor3 = Theme.AMBER:Lerp(Theme.BONE, 0.16)
		else
			item.BackgroundColor3 = Theme.GUNMETAL
			accentBar.BackgroundColor3 = Theme.AMBER
			if stroke then
				stroke.Color = Theme.AMBER
				stroke.Transparency = 0.2
			end
		end
	end)
	item.MouseLeave:Connect(function()
		if primary then
			item.BackgroundColor3 = Theme.AMBER
		else
			item.BackgroundColor3 = Theme.SLOT
			accentBar.BackgroundColor3 = Theme.GUNMETAL
			if stroke then
				stroke.Color = Theme.BORDER
				stroke.Transparency = 0.25
			end
		end
	end)
	return item, titleLabel
end

-- Clean rectangular progress/stat bar.
function UiKit.bar(parent, color)
	local track = UiKit.create("Frame", parent, {
		BackgroundColor3 = Theme.GUNMETAL,
		BackgroundTransparency = 0.35,
		BorderSizePixel = 0,
	})
	local fill = UiKit.create("Frame", track, {
		Size = UDim2.fromScale(0, 1),
		BackgroundColor3 = color,
		BorderSizePixel = 0,
	})
	return track, fill
end

-- Vertical ScrollingFrame styled with Gunmetal scrollbar.
function UiKit.scroller(parent, name)
	return UiKit.create("ScrollingFrame", parent, {
		Name = name,
		CanvasSize = UDim2.new(),
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		ScrollBarThickness = 3,
		ScrollBarImageColor3 = Theme.BORDER,
		ScrollingDirection = Enum.ScrollingDirection.Y,
		Selectable = false,
	})
end

return UiKit
