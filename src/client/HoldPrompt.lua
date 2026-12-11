--[[
	HoldPrompt (ModuleScript, client only)

	How the game shows any ProximityPrompt whose Style is Custom: the key to press, what it does
	and, if it has to be held, a bar that fills up meanwhile. If the prompt is of something with a
	rarity, like a crate, in its colour. The dead get none.

		HoldPrompt.Start()
		HoldPrompt.IsShown() -> whether there is some on the screen
]]

local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Perks = require(Shared:WaitForChild("Perks"))
local TouchControls = require(script.Parent:WaitForChild("TouchControls"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local HoldPrompt = {}

local SIZE = Vector2.new(264, 68)
local KEY_SIZE = 40
local HEIGHT_ON_SCREEN = 0.68 -- Share of the screen, from the top. Above the Hud.
local HEIGHT_ON_TOUCH_SCREEN = 0.6
local TOUCH_MARGIN = 10 -- To the buttons.
local CANCEL_SECONDS = 0.15
local DONE_SECONDS = 2 -- Out of sight after completing it, while what it does happens.
local HUMANOID_TIMEOUT = 10

local shown = 0 -- How many.

local function colorOf(prompt)
	local model = prompt:FindFirstAncestorOfClass("Model")
	local rarity = model and ItemCatalog.RARITIES[model:GetAttribute("Rarity")]
	return rarity and rarity.color or UiKit.GOLD
end

-- Some players take less than the rest to open crates (see Perks). The server does not know it.
local function quicken(prompt)
	local model = prompt:FindFirstAncestorOfClass("Model")
	local usual = model and model:GetAttribute("Seconds")
	if usual and prompt.HoldDuration > 0 then
		prompt.HoldDuration = Perks.OpenSeconds(Players.LocalPlayer, usual)
	end
end

local function keyName(prompt, inputType)
	if inputType == Enum.ProximityPromptInputType.Keyboard then
		return prompt.KeyboardKeyCode.Name
	elseif inputType == Enum.ProximityPromptInputType.Gamepad then
		return (prompt.GamepadKeyCode.Name:gsub("Button", ""))
	end
	return "●" -- Touch: hold the prompt itself.
end

-- Where its middle is. On touch screens, clear of the buttons on the right.
local function placeOn(gui, inputType)
	if inputType ~= Enum.ProximityPromptInputType.Touch then
		return UDim2.fromScale(0.5, HEIGHT_ON_SCREEN)
	end
	local rightmost = TouchControls.GetLeft() - TOUCH_MARGIN - SIZE.X / 2
	return UDim2.new(0, math.min(gui.AbsoluteSize.X / 2, rightmost), HEIGHT_ON_TOUCH_SCREEN, 0)
end

local function show(prompt, inputType)
	local color = colorOf(prompt)
	local gui = create("ScreenGui", Players.LocalPlayer:WaitForChild("PlayerGui"), {
		Name = "VisionaryPrompt",
		ResetOnSpawn = false,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	})
	local panel = create("TextButton", gui, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = placeOn(gui, inputType),
		Size = UDim2.fromOffset(SIZE.X, SIZE.Y),
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.25,
		AutoButtonColor = false,
		Selectable = false,
		Text = "",
	})
	UiKit.round(panel, 12)
	UiKit.outline(panel, color, 0.35)

	local key = label(panel, keyName(prompt, inputType), 20, Enum.Font.GothamBlack)
	key.Position = UDim2.fromOffset(12, (SIZE.Y - KEY_SIZE) / 2)
	key.Size = UDim2.fromOffset(KEY_SIZE, KEY_SIZE)
	key.TextXAlignment = Enum.TextXAlignment.Center
	key.TextColor3 = UiKit.DARK
	key.BackgroundColor3 = UiKit.TEXT
	key.BackgroundTransparency = 0
	UiKit.round(key, 8)

	local x = 12 + KEY_SIZE + 14
	local title = label(panel, "", 16, Enum.Font.GothamBold)
	title.Size = UDim2.new(1, -x - 12, 0, 20)
	title.TextColor3 = color
	local hint = label(panel, "", 13, Enum.Font.Gotham)
	hint.Size = UDim2.new(1, -x - 12, 0, 16)
	hint.TextColor3 = UiKit.TEXT_DIM

	local track = create("Frame", panel, {
		Position = UDim2.fromOffset(x, 51),
		Size = UDim2.new(1, -x - 14, 0, 5),
		BackgroundColor3 = UiKit.LINE,
		BackgroundTransparency = 0.6,
		BorderSizePixel = 0,
	})
	UiKit.round(track, 3)
	local fill = create("Frame", track, {
		Size = UDim2.fromScale(0, 1),
		BackgroundColor3 = color,
		BorderSizePixel = 0,
	})
	UiKit.round(fill, 3)

	local function fillTo(amount, seconds)
		TweenService:Create(fill, TweenInfo.new(seconds, Enum.EasingStyle.Linear), { Size = UDim2.fromScale(amount, 1) }):Play()
	end
	local function showTexts()
		quicken(prompt)
		local isHeld = prompt.HoldDuration > 0
		local y = isHeld and 10 or 16
		title.Text = prompt.ObjectText
		title.Position = UDim2.fromOffset(x, y)
		hint.Text = isHeld and "Hold to " .. prompt.ActionText:lower() or prompt.ActionText
		hint.Position = UDim2.fromOffset(x, y + 20)
		track.Visible = isHeld
	end
	showTexts()
	local connections = {
		prompt:GetPropertyChangedSignal("ObjectText"):Connect(showTexts),
		prompt:GetPropertyChangedSignal("ActionText"):Connect(showTexts),
		prompt:GetPropertyChangedSignal("HoldDuration"):Connect(showTexts),
		prompt.PromptButtonHoldBegan:Connect(function()
			fillTo(1, prompt.HoldDuration)
		end),
		prompt.PromptButtonHoldEnded:Connect(function()
			fillTo(0, CANCEL_SECONDS)
		end),
		prompt.Triggered:Connect(function()
			gui.Enabled = false
			task.wait(DONE_SECONDS)
			gui.Enabled = true
		end),
	}
	if inputType == Enum.ProximityPromptInputType.Touch then
		panel.InputBegan:Connect(function(input)
			if input.UserInputType == Enum.UserInputType.Touch then
				prompt:InputHoldBegin()
			end
		end)
		panel.InputEnded:Connect(function(input)
			if input.UserInputType == Enum.UserInputType.Touch then
				prompt:InputHoldEnd()
			end
		end)
	end

	shown += 1
	prompt.PromptHidden:Wait()
	shown -= 1
	for _, connection in ipairs(connections) do
		connection:Disconnect()
	end
	gui:Destroy()
end

local function watchCharacter(character)
	ProximityPromptService.Enabled = true
	local humanoid = character:WaitForChild("Humanoid", HUMANOID_TIMEOUT)
	if humanoid then
		humanoid.Died:Once(function()
			ProximityPromptService.Enabled = false
		end)
	end
end

function HoldPrompt.IsShown()
	return shown > 0
end

function HoldPrompt.Start()
	local player = Players.LocalPlayer
	player.CharacterAdded:Connect(watchCharacter)
	if player.Character then
		task.spawn(watchCharacter, player.Character)
	end
	ProximityPromptService.PromptShown:Connect(function(prompt, inputType)
		if prompt.Style == Enum.ProximityPromptStyle.Custom then
			show(prompt, inputType)
		end
	end)
end

return HoldPrompt
