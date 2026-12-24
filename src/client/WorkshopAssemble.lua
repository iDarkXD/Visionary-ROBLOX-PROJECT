--[[
	WorkshopAssemble (ModuleScript, client only)

	The page of WorkshopMenu where accessories go on weapons, and upgrades on helmets and vests
	(see WeaponBuild): on the left what can be worked on, in the middle the one chosen and what it
	has, and on the right what the player carries that fits it, with how it would change.

		local page = WorkshopAssemble.New(view)  -- view: see WorkshopMenu.
		page:Refresh()   page:First()   page:ActOnSelected(guiObject)   page:Destroy()
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local WeaponBuild = require(Shared:WaitForChild("WeaponBuild"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local ItemCard = require(script.Parent:WaitForChild("ItemCard"))
local ItemIcon = require(script.Parent:WaitForChild("ItemIcon"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))
local WorkshopGrid = require(script.Parent:WaitForChild("WorkshopGrid"))
local WorkshopInfo = require(script.Parent:WaitForChild("WorkshopInfo"))

local create, label = UiKit.create, UiKit.label

local WorkshopAssemble = {}
WorkshopAssemble.__index = WorkshopAssemble

local LEFT_COLUMNS, RIGHT_COLUMNS = 3, 5
local GAP = 10
local PREVIEW_HEIGHT = 140
local ROW = 24
local FITS_HEIGHT = 144
local NOTHING = {
	WeaponBench = "You carry no weapon that things can go on.",
	GearBench = "You have no gear that things can go on.",
}
local NO_FITS = "Nothing you carry fits it."

function WorkshopAssemble.New(view)
	local self = setmetatable({ view = view, rows = {} }, WorkshopAssemble)
	local canvas, top, size = view.canvas, view.top, view.size
	local root = create("Frame", canvas, { Name = "Assemble", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) })
	self.root = root

	self.pieces = WorkshopGrid.New(root, LEFT_COLUMNS, function(thing)
		self:_choosePiece(thing)
	end, function() end)
	local leftWidth = WorkshopGrid.Width(LEFT_COLUMNS)
	self.pieces.frame.Position = UDim2.fromOffset(-3, top - 3)
	self.pieces.frame.Size = UDim2.fromOffset(leftWidth, size.Y - top + 3)

	local rightWidth = WorkshopGrid.Width(RIGHT_COLUMNS)
	local middleX = leftWidth + GAP
	local middleWidth = size.X - middleX - rightWidth - GAP
	local rightX = size.X - rightWidth + 3

	self.preview = create("Frame", root, {
		Name = "Preview",
		Position = UDim2.fromOffset(middleX, top),
		Size = UDim2.fromOffset(middleWidth, PREVIEW_HEIGHT),
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.5,
	})
	self.previewShape = middleWidth / PREVIEW_HEIGHT
	self.name = label(self.preview, "", 14, Enum.Font.GothamBold)
	self.name.Position = UDim2.fromOffset(8, 4)
	self.name.Size = UDim2.new(1, -16, 0, 18)
	self.name.ZIndex = 2

	local belowY = top + PREVIEW_HEIGHT + 6
	local halfWidth = (middleWidth - GAP) / 2
	self.stats = label(root, "", 12, Enum.Font.Gotham)
	self.stats.RichText = true
	self.stats.TextYAlignment = Enum.TextYAlignment.Top
	self.stats.TextColor3 = UiKit.TEXT_DIM
	self.stats.Position = UDim2.fromOffset(middleX, belowY)
	self.stats.Size = UDim2.fromOffset(halfWidth, size.Y - belowY)

	self.list = UiKit.scroller(root, "OnIt")
	self.list.Position = UDim2.fromOffset(middleX + halfWidth + GAP, belowY)
	self.list.Size = UDim2.fromOffset(halfWidth, size.Y - belowY)

	self.fits = WorkshopGrid.New(root, RIGHT_COLUMNS, function(thing)
		self:_chooseFit(thing)
	end, function(thing)
		self:_attach(thing)
	end)
	self.fits.frame.Position = UDim2.fromOffset(rightX - 6, top - 3)
	self.fits.frame.Size = UDim2.fromOffset(rightWidth, FITS_HEIGHT)

	self.card = ItemCard.New(root, function()
		self:_attach(self.fits.chosen)
	end)
	self.card.frame.Position = UDim2.fromOffset(rightX - 3, top + FITS_HEIGHT + 6)
	self.card.frame.Size = UDim2.fromOffset(rightWidth - 6, ItemCard.FULL_HEIGHT)

	self.hint = label(root, "", 13, Enum.Font.Gotham)
	self.hint.TextWrapped = true
	self.hint.TextYAlignment = Enum.TextYAlignment.Top
	self.hint.TextColor3 = UiKit.TEXT_DIM
	self.hint.Position = UDim2.fromOffset(rightX, top + FITS_HEIGHT + 6)
	self.hint.Size = UDim2.fromOffset(rightWidth - 6, 60)
	return self
end

------------------------------------------------------------------------------- Showing it

function WorkshopAssemble:_showPicture(entry)
	local key = entry and entry.id .. "|" .. WeaponBuild.LookKey(entry) or ""
	if self.pictureKey == key then
		return
	end
	self.pictureKey = key
	local old = self.preview:FindFirstChild("Icon")
	if old then
		old:Destroy()
	end
	if entry then
		ItemIcon.NewWide(self.preview, entry.id, self.previewShape, entry)
	end
end

-- The name of a slot of its build: those of accessories that take one of their own are parts.
local function slotName(slot)
	if ItemCatalog.ITEMS[slot] then
		return "Part"
	end
	return (slot:gsub("(%l)(%u)", "%1 %2")) -- "PlateFront" -> "Plate Front"
end

function WorkshopAssemble:_showList(thing)
	for _, row in ipairs(self.rows) do
		row:Destroy()
	end
	self.rows = {}
	if not thing then
		return
	end
	local entry = thing.entry
	local build = WeaponBuild.Of(entry)
	local slots = {}
	for _, mount in ipairs(ItemCatalog.ITEMS[entry.id].mounts or {}) do
		table.insert(slots, mount)
	end
	for _, slot in ipairs(WeaponBuild.SLOTS) do
		if build.parts[slot] then
			table.insert(slots, slot)
		end
	end
	for slot in pairs(build.parts) do
		if not table.find(slots, slot) then
			table.insert(slots, slot)
		end
	end
	for index, slot in ipairs(slots) do
		local id = build.parts[slot]
		local row = create("Frame", self.list, {
			Name = slot,
			BackgroundTransparency = 1,
			Position = UDim2.fromOffset(0, (index - 1) * ROW),
			Size = UDim2.new(1, -6, 0, ROW - 2),
		})
		local name = id and ItemCatalog.NameOf({ id = id, color = build.colors and build.colors[slot] }) or "—"
		local text = label(row, ("%s:  %s"):format(slotName(slot), name), 12, Enum.Font.Gotham)
		text.Size = UDim2.new(1, -30, 1, 0)
		text.TextTruncate = Enum.TextTruncate.AtEnd
		text.TextColor3 = id and UiKit.TEXT or UiKit.TEXT_DIM
		if id then
			local remove = UiKit.pill(row, "×", 24, ROW - 4)
			remove.Name = "Remove"
			remove.Position = UDim2.new(1, -24, 0, 1)
			remove.Activated:Connect(function()
				self.view.send("Detach", thing.container, thing.slot, entry.id, slot)
			end)
		end
		table.insert(self.rows, row)
	end
	if #slots == 0 then
		local row = label(self.list, "Nothing on it yet.", 12, Enum.Font.Gotham)
		row.Size = UDim2.new(1, 0, 0, ROW)
		row.TextColor3 = UiKit.TEXT_DIM
		table.insert(self.rows, row)
	end
	self.list.CanvasSize = UDim2.fromOffset(0, math.max(#slots, 1) * ROW)
end

-- What the chosen piece would be with that thing on it, or nil.
function WorkshopAssemble:_with(thing)
	local piece = self.pieces.chosen
	if not piece or not thing then
		return nil
	end
	local build = WeaponBuild.Attach(piece.entry.id, WeaponBuild.Of(piece.entry), thing.entry.id, thing.entry.color)
	if not build then
		return nil
	end
	local new = table.clone(piece.entry)
	new.build = build
	return new
end

function WorkshopAssemble:_chooseFit(thing)
	local piece = self.pieces.chosen
	local new = self:_with(thing)
	self.card.frame.Visible = thing ~= nil
	self.hint.Visible = thing == nil
	if thing then
		self.card:Show(thing.entry, "Attach")
	end
	if piece then
		self:_showPicture(new or piece.entry)
		self.stats.Text = WorkshopInfo.Stats(piece.entry, new)
	end
end

function WorkshopAssemble:_listFits(piece)
	if not piece then
		return {}
	end
	local state = InventoryClient.Get()
	local seen = {}
	return WorkshopInfo.Carried(state, function(entry)
		local item, name = ItemCatalog.ITEMS[entry.id], ItemCatalog.NameOf(entry)
		if not (item.accessory or item.upgrade) or seen[name] then
			return false
		end
		local fits = WeaponBuild.Attach(piece.entry.id, WeaponBuild.Of(piece.entry), entry.id) ~= nil
		seen[name] = fits -- One of each, and of each colour, is enough.
		return fits
	end)
end

function WorkshopAssemble:_choosePiece(piece)
	self.name.Text = piece and ItemCatalog.NameOf(piece.entry) or ""
	self.stats.Text = piece and WorkshopInfo.Stats(piece.entry) or ""
	self:_showPicture(piece and piece.entry)
	self:_showList(piece)
	if self.shownPiece ~= (piece and piece.key) then
		self.shownPiece = piece and piece.key
		self.fits.chosen = nil
	end
	self.fits:Set(self:_listFits(piece))
	self.hint.Text = piece and (#self.fits.list > 0 and "Choose something to see how it changes it." or NO_FITS) or ""
end

function WorkshopAssemble:_attach(thing)
	local piece = self.pieces.chosen
	if piece and thing then
		self.view.send("Attach", piece.container, piece.slot, piece.entry.id, thing.container, thing.slot, thing.entry.id)
	end
end

------------------------------------------------------------------------------- The page

function WorkshopAssemble:Refresh()
	local pieces = WorkshopInfo.Workpieces(InventoryClient.Get(), self.view.station)
	if not self.pieces.chosen and pieces[1] then
		self.pieces.chosen = pieces[1] -- So that there is always one shown.
	end
	self.pieces:Set(pieces)
	if #pieces == 0 then
		self.name.Text = ""
		self.hint.Text = NOTHING[self.view.station] or ""
		self.hint.Visible = true
		self.card.frame.Visible = false
	end
end

function WorkshopAssemble:First()
	return self.pieces:First()
end

function WorkshopAssemble:ActOnSelected(guiObject)
	return self.fits:ActOnSelected(guiObject)
end

function WorkshopAssemble:Destroy()
	self.root:Destroy()
end

return WorkshopAssemble
