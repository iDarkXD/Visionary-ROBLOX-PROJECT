--[[
	WorkshopGrid (ModuleScript, client only)

	A window of item slots that scrolls, for the pages of WorkshopMenu: one of them is chosen at a
	time, and a right click (or the button of quick moves) does the main thing with it.

		local grid = WorkshopGrid.New(parent, columns, onChoose, onAct)
			-- onChoose(thing or nil), onAct(thing). thing: one of the list given to Set.
		grid.frame                       -- Place it and give it a size.
		grid:Set(list)                   -- A list of { key, entry, detail? }. What was chosen stays so.
		grid:Choose(key)
		grid.chosen                      -- The thing chosen, or nil.
		grid:First()                     -- Its first slot, for the gamepad, or nil.
		grid:ActOnSelected(guiObject)    -- If it is one of its slots, onAct on its thing. Returns whether.
]]

local UiKit = require(script.Parent:WaitForChild("UiKit"))
local ItemSlot = require(script.Parent:WaitForChild("ItemSlot"))

local WorkshopGrid = {}
WorkshopGrid.__index = WorkshopGrid

local SLOT, PITCH = 64, 70
local EDGE = 3 -- Room around the slots, or their borders would be cut.

function WorkshopGrid.New(parent, columns, onChoose, onAct)
	local self = setmetatable({ columns = columns, onChoose = onChoose, onAct = onAct, slots = {}, list = {} }, WorkshopGrid)
	self.frame = UiKit.scroller(parent, "Grid")
	return self
end

function WorkshopGrid.Width(columns)
	return columns * PITCH + 2 * EDGE + 4
end

function WorkshopGrid:_slot(index)
	local slot = ItemSlot.New(self.frame)
	slot.frame.Position = UDim2.fromOffset(EDGE + (index - 1) % self.columns * PITCH, EDGE + (index - 1) // self.columns * PITCH)
	slot.frame.Size = UDim2.fromOffset(SLOT, SLOT)
	local function choose()
		self:Choose(self.list[index] and self.list[index].key)
	end
	slot.frame.Activated:Connect(choose)
	slot.frame.SelectionGained:Connect(choose)
	slot.frame.MouseButton2Click:Connect(function()
		if self.list[index] then
			self:Choose(self.list[index].key)
			self.onAct(self.list[index])
		end
	end)
	return slot
end

function WorkshopGrid:Set(list)
	self.list = list
	local chosenKey = self.chosen and self.chosen.key
	self.chosen = nil
	for index = 1, math.max(#list, #self.slots) do
		self.slots[index] = self.slots[index] or self:_slot(index)
		local slot, thing = self.slots[index], list[index]
		slot.frame.Visible = thing ~= nil
		slot:SetEntry(thing and thing.entry or nil)
		slot:SetDetail(thing and thing.detail or nil)
		if thing and thing.key == chosenKey then
			self.chosen = thing
		end
	end
	self.frame.CanvasSize = UDim2.fromOffset(0, math.ceil(#list / self.columns) * PITCH + EDGE)
	self:_light()
	self.onChoose(self.chosen)
end

function WorkshopGrid:_light()
	for index, slot in ipairs(self.slots) do
		slot:SetSelected(self.chosen ~= nil and self.list[index] == self.chosen)
	end
end

function WorkshopGrid:Choose(key)
	self.chosen = nil
	for _, thing in ipairs(self.list) do
		if thing.key == key then
			self.chosen = thing
		end
	end
	self:_light()
	self.onChoose(self.chosen)
end

function WorkshopGrid:First()
	return self.list[1] and self.slots[1].frame or nil
end

function WorkshopGrid:ActOnSelected(guiObject)
	for index, slot in ipairs(self.slots) do
		if slot.frame == guiObject and self.list[index] then
			self.onAct(self.list[index])
			return true
		end
	end
	return false
end

return WorkshopGrid
