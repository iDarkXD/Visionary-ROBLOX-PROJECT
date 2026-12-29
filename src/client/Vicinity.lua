--[[
	Vicinity (ModuleScript, client only)

	What is around the player, on the left of the inventory. First what is open: the vault, and
	the crates and bags whose contents they can already take. Then what is still closed, to open
	it from here, as many at a time as they want: pressing one starts on it, and a circle shows how
	much is left; pressing it again stops. It is the server that counts the time (see Crates).

		local vicinity = Vicinity.New(parent, board, measures)  -- board: see SlotBoard.
			-- measures: { width, height, top (from its heading to what is under it), slot, pitch (of
			-- the slots, from one to the next), pill (the height of its buttons) }
		vicinity.frame               -- Place it.
		vicinity:SetHeight(height)
		vicinity:Refresh(state)      -- What is open, as InventoryClient has it.
		vicinity:Reveal(container)   -- Scrolls to it.
		vicinity:Destroy()           -- It stops the searches.
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local FieldBoxes = require(Shared:WaitForChild("FieldBoxes"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local LootChest = require(Shared:WaitForChild("LootChest"))
local Perks = require(Shared:WaitForChild("Perks"))
local ItemIcon = require(script.Parent:WaitForChild("ItemIcon"))
local ItemSlot = require(script.Parent:WaitForChild("ItemSlot"))
local ProgressRing = require(script.Parent:WaitForChild("ProgressRing"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local Vicinity = {}
Vicinity.__index = Vicinity

local TITLE_GAP, SECTION_GAP = 6, 4 -- Under the title of each section, and after it.
local ROW_HEIGHT, RING = 44, 22
local ROW_END = 62 -- Of each row, what its sign takes.
local EDGE = 3 -- Room around the slots, or their borders would be cut.
local REFRESH_SECONDS = 0.2
local REVEAL_DELAY = 0.08 -- Seconds between one item and the next, when something is opened.
local METERS = 0.28 -- In a stud.
-- The server counts the time too, so it may finish a little sooner or later than here.
local DONE_MARGIN = 0.4
local OPENING_SECONDS = 2 -- The most it waits, once it is done, for what is inside to arrive.
local VAULT = "Stash"

------------------------------------------------------------------------------- What is closed

-- What can be opened from where the player is, the nearest first: { chest, prompt, distance }.
function Vicinity:_findClosed()
	local character = Players.LocalPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local found = {}
	for _, chest in ipairs(root and CollectionService:GetTagged(LootChest.TAG) or {}) do
		local hitbox = chest:IsDescendantOf(workspace) and chest:FindFirstChild("Hitbox")
		local prompt = hitbox and hitbox:FindFirstChildOfClass("ProximityPrompt")
		local distance = hitbox and (hitbox.Position - root.Position).Magnitude
		local search = self.searches[chest]
		local isOpening = search ~= nil and search.done ~= nil and not self.sections[chest:GetAttribute("Key")]
		local isClosed = not chest:GetAttribute("Open") or isOpening
		if prompt and prompt.Enabled and isClosed and distance <= LootChest.SEARCH_DISTANCE then
			table.insert(found, { chest = chest, prompt = prompt, distance = distance })
		end
	end
	table.sort(found, function(a, b)
		return a.distance < b.distance
	end)
	return found
end

-- What its row looks like.
local function pictureOf(parent, chest, rarity)
	local kind = chest:GetAttribute("BoxKind")
	if FieldBoxes.Names[kind] then
		local preview = FieldBoxes.New(kind)
		preview:RemoveTag(LootChest.TAG)
		for _, child in preview:GetChildren() do
			if child:HasTag("ChestLid") then child:RemoveTag("ChestLid") end
		end
		return ItemIcon.OfModel(parent, preview, Vector3.new(-20, 150, 0))
	end
	if not chest:GetAttribute("IsBag") then
		return ItemIcon.OfModel(parent, LootChest.New(rarity.color, rarity.chest), Vector3.new(-20, 150, 0))
	end
	local bag = chest:Clone()
	CollectionService:RemoveTag(bag, LootChest.TAG)
	for _, item in ipairs(bag:GetDescendants()) do
		if item:IsA("ProximityPrompt") then
			item:Destroy()
		end
	end
	return ItemIcon.OfModel(parent, bag, Vector3.new(-10, 150, 0))
end

function Vicinity:_newRow(closed)
	local chest = closed.chest
	local rarity = ItemCatalog.RARITIES[chest:GetAttribute("Rarity")] or ItemCatalog.RARITIES.Common
	self.rowCount += 1
	local button = create("TextButton", self.window, {
		Name = "Closed",
		Text = "",
		AutoButtonColor = false,
		LayoutOrder = 1000 + self.rowCount,
		Size = UDim2.fromOffset(self.width, ROW_HEIGHT),
		BackgroundColor3 = UiKit.DARK,
		BorderSizePixel = 0,
	})
	local row = { chest = chest, prompt = closed.prompt, button = button, color = rarity.color }
	-- It fills up from the left while it is being opened.
	row.fill = create("Frame", button, {
		Size = UDim2.fromScale(0, 1),
		BackgroundColor3 = rarity.color,
		BackgroundTransparency = 0.82,
		BorderSizePixel = 0,
	})
	create("Frame", button, {
		Name = "Rarity",
		Size = UDim2.new(0, 2, 1, 0),
		BackgroundColor3 = rarity.color,
		BorderSizePixel = 0,
	})

	local picture = create("Frame", button, {
		Position = UDim2.fromOffset(5, 2),
		Size = UDim2.fromOffset(ROW_HEIGHT - 4, ROW_HEIGHT - 4),
		BackgroundTransparency = 1,
	})
	pictureOf(picture, chest, rarity)
	local title = label(button, closed.prompt.ObjectText, 13, UiKit.FONT_BODY)
	title.Position = UDim2.fromOffset(ROW_HEIGHT + 6, 7)
	title.Size = UDim2.new(1, -ROW_HEIGHT - 6 - ROW_END, 0, 16)
	title.TextTruncate = Enum.TextTruncate.AtEnd
	row.hint = label(button, "", 11, UiKit.FONT_BODY)
	row.hint.Position = UDim2.fromOffset(ROW_HEIGHT + 6, 23)
	row.hint.Size = UDim2.new(1, -ROW_HEIGHT - 6 - ROW_END, 0, 13)
	row.hint.TextColor3 = UiKit.TEXT_DIM
	row.hint.TextTruncate = Enum.TextTruncate.AtEnd

	row.ring = ProgressRing.New(button, RING, rarity.color)
	row.ring.frame.AnchorPoint = Vector2.new(0.5, 0.5)
	row.ring.frame.Position = UDim2.new(1, -24, 0.5, 0)
	row.ring.frame.Visible = false
	row.seconds = label(row.ring.frame, "", 10, UiKit.FONT_DISPLAY)
	row.seconds.Size = UDim2.fromScale(1, 1)
	row.seconds.TextXAlignment = Enum.TextXAlignment.Center
	row.sign = label(button, closed.prompt.ActionText == "Search" and "SEARCH" or "OPEN", 10, UiKit.FONT_TECH)
	row.sign.Position = UDim2.new(1, -ROW_END, 0, 0)
	row.sign.Size = UDim2.new(0, ROW_END - 12, 1, 0)
	row.sign.TextXAlignment = Enum.TextXAlignment.Right

	button.Activated:Connect(function()
		self:_press(row)
	end)
	button.MouseEnter:Connect(function()
		row.hovered = true
	end)
	button.MouseLeave:Connect(function()
		row.hovered = false
	end)
	return row
end

function Vicinity:_refreshClosed()
	local isThere = {}
	for _, closed in ipairs(self:_findClosed()) do
		isThere[closed.chest] = true
		local row = self.rows[closed.chest] or self:_newRow(closed)
		self.rows[closed.chest] = row
		row.distance = math.ceil(closed.distance * METERS)
	end
	for chest, row in pairs(self.rows) do
		if not isThere[chest] then
			row.button:Destroy()
			self.rows[chest] = nil
			self:_stop(chest)
		end
	end
	self:_showSummary()
end

------------------------------------------------------------------------------- Opening it

function Vicinity:_start(row)
	local seconds = Perks.OpenSeconds(Players.LocalPlayer, row.chest:GetAttribute("Seconds") or 0)
	self.searches[row.chest] = { since = os.clock(), seconds = seconds }
	self.remote:FireServer(row.chest, true)
end

function Vicinity:_stop(chest)
	local search = self.searches[chest]
	self.searches[chest] = nil
	if search and not search.done then
		self.remote:FireServer(chest, false)
	end
end

function Vicinity:_press(row)
	if not self.searches[row.chest] then
		self:_start(row)
	elseif not self.searches[row.chest].done then
		self:_stop(row.chest)
	end
	self:_showSummary()
end

-- The server says that one is over: it is open, or it could not be.
function Vicinity:_onOver(chest)
	local search = chest and self.searches[chest]
	if search and os.clock() - search.since > search.seconds - DONE_MARGIN then
		search.done = os.clock()
	elseif search then
		self.searches[chest] = nil
	end
end

-- All of them at once or, if they already are being opened, none.
function Vicinity:_pressAll()
	local idle = {}
	for chest, row in pairs(self.rows) do
		if not self.searches[chest] then
			table.insert(idle, row)
		end
	end
	for _, row in ipairs(idle) do
		self:_start(row)
	end
	if #idle == 0 then
		for chest in pairs(self.rows) do
			self:_stop(chest)
		end
	end
	self:_showSummary()
end

function Vicinity:_showSummary()
	local hasRows, hasIdle = false, false
	for chest in pairs(self.rows) do
		hasRows = true
		hasIdle = hasIdle or not self.searches[chest]
	end
	self.all.Visible = hasRows
	self.all.Text = hasIdle and "Open all" or "Stop"
	self.none.Visible = not hasRows and next(self.sections) == nil
end

function Vicinity:_draw()
	for chest, row in pairs(self.rows) do
		local search = self.searches[chest]
		if search and search.done and os.clock() - search.done > OPENING_SECONDS then
			self.searches[chest], search = nil, nil
		end
		local lit = search ~= nil or row.hovered
		row.button.BackgroundTransparency = lit and 0.25 or 0.5
		row.ring.frame.Visible = search ~= nil and not search.done
		row.sign.Visible = search == nil
		row.sign.TextTransparency = row.hovered and 0 or 0.35
		local progress = search and (search.done and 1 or math.min(1, (os.clock() - search.since) / search.seconds)) or 0
		row.fill.Size = UDim2.fromScale(progress, 1)
		row.ring:Set(progress)
		if search then
			row.seconds.Text = ("%.1f"):format(math.max(0, search.seconds - (os.clock() - search.since)))
			row.hint.Text = search.done and "Opening…" or "Press again to stop"
		else
			row.hint.Text = ("Unknown loot  ·  %d m"):format(row.distance or 0)
		end
	end
end

------------------------------------------------------------------------------- What is open

-- info: { key, title, color, contents, locked (slots that cannot be used yet) }. buttons: a list
-- of { text, width, action, ... (what InventoryAction takes) }, from right to left.
function Vicinity:_newSection(info, buttons)
	local count = #info.contents + (info.locked or 0)
	local rows = math.ceil(count / self.columns)
	local titleHeight = self.pill + TITLE_GAP
	local frame = create("Frame", self.window, {
		Name = info.key,
		Size = UDim2.fromOffset(self.width, titleHeight + rows * self.pitch + SECTION_GAP),
		BackgroundTransparency = 1,
	})
	local right = 0
	for _, info in ipairs(buttons) do
		local pill = UiKit.pill(frame, info.text, info.width, self.pill)
		pill.AnchorPoint = Vector2.new(1, 0)
		pill.Position = UDim2.new(1, -right - 1, 0, 0)
		pill.Activated:Connect(function()
			self.action:FireServer(info.action, info.container)
		end)
		right += info.width + 6
	end
	local title = label(frame, "", 11, UiKit.FONT_TECH)
	title.Size = UDim2.new(1, -right, 0, self.pill)
	title.TextColor3 = info.color
	title.TextTruncate = Enum.TextTruncate.AtEnd

	local section = { frame = frame, title = title, size = #info.contents, slots = {} }
	for index = 1, count do
		local slot = ItemSlot.New(frame)
		slot.frame.Position = UDim2.fromOffset((index - 1) % self.columns * self.pitch,
			titleHeight + (index - 1) // self.columns * self.pitch)
		slot.frame.Size = UDim2.fromOffset(self.slot, self.slot)
		if index <= #info.contents then
			section.slots[index] = slot
			self.board:Add(slot, info.key, index)
		else
			slot.frame.Selectable = false
			slot:SetLocked(true)
		end
	end
	return section
end

local function newLoot(section, contents)
	local revealed = 0
	for index, entry in ipairs(contents) do
		if entry then
			section.slots[index]:SetEntry(entry)
			section.slots[index]:Reveal(revealed * REVEAL_DELAY)
			revealed += 1
		end
	end
end

function Vicinity:_openOnes(state)
	local list = {}
	if state.atVault then
		table.insert(list, {
			key = VAULT,
			title = "Vault",
			color = UiKit.GOLD,
			contents = state.Stash,
			locked = InventoryLayout.VaultUpgrade(state.vaultLevel) and InventoryLayout.LOCKED_STASH_SLOTS or 0,
			buttons = {
				{ text = "Close", width = 50, action = "CloseVault" },
				{ text = "Store all", width = 64, action = "StoreAll" },
				InventoryLayout.VaultUpgrade(state.vaultLevel) and { text = "Grow", width = 50, action = "GrowVault" } or nil,
			},
		})
	end
	for _, crate in ipairs(state.Crates) do
		table.insert(list, {
			key = crate.key,
			title = crate.title,
			color = ItemCatalog.RARITIES[crate.rarity].color,
			contents = crate.contents,
			buttons = { { text = "Take all", width = 64, action = "TakeAll", container = crate.key } },
		})
	end
	return list
end

function Vicinity:Refresh(state)
	local isThere = {}
	for order, info in ipairs(self:_openOnes(state)) do
		isThere[info.key] = true
		local section = self.sections[info.key]
		if section and section.size ~= #info.contents then
			self:_removeSection(info.key)
			section = nil
		end
		if not section then
			section = self:_newSection(info, info.buttons)
			self.sections[info.key] = section
			if info.key ~= VAULT then
				newLoot(section, info.contents)
			end
		end
		section.frame.LayoutOrder = order
		local used = 0
		for _, entry in ipairs(info.contents) do
			used += entry and 1 or 0
		end
		section.title.Text = ("%s  %d/%d"):format(info.title, used, #info.contents)
	end
	for key in pairs(self.sections) do
		if not isThere[key] then
			self:_removeSection(key)
		end
	end
	self:_showSummary()
end

function Vicinity:_removeSection(key)
	self.board:Remove(key)
	self.sections[key].frame:Destroy()
	self.sections[key] = nil
end

-------------------------------------------------------------------------------

function Vicinity:Reveal(container)
	task.wait() -- It takes its place.
	local section = self.sections[container]
	if section and section.frame:IsDescendantOf(game) then
		local y = section.frame.AbsolutePosition.Y - self.window.AbsolutePosition.Y
		self.window.CanvasPosition += Vector2.new(0, y - EDGE)
	end
end

-- Scrolls until that slot is seen.
function Vicinity:RevealSlot(slot)
	local frame, window = slot.frame, self.window
	local below = frame.AbsolutePosition.Y + frame.AbsoluteSize.Y - window.AbsolutePosition.Y - window.AbsoluteSize.Y
	if below > 0 then
		window.CanvasPosition += Vector2.new(0, below + EDGE)
	end
end

function Vicinity:SetHeight(height)
	self.window.Size = UDim2.fromOffset(self.width + 2 * EDGE + 4, height - self.top + EDGE)
end

function Vicinity.New(parent, board, measures)
	local width, height = measures.width, measures.height
	local frame = create("Frame", parent, {
		Name = "Vicinity",
		Size = UDim2.fromOffset(width, height),
		BackgroundTransparency = 1,
	})
	UiKit.heading(frame, "Vicinity")
	local self = setmetatable({
		frame = frame,
		board = board,
		width = width,
		top = measures.top,
		slot = measures.slot,
		pitch = measures.pitch,
		pill = measures.pill,
		columns = (width + measures.pitch - measures.slot) // measures.pitch,
		rows = {}, -- [chest] = what is closed.
		rowCount = 0,
		searches = {}, -- [chest] = { since, seconds, done (when it was over) }
		sections = {}, -- [container] = what is open: { frame, title, size, slots }
		remote = ReplicatedStorage:WaitForChild("SearchCrate"),
		action = ReplicatedStorage:WaitForChild("InventoryAction"),
	}, Vicinity)

	self.all = UiKit.pill(frame, "Open all", 64, self.pill)
	self.all.AnchorPoint = Vector2.new(1, 0.5)
	self.all.Position = UDim2.new(1, -1, 0, 10)
	self.all.Activated:Connect(function()
		self:_pressAll()
	end)

	self.window = UiKit.scroller(frame, "Window")
	self.window.Position = UDim2.fromOffset(-EDGE, self.top - EDGE)
	self.window.AutomaticCanvasSize = Enum.AutomaticSize.Y
	create("UIListLayout", self.window, { SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 6) })
	create("UIPadding", self.window, {
		PaddingLeft = UDim.new(0, EDGE),
		PaddingTop = UDim.new(0, EDGE),
		PaddingBottom = UDim.new(0, EDGE),
	})
	board:AddWindow(self.window)
	self:SetHeight(height)

	self.none = label(frame, "Nothing around", 13, UiKit.FONT_BODY)
	self.none.Position = UDim2.fromOffset(0, self.top)
	self.none.Size = UDim2.new(1, 0, 0, 20)
	self.none.TextColor3 = UiKit.TEXT_DIM
	self.none.TextTransparency = 0.4

	local refreshedAt = 0
	self.connections = {
		self.remote.OnClientEvent:Connect(function(chest)
			self:_onOver(chest)
		end),
		RunService.Heartbeat:Connect(function()
			if os.clock() - refreshedAt > REFRESH_SECONDS then
				refreshedAt = os.clock()
				self:_refreshClosed()
			end
			self:_draw()
		end),
	}
	return self
end

function Vicinity:Destroy()
	for chest in pairs(table.clone(self.searches)) do
		self:_stop(chest)
	end
	for _, connection in ipairs(self.connections) do
		connection:Disconnect()
	end
	self.frame:Destroy()
end

return Vicinity
