--[[
	LoadingScreen (ModuleScript, client only)

	What is in front of everything while something loads: the background of the menu out of focus, and
	what is being loaded. It is in ReplicatedFirst because it is there before the rest of the game.

		LoadingScreen.Show(text)  -- At once. If it was already there, it says that from now on.
		LoadingScreen.Say(text, share?)  -- share: how much of it is done, 0 to 1.
		LoadingScreen.Hide()      -- Little by little.
		LoadingScreen.IsOpen()

	Whatever happens, it goes away by itself after a while: no mistake must leave anybody locked out.
]]

local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local LoadingScreen = {}

-- Uploaded from assets/ui/loading_background.png: the scene of the menu, out of focus.
local BACKGROUND_IMAGE = "rbxassetid://118763038852691"
local BACKGROUND_COLOR = Color3.fromRGB(62, 49, 34) -- Until it arrives.
local SHADE_TRANSPARENCY = 0.55
local DISPLAY_ORDER = 1000
local MOST_SECONDS = 60
local FADE = TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)

local parts -- { gui, back, image, shade, text } once it is built.
local isOpen = false
local turn = 0 -- Goes up each time that it is shown or hidden.
local tweens = {} -- Those that hide it.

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
	})
	-- A button, so that nothing behind it can be pressed.
	local back = create("TextButton", gui, {
		Name = "Back",
		Size = UDim2.fromScale(1, 1),
		Text = "",
		AutoButtonColor = false,
		Selectable = false,
		Modal = true,
		BackgroundColor3 = BACKGROUND_COLOR,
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
		BackgroundColor3 = Color3.fromRGB(11, 12, 14),
		BorderSizePixel = 0,
	})
	local text = create("TextLabel", back, {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 0.9, 0),
		Size = UDim2.new(0.9, 0, 0, 24),
		BackgroundTransparency = 1,
		Font = Enum.Font.Gotham,
		TextSize = 18,
		TextColor3 = Color3.fromRGB(244, 244, 239),
	})
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	parts = { gui = gui, back = back, image = image, shade = shade, text = text }
	task.spawn(ContentProvider.PreloadAsync, ContentProvider, { image })
end

-- Calls set(instance, property, value) with what makes it seen, or not.
local function forEach(isSeen, set)
	set(parts.back, "BackgroundTransparency", isSeen and 0 or 1)
	set(parts.image, "ImageTransparency", isSeen and 0 or 1)
	set(parts.shade, "BackgroundTransparency", isSeen and SHADE_TRANSPARENCY or 1)
	set(parts.text, "TextTransparency", isSeen and 0 or 1)
end

function LoadingScreen.IsOpen()
	return isOpen
end

function LoadingScreen.Say(text, share)
	if parts then
		parts.text.Text = share and ("%s · %d%%"):format(text, math.clamp(share, 0, 1) * 100) or text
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
