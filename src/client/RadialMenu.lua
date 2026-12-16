--[[
	RadialMenu (ModuleScript, client only)

	On a gamepad, the D-pad right (the action "QuickWheel" in Inputs): pressed and let go, it
	chooses the next item as before ("NextItem"); held, a wheel opens with the nine slots of the
	hotbar and what has no button of its own on a gamepad (inspect, drop what is in the hand). The
	right stick points at one, and letting go of the D-pad does it. Pointing at none, nothing is done.
	While it is open the right stick does not turn the camera.

		RadialMenu.Start()

	What each one does is the action of Inputs with that name, fired as if its key were pressed.
]]

local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Theme = require(Shared:WaitForChild("Theme"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local ItemIcon = require(script.Parent:WaitForChild("ItemIcon"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local RadialMenu = {}

local HOLD_SECONDS = 0.28 -- Held this long, it is the wheel; less, a press of NextItem.
local DEAD_ZONE = 0.45 -- Of the stick: less than this points at nothing.
local RADIUS, CELL, HUB = 170, 78, 120 -- Pixels.
local SINK = "VisionaryRadialSink"
local SINK_PRIORITY = 3000 -- Above the camera's own.
local SLOTS = 9
-- Besides the slots: { action of Inputs, what is shown }.
local EXTRAS = {
	{ action = "Inspect", text = "INSPECT" },
	{ action = "DropHeld", text = "DROP HELD" },
}

local player = Players.LocalPlayer
local cells = {} -- { frame, stroke, action, name, isEmpty }
local gui, hub, hubText
local pressedAt, isOpen, pointed = nil, false, nil

-- As if its key were pressed and let go.
local function trigger(name)
	local action = ReplicatedStorage:FindFirstChild("Inputs") and ReplicatedStorage.Inputs:FindFirstChild(name, true)
	if action then
		action:Fire(true)
		action:Fire(false)
	end
end

local function sink()
	return Enum.ContextActionResult.Sink
end

local function newCell(index, count)
	local angle = (index - 1) / count * 2 * math.pi - math.pi / 2 -- The first one at the top.
	local frame = create("Frame", gui, {
		Name = "Cell" .. index,
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.new(0.5, math.cos(angle) * RADIUS, 0.5, math.sin(angle) * RADIUS),
		Size = UDim2.fromOffset(CELL, CELL),
		BackgroundColor3 = Theme.CHARCOAL,
		BackgroundTransparency = 0.2,
		BorderSizePixel = 0,
	})
	create("UICorner", frame, { CornerRadius = UDim.new(0.5, 0) })
	local stroke = UiKit.outline(frame, Theme.BORDER, 0.1, 2)
	return { frame = frame, stroke = stroke, angle = angle }
end

-- What is in each slot now.
local function fill()
	local state = InventoryClient.Get()
	for index = 1, SLOTS do
		local cell = cells[index]
		for _, child in ipairs(cell.frame:GetChildren()) do
			if child:IsA("GuiObject") then
				child:Destroy()
			end
		end
		local entry = state and state.Hotbar[index]
		local item = entry and ItemCatalog.ITEMS[entry.id]
		cell.isEmpty = item == nil
		cell.name = item and item.name or "Empty"
		cell.frame.BackgroundTransparency = item and 0.2 or 0.55
		if item then
			local holder = create("Frame", cell.frame, {
				AnchorPoint = Vector2.new(0.5, 0.5),
				Position = UDim2.fromScale(0.5, 0.5),
				Size = UDim2.fromScale(0.7, 0.7),
				BackgroundTransparency = 1,
			})
			if not ItemIcon.New(holder, entry.id, entry) then
				local text = label(holder, string.upper(item.name), 10, UiKit.FONT_BODY)
				text.Size = UDim2.fromScale(1, 1)
				text.TextWrapped = true
			end
		end
		local number = label(cell.frame, tostring(index), 12, UiKit.FONT_BODY)
		number.Position = UDim2.fromOffset(0, 2)
		number.Size = UDim2.new(1, 0, 0, 14)
		number.TextXAlignment = Enum.TextXAlignment.Center
		number.TextColor3 = Theme.MUTED
	end
end

local function light()
	for index, cell in ipairs(cells) do
		local isOn = index == pointed
		cell.stroke.Color = isOn and Theme.AMBER or Theme.BORDER
		cell.frame.Size = UDim2.fromOffset(isOn and CELL * 1.15 or CELL, isOn and CELL * 1.15 or CELL)
	end
	local cell = pointed and cells[pointed]
	hubText.Text = cell and string.upper(cell.name) or ""
end

local function open()
	isOpen, pointed = true, nil
	fill()
	light()
	gui.Enabled = true
	ContextActionService:BindActionAtPriority(SINK, sink, false, SINK_PRIORITY, Enum.KeyCode.Thumbstick2)
end

local function close()
	isOpen = false
	gui.Enabled = false
	ContextActionService:UnbindAction(SINK)
	local cell = pointed and cells[pointed]
	if cell and not cell.isEmpty then
		trigger(cell.action)
	end
end

-- The cell the right stick points at, or nil.
local function pointedCell()
	local stick
	for _, input in ipairs(UserInputService:GetGamepadState(Enum.UserInputType.Gamepad1)) do
		if input.KeyCode == Enum.KeyCode.Thumbstick2 then
			stick = Vector2.new(input.Position.X, -input.Position.Y) -- Up is negative on the screen.
		end
	end
	if not stick or stick.Magnitude < DEAD_ZONE then
		return pointed -- It stays on the last one, as the stick goes back to the middle.
	end
	local angle = math.atan2(stick.Y, stick.X)
	local best, bestGap = nil, math.huge
	for index, cell in ipairs(cells) do
		local gap = math.abs((angle - cell.angle + math.pi) % (2 * math.pi) - math.pi)
		if gap < bestGap then
			best, bestGap = index, gap
		end
	end
	return best
end

function RadialMenu.Start()
	gui = create("ScreenGui", player:WaitForChild("PlayerGui"), {
		Name = "VisionaryRadial",
		ResetOnSpawn = false,
		DisplayOrder = 20,
		IgnoreGuiInset = true,
		Enabled = false,
	})
	hub = create("Frame", gui, {
		Name = "Hub",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(HUB, HUB),
		BackgroundColor3 = Theme.CHARCOAL,
		BackgroundTransparency = 0.35,
		BorderSizePixel = 0,
	})
	create("UICorner", hub, { CornerRadius = UDim.new(0.5, 0) })
	hubText = label(hub, "", 13, UiKit.FONT_BODY)
	hubText.Size = UDim2.fromScale(1, 1)
	hubText.TextWrapped = true
	hubText.TextXAlignment = Enum.TextXAlignment.Center

	local count = SLOTS + #EXTRAS
	for index = 1, SLOTS do
		local cell = newCell(index, count)
		cell.action = "Slot" .. index
		table.insert(cells, cell)
	end
	for offset, extra in ipairs(EXTRAS) do
		local cell = newCell(SLOTS + offset, count)
		cell.action, cell.name, cell.isEmpty = extra.action, extra.text, false
		local text = label(cell.frame, extra.text, 11, UiKit.FONT_BODY)
		text.Size = UDim2.fromScale(1, 1)
		text.TextWrapped = true
		text.TextXAlignment = Enum.TextXAlignment.Center
		table.insert(cells, cell)
	end

	Inputs.OnPressed("QuickWheel", function()
		pressedAt = os.clock()
	end)
	RunService.RenderStepped:Connect(function()
		if not pressedAt then
			return
		end
		local isDown = Inputs.IsDown("QuickWheel")
		if isDown and not isOpen and os.clock() - pressedAt >= HOLD_SECONDS then
			open()
		elseif isOpen and isDown then
			local now = pointedCell()
			if now ~= pointed then
				pointed = now
				light()
			end
		elseif not isDown then
			pressedAt = nil
			if isOpen then
				close()
			else
				trigger("NextItem") -- Only a tap.
			end
		end
	end)
	player.CharacterRemoving:Connect(function()
		if isOpen then
			pointed = nil
			close()
		end
	end)
end

return RadialMenu
