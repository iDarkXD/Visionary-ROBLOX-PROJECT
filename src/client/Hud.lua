--[[
	Hud (ModuleScript, client only)

	What is always at the bottom of the screen: health (green), stamina (yellow) and the hotbar.
	The keys 1 to 9, or touching a slot, use what is in it (see ItemUse, on the server).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local InventoryLayout = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("InventoryLayout"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local ItemSlot = require(script.Parent:WaitForChild("ItemSlot"))
local Movement = require(script.Parent:WaitForChild("Movement"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local Hud = {}

local KEYS = {
	[Enum.KeyCode.One] = 1, [Enum.KeyCode.Two] = 2, [Enum.KeyCode.Three] = 3,
	[Enum.KeyCode.Four] = 4, [Enum.KeyCode.Five] = 5, [Enum.KeyCode.Six] = 6,
	[Enum.KeyCode.Seven] = 7, [Enum.KeyCode.Eight] = 8, [Enum.KeyCode.Nine] = 9,
}

local HEALTH = Color3.fromRGB(92, 204, 96)
local STAMINA = Color3.fromRGB(250, 206, 72)
local WARNING = Color3.fromRGB(255, 110, 90)

local SLOT, GAP = 56, 6
local WEAPON_SLOTS, GROUP_GAP = 4, 18 -- Between the weapons and the quick access.
local HEALTH_HEIGHT, STAMINA_HEIGHT, BAR_GAP = 14, 8, 5
local SLOTS_Y = HEALTH_HEIGHT + STAMINA_HEIGHT + BAR_GAP + 9
local BOTTOM_MARGIN = 12
local DESIGN_HEIGHT = 600 -- Screen height it was designed for.
local MIN_SCALE, MAX_SCALE = 0.62, 1.5
local MESSAGE_SECONDS = 2
local BAR_RESPONSE = 12

local COUNT = #InventoryLayout.HOTBAR
local WIDTH = COUNT * (SLOT + GAP) - GAP + GROUP_GAP

local player = Players.LocalPlayer

local function addBar(parent, y, height, color)
	local track = create("Frame", parent, {
		Position = UDim2.fromOffset(0, y),
		Size = UDim2.new(1, 0, 0, height),
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.35,
		BorderSizePixel = 0,
	})
	UiKit.round(track, height / 2)
	UiKit.outline(track, Color3.new(), 0.6)
	local fill = create("Frame", track, {
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = color,
		BorderSizePixel = 0,
	})
	UiKit.round(fill, height / 2)
	return track, fill
end

-- isVisible() says when to show it.
function Hud.Init(isVisible)
	local useItem = ReplicatedStorage:WaitForChild("UseItem")
	local gui = create("ScreenGui", player:WaitForChild("PlayerGui"), {
		Name = "VisionaryHud",
		ResetOnSpawn = false,
		Enabled = false,
		ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	})
	local panel = create("Frame", gui, {
		Name = "Panel",
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -BOTTOM_MARGIN),
		Size = UDim2.fromOffset(WIDTH, SLOTS_Y + SLOT),
		BackgroundTransparency = 1,
	})
	local scale = create("UIScale", panel, {})
	local function fit()
		scale.Scale = math.clamp(gui.AbsoluteSize.Y / DESIGN_HEIGHT, MIN_SCALE, MAX_SCALE)
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()

	local healthTrack, healthFill = addBar(panel, 0, HEALTH_HEIGHT, HEALTH)
	local healthText = label(healthTrack, "", 11, Enum.Font.GothamBold)
	healthText.Size = UDim2.fromScale(1, 1)
	healthText.TextXAlignment = Enum.TextXAlignment.Center
	healthText.TextStrokeTransparency = 0.5
	healthText.ZIndex = 2
	local _, staminaFill = addBar(panel, HEALTH_HEIGHT + BAR_GAP, STAMINA_HEIGHT, STAMINA)

	local message = label(panel, "", 14, Enum.Font.GothamBold)
	message.Position = UDim2.fromOffset(0, -28)
	message.Size = UDim2.new(1, 0, 0, 20)
	message.TextXAlignment = Enum.TextXAlignment.Center
	message.TextColor3 = WARNING
	message.TextStrokeTransparency = 0.6

	local function use(index)
		if gui.Enabled then
			useItem:FireServer(index)
		end
	end

	local slots = {}
	for index = 1, COUNT do
		local slot = ItemSlot.New(panel)
		slot.frame.Position = UDim2.fromOffset((index - 1) * (SLOT + GAP) + (index > WEAPON_SLOTS and GROUP_GAP or 0), SLOTS_Y)
		slot.frame.Size = UDim2.fromOffset(SLOT, SLOT)
		slot.frame.Selectable = false
		slot:SetNumber(tostring(index))
		slot.frame.Activated:Connect(function()
			use(index)
		end)
		slots[index] = slot
	end

	local lastMessage
	InventoryClient.Listen(function(state, text)
		for index, slot in ipairs(slots) do
			slot:SetEntry(state.Hotbar[index] or nil)
		end
		if text then
			local this = {}
			lastMessage = this
			message.Text = text
			task.delay(MESSAGE_SECONDS, function()
				if lastMessage == this then
					message.Text = ""
				end
			end)
		end
	end)

	player:GetAttributeChangedSignal("HeldSlot"):Connect(function()
		local held = player:GetAttribute("HeldSlot")
		for index, slot in ipairs(slots) do
			slot:SetSelected(index == held)
		end
	end)

	-- A shade that empties over the slot being used.
	local shade
	player:GetAttributeChangedSignal("UsingSlot"):Connect(function()
		if shade then
			shade:Destroy()
			shade = nil
		end
		local slot = slots[player:GetAttribute("UsingSlot")]
		if slot then
			shade = create("Frame", slot.frame, {
				Size = UDim2.fromScale(1, 1),
				BackgroundColor3 = HEALTH,
				BackgroundTransparency = 0.45,
				BorderSizePixel = 0,
				ZIndex = 4,
			})
			UiKit.round(shade, 8)
			local info = TweenInfo.new(player:GetAttribute("UseSeconds") or 1, Enum.EasingStyle.Linear)
			TweenService:Create(shade, info, { Size = UDim2.fromScale(1, 0) }):Play()
		end
	end)

	UserInputService.InputBegan:Connect(function(input, gameProcessed)
		if not gameProcessed and KEYS[input.KeyCode] and not UserInputService:GetFocusedTextBox() then
			use(KEYS[input.KeyCode])
		end
	end)

	local shownHealth, shownStamina = 1, 1
	RunService.RenderStepped:Connect(function(deltaTime)
		gui.Enabled = isVisible()
		local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		if not gui.Enabled or not humanoid then
			return
		end
		local blend = 1 - math.exp(-BAR_RESPONSE * deltaTime)
		local health = math.clamp(humanoid.Health / math.max(humanoid.MaxHealth, 1), 0, 1)
		local stamina, exhausted = Movement.GetStamina()
		shownHealth += (health - shownHealth) * blend
		shownStamina += (stamina - shownStamina) * blend
		healthFill.Size = UDim2.fromScale(shownHealth, 1)
		healthText.Text = tostring(math.ceil(humanoid.Health))
		staminaFill.Size = UDim2.fromScale(shownStamina, 1)
		staminaFill.BackgroundTransparency = exhausted and 0.6 or 0
	end)
end

return Hud
