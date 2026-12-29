--[[
	LoadingScreen (ModuleScript, client only, ReplicatedFirst)

	Tactical Decay loading overlay displayed before ReplicatedStorage replicates. Mirrors Theme.lua
	tokens locally so it renders instantly without yielding: Charcoal backdrop, VISIONARY stencil
	header + amber hazard stripe, Hazard Amber progress bar, and Michroma / RobotoCondensed copy.

		LoadingScreen.Show(text)          -- Immediately shows or updates the overlay.
		LoadingScreen.Say(text, share?)   -- Updates status text and optional 0..1 progress bar.
		LoadingScreen.Hide()              -- Smoothly fades out.
		LoadingScreen.IsOpen()
]]

local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local LoadingScreen = {}

-- Local copies of Theme.lua tokens (ReplicatedFirst cannot yield for ReplicatedStorage).
local CHARCOAL = Color3.fromRGB(20, 22, 18)
local GUNMETAL = Color3.fromRGB(46, 50, 42)
local BONE = Color3.fromRGB(232, 226, 208)
local MUTED = Color3.fromRGB(169, 167, 149)
local AMBER = Color3.fromRGB(242, 169, 59)
local FONT_DISPLAY = Enum.Font.Oswald
local FONT_TECH = Enum.Font.Michroma
local FONT_BODY = Enum.Font.RobotoCondensed

local BACKGROUND_IMAGE = "rbxassetid://118763038852691"
local LOGO_IMAGE = "" -- Set to uploaded assets/ui/logo_visionary.png when published
local SHADE_TRANSPARENCY = 0.32
local DISPLAY_ORDER = 1000
local MOST_SECONDS = 60
local FADE = TweenInfo.new(0.55, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local BAR_TWEEN = TweenInfo.new(0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)

local parts
local isOpen = false
local turn = 0
local tweens = {}
local barTween

local function create(className, parent, properties)
	local instance = Instance.new(className)
	for name, value in pairs(properties) do
		instance[name] = value
	end
	instance.Parent = parent
	return instance
end

local function build()
	local gui = create("ScreenGui", nil, {
		Name = "VisionaryLoading",
		DisplayOrder = DISPLAY_ORDER,
		ResetOnSpawn = false,
		ScreenInsets = Enum.ScreenInsets.None,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	})
	-- Full-screen input blocker while loading.
	local back = create("TextButton", gui, {
		Name = "Back",
		Size = UDim2.fromScale(1, 1),
		Text = "",
		AutoButtonColor = false,
		Selectable = false,
		Modal = true,
		BackgroundColor3 = CHARCOAL,
		BorderSizePixel = 0,
	})
	local image = create("ImageLabel", back, {
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		Image = BACKGROUND_IMAGE,
		ScaleType = Enum.ScaleType.Crop,
	})
	local shade = create("Frame", back, {
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = CHARCOAL,
		BorderSizePixel = 0,
	})

	-- Centered brand emblem / wordmark
	local brand = create("Frame", back, {
		Name = "Brand",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.44),
		Size = UDim2.fromOffset(380, 110),
		BackgroundTransparency = 1,
	})
	local logoImage, titleLabel, stripe, subtitleLabel
	if LOGO_IMAGE ~= "" then
		logoImage = create("ImageLabel", brand, {
			Size = UDim2.fromScale(1, 1),
			BackgroundTransparency = 1,
			Image = LOGO_IMAGE,
			ScaleType = Enum.ScaleType.Fit,
		})
	else
		titleLabel = create("TextLabel", brand, {
			Position = UDim2.fromOffset(0, 0),
			Size = UDim2.new(1, 0, 0, 58),
			BackgroundTransparency = 1,
			Font = FONT_DISPLAY,
			Text = "VISIONARY",
			TextSize = 56,
			TextColor3 = BONE,
		})
		stripe = create("Frame", brand, {
			AnchorPoint = Vector2.new(0.5, 0),
			Position = UDim2.new(0.5, 0, 0, 64),
			Size = UDim2.fromOffset(300, 7),
			BackgroundColor3 = AMBER,
			BorderSizePixel = 0,
		})
		local intervals = 18 -- Nine stripes plus the final endpoint use 19 of 20 keypoints.
		local keys = {}
		for i = 0, intervals do
			keys[i + 1] = NumberSequenceKeypoint.new(i / intervals, i % 2 == 0 and 0.05 or 0.92)
		end
		create("UIGradient", stripe, { Rotation = -45, Transparency = NumberSequence.new(keys) })

		subtitleLabel = create("TextLabel", brand, {
			Position = UDim2.fromOffset(0, 78),
			Size = UDim2.new(1, 0, 0, 18),
			BackgroundTransparency = 1,
			Font = FONT_TECH,
			Text = "POST-APOCALYPTIC SURVIVAL SHOOTER",
			TextSize = 11,
			TextColor3 = MUTED,
		})
	end

	-- Bottom loading bar & status
	local footer = create("Frame", back, {
		Name = "Footer",
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.fromScale(0.5, 0.91),
		Size = UDim2.new(0.65, 0, 0, 44),
		BackgroundTransparency = 1,
	})
	create("UISizeConstraint", footer, { MaxSize = Vector2.new(520, 44) })

	local text = create("TextLabel", footer, {
		Position = UDim2.fromOffset(0, 0),
		Size = UDim2.new(0.78, 0, 0, 20),
		BackgroundTransparency = 1,
		Font = FONT_TECH,
		TextSize = 12,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextColor3 = BONE,
	})
	local pct = create("TextLabel", footer, {
		Position = UDim2.fromScale(0.78, 0),
		Size = UDim2.new(0.22, 0, 0, 22),
		BackgroundTransparency = 1,
		Font = FONT_DISPLAY,
		Text = "",
		TextSize = 18,
		TextXAlignment = Enum.TextXAlignment.Right,
		TextColor3 = AMBER,
	})
	local track = create("Frame", footer, {
		Name = "ProgressTrack",
		Position = UDim2.fromOffset(0, 26),
		Size = UDim2.new(1, 0, 0, 5),
		BackgroundColor3 = GUNMETAL,
		BorderSizePixel = 0,
	})
	local fill = create("Frame", track, {
		Name = "ProgressFill",
		Size = UDim2.fromScale(0.08, 1),
		BackgroundColor3 = AMBER,
		BorderSizePixel = 0,
	})
	local hint = create("TextLabel", footer, {
		Position = UDim2.fromOffset(0, 34),
		Size = UDim2.new(1, 0, 0, 14),
		BackgroundTransparency = 1,
		Font = FONT_BODY,
		Text = "Stay alert outside the safe zone. Store valuable loot in the vault.",
		TextSize = 12,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextColor3 = MUTED,
	})

	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	parts = {
		gui = gui,
		back = back,
		image = image,
		shade = shade,
		logoImage = logoImage,
		titleLabel = titleLabel,
		stripe = stripe,
		subtitleLabel = subtitleLabel,
		text = text,
		pct = pct,
		track = track,
		fill = fill,
		hint = hint,
	}
	task.spawn(ContentProvider.PreloadAsync, ContentProvider, { image })
end

local function forEach(isSeen, set)
	set(parts.back, "BackgroundTransparency", isSeen and 0 or 1)
	set(parts.image, "ImageTransparency", isSeen and 0 or 1)
	set(parts.shade, "BackgroundTransparency", isSeen and SHADE_TRANSPARENCY or 1)
	set(parts.text, "TextTransparency", isSeen and 0 or 1)
	set(parts.pct, "TextTransparency", isSeen and 0 or 1)
	set(parts.hint, "TextTransparency", isSeen and 0.15 or 1)
	set(parts.track, "BackgroundTransparency", isSeen and 0.25 or 1)
	set(parts.fill, "BackgroundTransparency", isSeen and 0 or 1)
	if parts.logoImage then
		set(parts.logoImage, "ImageTransparency", isSeen and 0 or 1)
	end
	if parts.titleLabel then
		set(parts.titleLabel, "TextTransparency", isSeen and 0 or 1)
	end
	if parts.stripe then
		set(parts.stripe, "BackgroundTransparency", isSeen and 0 or 1)
	end
	if parts.subtitleLabel then
		set(parts.subtitleLabel, "TextTransparency", isSeen and 0.1 or 1)
	end
end

function LoadingScreen.IsOpen()
	return isOpen
end

function LoadingScreen.Say(text, share)
	if not parts then
		return
	end
	parts.text.Text = string.upper(text or "LOADING")
	if share ~= nil then
		local clamped = math.clamp(share, 0, 1)
		parts.pct.Text = ("%d%%"):format(math.round(clamped * 100))
		if barTween then
			barTween:Cancel()
		end
		barTween = TweenService:Create(parts.fill, BAR_TWEEN, { Size = UDim2.fromScale(math.max(0.04, clamped), 1) })
		barTween:Play()
	else
		parts.pct.Text = ""
	end
end

function LoadingScreen.Show(text)
	if not parts then
		build()
	end
	turn += 1
	local mine = turn
	isOpen = true
	for _, tween in ipairs(tweens) do
		tween:Cancel()
	end
	tweens = {}
	parts.fill.Size = UDim2.fromScale(0.08, 1)
	forEach(true, function(instance, property, value)
		instance[property] = value
	end)
	parts.back.Modal, parts.back.Active = true, true
	parts.gui.Enabled = true
	LoadingScreen.Say(text)
	task.delay(MOST_SECONDS, function()
		if turn == mine then
			LoadingScreen.Hide()
		end
	end)
end

function LoadingScreen.Hide()
	if not isOpen then
		return
	end
	turn += 1
	local mine = turn
	isOpen = false
	parts.back.Modal, parts.back.Active = false, false
	forEach(false, function(instance, property, value)
		local tween = TweenService:Create(instance, FADE, { [property] = value })
		table.insert(tweens, tween)
		tween:Play()
	end)
	task.delay(FADE.Time, function()
		if turn == mine then
			parts.gui.Enabled = false
		end
	end)
end

return LoadingScreen
