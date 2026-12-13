--[[
	Hud (ModuleScript, client only)

	What is always at the bottom of the screen: a compass, health (green), stamina (yellow), the ammo
	that is left, whether the player carries too much, and the hotbar. What is in a slot of it is used (see ItemUse, on the server) by touching it
	or with its key, from 1 to 9. With a gamepad, some buttons change of weapon and others choose
	one of the rest and use it (see Inputs).

	And at the top, a warning in the middle of a fight (see Fights, on the server).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local InventoryLayout = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("InventoryLayout"))
local Effects = require(script.Parent:WaitForChild("Effects"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local Minimap = require(script.Parent:WaitForChild("Minimap"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local ItemSlot = require(script.Parent:WaitForChild("ItemSlot"))
local Movement = require(script.Parent:WaitForChild("Movement"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))
local Weapons = require(script.Parent:WaitForChild("Weapons"))

local create, label = UiKit.create, UiKit.label

local Hud = {}

local HEALTH = Color3.fromRGB(92, 204, 96)
local STAMINA = Color3.fromRGB(250, 206, 72)
local WARNING = UiKit.WARNING

local SLOT, GAP = 56, 6
-- The ones of the weapons are wider; less in narrow screens, such as a phone's.
local WIDE_SLOT, NARROW_WIDE_SLOT, NARROW_SCREEN = 112, 84, 900
local SIDE_SHARE, TOUCH_SIDE_SHARE = 0.05, 0.17 -- Of the screen, at each side, that is left for other things.
local WEAPON_SLOTS, GROUP_GAP = 4, 18 -- Between the weapons and the quick access.
local HEALTH_HEIGHT, STAMINA_HEIGHT, BAR_GAP = 14, 8, 5
local SLOTS_Y = HEALTH_HEIGHT + STAMINA_HEIGHT + BAR_GAP + 9
local BOTTOM_MARGIN = 12
local FIGHT_SIZE, FIGHT_MARGIN = Vector2.new(330, 46), 10
local DESIGN_HEIGHT = 600 -- Screen height it was designed for.
local MIN_SCALE, MAX_SCALE = 0.62, 1.5
local MIN_FIGHT_SCALE = 0.8
local MESSAGE_SECONDS = 3
local AMMO_WIDTH = 135
local BURDENS = { -- See Movement.GetBurden.
	Heavy = { text = "OVERWEIGHT", color = STAMINA },
	Stuck = { text = "TOO HEAVY", color = WARNING },
}
local BAR_RESPONSE = 12
-- The compass, over the bars: how wide, how high, and how many degrees fit in it.
local COMPASS_WIDTH, COMPASS_HEIGHT, COMPASS_DEGREES, COMPASS_Y = 300, 22, 130, -30
local COMPASS_STEP = 15
local POINTS = { [0] = "N", [45] = "NE", [90] = "E", [135] = "SE", [180] = "S", [225] = "SW", [270] = "W", [315] = "NW" }

local COUNT = #InventoryLayout.HOTBAR

local player = Players.LocalPlayer
local useItem
local gui
local slots = {}
local chosen -- With a gamepad, the slot of the quick access that its button would use.

------------------------------------------------------------------------------- The hotbar

local function use(index)
	if gui.Enabled then
		useItem:FireServer(index)
	end
end

-- The slot with something in it that goes after (step 1) or before (-1) that one, from `first`
-- to `last`, or nil.
local function nextSlot(index, step, first, last)
	local state = InventoryClient.Get()
	local count = last - first + 1
	for i = 1, count do
		local slot = first + (index - first + step * i) % count
		if state and state.Hotbar[slot] then
			return slot
		end
	end
	return nil
end

local function showSelected()
	local held = player:GetAttribute("HeldSlot")
	local isGamepad = UserInputService.PreferredInput == Enum.PreferredInput.Gamepad
	for index, slot in ipairs(slots) do
		slot:SetSelected(index == held or (isGamepad and index == chosen))
	end
end

local function changeWeapon(step)
	local held = player:GetAttribute("HeldSlot") or (step > 0 and 0 or WEAPON_SLOTS + 1)
	local slot = nextSlot(held, step, 1, WEAPON_SLOTS)
	if slot then
		use(slot)
	end
end

local function chooseItem()
	chosen = nextSlot(chosen or WEAPON_SLOTS, 1, WEAPON_SLOTS + 1, COUNT)
	showSelected()
end

local function useChosen()
	local state = InventoryClient.Get()
	if not (chosen and state and state.Hotbar[chosen]) then
		chooseItem()
	end
	if chosen then
		use(chosen)
	end
end

-- The ones of the weapons, that wide. Returns how wide they are altogether.
local function placeSlots(weaponWidth)
	local x = 0
	for index, slot in ipairs(slots) do
		local width = index <= WEAPON_SLOTS and weaponWidth or SLOT
		slot.frame.Position = UDim2.fromOffset(x, SLOTS_Y)
		slot.frame.Size = UDim2.fromOffset(width, SLOT)
		x += width + GAP + (index == WEAPON_SLOTS and GROUP_GAP or 0)
	end
	return x - GAP
end

local function addSlots(panel)
	for index = 1, COUNT do
		local slot = ItemSlot.New(panel)
		slot.frame.Selectable = false
		if index <= WEAPON_SLOTS then
			slot:SetWide()
		end
		slot:SetNumber(tostring(index))
		local function useIt()
			use(index)
		end
		slot.frame.Activated:Connect(useIt)
		Inputs.OnPressed("Slot" .. index, useIt)
		slots[index] = slot
	end
	Inputs.OnPressed("NextWeapon", function()
		changeWeapon(1)
	end)
	Inputs.OnPressed("PreviousWeapon", function()
		changeWeapon(-1)
	end)
	Inputs.OnPressed("NextItem", chooseItem)
	Inputs.OnPressed("UseItem", useChosen)
	player:GetAttributeChangedSignal("HeldSlot"):Connect(showSelected)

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
			local info = TweenInfo.new(player:GetAttribute("UseSeconds") or 1, Enum.EasingStyle.Linear)
			TweenService:Create(shade, info, { Size = UDim2.fromScale(1, 0) }):Play()
		end
	end)
end

------------------------------------------------------------------------------- What goes over it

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

local function addText(parent, y, height, size, font, alignment)
	local text = label(parent, "", size, font)
	text.Position = UDim2.fromOffset(0, y)
	text.Size = UDim2.new(1, 0, 0, height)
	text.TextXAlignment = alignment
	text.TextStrokeTransparency = 0.5
	text.ZIndex = 2
	return text
end

-- Returns what has to be called each frame.
local function addBars(panel)
	local healthTrack, healthFill = addBar(panel, 0, HEALTH_HEIGHT, HEALTH)
	local healthText = addText(healthTrack, 0, HEALTH_HEIGHT, 11, Enum.Font.GothamBold, Enum.TextXAlignment.Center)
	local _, staminaFill = addBar(panel, HEALTH_HEIGHT + BAR_GAP, STAMINA_HEIGHT, STAMINA)
	local ammoText = addText(panel, -32, 28, 24, Enum.Font.GothamBlack, Enum.TextXAlignment.Right)
	ammoText.RichText = true
	local burdenText = addText(panel, -38, 34, 14, Enum.Font.GothamBlack, Enum.TextXAlignment.Left)
	burdenText.RichText = true

	local shownHealth, shownStamina = 1, 1
	return function(humanoid, deltaTime)
		local blend = 1 - math.exp(-BAR_RESPONSE * deltaTime)
		local health = math.clamp(humanoid.Health / math.max(humanoid.MaxHealth, 1), 0, 1)
		local stamina, exhausted = Movement.GetStamina()
		shownHealth += (health - shownHealth) * blend
		shownStamina += (stamina - shownStamina) * blend
		healthFill.Size = UDim2.fromScale(shownHealth, 1)
		healthText.Text = tostring(math.ceil(math.max(0, humanoid.Health)))
		staminaFill.Size = UDim2.fromScale(shownStamina, 1)
		staminaFill.BackgroundTransparency = exhausted and 0.6 or 0

		local loaded, spare, isReloading = Weapons.GetAmmo()
		ammoText.Text = loaded and ('<font size="12">%s</font>  %d<font size="14">  / %d</font>')
			:format(isReloading and "RELOADING" or "AMMO", loaded, spare) or ""
		ammoText.TextColor3 = loaded == 0 and not isReloading and WARNING or UiKit.TEXT
		-- On touch screens, the button to attack is on the right.
		local isTouch = Inputs.IsTouch()
		ammoText.TextXAlignment = isTouch and Enum.TextXAlignment.Left or Enum.TextXAlignment.Right

		local burden = BURDENS[Movement.GetBurden()]
		burdenText.Visible = burden ~= nil
		if burden then
			local state = InventoryClient.Get()
			burdenText.Text = ('%s\n<font size="11">%.1f / %s</font>'):format(burden.text,
				InventoryLayout.GetTotalWeight(state) / 1000, UiKit.kilos(InventoryLayout.GetCapacity(state.Equipment, player)))
			burdenText.TextColor3 = burden.color
			burdenText.Position = UDim2.fromOffset(0, isTouch and -70 or -38)
		end
	end
end

-- Returns what has to be called each frame.
local function addCompass(panel)
	local strip = create("Frame", panel, {
		Name = "Compass",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, COMPASS_Y),
		Size = UDim2.fromOffset(COMPASS_WIDTH, COMPASS_HEIGHT),
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.55,
		BorderSizePixel = 0,
		ClipsDescendants = true,
	})
	UiKit.round(strip, 6)
	local marks = {}
	for degrees = 0, 359, COMPASS_STEP do
		local name = POINTS[degrees]
		local mark = addText(strip, 0, COMPASS_HEIGHT, name and (#name == 1 and 15 or 11) or 10,
			name and Enum.Font.GothamBlack or Enum.Font.GothamBold, Enum.TextXAlignment.Center)
		mark.AnchorPoint = Vector2.new(0.5, 0)
		mark.Size = UDim2.fromOffset(30, COMPASS_HEIGHT)
		mark.Text = name or "|"
		mark.TextColor3 = degrees == 0 and Color3.fromRGB(255, 96, 86) or name and UiKit.TEXT or UiKit.TEXT_DIM
		marks[degrees] = mark
	end
	local middle = create("Frame", strip, {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0),
		Size = UDim2.new(0, 2, 0, 4),
		BackgroundColor3 = STAMINA,
		BorderSizePixel = 0,
		ZIndex = 3,
	})
	local pixels = COMPASS_WIDTH / COMPASS_DEGREES -- For each degree.
	return function()
		local heading = Minimap.Heading()
		strip.Visible = heading ~= nil
		middle.Visible = heading ~= nil
		if not heading then
			return
		end
		for degrees, mark in pairs(marks) do
			local away = (degrees - heading + 540) % 360 - 180
			mark.Visible = math.abs(away) < COMPASS_DEGREES / 2 + 10
			mark.Position = UDim2.fromOffset(COMPASS_WIDTH / 2 + away * pixels, 0)
		end
	end
end

-- Returns what has to be called each frame.
local function addFight()
	local sign = create("Frame", gui, {
		Name = "Fight",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, FIGHT_MARGIN),
		Size = UDim2.fromOffset(FIGHT_SIZE.X, FIGHT_SIZE.Y),
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.35,
		BorderSizePixel = 0,
		Visible = false,
	})
	UiKit.round(sign, 12)
	UiKit.outline(sign, WARNING, 0.4)
	local title = addText(sign, 5, 20, 15, Enum.Font.GothamBlack, Enum.TextXAlignment.Center)
	title.TextColor3 = WARNING
	local hint = addText(sign, 24, 16, 12, Enum.Font.GothamBold, Enum.TextXAlignment.Center)
	hint.Text = "If you leave now, you lose what you carry"
	return sign, function()
		local seconds = (player:GetAttribute("FightEnds") or 0) - workspace:GetServerTimeNow()
		sign.Visible = seconds > 0
		title.Text = ("IN COMBAT  ·  %d"):format(math.ceil(seconds))
	end
end

-- Returns what shows a message for a while.
local function addMessage(panel)
	local text = addText(panel, -90, 80, 14, Enum.Font.GothamBold, Enum.TextXAlignment.Center)
	-- If it is long, in several lines: the ammo is beside it.
	text.Position = UDim2.fromOffset(AMMO_WIDTH, -90 + COMPASS_Y)
	text.Size = UDim2.new(1, -2 * AMMO_WIDTH, 0, 80)
	text.TextWrapped = true
	text.TextYAlignment = Enum.TextYAlignment.Bottom
	local last
	return function(message, isGood)
		local this = {}
		last = this
		text.Text = message
		text.TextColor3 = isGood and UiKit.TEXT or WARNING
		task.delay(MESSAGE_SECONDS, function()
			if last == this then
				text.Text = ""
			end
		end)
	end
end

-- isVisible() says when to show it.
function Hud.Init(isVisible)
	useItem = ReplicatedStorage:WaitForChild("UseItem")
	gui = create("ScreenGui", player:WaitForChild("PlayerGui"), {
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
		BackgroundTransparency = 1,
	})
	local fightSign, updateFight = addFight()
	local panelScale, fightScale = create("UIScale", panel, {}), create("UIScale", fightSign, {})
	addSlots(panel)
	local function fit()
		local screen = gui.AbsoluteSize
		local scale = screen.Y / DESIGN_HEIGHT
		local width = placeSlots(screen.X < NARROW_SCREEN and NARROW_WIDE_SLOT or WIDE_SLOT)
		local room = screen.X * (1 - 2 * (UserInputService.TouchEnabled and TOUCH_SIDE_SHARE or SIDE_SHARE))
		panel.Size = UDim2.fromOffset(width, SLOTS_Y + SLOT)
		panelScale.Scale = math.max(0.1, math.min(math.clamp(scale, MIN_SCALE, MAX_SCALE), room / width))
		fightScale.Scale = math.clamp(scale, MIN_FIGHT_SCALE, MAX_SCALE)
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()

	local updateBars = addBars(panel)
	local updateCompass = addCompass(panel)
	local showMessage = addMessage(panel)
	InventoryClient.Listen(function(state, message, _, isGood)
		for index, slot in ipairs(slots) do
			slot:SetEntry(state.Hotbar[index] or nil)
		end
		if message then
			showMessage(message, isGood)
		end
		if isGood then
			Effects.Sound("PickUp", workspace.CurrentCamera.CFrame.Position)
		end
	end)
	RunService.RenderStepped:Connect(function(deltaTime)
		gui.Enabled = isVisible()
		local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		if gui.Enabled and humanoid then
			updateBars(humanoid, deltaTime)
			updateCompass()
			updateFight()
		end
	end)
end

return Hud
