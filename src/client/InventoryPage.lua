--[[
	InventoryPage (ModuleScript, client only)

	The page of the InventoryMenu with everything that the player carries, in three columns: what
	is around them (see Vicinity); what they wear, their weapons and their quick access; and what
	they carry, one section for each of their pockets. It only asks the server for changes (see
	PlayerInventory) and shows its answer.

	It has what any page of the InventoryMenu has (see there), and besides:
		page:Reveal(container)  -- So that it is seen.
		page:QuickMove(button)  -- What is in that slot, if it is the one of a slot.
		page:DropPointed(button?) -- Drops what is in that slot, or under the mouse, or selected.
]]

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local CharacterPreview = require(script.Parent:WaitForChild("CharacterPreview"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local ItemCard = require(script.Parent:WaitForChild("ItemCard"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local ItemSlot = require(script.Parent:WaitForChild("ItemSlot"))
local Movement = require(script.Parent:WaitForChild("Movement"))
local SlotBoard = require(script.Parent:WaitForChild("SlotBoard"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))
local Vicinity = require(script.Parent:WaitForChild("Vicinity"))

local create, label = UiKit.create, UiKit.label

local InventoryPage = {}
InventoryPage.__index = InventoryPage

InventoryPage.HELP = {
	[Enum.PreferredInput.KeyboardAndMouse] = "Drag to move  ·  G or drag to Vicinity to drop  ·  Right click to equip, put away or take",
	[Enum.PreferredInput.Gamepad] = "Select an item and press X to equip, put away or take",
	[Enum.PreferredInput.Touch] = "Hold to drag  ·  Drag to Vicinity to drop  ·  Double tap to equip, put away or take",
}

-- What is written over the pockets, and in the slots.
local NAMES = { Bag = "Pockets", LegArmor = "Leg Armor", Secondary = "Side Arm" }

-- How everything is measured, in pixels of the canvas. Small: in phones, where there is less
-- room and fingers are big.
local MEASURES = {
	slot = 44, pitch = 47, -- Of what is stored, and from one to the next.
	equipment = 47, equipmentPitch = 50,
	weapon = 56, quick = Vector2.new(53, 50),
	character = 446, vicinity = 292, gap = 24, -- Widths of the columns.
	top = 42, weaponsGap = 8, quickGap = 12,
	hasTitles = true,
}
local SMALL_MEASURES = {
	slot = 46, pitch = 49,
	equipment = 47, equipmentPitch = 50,
	weapon = 46, quick = Vector2.new(53, 46),
	character = 384, vicinity = 206, gap = 12,
	top = 0, weaponsGap = 4, quickGap = 8,
	hasTitles = false,
}
local HEADING = 28 -- From a heading to what goes under it.
local PILL, SMALL_PILL = 22, 28
local EQUIPMENT_ROWS = 4 -- Two columns, on either side of the character.
local SECTION_COLUMNS, SECTION_SPACE = 4, 22 -- Slots side by side, and what is left between two sections.
local SECTION_TITLE, SECTION_GAP = 34, 14
local SCROLL_EDGE = 3 -- Room around the slots, or their borders would be cut.
local WEAPON_SLOTS, WEAPON_GAP = 4, 5
local DROP_EDGE = 6 -- Around the place to drop things.

local HEALTH, STAMINA = Color3.fromRGB(150, 226, 60), Color3.fromRGB(250, 206, 72)
-- Of the bars of weight, up to each share of what fits.
local LOADS = {
	{ 0.5, Color3.fromRGB(58, 140, 235) },
	{ 0.85, Color3.fromRGB(242, 190, 40) },
	{ math.huge, Color3.fromRGB(235, 66, 62) },
}
-- What is said of what the player carries altogether (see Movement.GetBurden).
local FINE = { text = "", color = UiKit.TEXT }
local BURDENS = {
	Heavy = { text = "Overweight  ·  ", color = STAMINA },
	Stuck = { text = "Too heavy to move  ·  ", color = UiKit.WARNING },
}

local function headingAt(parent, text, x, y, width)
	local heading = UiKit.heading(parent, text)
	heading.Position = UDim2.fromOffset(x, y)
	heading.Size = UDim2.fromOffset(width, 20)
	return heading
end

------------------------------------------------------------------------------- Building it

function InventoryPage:_addSlot(parent, container, index, x, y, width, height)
	local slot = ItemSlot.New(parent)
	slot.frame.Position = UDim2.fromOffset(x, y)
	slot.frame.Size = UDim2.fromOffset(width, height or width)
	self.board:Add(slot, container, index)
	return slot
end

-- What is around and, below, the details of what is selected.
function InventoryPage:_buildVicinity()
	local m = self.measures
	self.vicinityHeight = self.height - m.top
	self.vicinity = Vicinity.New(self.frame, self.board, {
		width = m.vicinity,
		height = self.vicinityHeight,
		top = HEADING,
		slot = m.slot,
		pitch = m.pitch,
		pill = self.pill,
	})
	self.vicinity.frame.Position = UDim2.fromOffset(0, m.top)
	self.card = ItemCard.New(self.frame, function()
		if self.board.selected then
			self.board:Quick(self.board.selected)
		end
	end, function()
		if self.board.selected then
			self:_drop(self.board.selected)
		end
	end)
	self.card.frame.Position = UDim2.fromOffset(0, self.height - ItemCard.FULL_HEIGHT)
	self.card.frame.Size = UDim2.fromOffset(m.vicinity, ItemCard.FULL_HEIGHT)
	self:_buildDropArea()
end

-- It is seen while the player drags something that can be dropped there.
function InventoryPage:_buildDropArea()
	local m = self.measures
	local area = create("Frame", self.frame, {
		Name = "DropArea",
		Position = UDim2.fromOffset(-DROP_EDGE, m.top + HEADING - DROP_EDGE),
		Size = UDim2.fromOffset(m.vicinity + 2 * DROP_EDGE, self.vicinityHeight - HEADING + DROP_EDGE),
		BackgroundColor3 = UiKit.TEXT,
		BackgroundTransparency = 0.95,
		BorderSizePixel = 0,
		Visible = false,
		ZIndex = 5,
	})
	UiKit.outline(area, UiKit.TEXT, 0.4)
	local text = label(area, "Drop here", 14, Enum.Font.GothamBold)
	text.AnchorPoint = Vector2.new(0, 1)
	text.Position = UDim2.new(0, 0, 1, -8)
	text.Size = UDim2.new(1, 0, 0, 20)
	text.TextXAlignment = Enum.TextXAlignment.Center
	self.dropArea = area
end

-- Beside the character.
function InventoryPage:_buildVitals(x, y)
	local function add(sign, color, lineY)
		local icon = label(self.frame, sign, 17, Enum.Font.GothamBlack)
		icon.Position = UDim2.fromOffset(x, lineY)
		icon.Size = UDim2.fromOffset(16, 20)
		icon.TextXAlignment = Enum.TextXAlignment.Center
		icon.TextColor3 = color
		icon.ZIndex = 2
		local value = label(self.frame, "", 16, Enum.Font.GothamMedium)
		value.Position = UDim2.fromOffset(x + 20, lineY)
		value.Size = UDim2.fromOffset(60, 20)
		value.TextColor3 = color
		value.ZIndex = 2
		return value
	end
	local health = add("+", HEALTH, y - 44)
	local stamina = add("⚡", STAMINA, y - 22)
	self.connection = RunService.Heartbeat:Connect(function()
		local character = Players.LocalPlayer.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		health.Text = tostring(math.ceil(math.max(0, humanoid and humanoid.Health or 0)))
		stamina.Text = tostring(math.ceil(Movement.GetStamina() * 100))
	end)
end

-- What the player wears, their weapons and their quick access.
function InventoryPage:_buildCharacter()
	local m = self.measures
	local left, width = m.vicinity + m.gap, m.character
	local top = m.top + HEADING
	local pitch = m.equipmentPitch
	local bottom = top + EQUIPMENT_ROWS * pitch
	headingAt(self.frame, "Character", left, m.top, width)
	local preview = CharacterPreview.New(self.frame, Vector2.new(width - 2 * pitch, EQUIPMENT_ROWS * pitch - 3))
	preview.Position = UDim2.fromOffset(left + pitch, top)
	self:_buildVitals(left + pitch + 8, bottom - 8)
	for index, kind in ipairs(InventoryLayout.EQUIPMENT) do
		local x = index <= EQUIPMENT_ROWS and left or left + width - m.equipment
		local y = top + (index - 1) % EQUIPMENT_ROWS * pitch
		self:_addSlot(self.frame, "Equipment", index, x, y, m.equipment):SetHint(NAMES[kind] or kind)
	end

	local weaponsY = bottom + m.weaponsGap
	local quickY = weaponsY + m.weapon + m.quickGap
	if m.hasTitles then
		headingAt(self.frame, "Quick Use", left, quickY, width)
		quickY += HEADING
	end
	local weaponWidth = (width + WEAPON_GAP) / WEAPON_SLOTS - WEAPON_GAP
	local quickPitch = m.quick.X + WEAPON_GAP
	local quickX = left + (width - (#InventoryLayout.HOTBAR - WEAPON_SLOTS) * quickPitch + WEAPON_GAP) / 2
	for index, kind in ipairs(InventoryLayout.HOTBAR) do
		local slot
		if index <= WEAPON_SLOTS then
			local x = left + (index - 1) * (weaponWidth + WEAPON_GAP)
			slot = self:_addSlot(self.frame, "Hotbar", index, x, weaponsY, weaponWidth, m.weapon)
			slot:SetWide()
			slot:SetHint(NAMES[kind] or kind)
		else
			local x = quickX + (index - WEAPON_SLOTS - 1) * quickPitch
			slot = self:_addSlot(self.frame, "Hotbar", index, x, quickY, m.quick.X, m.quick.Y)
			slot:SetHint("")
		end
		slot:SetNumber(tostring(index))
	end
end

-- The sections are put in as many columns as fit (see _arrangeStorage).
function InventoryPage:_buildStorage()
	local m = self.measures
	local left = m.vicinity + m.character + 2 * m.gap
	local width = self.shell.size.X - left
	local sort = UiKit.pill(self.frame, "Sort", 46, self.pill)
	sort.Position = UDim2.fromOffset(left + width - 46, m.top + 10 - self.pill / 2)
	sort.Activated:Connect(function()
		self.action:FireServer("Sort")
	end)
	self.carrying = label(self.frame, "", m.hasTitles and 16 or 13, Enum.Font.Gotham)
	self.carrying.TextXAlignment = Enum.TextXAlignment.Right
	self.carrying.TextColor3 = UiKit.TEXT_DIM
	self.carrying.RichText = true
	if m.hasTitles then
		UiKit.title(self.frame, "Inventory")
		self.carrying.Position = UDim2.fromOffset(left, 0)
		self.carrying.Size = UDim2.fromOffset(width, 32)
	else
		self.carrying.Position = UDim2.fromOffset(left, m.top)
		self.carrying.Size = UDim2.fromOffset(width - 56, 20)
	end
	headingAt(self.frame, "Inventory", left, m.top, width / 2)

	self.sectionWidth = SECTION_COLUMNS * m.pitch - (m.pitch - m.slot)
	self.sectionPitch = self.sectionWidth + SECTION_SPACE
	self.storageColumns = math.max(1, (width + SECTION_SPACE) // self.sectionPitch)
	self.storage = UiKit.scroller(self.frame, "Storage")
	self.storage.Position = UDim2.fromOffset(left - SCROLL_EDGE, m.top + HEADING - SCROLL_EDGE)
	self.storage.Size = UDim2.fromOffset(width + SCROLL_EDGE, self.height - m.top - HEADING + SCROLL_EDGE)
	self.board:AddWindow(self.storage)
	for _, container in ipairs(InventoryLayout.STORAGE) do
		self.sections[container] = self:_newSection(container)
	end
end

function InventoryPage:_newSection(container)
	local m = self.measures
	local frame = create("Frame", self.storage, { Name = container, BackgroundTransparency = 1 })
	local section = { frame = frame, slots = {} }
	section.title = label(frame, "", 12, Enum.Font.GothamBold)
	section.title.Size = UDim2.new(1, 0, 0, 14)
	section.title.TextTruncate = Enum.TextTruncate.AtEnd
	section.weight = label(frame, "", 10, Enum.Font.Gotham)
	section.weight.Position = UDim2.fromOffset(0, 16)
	section.weight.Size = UDim2.new(1, 0, 0, 12)
	section.weight.TextColor3 = UiKit.TEXT_DIM
	section.bar, section.fill = UiKit.bar(frame, UiKit.TEXT)
	section.bar.AnchorPoint = Vector2.new(1, 0)
	section.bar.Position = UDim2.new(1, 0, 0, 21)
	section.bar.Size = UDim2.new(0.58, 0, 0, 3)
	for index = 1, InventoryLayout.SIZES[container] do
		section.slots[index] = self:_addSlot(frame, container, index,
			(index - 1) % SECTION_COLUMNS * m.pitch, SECTION_TITLE + (index - 1) // SECTION_COLUMNS * m.pitch, m.slot)
	end
	return section
end

function InventoryPage.New(shell)
	local self = setmetatable({
		shell = shell,
		frame = create("Frame", shell.canvas, {
			Name = "Inventory",
			Size = UDim2.fromScale(1, 1),
			BackgroundTransparency = 1,
		}),
		action = ReplicatedStorage:WaitForChild("InventoryAction"),
		measures = shell.isSmall and SMALL_MEASURES or MEASURES,
		pill = shell.isSmall and SMALL_PILL or PILL,
		height = shell.size.Y,
		sections = {},
	}, InventoryPage)
	self.board = SlotBoard.New(shell.gui, {
		onSelect = function(spot, entry)
			self:_onSelect(spot, entry)
		end,
		onQuick = function(spot)
			self.action:FireServer("Quick", spot.container, spot.slot)
		end,
		onMove = function(from, to)
			self.action:FireServer("Move", from.container, from.slot, to.container, to.slot)
		end,
		onDrag = function(spot)
			local canDrop = spot ~= nil and self:_canDrop(spot)
			self.dropArea.Visible = canDrop
			self.board.dropArea = canDrop and self.dropArea or nil
		end,
		onDrop = function(spot)
			self:_drop(spot)
		end,
	})
	self:_buildVicinity()
	self:_buildCharacter()
	self:_buildStorage()
	return self
end

function InventoryPage:Destroy()
	self.connection:Disconnect()
	self.vicinity:Destroy()
	self.board:Destroy()
	self.frame:Destroy()
end

------------------------------------------------------------------------------- Keeping it up to date

local function isAround(spot)
	return spot.container == "Stash" or InventoryLayout.IsCrate(spot.container)
end

function InventoryPage:_canDrop(spot)
	return not isAround(spot)
end

function InventoryPage:_drop(spot)
	self.action:FireServer("Drop", spot.container, spot.slot)
end

-- What the button of the card does with the item there.
function InventoryPage:_actionName(spot, entry)
	if isAround(spot) then
		return "Take"
	elseif not InventoryLayout.IsStorage(spot.container) then
		return "To inventory"
	elseif self.state.atVault then
		return "Store in the vault"
	end
	return ItemCatalog.ITEMS[entry.id].slot and "Equip" or "To quick access"
end

-- The details take the place of part of what is around.
function InventoryPage:_onSelect(spot, entry)
	if entry then
		self.card:Show(entry, self:_actionName(spot, entry), self:_canDrop(spot))
	else
		self.card:Hide()
	end
	self.vicinity:SetHeight(entry and self.vicinityHeight - ItemCard.FULL_HEIGHT - 8 or self.vicinityHeight)
	if entry and isAround(spot) then
		self.vicinity:RevealSlot(self.board:SlotAt(spot))
	end
end

-- Its name is the one of what the player wears there.
function InventoryPage:_showSection(container, usable)
	local section = self.sections[container]
	local worn = self.state.Equipment[table.find(InventoryLayout.EQUIPMENT, container) or 0]
	section.title.Text = worn and ItemCatalog.ITEMS[worn.id].name or NAMES[container] or container
	for index, slot in ipairs(section.slots) do
		slot.frame.Visible = index <= usable
	end

	local weight = InventoryLayout.GetWeight(self.state[container])
	local most = InventoryLayout.MostWeight(container, self.state.Equipment, Players.LocalPlayer)
	local share = weight / most
	section.weight.Text = ("%.1f / %s"):format(weight / 1000, UiKit.kilos(most))
	section.fill.Size = UDim2.fromScale(math.min(1, share), 1)
	for _, load in ipairs(LOADS) do
		if share <= load[1] then
			section.fill.BackgroundColor3 = load[2]
			break
		end
	end
end

-- Shows a section for each of the pockets there are, each one in the column that ends higher.
function InventoryPage:_arrangeStorage()
	local ends = table.create(self.storageColumns, 0)
	for _, container in ipairs(InventoryLayout.STORAGE) do
		local frame = self.sections[container].frame
		local usable = InventoryLayout.Usable(container, self.state.Equipment)
		frame.Visible = usable > 0
		if usable > 0 then
			local column = 1
			for other = 2, self.storageColumns do
				if ends[other] < ends[column] then
					column = other
				end
			end
			local height = SECTION_TITLE + math.ceil(usable / SECTION_COLUMNS) * self.measures.pitch + SECTION_GAP
			frame.Position = UDim2.fromOffset(SCROLL_EDGE + (column - 1) * self.sectionPitch, SCROLL_EDGE + ends[column])
			frame.Size = UDim2.fromOffset(self.sectionWidth, height)
			ends[column] += height
			self:_showSection(container, usable)
		end
	end
	self.storage.CanvasSize = UDim2.fromOffset(0, math.max(table.unpack(ends)))
end

function InventoryPage:_showCarrying()
	local state = self.state
	local load = InventoryLayout.GetLoad(state, Players.LocalPlayer)
	local burden = load >= InventoryLayout.STUCK and BURDENS.Stuck or load >= InventoryLayout.HEAVY and BURDENS.Heavy or FINE
	self.carrying.Text = ('%s<font color="#%s"><b>%.1f</b></font> / %s'):format(
		self.measures.hasTitles and (burden == FINE and "Carrying  " or burden.text) or "",
		burden.color:ToHex(),
		InventoryLayout.GetTotalWeight(state) / 1000,
		UiKit.kilos(InventoryLayout.GetCapacity(state.Equipment, Players.LocalPlayer))
	)
end

function InventoryPage:_showAmmo()
	for index = 1, WEAPON_SLOTS do
		local entry = self.state.Hotbar[index]
		local loaded = entry and ItemCatalog.GetLoaded(entry)
		local detail = loaded and ("%d / %d"):format(loaded, InventoryClient.Count(ItemCatalog.GetAttack(entry).ammo))
		self.board:SlotAt({ container = "Hotbar", slot = index }):SetDetail(detail or nil)
	end
end

function InventoryPage:Refresh(state)
	self.state = state
	self.vicinity:Refresh(state)
	self:_arrangeStorage()
	self:_showCarrying()
	self.board:Show(state)
	self:_showAmmo()
end

function InventoryPage:Reveal(container)
	self.vicinity:Reveal(container)
end

function InventoryPage:QuickMove(button)
	local spot = self.board:SpotOf(button)
	if spot then
		self.board:Quick(spot)
	end
end

function InventoryPage:DropPointed(button)
	local inset = GuiService:GetGuiInset()
	local spot = button and self.board:SpotOf(button)
		or not Inputs.IsGamepad() and self.board:SpotAt(UserInputService:GetMouseLocation() - inset)
		or self.board.selected
	if spot and self.board:EntryAt(spot) and self:_canDrop(spot) then
		self:_drop(spot)
	end
end

-- What is selected first with a gamepad.
function InventoryPage:GetFirst()
	return self.board:SlotAt({ container = "Bag", slot = 1 }).frame
end

return InventoryPage
