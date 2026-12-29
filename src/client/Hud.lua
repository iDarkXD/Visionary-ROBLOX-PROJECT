--[[
	Hud (ModuleScript, client only)

	Tactical Decay in-game HUD structured into 3 independent bottom blocks + top-center compass & combat alert:
	  1. Bottom-Left (VitalsPanel): Health (Signal Green / critical Rust Red pulse), Stamina (Hazard Amber),
	     and live Weight/Burden badge (NORMAL / OVERWEIGHT / TOO HEAVY). Above it, food, water, body
     temperature and conditions (see SurvivalHud).
	  2. Bottom-Center (HotbarPanel): Left-aligned keyboard hints row (PC only, auto-hidden on Touch/Gamepad),
	     4 wide weapon slots (3D ViewportFrame previews + role tags) + 18px gap + 5 square quick slots.
	  3. Bottom-Right (HeldItemPanel): Mini 3D preview of held weapon/item, rarity + category header,
	     Oswald item name, and dynamic ammo/reload or consumable/melee readout. Smoothly hidden when empty.
	  4. Top-Center (Compass & FightSign): Tactical heading strip and PvP/combat timer warning.

	Performance notes:
	  - Zero per-frame text re-layout: all labels are dirty-checked against cached values before writing.
	  - 3D held-item preview rebuilds only when the held item's id/rarity/attachments key changes.
	  - Uses UserInputService.PreferredInput (modern Roblox API) for responsive cross-platform layout.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Theme = require(Shared:WaitForChild("Theme"))
local WeaponBuild = require(Shared:WaitForChild("WeaponBuild"))

local Effects = require(script.Parent:WaitForChild("Effects"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local Minimap = require(script.Parent:WaitForChild("Minimap"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local ItemIcon = require(script.Parent:WaitForChild("ItemIcon"))
local ItemSlot = require(script.Parent:WaitForChild("ItemSlot"))
local Movement = require(script.Parent:WaitForChild("Movement"))
local HudOptions = require(script.Parent:WaitForChild("HudOptions"))
local SurvivalHud = require(script.Parent:WaitForChild("SurvivalHud"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))
local Weapons = require(script.Parent:WaitForChild("Weapons"))

local create, label = UiKit.create, UiKit.label

local Hud = {}

-- Layout geometry matching docs/graphics_implementation_plan_V1.md & diseno_hud_visionary.png
local BOTTOM_MARGIN = 24
local SIDE_MARGIN = 28
local BLOCK_GAP = 18

local VITALS_WIDTH, VITALS_HEIGHT = 320, 146
local HELD_WIDTH, HELD_HEIGHT = 330, 102

local WEAPON_SLOTS, GROUP_GAP = 4, 18
local WIDE_W, WIDE_H = 124, 66
local NARROW_WIDE_W, NARROW_H = 88, 56
local QUICK_SIZE, NARROW_QUICK = 66, 54
local SLOT_GAP = 7
local NARROW_SCREEN = 900

local DESIGN_HEIGHT = 900
local MIN_SCALE, MAX_SCALE = 0.58, 1.15
local MIN_FIGHT_SCALE = 0.8
local FIGHT_SIZE, FIGHT_MARGIN = Vector2.new(340, 50), 40
local MESSAGE_SECONDS = 3
local BAR_RESPONSE = 12
local CRITICAL_HEALTH_SHARE = 0.25

-- Top-center compass strip: width, height, visible field of view in degrees, and top margin.
local COMPASS_WIDTH, COMPASS_HEIGHT, COMPASS_DEGREES, COMPASS_MARGIN = 300, 24, 130, 10
local COMPASS_STEP = 15
local POINTS = { [0] = "N", [45] = "NE", [90] = "E", [135] = "SE", [180] = "S", [225] = "SW", [270] = "W", [315] = "NW" }

local HOTBAR_ROLES = { "PRIMARY", "PRIMARY", "SIDEARM", "MELEE" }
local BURDEN_STYLE = {
	Normal = { text = "NORMAL", color = Theme.GREEN },
	Heavy = { text = "OVERWEIGHT", color = Theme.AMBER },
	Stuck = { text = "TOO HEAVY", color = Theme.RED },
}
local HINT_ITEMS = {
	{ action = "Inventory", fallback = "TAB", label = "Inventory" },
	{ action = "Reload", fallback = "R", label = "Reload" },
	{ action = "Run", fallback = "L-SHIFT", label = "Sprint" },
	{ action = "View", fallback = "V", label = "Camera" },
}

local MUTED_HEX = Theme.ToHex(Theme.MUTED)
local RED_HEX = Theme.ToHex(Theme.RED)
local BONE_HEX = Theme.ToHex(Theme.BONE)

local COUNT = #InventoryLayout.HOTBAR

local player = Players.LocalPlayer
local useItem
local gui
local slots = {}
local chosen -- Gamepad quick-access cursor.

------------------------------------------------------------------------------- Helpers

local function use(index)
	if gui.Enabled then
		useItem:FireServer(index)
	end
end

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
	local isGamepad = Inputs.IsGamepad()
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

local function isWeaponSlot(slotName)
	return slotName == "Primary" or slotName == "Secondary" or slotName == "Melee"
end

------------------------------------------------------------------------------- 1. VitalsPanel (Bottom-Left)

local function buildVitals(parent)
	local panel, topAccent = UiKit.panel(parent, Theme.GREEN, {
		name = "VitalsPanel",
		backgroundColor = Theme.CHARCOAL,
		backgroundTransparency = Theme.HUD_TRANSPARENCY,
		borderColor = Theme.BORDER,
		borderTransparency = 0.2,
	})
	panel.AnchorPoint = Vector2.new(0, 1)
	panel.Size = UDim2.fromOffset(VITALS_WIDTH, VITALS_HEIGHT)

	local pad = create("Frame", panel, {
		Name = "Inner",
		Position = UDim2.fromOffset(12, 10),
		Size = UDim2.new(1, -24, 1, -18),
		BackgroundTransparency = 1,
	})

	-- Health header row
	local healthTitle = label(pad, "+  HEALTH", 20, Theme.FONT_TECH)
	healthTitle.Position = UDim2.fromOffset(0, 0)
	healthTitle.Size = UDim2.new(0.45, 0, 0, 26)
	healthTitle.TextColor3 = Theme.GREEN

	local healthValue = label(pad, "100 / 100", 26, Theme.FONT_DISPLAY)
	healthValue.Position = UDim2.new(0.45, 0, 0, -1)
	healthValue.Size = UDim2.new(0.55, 0, 0, 28)
	healthValue.TextXAlignment = Enum.TextXAlignment.Right
	healthValue.RichText = true

	local healthTrack, healthFill = UiKit.bar(pad, Theme.GREEN)
	healthTrack.Name = "HealthBar"
	healthTrack.Position = UDim2.fromOffset(0, 29)
	healthTrack.Size = UDim2.new(1, 0, 0, 15)
	healthTrack.BackgroundColor3 = Theme.GUNMETAL
	healthTrack.BackgroundTransparency = 0.25

	-- Stamina header row
	local staminaTitle = label(pad, "STAMINA", 20, Theme.FONT_TECH)
	staminaTitle.Position = UDim2.fromOffset(0, 51)
	staminaTitle.Size = UDim2.new(0.55, 0, 0, 26)
	staminaTitle.TextColor3 = Theme.AMBER

	local staminaValue = label(pad, "100%", 24, Theme.FONT_DISPLAY)
	staminaValue.Position = UDim2.new(0.55, 0, 0, 51)
	staminaValue.Size = UDim2.new(0.45, 0, 0, 26)
	staminaValue.TextXAlignment = Enum.TextXAlignment.Right
	staminaValue.TextColor3 = Theme.BONE

	local staminaTrack, staminaFill = UiKit.bar(pad, Theme.AMBER)
	staminaTrack.Name = "StaminaBar"
	staminaTrack.Position = UDim2.fromOffset(0, 80)
	staminaTrack.Size = UDim2.new(1, 0, 0, 13)
	staminaTrack.BackgroundColor3 = Theme.GUNMETAL
	staminaTrack.BackgroundTransparency = 0.25

	-- Divider
	create("Frame", pad, {
		Position = UDim2.fromOffset(0, 101),
		Size = UDim2.new(1, 0, 0, 1),
		BackgroundColor3 = Theme.GUNMETAL,
		BorderSizePixel = 0,
	})

	-- Weight & burden status row
	local weightText = label(pad, "0.0 / 20.0 kg", 13, Theme.FONT_BODY)
	weightText.Position = UDim2.fromOffset(0, 107)
	weightText.Size = UDim2.new(0.55, 0, 0, 18)
	weightText.TextColor3 = Theme.MUTED

	local burdenFrame = create("Frame", pad, {
		Name = "BurdenBadge",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, 0, 0, 107),
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, 18),
		BackgroundColor3 = Theme.PANEL,
		BackgroundTransparency = 0.1,
		BorderSizePixel = 0,
	})
	local burdenStroke = UiKit.outline(burdenFrame, Theme.GREEN, 0.25, 1)
	create("UIPadding", burdenFrame, { PaddingLeft = UDim.new(0, 6), PaddingRight = UDim.new(0, 6) })
	local burdenLabel = label(burdenFrame, "NORMAL", 9, Theme.FONT_TECH)
	burdenLabel.AutomaticSize = Enum.AutomaticSize.X
	burdenLabel.Size = UDim2.fromScale(0, 1)
	burdenLabel.TextXAlignment = Enum.TextXAlignment.Center
	burdenLabel.TextColor3 = Theme.GREEN

	local shownHealth, shownStamina = 1, 1
	local lastHpInt, lastMaxInt, lastCritical = -1, -1, nil
	local lastStaminaPct, lastExhausted = -1, nil
	local lastBurdenKey = nil
	local lastWeightStr = ""

	local function updateWeight()
		local state = InventoryClient.Get()
		if not state then
			return
		end
		local weightStr = ("%.1f / %s"):format(
			InventoryLayout.GetTotalWeight(state) / 1000,
			UiKit.kilos(InventoryLayout.GetCapacity(state.Equipment, player))
		)
		if weightStr ~= lastWeightStr then
			lastWeightStr = weightStr
			weightText.Text = weightStr
		end
	end

	local function update(humanoid, deltaTime)
		local blend = 1 - math.exp(-BAR_RESPONSE * deltaTime)
		local maxHp = math.max(humanoid.MaxHealth, 1)
		local hp = math.clamp(humanoid.Health, 0, maxHp)
		local hpShare = hp / maxHp
		local stamina, exhausted = Movement.GetStamina()

		shownHealth += (hpShare - shownHealth) * blend
		shownStamina += (stamina - shownStamina) * blend
		healthFill.Size = UDim2.fromScale(math.clamp(shownHealth, 0, 1), 1)
		staminaFill.Size = UDim2.fromScale(math.clamp(shownStamina, 0, 1), 1)

		local isCritical = hpShare < CRITICAL_HEALTH_SHARE and hp > 0
		local criticalChanged = isCritical ~= lastCritical
		if criticalChanged then
			lastCritical = isCritical
			local activeColor = isCritical and Theme.RED or Theme.GREEN
			healthTitle.Text = isCritical and "+  CRITICAL" or "+  HEALTH"
			healthTitle.TextColor3 = activeColor
			healthFill.BackgroundColor3 = activeColor
			if topAccent then
				topAccent.BackgroundColor3 = activeColor
			end
			if not isCritical then
				healthFill.BackgroundTransparency = 0
			end
		end
		if isCritical then
			-- Lightweight zero-allocation pulse while in critical health.
			healthFill.BackgroundTransparency = 0.2 * (0.5 - 0.5 * math.cos(os.clock() * 7))
		end

		local hpInt = math.ceil(hp)
		local maxInt = math.ceil(maxHp)
		if hpInt ~= lastHpInt or maxInt ~= lastMaxInt or criticalChanged then
			lastHpInt, lastMaxInt = hpInt, maxInt
			local numHex = isCritical and RED_HEX or BONE_HEX
			healthValue.Text = ('<font color="%s">%d</font> <font size="20" color="%s">/ %d</font>'):format(
				numHex,
				hpInt,
				MUTED_HEX,
				maxInt
			)
		end

		local staminaPct = math.round(math.clamp(stamina, 0, 1) * 100)
		if staminaPct ~= lastStaminaPct then
			lastStaminaPct = staminaPct
			staminaValue.Text = staminaPct .. "%"
		end
		if exhausted ~= lastExhausted then
			lastExhausted = exhausted
			staminaFill.BackgroundTransparency = exhausted and 0.58 or 0
			staminaTitle.TextColor3 = exhausted and Theme.RED or Theme.AMBER
		end

		local burdenKey = Movement.GetBurden() or "Normal"
		if burdenKey ~= lastBurdenKey then
			lastBurdenKey = burdenKey
			local style = BURDEN_STYLE[burdenKey] or BURDEN_STYLE.Normal
			burdenLabel.Text = style.text
			burdenLabel.TextColor3 = style.color
			burdenStroke.Color = style.color
		end
	end

	return panel, update, updateWeight
end

------------------------------------------------------------------------------- 2. HotbarPanel (Bottom-Center)

local function buildHotbar(parent)
	local container = create("Frame", parent, {
		Name = "HotbarPanel",
		AnchorPoint = Vector2.new(0.5, 1),
		BackgroundTransparency = 1,
	})

	-- Keyboard hints row aligned flush-left above slot 1 (hidden automatically on Touch & Gamepad).
	local hintsRow = create("Frame", container, {
		Name = "KeyHints",
		Position = UDim2.fromOffset(0, -26),
		Size = UDim2.new(1, 0, 0, 20),
		BackgroundTransparency = 1,
	})
	create("UIListLayout", hintsRow, {
		FillDirection = Enum.FillDirection.Horizontal,
		HorizontalAlignment = Enum.HorizontalAlignment.Left,
		VerticalAlignment = Enum.VerticalAlignment.Center,
		Padding = UDim.new(0, 12),
		SortOrder = Enum.SortOrder.LayoutOrder,
	})

	local hintCapLabels = {}
	for index, info in ipairs(HINT_ITEMS) do
		local entry = create("Frame", hintsRow, {
			Name = info.action,
			LayoutOrder = index,
			AutomaticSize = Enum.AutomaticSize.X,
			Size = UDim2.fromOffset(0, 20),
			BackgroundTransparency = 1,
		})
		create("UIListLayout", entry, {
			FillDirection = Enum.FillDirection.Horizontal,
			VerticalAlignment = Enum.VerticalAlignment.Center,
			Padding = UDim.new(0, 5),
			SortOrder = Enum.SortOrder.LayoutOrder,
		})
		local cap, capText = UiKit.keycap(entry, info.fallback)
		cap.LayoutOrder = 1
		local desc = label(entry, info.label, 12, Theme.FONT_BODY)
		desc.LayoutOrder = 2
		desc.AutomaticSize = Enum.AutomaticSize.X
		desc.Size = UDim2.fromOffset(0, 18)
		desc.TextColor3 = Theme.MUTED
		desc.TextStrokeTransparency = 0.65
		hintCapLabels[index] = { action = info.action, fallback = info.fallback, text = capText }
	end

	local function refreshHints()
		local show = Inputs.IsKeyboard() and HudOptions.IsShown("KeyHints")
		hintsRow.Visible = show
		if show then
			for _, item in ipairs(hintCapLabels) do
				local resolved = Inputs.NameOf(item.action)
				if resolved == "Shift" then
					resolved = "L-SHIFT"
				end
				item.text.Text = string.upper(resolved or item.fallback)
			end
		end
	end
	refreshHints()

	-- Build the 9 slots (4 wide weapons + 5 square quick slots).
	for index = 1, COUNT do
		local slot = ItemSlot.New(container)
		slot.frame.Selectable = false
		if index <= WEAPON_SLOTS then
			slot:SetWide()
			slot:SetRole(HOTBAR_ROLES[index] or "")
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

	-- Progress shade while consuming/using an item in a slot.
	local shade
	player:GetAttributeChangedSignal("UsingSlot"):Connect(function()
		if shade then
			shade:Destroy()
			shade = nil
		end
		local slot = slots[player:GetAttribute("UsingSlot")]
		if slot then
			shade = create("Frame", slot.frame, {
				Name = "UseShade",
				AnchorPoint = Vector2.new(0, 1),
				Position = UDim2.fromScale(0, 1),
				Size = UDim2.fromScale(1, 1),
				BackgroundColor3 = Theme.GREEN,
				BackgroundTransparency = 0.45,
				BorderSizePixel = 0,
				ZIndex = 4,
			})
			local info = TweenInfo.new(player:GetAttribute("UseSeconds") or 1, Enum.EasingStyle.Linear)
			TweenService:Create(shade, info, { Size = UDim2.fromScale(1, 0) }):Play()
		end
	end)

	-- Temporary pickup / feedback message floating neatly above hints.
	local messageLabel = label(container, "", 15, Theme.FONT_BODY)
	messageLabel.Name = "Message"
	messageLabel.Position = UDim2.fromOffset(0, -88)
	messageLabel.Size = UDim2.new(1, 0, 0, 56)
	messageLabel.TextXAlignment = Enum.TextXAlignment.Center
	messageLabel.TextYAlignment = Enum.TextYAlignment.Bottom
	messageLabel.TextWrapped = true
	messageLabel.TextStrokeTransparency = 0.5
	messageLabel.ZIndex = 4

	local lastMessageToken
	local function showMessage(message, isGood)
		local token = {}
		lastMessageToken = token
		messageLabel.Text = message
		messageLabel.TextColor3 = isGood and Theme.BONE or Theme.RED
		task.delay(MESSAGE_SECONDS, function()
			if lastMessageToken == token then
				messageLabel.Text = ""
			end
		end)
	end

	local function placeSlots(isNarrow)
		local wideW = isNarrow and NARROW_WIDE_W or WIDE_W
		local slotH = isNarrow and NARROW_H or WIDE_H
		local quickW = isNarrow and NARROW_QUICK or QUICK_SIZE
		local x = 0
		for index, slot in ipairs(slots) do
			local w = index <= WEAPON_SLOTS and wideW or quickW
			slot.frame.Position = UDim2.fromOffset(x, 0)
			slot.frame.Size = UDim2.fromOffset(w, slotH)
			x += w + SLOT_GAP + (index == WEAPON_SLOTS and GROUP_GAP or 0)
		end
		local totalWidth = x - SLOT_GAP
		container.Size = UDim2.fromOffset(totalWidth, slotH)
		return totalWidth, slotH
	end

	return container, placeSlots, refreshHints, showMessage
end

------------------------------------------------------------------------------- 3. HeldItemPanel (Bottom-Right)

local function buildHeldItem(parent)
	local panel, topAccent = UiKit.panel(parent, Theme.AMBER, {
		name = "HeldItemPanel",
		backgroundColor = Theme.CHARCOAL,
		backgroundTransparency = Theme.HUD_TRANSPARENCY,
		borderColor = Theme.BORDER,
		borderTransparency = 0.2,
	})
	panel.AnchorPoint = Vector2.new(1, 1)
	panel.Size = UDim2.fromOffset(HELD_WIDTH, HELD_HEIGHT)
	panel.Visible = false

	-- Left mini 3D preview container (86x64) with 3px rarity bar
	local previewBox = create("Frame", panel, {
		Name = "Preview3D",
		Position = UDim2.fromOffset(12, 18),
		Size = UDim2.fromOffset(86, 66),
		BackgroundColor3 = Theme.PANEL,
		BackgroundTransparency = 0.15,
		BorderSizePixel = 0,
		ClipsDescendants = true,
	})
	UiKit.outline(previewBox, Theme.GUNMETAL, 0.2, 1)
	local previewRarityBar = create("Frame", previewBox, {
		Name = "RarityBar",
		Size = UDim2.new(0, 3, 1, 0),
		BackgroundColor3 = Theme.AMBER,
		BorderSizePixel = 0,
		ZIndex = 3,
	})
	local previewHolder = create("Frame", previewBox, {
		Name = "ViewportHolder",
		Position = UDim2.fromOffset(4, 2),
		Size = UDim2.new(1, -6, 1, -4),
		BackgroundTransparency = 1,
		ZIndex = 2,
	})

	-- Right column content (meta + name + ammo/action block)
	local infoCol = create("Frame", panel, {
		Name = "Info",
		Position = UDim2.fromOffset(108, 10),
		Size = UDim2.new(1, -120, 1, -18),
		BackgroundTransparency = 1,
	})

	-- Top header row: Rarity · Category + right badge (AUTO / SEMI / RELOAD / xN)
	local metaLabel = label(infoCol, "", 9, Theme.FONT_TECH)
	metaLabel.Position = UDim2.fromOffset(0, 1)
	metaLabel.Size = UDim2.new(1, -64, 0, 14)
	metaLabel.TextTruncate = Enum.TextTruncate.AtEnd

	local badgeFrame = create("Frame", infoCol, {
		Name = "Badge",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.fromScale(1, 0),
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, 16),
		BackgroundColor3 = Theme.AMBER,
		BorderSizePixel = 0,
		Visible = false,
	})
	create("UIPadding", badgeFrame, { PaddingLeft = UDim.new(0, 6), PaddingRight = UDim.new(0, 6) })
	local badgeLabel = label(badgeFrame, "", 9, Theme.FONT_TECH)
	badgeLabel.AutomaticSize = Enum.AutomaticSize.X
	badgeLabel.Size = UDim2.fromScale(0, 1)
	badgeLabel.TextXAlignment = Enum.TextXAlignment.Center
	badgeLabel.TextColor3 = Theme.CHARCOAL

	-- Item name (Oswald Display, UPPERCASE)
	local nameLabel = label(infoCol, "", 21, Theme.FONT_DISPLAY)
	nameLabel.Position = UDim2.fromOffset(0, 15)
	nameLabel.Size = UDim2.new(1, 0, 0, 24)
	nameLabel.TextColor3 = Theme.BONE
	nameLabel.TextTruncate = Enum.TextTruncate.AtEnd

	-- Firearm ammo block
	local ammoBlock = create("Frame", infoCol, {
		Name = "AmmoBlock",
		Position = UDim2.fromOffset(0, 42),
		Size = UDim2.new(1, 0, 0, 40),
		BackgroundTransparency = 1,
		Visible = false,
	})
	local ammoCount = label(ammoBlock, "", 32, Theme.FONT_DISPLAY)
	ammoCount.Position = UDim2.fromOffset(0, 2)
	ammoCount.Size = UDim2.fromScale(0.62, 1)
	ammoCount.RichText = true

	local ammoMeta = label(ammoBlock, "", 11, Theme.FONT_BODY)
	ammoMeta.Position = UDim2.new(0.58, 0, 0, 6)
	ammoMeta.Size = UDim2.new(0.42, 0, 0, 30)
	ammoMeta.TextXAlignment = Enum.TextXAlignment.Right
	ammoMeta.TextYAlignment = Enum.TextYAlignment.Bottom
	ammoMeta.TextColor3 = Theme.MUTED
	ammoMeta.RichText = true

	-- Consumable / Melee / Tool block
	local utilityBlock = create("Frame", infoCol, {
		Name = "UtilityBlock",
		Position = UDim2.fromOffset(0, 48),
		Size = UDim2.new(1, 0, 0, 30),
		BackgroundTransparency = 1,
		Visible = false,
	})
	local utilitySummary = label(utilityBlock, "", 13, Theme.FONT_BODY)
	utilitySummary.Position = UDim2.fromOffset(0, 6)
	utilitySummary.Size = UDim2.new(0.62, 0, 0, 20)
	utilitySummary.TextColor3 = Theme.MUTED
	utilitySummary.TextTruncate = Enum.TextTruncate.AtEnd

	local utilityPrompt = label(utilityBlock, "[LMB] USE", 10, Theme.FONT_TECH)
	utilityPrompt.Position = UDim2.new(0.58, 0, 0, 7)
	utilityPrompt.Size = UDim2.new(0.42, 0, 0, 18)
	utilityPrompt.TextXAlignment = Enum.TextXAlignment.Right
	utilityPrompt.TextColor3 = Theme.AMBER

	-- Cached state to eliminate redundant per-frame allocations & ViewportFrame rebuilds
	local lastPreviewKey = nil
	local lastAmmoState = nil
	local lastUtilityKey = nil
	local lastVisible = false
	local currentIcon = nil

	local function describeUtility(item, attack)
		if item.use then
			local parts = {}
			if item.use.health then
				table.insert(parts, ("+%d HP"):format(item.use.health))
			end
			if item.use.stamina then
				table.insert(parts, ("+%d STAMINA"):format(item.use.stamina))
			end
			if item.use.seconds then
				table.insert(parts, ("%.1f s"):format(item.use.seconds))
			end
			return table.concat(parts, " · "), "USE"
		elseif item.light then
			return "Tactical Light", "TOGGLE"
		elseif attack then
			return ("Melee · %d DMG"):format(math.round(attack.damage or 0)), "ATTACK"
		end
		return item.category or "Item", "USE"
	end

	local function update()
		local heldSlot = player:GetAttribute("HeldSlot")
		local state = InventoryClient.Get()
		local entry = heldSlot and state and state.Hotbar[heldSlot] or nil

		if not entry then
			if lastVisible then
				lastVisible = false
				panel.Visible = false
			end
			return
		end

		if not lastVisible then
			lastVisible = true
			panel.Visible = true
		end

		local item = ItemCatalog.ITEMS[entry.id]
		if not item then
			return
		end
		local rarityName = entry.rarity or item.rarity or "Common"
		local rarity = ItemCatalog.RARITIES[rarityName] or ItemCatalog.RARITIES.Common
		local attack = ItemCatalog.GetAttack(entry)

		-- Rebuild 3D ViewportFrame preview ONLY when item / rarity / attachments change
		local previewKey = entry.id .. "/" .. rarityName .. "/" .. WeaponBuild.LookKey(entry)
		if previewKey ~= lastPreviewKey then
			lastPreviewKey = previewKey
			if currentIcon then
				currentIcon:Destroy()
				currentIcon = nil
			end
			if isWeaponSlot(item.slot) then
				currentIcon = ItemIcon.NewWide(previewHolder, entry.id, 80 / 60, entry)
			else
				currentIcon = ItemIcon.New(previewHolder, entry.id, entry)
			end
			previewRarityBar.BackgroundColor3 = rarity.color
			nameLabel.Text = string.upper(item.name)
			lastAmmoState = nil
			lastUtilityKey = nil
		end

		if attack and attack.ammo then
			-- Firearm readout
			local loaded, spare, reloading = Weapons.GetAmmo()
			loaded = loaded or 0
			spare = spare or 0
			local mag = math.max(attack.magazine or 1, 1)
			local lowThreshold = math.max(1, math.floor(mag * 0.25))
			local isLow = loaded == 0 or loaded <= lowThreshold
			local ammoKey = ("%d/%d/%s/%s"):format(loaded, spare, tostring(reloading), tostring(isLow))
			if ammoKey ~= lastAmmoState then
				lastAmmoState = ammoKey
				ammoBlock.Visible = true
				utilityBlock.Visible = false

				local ammoItem = ItemCatalog.ITEMS[attack.ammo]
				local ammoName = ammoItem and string.upper(ammoItem.name:gsub(" Ammo$", "")) or "AMMO"
				ammoMeta.Text = ("%s\nMAG %d"):format(ammoName, mag)

				local numHex = (isLow and not reloading) and RED_HEX or BONE_HEX
				ammoCount.Text = ('<font color="%s">%d</font> <font size="14" face="Michroma" color="%s">/ %d</font>'):format(
					numHex,
					loaded,
					MUTED_HEX,
					spare
				)

				if reloading then
					metaLabel.Text = "RELOADING..."
					metaLabel.TextColor3 = Theme.AMBER
					badgeFrame.Visible = true
					badgeFrame.BackgroundColor3 = Theme.AMBER
					badgeLabel.Text = "RELOADING"
					badgeLabel.TextColor3 = Theme.CHARCOAL
					if topAccent then
						topAccent.BackgroundColor3 = Theme.AMBER
					end
				elseif isLow then
					local reloadKey = Inputs.NameOf("Reload")
					metaLabel.Text = reloadKey and ("LOW AMMO · PRESS [%s]"):format(string.upper(reloadKey))
						or "LOW AMMO"
					metaLabel.TextColor3 = Theme.RED
					badgeFrame.Visible = true
					badgeFrame.BackgroundColor3 = Theme.RED
					badgeLabel.Text = "RELOAD"
					badgeLabel.TextColor3 = Theme.BONE
					if topAccent then
						topAccent.BackgroundColor3 = Theme.RED
					end
				else
					local categoryTag = string.upper(item.slot or item.category or "WEAPON")
					metaLabel.Text = ("%s · %s"):format(string.upper(rarityName), categoryTag)
					metaLabel.TextColor3 = rarity.color
					badgeFrame.Visible = true
					badgeFrame.BackgroundColor3 = Theme.AMBER
					badgeLabel.Text = attack.automatic and "AUTO" or "SEMI"
					badgeLabel.TextColor3 = Theme.CHARCOAL
					if topAccent then
						topAccent.BackgroundColor3 = rarity.color
					end
				end
			end
		else
			-- Consumable / Melee / Flashlight readout
			local count = entry.amount or 1
			local mode = Inputs.IsTouch() and "T" or Inputs.IsGamepad() and "G" or "K"
			local utilKey = previewKey .. "/" .. count .. "/" .. mode
			if utilKey ~= lastUtilityKey then
				lastUtilityKey = utilKey
				ammoBlock.Visible = false
				utilityBlock.Visible = true

				local categoryTag = string.upper(item.category or item.slot or "ITEM")
				metaLabel.Text = ("%s · %s"):format(string.upper(rarityName), categoryTag)
				metaLabel.TextColor3 = rarity.color
				if topAccent then
					topAccent.BackgroundColor3 = rarity.color
				end

				if count > 1 then
					badgeFrame.Visible = true
					badgeFrame.BackgroundColor3 = Theme.SLOT
					badgeLabel.Text = "x" .. count
					badgeLabel.TextColor3 = Theme.BONE
				else
					badgeFrame.Visible = false
				end

				local summaryText, verb = describeUtility(item, attack)
				utilitySummary.Text = summaryText
				if Inputs.IsTouch() then
					utilityPrompt.Text = "TAP " .. verb
				elseif Inputs.IsGamepad() then
					utilityPrompt.Text = "[RT] " .. verb
				else
					utilityPrompt.Text = "[LMB] " .. verb
				end
			end
		end
	end

	return panel, update
end

------------------------------------------------------------------------------- 4. FightSign (Top-Center)

local function buildFightSign(parent)
	local sign = UiKit.panel(parent, Theme.RED, {
		name = "Fight",
		backgroundColor = Theme.CHARCOAL,
		backgroundTransparency = 0.14,
		borderColor = Theme.RED,
		borderTransparency = 0.25,
	})
	sign.AnchorPoint = Vector2.new(0.5, 0)
	sign.Position = UDim2.new(0.5, 0, 0, FIGHT_MARGIN)
	sign.Size = UDim2.fromOffset(FIGHT_SIZE.X, FIGHT_SIZE.Y)
	sign.Visible = false

	local title = label(sign, "", 13, Theme.FONT_TECH)
	title.Position = UDim2.fromOffset(0, 7)
	title.Size = UDim2.new(1, 0, 0, 18)
	title.TextXAlignment = Enum.TextXAlignment.Center
	title.TextColor3 = Theme.RED

	local hint = label(sign, "If you leave now, you lose what you carry", 13, Theme.FONT_BODY)
	hint.Position = UDim2.fromOffset(0, 26)
	hint.Size = UDim2.new(1, 0, 0, 18)
	hint.TextXAlignment = Enum.TextXAlignment.Center
	hint.TextColor3 = Theme.BONE

	local lastSec = -1
	local lastShown = false
	return sign, function()
		local seconds = (player:GetAttribute("FightEnds") or 0) - workspace:GetServerTimeNow()
		local shown = seconds > 0
		if shown ~= lastShown then
			lastShown = shown
			sign.Visible = shown
		end
		if shown then
			local sec = math.ceil(seconds)
			if sec ~= lastSec then
				lastSec = sec
				title.Text = ("IN COMBAT  ·  %dS"):format(sec)
			end
		end
	end
end

------------------------------------------------------------------------------- 5. Compass (Top-Center)

local function buildCompass(parent)
	local strip = create("Frame", parent, {
		Name = "Compass",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, COMPASS_MARGIN),
		Size = UDim2.fromOffset(COMPASS_WIDTH, COMPASS_HEIGHT),
		BackgroundColor3 = Theme.CHARCOAL,
		BackgroundTransparency = Theme.HUD_TRANSPARENCY,
		BorderSizePixel = 0,
		ClipsDescendants = true,
	})
	UiKit.outline(strip, Theme.BORDER, 0.25, 1)
	local marks = {}
	for degrees = 0, 359, COMPASS_STEP do
		local name = POINTS[degrees]
		local mark = label(
			strip,
			name or "|",
			name and (#name == 1 and 14 or 10) or 10,
			name and (#name == 1 and Theme.FONT_DISPLAY or Theme.FONT_TECH) or Theme.FONT_BODY
		)
		mark.AnchorPoint = Vector2.new(0.5, 0)
		mark.Size = UDim2.fromOffset(30, COMPASS_HEIGHT)
		mark.TextXAlignment = Enum.TextXAlignment.Center
		mark.TextColor3 = degrees == 0 and Theme.RED or name and Theme.BONE or Theme.MUTED
		marks[degrees] = mark
	end
	local middle = create("Frame", strip, {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0),
		Size = UDim2.new(0, 2, 0, 5),
		BackgroundColor3 = Theme.AMBER,
		BorderSizePixel = 0,
		ZIndex = 3,
	})
	local pixels = COMPASS_WIDTH / COMPASS_DEGREES -- Pixels per degree.
	return strip, function()
		local heading = Minimap.Heading()
		strip.Visible = heading ~= nil and HudOptions.IsShown("Compass") -- See SettingsPage.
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

------------------------------------------------------------------------------- Init & Responsive Layout
function Hud.Init(isVisible)
	useItem = ReplicatedStorage:WaitForChild("UseItem")
	gui = create("ScreenGui", player:WaitForChild("PlayerGui"), {
		Name = "VisionaryHud",
		ResetOnSpawn = false,
		Enabled = false,
		ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	})

	local vitalsPanel, updateVitals, updateWeight = buildVitals(gui)
	local survival = SurvivalHud.New(vitalsPanel)
	local hotbarPanel, placeSlots, refreshHints, showMessage = buildHotbar(gui)
	local heldPanel, updateHeld = buildHeldItem(gui)
	local fightSign, updateFight = buildFightSign(gui)
	local compassStrip, updateCompass = buildCompass(gui)
	local siege = label(gui, "", 13, Theme.FONT_TECH)
	siege.Name = "TownDefense"
	siege.AnchorPoint = Vector2.new(0.5, 0)
	siege.Size = UDim2.new(0.65, 0, 0, 24)
	create("UISizeConstraint", siege, { MaxSize = Vector2.new(440, 24) })
	siege.TextXAlignment = Enum.TextXAlignment.Center
	siege.TextScaled = true
	create("UITextSizeConstraint", siege, { MaxTextSize = 13 })
	siege.BackgroundColor3 = Theme.CHARCOAL
	siege.BackgroundTransparency = 0.12
	siege.TextColor3 = Theme.AMBER
	siege.BorderSizePixel = 0
	UiKit.outline(siege, Theme.AMBER, 0.4, 1)
	local objective = label(gui, "", 12, Theme.FONT_TECH)
	objective.AnchorPoint = Vector2.new(0.5, 0.5)
	objective.Size = UDim2.fromOffset(122, 21)
	objective.TextXAlignment = Enum.TextXAlignment.Center
	objective.TextColor3 = Theme.AMBER
	objective.BackgroundColor3 = Theme.CHARCOAL
	objective.BackgroundTransparency = 0.22
	objective.BorderSizePixel = 0
	local function updateDefense()
		local info, goal = player:GetAttribute("SiegeText"), player:GetAttribute("SiegeGoal")
		siege.Visible, objective.Visible = info ~= nil, false
		if not info or not goal then return end
		siege.Text = info
		local y = fightSign.Visible and fightSign.AbsolutePosition.Y + fightSign.AbsoluteSize.Y + 4 or 37
		siege.Position = UDim2.new(0.5, 0, 0, y)
		local camera = workspace.CurrentCamera
		local point, visible = camera:WorldToViewportPoint(goal + Vector3.yAxis * 11)
		local distance = (goal - camera.CFrame.Position).Magnitude
		if distance > 18 and gui.AbsoluteSize.X > 150 then
			local x = visible and point.X or (point.X < gui.AbsoluteSize.X / 2 and 0 or gui.AbsoluteSize.X)
			if point.Z < 0 then x = gui.AbsoluteSize.X - x end
			objective.Visible = true
			objective.Position = UDim2.fromOffset(math.clamp(x, 67, gui.AbsoluteSize.X - 67),
				visible and math.max(point.Y, y + 42) or gui.AbsoluteSize.Y / 2)
			local prefix = visible and "DEFEND" or (x == 0 and "<< GATE" or "GATE >>")
			objective.Text = ("%s  %d"):format(prefix, math.round(distance))
		end
	end

	local vitalsScale = create("UIScale", vitalsPanel, {})
	local hotbarScale = create("UIScale", hotbarPanel, {})
	local heldScale = create("UIScale", heldPanel, {})
	local fightScale = create("UIScale", fightSign, {})
	local compassScale = create("UIScale", compassStrip, {})

	local function fit()
		local screen = gui.AbsoluteSize
		if screen.X <= 0 or screen.Y <= 0 then
			return
		end
		local isTouch = Inputs.IsTouch()
		local isNarrow = screen.X < NARROW_SCREEN or isTouch
		survival:Place(isTouch)
		local hotbarWidth = placeSlots(isNarrow)
		local heightScale = math.clamp(screen.Y / DESIGN_HEIGHT, MIN_SCALE, MAX_SCALE)

		if isTouch then
			-- Touch layout: keep bottom-right completely clear for TouchControls (Attack/Aim/Jump).
			-- Hotbar sits bottom-center scaled cleanly; Vitals & Held stack neatly top-left/mid-left.
			local hotbarRoom = screen.X * 0.64
			local hScale = math.clamp(math.min(heightScale, hotbarRoom / hotbarWidth), 0.52, 0.92)
			local sideScale = math.clamp(heightScale * 0.85, 0.55, 0.85)
			hotbarScale.Scale = hScale
			vitalsScale.Scale = sideScale
			heldScale.Scale = sideScale

			hotbarPanel.Position = UDim2.new(0.46, 0, 1, -12)

			vitalsPanel.AnchorPoint = Vector2.new(0, 0)
			vitalsPanel.Position = UDim2.fromOffset(12, 12)

			heldPanel.AnchorPoint = Vector2.new(0, 0)
			heldPanel.Position = UDim2.fromOffset(12, 12 + math.round((VITALS_HEIGHT + 8) * sideScale))
		else
			-- Desktop & Gamepad layout: 3 clean independent bottom blocks (Vitals | Hotbar | Held).
			local totalNeeded = VITALS_WIDTH + BLOCK_GAP + hotbarWidth + BLOCK_GAP + HELD_WIDTH + 2 * SIDE_MARGIN
			local widthScale = screen.X / totalNeeded
			local unifiedScale = math.max(0.45, math.min(heightScale, widthScale))

			-- Use spare room left of the centered hotbar on short desktop windows.
			local leftRoom = (screen.X - hotbarWidth * unifiedScale) / 2 - (SIDE_MARGIN + BLOCK_GAP) * unifiedScale
			vitalsScale.Scale = math.max(unifiedScale, math.min(0.85, leftRoom / VITALS_WIDTH))
			hotbarScale.Scale = unifiedScale
			heldScale.Scale = unifiedScale

			local bottomOffset = -math.round(BOTTOM_MARGIN * unifiedScale)
			local sideOffset = math.round(SIDE_MARGIN * unifiedScale)

			vitalsPanel.AnchorPoint = Vector2.new(0, 1)
			vitalsPanel.Position = UDim2.new(0, sideOffset, 1, bottomOffset)

			hotbarPanel.Position = UDim2.new(0.5, 0, 1, bottomOffset)

			heldPanel.AnchorPoint = Vector2.new(1, 1)
			heldPanel.Position = UDim2.new(1, -sideOffset, 1, bottomOffset)
		end

		local topScale = math.clamp(screen.Y / DESIGN_HEIGHT, MIN_FIGHT_SCALE, MAX_SCALE)
		fightScale.Scale = topScale
		compassScale.Scale = topScale
		fightSign.Position = UDim2.new(0.5, 0, 0, math.round(FIGHT_MARGIN * topScale))
	end

	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(function()
		refreshHints()
		showSelected()
		fit()
	end)
	HudOptions.OnChanged(refreshHints) -- What the player chose to see (see SettingsPage).
	fit()

	InventoryClient.Listen(function(state, message, _, isGood)
		for index, slot in ipairs(slots) do
			slot:SetEntry(state.Hotbar[index] or nil)
		end
		updateWeight()
		if message then
			showMessage(message, isGood)
		end
		if isGood then
			Effects.Sound("PickUp", workspace.CurrentCamera.CFrame.Position)
		end
	end)

	RunService.RenderStepped:Connect(function(deltaTime)
		local visible = isVisible()
		if gui.Enabled ~= visible then
			gui.Enabled = visible
		end
		if visible then
			local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
			if humanoid then
				updateVitals(humanoid, deltaTime)
			end
			survival:Update()
			updateHeld()
			updateCompass()
			updateFight()
			updateDefense()
		end
	end)
end

return Hud
