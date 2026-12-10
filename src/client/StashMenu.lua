--[[
	StashMenu (ModuleScript, client only)

	The stash: a grid with everything the player keeps in the vault, filters by category and a
	card with the details of the selected item. It only shows what it is given:

		{ unlocked = slots the player has, total = slots shown (the rest appear locked),
		entries = { { id, amount?, rarity? }... } }
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local ItemCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ItemCatalog"))
local ItemCard = require(script.Parent:WaitForChild("ItemCard"))
local ItemSlot = require(script.Parent:WaitForChild("ItemSlot"))
local TopBar = require(script.Parent:WaitForChild("TopBar"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label, button = UiKit.create, UiKit.label, UiKit.button

local StashMenu = {}

local TOP_MARGIN = 20
local SIDE = 24
local HEADER_HEIGHT = 32
local GRID_GAP = 14
local CARD_WIDTH = 440
local SLOT_GAP = 6
local SCROLL_BAR = 4
-- A slot takes this share of the screen's height, within these limits in pixels.
local SLOT_SHARE, SLOT_MIN, SLOT_MAX = 0.1, 46, 100

local ALL = "All Items"

-- Covers `parent` (a ScreenGui) with the stash. onBack() is called when the player asks to
-- leave; whoever opened it then calls Close(). Returns { firstButton, Close }.
function StashMenu.Open(parent, stash, onBack)
	local top = TopBar.GetHeight() + TOP_MARGIN
	local gridTop = top + HEADER_HEIGHT + GRID_GAP
	local root = create("Frame", parent, {
		Name = "Stash",
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Color3.fromRGB(7, 13, 14),
		BorderSizePixel = 0,
	})
	-- Darker behind the grid, so the scene shows below it.
	create("UIGradient", root, {
		Rotation = 90,
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.2),
			NumberSequenceKeypoint.new(0.55, 0.5),
			NumberSequenceKeypoint.new(1, 1),
		}),
	})

	local back = button(root, "Back", nil, false)
	back.Position = UDim2.fromOffset(SIDE, top)
	back.Size = UDim2.fromOffset(70, HEADER_HEIGHT)
	back.Activated:Connect(onBack)

	local title = UiKit.title(root, "Stash")
	title.Position = UDim2.fromOffset(SIDE + 88, top)
	title.Size = UDim2.fromOffset(100, HEADER_HEIGHT)

	local tabs = create("ScrollingFrame", root, {
		Name = "Categories",
		Position = UDim2.fromOffset(SIDE + 214, top),
		Size = UDim2.new(1, -(SIDE + 214) - (SIDE + 100), 0, HEADER_HEIGHT),
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		CanvasSize = UDim2.new(),
		AutomaticCanvasSize = Enum.AutomaticSize.X,
		ScrollingDirection = Enum.ScrollingDirection.X,
		ScrollBarThickness = 0,
	})
	create("UIListLayout", tabs, {
		FillDirection = Enum.FillDirection.Horizontal,
		VerticalAlignment = Enum.VerticalAlignment.Center,
		Padding = UDim.new(0, 6),
		SortOrder = Enum.SortOrder.LayoutOrder,
	})

	local counter = label(root, "", 14, Enum.Font.GothamBold)
	counter.AnchorPoint = Vector2.new(1, 0)
	counter.Position = UDim2.new(1, -SIDE, 0, top)
	counter.Size = UDim2.fromOffset(100, HEADER_HEIGHT)
	counter.TextXAlignment = Enum.TextXAlignment.Right
	counter.TextColor3 = UiKit.TEXT_DIM

	local scroll = create("ScrollingFrame", root, {
		Name = "Slots",
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		CanvasSize = UDim2.new(),
		AutomaticCanvasSize = Enum.AutomaticSize.Y,
		ScrollingDirection = Enum.ScrollingDirection.Y,
		ScrollBarThickness = SCROLL_BAR,
	})
	-- Room for the outlines of the slots at the edges.
	create("UIPadding", scroll, {
		PaddingLeft = UDim.new(0, 2),
		PaddingTop = UDim.new(0, 2),
		PaddingBottom = UDim.new(0, 2),
	})
	local grid = create("UIGridLayout", scroll, {
		CellPadding = UDim2.fromOffset(SLOT_GAP, SLOT_GAP),
		SortOrder = Enum.SortOrder.LayoutOrder,
	})

	local card = ItemCard.New(root)
	card.frame.AnchorPoint = Vector2.new(0, 1)
	card.frame.Position = UDim2.new(0, SIDE, 1, -16)
	card.frame.Size = UDim2.new(1, -2 * SIDE, 0, ItemCard.HEIGHT)
	create("UISizeConstraint", card.frame, { MaxSize = Vector2.new(CARD_WIDTH, ItemCard.HEIGHT) })

	-- As many columns as fit, with the slots stretched to fill the whole width.
	local function resizeSlots()
		local width = scroll.AbsoluteSize.X - SCROLL_BAR - 4 + SLOT_GAP
		local wanted = math.clamp(root.AbsoluteSize.Y * SLOT_SHARE, SLOT_MIN, SLOT_MAX) + SLOT_GAP
		local columns = math.max(1, math.floor(width / wanted))
		local size = math.floor(width / columns) - SLOT_GAP
		grid.CellSize = UDim2.fromOffset(size, size)
	end
	local function placeScroll()
		local bottom = card.frame.Visible and ItemCard.HEIGHT + 28 or 12
		scroll.Size = UDim2.new(1, -2 * SIDE + 4 + SCROLL_BAR, 1, -gridTop - bottom)
	end
	-- On short screens the card takes room from the grid, and could hide the selected slot.
	local selected
	local function revealSelected()
		if selected then
			local bottom = selected.frame.AbsolutePosition.Y + selected.frame.AbsoluteSize.Y + 2
			local hidden = bottom - (scroll.AbsolutePosition.Y + scroll.AbsoluteSize.Y)
			if hidden > 0 then
				scroll.CanvasPosition += Vector2.new(0, hidden)
			end
		end
	end
	scroll:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		resizeSlots()
		revealSelected()
	end)
	card.frame:GetPropertyChangedSignal("Visible"):Connect(placeScroll)
	placeScroll()
	resizeSlots()

	local function select(slot)
		if slot == selected then
			return
		end
		if selected then
			selected:SetSelected(false)
		end
		selected = slot
		if slot then
			slot:SetSelected(true)
			card:Show(slot.entry)
			revealSelected()
		else
			card:Hide()
		end
	end

	local slots = {}
	local function newSlot()
		local slot = ItemSlot.New(scroll)
		slot.frame.LayoutOrder = #slots
		table.insert(slots, slot)
		return slot
	end
	for _, entry in ipairs(stash.entries) do
		if ItemCatalog.ITEMS[entry.id] then
			local slot = newSlot()
			slot:SetEntry(entry)
			local function choose()
				select(slot)
			end
			slot.frame.Activated:Connect(choose)
			slot.frame.SelectionGained:Connect(choose)
		else
			warn(("StashMenu: unknown item %q."):format(tostring(entry.id)))
		end
	end
	local items = #slots
	if items == 0 then
		local hint = label(root, "Nothing here yet. Store what you find in the vault of the safe zone.", 15, Enum.Font.GothamBold)
		hint.AnchorPoint = Vector2.new(0.5, 1)
		hint.Position = UDim2.new(0.5, 0, 1, -28)
		hint.Size = UDim2.new(1, -2 * SIDE, 0, 22)
		hint.TextXAlignment = Enum.TextXAlignment.Center
		hint.TextColor3 = UiKit.TEXT_DIM
	end
	while #slots < stash.total do
		local slot = newSlot()
		slot.frame.Selectable = false
		slot:SetLocked(#slots > stash.unlocked)
	end

	local tabButtons = {}
	local function showCategory(category)
		select(nil)
		local shown = 0
		for _, slot in ipairs(slots) do
			local entry = slot.entry
			slot.frame.Visible = category == ALL or entry ~= nil and ItemCatalog.ITEMS[entry.id].category == category
			if entry and slot.frame.Visible then
				shown += 1
			end
		end
		counter.Text = shown == 1 and "1 Item" or shown .. " Items"
		scroll.CanvasPosition = Vector2.zero
		for name, tab in pairs(tabButtons) do
			local active = name == category
			tab.BackgroundColor3 = active and UiKit.TEXT or UiKit.DARK
			tab.BackgroundTransparency = active and 0.05 or 0.4
			tab.TextColor3 = active and UiKit.DARK or UiKit.TEXT_DIM
		end
	end
	for order, category in ipairs({ ALL, table.unpack(ItemCatalog.CATEGORIES) }) do
		local tab = create("TextButton", tabs, {
			Name = category,
			LayoutOrder = order,
			AutomaticSize = Enum.AutomaticSize.X,
			Size = UDim2.fromOffset(0, 28),
			Text = category,
			TextSize = 13,
			Font = Enum.Font.GothamBold,
			BorderSizePixel = 0,
		})
		create("UIPadding", tab, { PaddingLeft = UDim.new(0, 14), PaddingRight = UDim.new(0, 14) })
		tab.Activated:Connect(function()
			showCategory(category)
		end)
		tabButtons[category] = tab
	end
	showCategory(ALL)

	scroll.Position = UDim2.fromOffset(SIDE - 2, gridTop + 22)
	TweenService:Create(scroll, TweenInfo.new(0.35, Enum.EasingStyle.Quad), {
		Position = UDim2.fromOffset(SIDE - 2, gridTop),
	}):Play()

	return {
		firstButton = items > 0 and slots[1].frame or back,
		Close = function()
			root:Destroy()
		end,
	}
end

return StashMenu
