--[[
	SlotBoard (ModuleScript, client only)

	The slots of a screen, wherever they are in it: what is in each one, which one is selected,
	and the dragging from one to another.

		                          Mouse                         Gamepad  Touch
		Move to another slot      drag                                   hold and drag
		Quick move                right click or double click   X        double tap
		Select                    click                         A        tap

		local board = SlotBoard.New(gui, {  -- gui: the ScreenGui.
			onSelect = function(spot, entry)  -- Nothing, if none is.
			onQuick = function(spot)
			onMove = function(from, to)
			onDrag = function(spot)           -- Optional. Nothing, when it ends.
			onDrop = function(spot)           -- Optional. It has been dragged to board.dropArea.
		})
		board.dropArea                      -- A GuiObject, or nil.
		board:Add(slot, container, index)   -- An ItemSlot. A spot is { container, slot (its index) }.
		board:Remove(container)             -- All its slots, which are destroyed elsewhere.
		board:AddWindow(scrollingFrame)     -- It does not scroll while dragging on touch screens.
		board:Show(state)                   -- What each slot has now (see InventoryClient).
		board.selected                      -- The spot, or nil.
		board:EntryAt(spot), board:SlotAt(spot)
		board:SpotOf(button)                -- The spot of that button, or nil.
		board:Destroy()
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local InventoryLayout = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("InventoryLayout"))
local ItemIcon = require(script.Parent:WaitForChild("ItemIcon"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local SlotBoard = {}
SlotBoard.__index = SlotBoard

local DRAG_DISTANCE = 8 -- Pixels the pointer must move for a press to become a drag.
local TOUCH_HOLD_SECONDS = 0.18 -- And a finger has to wait, or else it is scrolling.
local DOUBLE_CLICK_SECONDS = 0.3

local function isTouch(input)
	return input.UserInputType == Enum.UserInputType.Touch
end

local function isPointer(input)
	return input.UserInputType == Enum.UserInputType.MouseButton1 or isTouch(input)
end

local function pointOf(input)
	return Vector2.new(input.Position.X, input.Position.Y)
end

local function isOver(frame, position)
	local offset = position - frame.AbsolutePosition
	return offset.X >= 0 and offset.Y >= 0 and offset.X <= frame.AbsoluteSize.X and offset.Y <= frame.AbsoluteSize.Y
end

-- Whether that point of the frame is on the screen.
local function isSeenAt(frame, position)
	local ancestor = frame
	while ancestor and ancestor:IsA("GuiObject") do
		if not ancestor.Visible or (ancestor.ClipsDescendants and not isOver(ancestor, position)) then
			return false
		end
		ancestor = ancestor.Parent
	end
	return isOver(frame, position)
end

function SlotBoard.New(gui, handlers)
	local self = setmetatable({ gui = gui, handlers = handlers, slots = {}, windows = {} }, SlotBoard)
	self.connections = {
		UserInputService.InputChanged:Connect(function(input)
			self:_onMoved(input)
		end),
		UserInputService.InputEnded:Connect(function(input)
			self:_onReleased(input)
		end),
	}
	return self
end

function SlotBoard:Destroy()
	for _, connection in ipairs(self.connections) do
		connection:Disconnect()
	end
end

------------------------------------------------------------------------------- Looking things up

function SlotBoard:EntryAt(spot)
	local contents = self.state and self.state[spot.container]
	return contents and contents[spot.slot] or nil
end

function SlotBoard:SlotAt(spot)
	local slots = self.slots[spot.container]
	return slots and slots[spot.slot]
end

function SlotBoard:_find(test)
	for container, slots in pairs(self.slots) do
		for index, slot in ipairs(slots) do
			if test(slot) then
				return { container = container, slot = index }
			end
		end
	end
	return nil
end

-- The one at that point of the screen (as the Position of an InputObject), if any.
function SlotBoard:SpotAt(position)
	return self:_find(function(slot)
		return isSeenAt(slot.frame, position)
	end)
end

function SlotBoard:SpotOf(button)
	return self:_find(function(slot)
		return slot.frame == button
	end)
end

function SlotBoard:_accepts(spot, entry)
	return InventoryLayout.Accepts(spot.container, spot.slot, entry.id, self.state.Equipment)
end

function SlotBoard:_each(callback)
	for container, slots in pairs(self.slots) do
		for index, slot in ipairs(slots) do
			callback(slot, { container = container, slot = index })
		end
	end
end

------------------------------------------------------------------------------- The slots

function SlotBoard:Add(slot, container, index)
	self.slots[container] = self.slots[container] or {}
	self.slots[container][index] = slot
	local spot = { container = container, slot = index }
	local frame = slot.frame
	local lastClick = 0
	frame.InputBegan:Connect(function(input)
		if isPointer(input) and self:EntryAt(spot) then
			self:_onPressed(spot, input)
		end
	end)
	frame.Activated:Connect(function()
		local now = os.clock()
		if now - lastClick < DOUBLE_CLICK_SECONDS then
			self:Quick(spot)
		end
		lastClick = now
		self:Select(spot)
	end)
	frame.MouseButton2Click:Connect(function()
		self:Quick(spot)
	end)
end

function SlotBoard:Remove(container)
	self.slots[container] = nil
	if self.drag and self.drag.spot.container == container then
		self:_endDrag()
	end
	if self.press and self.press.spot.container == container then
		self.press = nil
		self:_setScrolling(true)
	end
	if self.selected and self.selected.container == container then
		self:Select(nil)
	end
end

function SlotBoard:AddWindow(window)
	table.insert(self.windows, window)
end

function SlotBoard:Show(state)
	self.state = state
	self:_each(function(slot, spot)
		slot:SetEntry(self:EntryAt(spot))
	end)
	if self.drag and not self:EntryAt(self.drag.spot) then
		self:_endDrag()
	end
	self:Select(self.selected)
end

function SlotBoard:Select(spot)
	local previous = self.selected and self:SlotAt(self.selected)
	if previous then
		previous:SetSelected(false)
	end
	local entry = spot and self:EntryAt(spot)
	self.selected = entry and spot or nil
	if entry then
		self:SlotAt(spot):SetSelected(true)
		self.handlers.onSelect(spot, entry)
	else
		self.handlers.onSelect()
	end
end

function SlotBoard:Quick(spot)
	if self:EntryAt(spot) then
		self.handlers.onQuick(spot)
	end
end

------------------------------------------------------------------------------- Dragging

function SlotBoard:_setScrolling(enabled)
	for _, window in ipairs(self.windows) do
		window.ScrollingEnabled = enabled
	end
end

function SlotBoard:_moveGhost(position)
	local corner = self.gui.AbsolutePosition
	self.drag.ghost.Position = UDim2.fromOffset(position.X - corner.X, position.Y - corner.Y)
end

function SlotBoard:_startDrag(spot, position)
	local entry = self:EntryAt(spot)
	local size = self:SlotAt(spot).frame.AbsoluteSize.Y
	local ghost = UiKit.create("Frame", self.gui, {
		Name = "Dragged",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Size = UDim2.fromOffset(size, size),
		BackgroundTransparency = 1,
		ZIndex = 10,
	})
	ItemIcon.New(ghost, entry.id, entry)
	self.drag = { spot = spot, ghost = ghost }
	self:_each(function(slot, other)
		slot:SetTarget(self:_accepts(other, entry))
	end)
	self:_moveGhost(position)
	if self.handlers.onDrag then
		self.handlers.onDrag(spot)
	end
end

function SlotBoard:_endDrag()
	if not self.drag then
		return
	end
	self.drag.ghost:Destroy()
	self.drag = nil
	self:_each(function(slot)
		slot:SetTarget(nil)
	end)
	if self.handlers.onDrag then
		self.handlers.onDrag()
	end
end

function SlotBoard:_onPressed(spot, input)
	local press = { spot = spot, start = pointOf(input), input = input, canDrag = not isTouch(input) }
	self.press = press
	if isTouch(input) then
		task.delay(TOUCH_HOLD_SECONDS, function()
			if self.press == press then
				press.canDrag = true
				self:_setScrolling(false)
			end
		end)
	end
end

function SlotBoard:_onMoved(input)
	local press = self.press
	if not press or not (input.UserInputType == Enum.UserInputType.MouseMovement or input == press.input) then
		return
	end
	local position = pointOf(input)
	if self.drag then
		self:_moveGhost(position)
	elseif (position - press.start).Magnitude > DRAG_DISTANCE and self:EntryAt(press.spot) then
		if press.canDrag then
			self:_startDrag(press.spot, position)
		else
			self.press = nil -- It is scrolling.
		end
	end
end

function SlotBoard:_onReleased(input)
	local press = self.press
	if not press or not isPointer(input) or (isTouch(input) and input ~= press.input) then
		return
	end
	self.press = nil
	self:_setScrolling(true)
	local drag = self.drag
	if not drag then
		return
	end
	local position, dropArea = pointOf(input), self.dropArea
	self:_endDrag()
	local target = self:_find(function(slot)
		return isSeenAt(slot.frame, position)
	end)
	local entry = self:EntryAt(drag.spot)
	if target and entry and self:_accepts(target, entry) then
		self.handlers.onMove(drag.spot, target)
	elseif not target and entry and dropArea and isOver(dropArea, position) then
		self.handlers.onDrop(drag.spot)
	end
end

return SlotBoard
