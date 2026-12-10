--[[
	InventoryMenu (ModuleScript, client only)

	The player's inventory: what they wear in the middle, what they carry on the right, one
	section for each of their pockets, and their weapons and quick access below. On the left, the
	crate or the vault they have open or, if none, the crates nearby (see NearbyCrates). It only
	asks the server for changes (see PlayerInventory) and shows its answer.

		                          Mouse                         Gamepad  Touch
		Move to another slot      drag                                   hold and drag
		Equip, put away, take     right click or double click   X        double tap
		Details                   click                         A        tap
]]

local GuiService = game:GetService("GuiService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local CharacterPreview = require(script.Parent:WaitForChild("CharacterPreview"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local ItemCard = require(script.Parent:WaitForChild("ItemCard"))
local ItemIcon = require(script.Parent:WaitForChild("ItemIcon"))
local ItemSlot = require(script.Parent:WaitForChild("ItemSlot"))
local NearbyCrates = require(script.Parent:WaitForChild("NearbyCrates"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label, button = UiKit.create, UiKit.label, UiKit.button

local InventoryMenu = {}

local POINTER_REASON = "Inventory"
-- What is written over the pockets, and in the empty slots of the equipment.
local NAMES = { Bag = "INVENTORY", LegArmor = "LEG ARMOR" }
-- Clothes and what goes over them: their slots are drawn joined.
local LAYERS = { Shirt = "Vest", Pants = "LegArmor" }
local DRAG_DISTANCE = 8 -- Pixels the pointer must move for a press to become a drag.
local TOUCH_HOLD_SECONDS = 0.18 -- And a finger has to wait, or else it is scrolling.
local DOUBLE_CLICK_SECONDS = 0.3
local MESSAGE_SECONDS = 2.5
local HELP = {
	[Enum.PreferredInput.KeyboardAndMouse] = "Drag to move  ·  Right click to equip, put away or take",
	[Enum.PreferredInput.Gamepad] = "Select an item and press X to equip, put away or take",
	[Enum.PreferredInput.Touch] = "Hold to drag  ·  Double tap to equip, put away or take",
}

-- Everything is laid out on a canvas of this size, which is then scaled to fit the screen.
local CANVAS = Vector2.new(1190, 524)
local TOP = 62 -- Below the Roblox top bar buttons.
local SLOT = 68
local PITCH = SLOT + 6
local ROWS_Y = 74
local LEFT, MIDDLE, RIGHT = 0, 400, 752
local CRATE_COLUMNS, CRATE_ROWS, VAULT_ROWS, BAG_COLUMNS = 5, 2, 4, 6
local PANEL_WIDTH = CRATE_COLUMNS * PITCH - 6
local CARD_Y = ROWS_Y + CRATE_ROWS * PITCH + 44
local EQUIPMENT_ROWS = 5 -- Two columns, on either side of the character.
local SECTION_TITLE, SECTION_GAP = 26, 6
local SCROLL_EDGE = 3 -- Room around the slots, or their borders would be cut.
local REVEAL_DELAY = 0.12 -- Seconds between one item of the crate and the next.
local EQUIPMENT_WIDTH = 316
local HOTBAR_Y = 456
local HOTBAR_GAP = 24 -- Between the weapons and the quick access.
local WEAPON_SLOTS = 4

local player = Players.LocalPlayer
local action
local controller -- CameraController
local canOpen

local state -- What InventoryClient has.
local view -- What is on screen while the menu is open.

------------------------------------------------------------------------------- Looking things up

local function entryAt(spot)
	return state and state[spot.container] and state[spot.container][spot.slot] or nil
end

local function slotAt(spot)
	return view.slots[spot.container][spot.slot]
end

local function accepts(spot, entry)
	return InventoryLayout.Accepts(spot.container, spot.slot, entry.id, state.Equipment)
end

local function forEachSlot(callback)
	for container, slots in pairs(view.slots) do
		for index, slot in ipairs(slots) do
			callback(slot, { container = container, slot = index })
		end
	end
end

local function isOver(frame, position)
	local offset = position - frame.AbsolutePosition
	return offset.X >= 0 and offset.Y >= 0 and offset.X <= frame.AbsoluteSize.X and offset.Y <= frame.AbsoluteSize.Y
end

-- The spot under a point of the screen, or nil.
local function spotUnder(position)
	local found
	forEachSlot(function(slot, spot)
		local window = slot.frame:FindFirstAncestorOfClass("ScrollingFrame")
		local section = slot.frame.Parent
		if slot.frame.Visible and section.Visible and isOver(slot.frame, position)
			and (not window or isOver(window, position)) then
			found = spot
		end
	end)
	return found
end

-- The spot whose slot is that button, or nil.
local function spotOf(guiObject)
	local found
	forEachSlot(function(slot, spot)
		if slot.frame == guiObject then
			found = spot
		end
	end)
	return found
end

-- What the button of the card does with the item there.
local function actionName(spot, entry)
	if spot.container == "Crate" then
		return "Take"
	elseif not InventoryLayout.IsStorage(spot.container) then
		return "To inventory"
	elseif state.atVault then
		return "Store in the vault"
	end
	return ItemCatalog.ITEMS[entry.id].slot and "Equip" or "To quick access"
end

------------------------------------------------------------------------------- The left side

-- The vault takes more room while there are no details to show.
local function arrangeLeft()
	local isOpen = state.Crate ~= nil
	local rows = state.atVault and not view.card.frame.Visible and VAULT_ROWS or CRATE_ROWS
	view.crate.Visible = isOpen
	view.back.Visible = isOpen
	view.nearby:SetVisible(not isOpen)
	view.crateWindow.Size = UDim2.fromOffset(PANEL_WIDTH + 2 * SCROLL_EDGE + 6, rows * PITCH - 6 + 2 * SCROLL_EDGE)
	view.all.Position = UDim2.fromOffset(LEFT, ROWS_Y + rows * PITCH + 2)
end

-- Scrolls the crate until the selected slot is seen.
local function revealSelected()
	if view.selected and view.selected.container == "Crate" then
		local frame, window = slotAt(view.selected).frame, view.crateWindow
		local hidden = frame.AbsolutePosition.Y + frame.AbsoluteSize.Y - window.AbsolutePosition.Y - window.AbsoluteSize.Y
		if hidden > 0 then
			window.CanvasPosition += Vector2.new(0, hidden + SCROLL_EDGE)
		end
	end
end

------------------------------------------------------------------------------- Selecting and dragging

local function select(spot)
	local previous = view.selected and slotAt(view.selected)
	if previous then
		previous:SetSelected(false)
	end
	local entry = spot and entryAt(spot)
	view.selected = entry and spot or nil
	if entry then
		slotAt(spot):SetSelected(true)
		view.card:Show(entry, actionName(spot, entry))
	else
		view.card:Hide()
	end
	arrangeLeft()
end

local function quickMove(spot)
	if entryAt(spot) then
		action:FireServer("Quick", spot.container, spot.slot)
	end
end

local function moveGhost(position)
	local corner = view.gui.AbsolutePosition
	view.drag.ghost.Position = UDim2.fromOffset(position.X - corner.X, position.Y - corner.Y)
end

local function startDrag(press, position)
	local entry = entryAt(press.spot)
	local source = slotAt(press.spot)
	local ghost = create("Frame", view.gui, {
		Name = "Dragged",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Size = UDim2.fromOffset(source.frame.AbsoluteSize.X, source.frame.AbsoluteSize.Y),
		BackgroundTransparency = 1,
		ZIndex = 10,
	})
	ItemIcon.New(ghost, entry.id)
	view.drag = { spot = press.spot, ghost = ghost }
	forEachSlot(function(slot, spot)
		slot:SetTarget(accepts(spot, entry))
	end)
	moveGhost(position)
end

local function endDrag()
	if not view.drag then
		return
	end
	view.drag.ghost:Destroy()
	view.drag = nil
	forEachSlot(function(slot)
		slot:SetTarget(nil)
	end)
end

local function isTouch(input)
	return input.UserInputType == Enum.UserInputType.Touch
end

local function isPointer(input)
	return input.UserInputType == Enum.UserInputType.MouseButton1 or isTouch(input)
end

local function pointOf(input)
	return Vector2.new(input.Position.X, input.Position.Y)
end

local function setScrolling(enabled)
	view.crateWindow.ScrollingEnabled = enabled
	view.storage.ScrollingEnabled = enabled
end

local function onPointerPressed(spot, input)
	local press = { spot = spot, start = pointOf(input), input = input, canDrag = not isTouch(input) }
	view.press = press
	if isTouch(input) then
		task.delay(TOUCH_HOLD_SECONDS, function()
			if view and view.press == press then
				press.canDrag = true
				setScrolling(false)
			end
		end)
	end
end

local function onPointerMoved(input)
	local press = view and view.press
	if not press or not (input.UserInputType == Enum.UserInputType.MouseMovement or input == press.input) then
		return
	end
	local position = pointOf(input)
	if view.drag then
		moveGhost(position)
	elseif (position - press.start).Magnitude > DRAG_DISTANCE and entryAt(press.spot) then
		if press.canDrag then
			startDrag(press, position)
		else
			view.press = nil -- It is scrolling.
		end
	end
end

local function onPointerReleased(input)
	local press = view and view.press
	if not press or not isPointer(input) or (isTouch(input) and input ~= press.input) then
		return
	end
	view.press = nil
	setScrolling(true)
	local drag = view.drag
	if drag then
		endDrag()
		local target = spotUnder(pointOf(input))
		local entry = entryAt(drag.spot)
		if target and entry and accepts(target, entry) then
			action:FireServer("Move", drag.spot.container, drag.spot.slot, target.container, target.slot)
		end
	end
end

local function connectSlot(slot, spot)
	local frame = slot.frame
	local lastClick = 0
	frame.InputBegan:Connect(function(input)
		if isPointer(input) and entryAt(spot) then
			onPointerPressed(spot, input)
		end
	end)
	frame.Activated:Connect(function()
		local now = os.clock()
		if now - lastClick < DOUBLE_CLICK_SECONDS then
			quickMove(spot)
		end
		lastClick = now
		select(spot)
	end)
	frame.MouseButton2Click:Connect(function()
		quickMove(spot)
	end)
end

------------------------------------------------------------------------------- Building the screen

local function heading(parent, text, x, y, width)
	local title = label(parent, text, 14, Enum.Font.GothamBold)
	title.Position = UDim2.fromOffset(x, y)
	title.Size = UDim2.fromOffset(width, 20)
	title.TextColor3 = UiKit.TEXT_DIM
	return title
end

-- A window on the canvas, with room for slots of that size, that scrolls if they do not fit.
local function scrollingWindow(parent, name, x, y, width, height)
	return create("ScrollingFrame", parent, {
		Name = name,
		Position = UDim2.fromOffset(x - SCROLL_EDGE, y - SCROLL_EDGE),
		Size = UDim2.fromOffset(width + 2 * SCROLL_EDGE + 6, height + 2 * SCROLL_EDGE),
		CanvasSize = UDim2.new(),
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		ScrollBarThickness = 4,
		ScrollBarImageColor3 = UiKit.LINE,
		ScrollingDirection = Enum.ScrollingDirection.Y,
		Selectable = false,
	})
end

local function addSlot(parent, x, y)
	local slot = ItemSlot.New(parent)
	slot.frame.Position = UDim2.fromOffset(x, y)
	slot.frame.Size = UDim2.fromOffset(SLOT, SLOT)
	return slot
end

-- positionOf(index) -> x, y inside the parent.
local function addSlots(parent, container, count, positionOf)
	local slots = {}
	for index = 1, count do
		slots[index] = addSlot(parent, positionOf(index))
		connectSlot(slots[index], { container = container, slot = index })
	end
	view.slots[container] = slots
	return slots
end

local function inGrid(columns, x, y)
	return function(index)
		return x + (index - 1) % columns * PITCH, y + (index - 1) // columns * PITCH
	end
end

local function buildHeader(canvas)
	local title = label(canvas, "INVENTORY", 26, Enum.Font.GothamBlack)
	title.Size = UDim2.fromOffset(200, 36)
	title.TextColor3 = UiKit.GOLD

	local help = label(canvas, "", 13, Enum.Font.Gotham)
	help.AnchorPoint = Vector2.new(0.5, 0)
	help.Position = UDim2.fromOffset(CANVAS.X / 2, 0)
	help.Size = UDim2.fromOffset(560, 36)
	help.TextXAlignment = Enum.TextXAlignment.Center
	help.TextColor3 = UiKit.TEXT_DIM
	view.help = help

	local close, closeText = button(canvas, "Close", nil, false)
	close.AnchorPoint = Vector2.new(1, 0)
	close.Position = UDim2.fromOffset(CANVAS.X, 0)
	close.Size = UDim2.fromOffset(120, 36)
	close.Activated:Connect(InventoryMenu.Close)
	view.closeText = closeText
end

-- The crate or the vault, the crates nearby and, below, the details of what is selected.
local function buildLeft(canvas)
	view.leftTitle = heading(canvas, "", LEFT, ROWS_Y - 28, PANEL_WIDTH - 96)
	view.leftTitle.TextTruncate = Enum.TextTruncate.AtEnd
	local back, backText = button(canvas, "Back", nil, false)
	back.Position = UDim2.fromOffset(LEFT + PANEL_WIDTH - 88, ROWS_Y - 31)
	back.Size = UDim2.fromOffset(88, 26)
	backText.TextSize = 12
	backText.Position = UDim2.new()
	backText.Size = UDim2.fromScale(1, 1)
	backText.TextXAlignment = Enum.TextXAlignment.Center
	back.Activated:Connect(function()
		action:FireServer("CloseCrate")
	end)
	view.back, view.backText = back, backText

	local crate = create("Frame", canvas, { Name = "Crate", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
	view.crate = crate
	view.crateWindow = scrollingWindow(crate, "Slots", LEFT, ROWS_Y, PANEL_WIDTH, CRATE_ROWS * PITCH - 6)
	view.crateWindow:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		if view then
			revealSelected()
		end
	end)
	local all, allText = button(crate, "Take all", nil, true)
	all.Size = UDim2.fromOffset(PANEL_WIDTH, 32)
	allText.TextXAlignment = Enum.TextXAlignment.Center
	all.Activated:Connect(function()
		action:FireServer(state.atVault and "StoreAll" or "TakeAll")
	end)
	view.all, view.allText = all, allText

	view.nearby = NearbyCrates.New(canvas, PANEL_WIDTH)
	view.nearby.frame.Position = UDim2.fromOffset(LEFT, ROWS_Y)

	view.card = ItemCard.New(canvas, function()
		if view.selected then
			quickMove(view.selected)
		end
	end)
	view.card.frame.Position = UDim2.fromOffset(LEFT, CARD_Y)
	view.card.frame.Size = UDim2.fromOffset(PANEL_WIDTH, ItemCard.HEIGHT + 42)
end

-- What the player wears.
local function buildEquipment(canvas)
	heading(canvas, "EQUIPMENT", MIDDLE, ROWS_Y - 28, EQUIPMENT_WIDTH)
	local preview = CharacterPreview.New(canvas, Vector2.new(EQUIPMENT_WIDTH - 2 * PITCH, EQUIPMENT_ROWS * PITCH - 6))
	preview.Position = UDim2.fromOffset(MIDDLE + PITCH, ROWS_Y)
	local function positionOf(index)
		local x = index <= EQUIPMENT_ROWS and MIDDLE or MIDDLE + EQUIPMENT_WIDTH - SLOT
		return x, ROWS_Y + (index - 1) % EQUIPMENT_ROWS * PITCH
	end
	for index, kind in ipairs(InventoryLayout.EQUIPMENT) do
		if LAYERS[kind] then
			local x, y = positionOf(index)
			create("Frame", canvas, {
				Name = "Layers",
				Position = UDim2.fromOffset(x + SLOT / 2 - 14, y + SLOT),
				Size = UDim2.fromOffset(28, PITCH - SLOT),
				BackgroundColor3 = UiKit.GOLD,
				BackgroundTransparency = 0.4,
				BorderSizePixel = 0,
			})
		end
	end
	local slots = addSlots(canvas, "Equipment", #InventoryLayout.EQUIPMENT, positionOf)
	for index, kind in ipairs(InventoryLayout.EQUIPMENT) do
		slots[index]:SetHint(NAMES[kind] or kind:upper())
	end
end

-- What the player carries, one section for each of their pockets.
local function buildStorage(canvas)
	local top = ROWS_Y - 28
	view.storage = scrollingWindow(canvas, "Storage", RIGHT, top, BAG_COLUMNS * PITCH - 6, HOTBAR_Y - 8 - top)
	for _, container in ipairs(InventoryLayout.STORAGE) do
		local section = create("Frame", view.storage, { Name = container, BackgroundTransparency = 1 })
		local title = heading(section, "", 0, 0, BAG_COLUMNS * PITCH)
		addSlots(section, container, InventoryLayout.SIZES[container], inGrid(BAG_COLUMNS, 0, SECTION_TITLE + 2))
		view.sections[container] = { frame = section, title = title }
	end
end

-- Weapons and quick access.
local function buildHotbar(canvas)
	local count = InventoryLayout.SIZES.Hotbar
	local start = (CANVAS.X - (count * PITCH - 6 + HOTBAR_GAP)) / 2
	local slots = addSlots(canvas, "Hotbar", count, function(index)
		return start + (index - 1) * PITCH + (index > WEAPON_SLOTS and HOTBAR_GAP or 0), HOTBAR_Y
	end)
	for index, kind in ipairs(InventoryLayout.HOTBAR) do
		slots[index]:SetNumber(tostring(index))
		if index <= WEAPON_SLOTS then
			slots[index]:SetHint(kind:upper())
		end
	end
end

local function build()
	local gui = create("ScreenGui", player:WaitForChild("PlayerGui"), {
		Name = "VisionaryInventory",
		ResetOnSpawn = false,
		DisplayOrder = 5,
		ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	})
	create("Frame", gui, {
		Name = "Shade",
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Color3.fromRGB(7, 13, 14),
		BackgroundTransparency = 0.35,
		BorderSizePixel = 0,
	})
	local canvas = create("Frame", gui, {
		Name = "Canvas",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, TOP),
		Size = UDim2.fromOffset(CANVAS.X, CANVAS.Y),
		BackgroundTransparency = 1,
	})
	local scale = create("UIScale", canvas, {})
	local function fit()
		local room = gui.AbsoluteSize - Vector2.new(40, TOP + 8)
		scale.Scale = math.max(0.1, math.min(room.X / CANVAS.X, room.Y / CANVAS.Y))
		local spare = math.max(0, room.Y - CANVAS.Y * scale.Scale)
		canvas.Position = UDim2.new(0.5, 0, 0, TOP + spare / 2)
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()

	view = { gui = gui, slots = {}, sections = {} }
	buildHeader(canvas)
	buildLeft(canvas)
	buildEquipment(canvas)
	buildStorage(canvas)
	buildHotbar(canvas)
end

------------------------------------------------------------------------------- Keeping it up to date

-- Shows a section for each of the pockets there are, side by side when they fit.
local function arrangeStorage()
	local column, y, rowHeight = 0, 0, 0
	for _, container in ipairs(InventoryLayout.STORAGE) do
		local section = view.sections[container]
		local usable = InventoryLayout.Usable(container, state.Equipment)
		section.frame.Visible = usable > 0
		if usable > 0 then
			local columns = math.min(usable, BAG_COLUMNS)
			local height = SECTION_TITLE + math.ceil(usable / BAG_COLUMNS) * PITCH + SECTION_GAP
			if column + columns > BAG_COLUMNS then
				column, y, rowHeight = 0, y + rowHeight, 0
			end
			section.frame.Position = UDim2.fromOffset(SCROLL_EDGE + column * PITCH, SCROLL_EDGE + y)
			section.frame.Size = UDim2.fromOffset(columns * PITCH, height)
			column += columns
			rowHeight = math.max(rowHeight, height)

			local used = 0
			for index, slot in ipairs(view.slots[container]) do
				slot.frame.Visible = index <= usable
				used += state[container][index] and 1 or 0
			end
			section.title.Text = ("%s  ·  %d / %d"):format(NAMES[container] or container:upper(), used, usable)
		end
	end
	view.storage.CanvasSize = UDim2.fromOffset(0, y + rowHeight)
end

-- Makes as many slots as what is open has; the vault has some more, locked.
local function arrangeCrate()
	local count = state.Crate and #state.Crate or 0
	if view.slots.Crate and #view.slots.Crate == count then
		return
	end
	view.crateWindow:ClearAllChildren()
	local positionOf = inGrid(CRATE_COLUMNS, SCROLL_EDGE, SCROLL_EDGE)
	addSlots(view.crateWindow, "Crate", count, positionOf)
	if state.atVault then
		for _ = 1, InventoryLayout.LOCKED_STASH_SLOTS do
			count += 1
			local slot = addSlot(view.crateWindow, positionOf(count))
			slot.frame.Selectable = false
			slot:SetLocked(true)
		end
	end
	view.crateWindow.CanvasSize = UDim2.fromOffset(0, math.ceil(count / CRATE_COLUMNS) * PITCH)
	view.crateWindow.CanvasPosition = Vector2.zero
end

local function showTitle()
	if state.atVault then
		local used = 0
		for _, entry in ipairs(state.Crate) do
			used += entry and 1 or 0
		end
		view.leftTitle.Text = ("VAULT  ·  %d / %d"):format(used, #state.Crate)
		view.leftTitle.TextColor3 = UiKit.GOLD
		view.allText.Text = "Store everything"
		view.backText.Text = "Close vault"
	elseif state.Crate then
		view.leftTitle.Text = state.crateTitle:upper()
		view.leftTitle.TextColor3 = ItemCatalog.RARITIES[state.crateRarity].color
		view.allText.Text = "Take all"
		view.backText.Text = "Close crate"
	else
		view.leftTitle.Text = "NEARBY"
		view.leftTitle.TextColor3 = UiKit.TEXT_DIM
	end
end

-- The items of a crate that has just been opened pop up one after another.
local function revealCrate()
	local revealed = 0
	for _, slot in ipairs(view.slots.Crate) do
		if slot.entry then
			slot:Reveal(revealed * REVEAL_DELAY)
			revealed += 1
		end
	end
end

local function showMessage(message)
	local shown = {}
	view.message = shown
	view.help.Text = message
	view.help.TextColor3 = Color3.fromRGB(255, 110, 90)
	task.delay(MESSAGE_SECONDS, function()
		if view and view.message == shown then
			view.message = nil
			view.help.Text = HELP[UserInputService.PreferredInput] or ""
			view.help.TextColor3 = UiKit.TEXT_DIM
		end
	end)
end

-- With a gamepad there must always be something selected.
local function selectForGamepad()
	local selected = GuiService.SelectedObject
	if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad
		and not (selected and selected:IsDescendantOf(view.gui)) then
		GuiService.SelectedObject = state.Crate and view.all or view.slots.Bag[1].frame
	end
end

local function showForDevice()
	if not view.message then
		view.help.Text = HELP[UserInputService.PreferredInput] or ""
	end
	local key = Inputs.NameOf("Close") or Inputs.NameOf("Inventory")
	view.closeText.Text = key and ("Close [%s]"):format(key) or "Close"
	selectForGamepad()
end

local function refresh(message)
	arrangeCrate()
	arrangeStorage()
	forEachSlot(function(slot, spot)
		slot:SetEntry(entryAt(spot))
	end)
	showTitle()
	local looting = state.Crate ~= nil and not state.atVault
	if looting and not view.looting then
		revealCrate()
	end
	view.looting = looting

	if view.drag and not entryAt(view.drag.spot) then
		endDrag()
	end
	select(view.selected)
	selectForGamepad()
	if message then
		showMessage(message)
	end
end

------------------------------------------------------------------------------- Opening and closing

function InventoryMenu.IsOpen()
	return view ~= nil
end

function InventoryMenu.Open()
	if view or not state or not canOpen() then
		return
	end
	build()
	view.blur = create("BlurEffect", Lighting, { Name = "VisionaryInventoryBlur", Size = 10 })
	controller.SetPointerUnlocked(POINTER_REASON, true)
	ProximityPromptService.Enabled = false
	GuiService.TouchControlsEnabled = false -- The ones to move and jump.
	refresh()
	showForDevice()
end

function InventoryMenu.Close()
	if not view then
		return
	end
	local closing = view
	view = nil
	if GuiService.SelectedObject and GuiService.SelectedObject:IsDescendantOf(closing.gui) then
		GuiService.SelectedObject = nil
	end
	closing.nearby:Destroy()
	closing.gui:Destroy()
	closing.blur:Destroy()
	controller.SetPointerUnlocked(POINTER_REASON, false)
	ProximityPromptService.Enabled = true
	GuiService.TouchControlsEnabled = true
	if state.Crate then
		action:FireServer("CloseCrate")
	end
end

-- mayOpen() says whether the player is in the world, rather than in the start menu.
function InventoryMenu.Init(cameraController, mayOpen)
	controller, canOpen = cameraController, mayOpen
	action = ReplicatedStorage:WaitForChild("InventoryAction")

	InventoryClient.Listen(function(newState, message, previous)
		local startedLooting = newState.Crate and not (previous and previous.Crate)
		state = newState
		if view then
			refresh(message)
		elseif startedLooting then
			InventoryMenu.Open()
		end
	end)

	Inputs.OnPressed("Inventory", function()
		if view then
			InventoryMenu.Close()
		else
			InventoryMenu.Open()
		end
	end)
	Inputs.OnPressed("Close", InventoryMenu.Close)
	Inputs.OnPressed("QuickMove", function()
		local spot = view and spotOf(GuiService.SelectedObject)
		if spot then
			quickMove(spot)
		end
	end)
	UserInputService.InputChanged:Connect(onPointerMoved)
	UserInputService.InputEnded:Connect(onPointerReleased)
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(function()
		if view then
			showForDevice()
		end
	end)

	local function watchCharacter(character)
		InventoryMenu.Close()
		local humanoid = character:WaitForChild("Humanoid", 10)
		if humanoid then
			humanoid.Died:Connect(InventoryMenu.Close)
		end
	end
	player.CharacterAdded:Connect(watchCharacter)
	if player.Character then
		task.spawn(watchCharacter, player.Character)
	end
end

return InventoryMenu
