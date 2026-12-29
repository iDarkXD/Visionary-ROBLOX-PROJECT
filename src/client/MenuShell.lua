--[[
	MenuShell (ModuleScript, client only)

	What every menu that opens in front of the world has in common: the game goes dark and out of
	focus, the mouse is free, and there is a thin bar at the top, with tabs, and the button to close.
	There is only one at a time.

		MenuShell.Init(CameraController)
		local shell = MenuShell.New({
			name,
			onClose,   -- When its button is pressed.
			size?,     -- Vector2: the canvas is that big, whatever the screen.
			onFit?,    -- When the size of the canvas changes, if it has no `size`.
		})
		shell.canvas                     -- A Frame, where everything goes; it is scaled to fit.
		shell.size                       -- Vector2, of the canvas.
		shell.isSmall                    -- It is on a small screen, such as a phone's.
		shell.gui                        -- The ScreenGui of the canvas.
		shell.back                       -- The one behind it, all over the screen.
		shell:AddTab(name, icon, onPressed?, isRight?, label?) -> the button, and light(isShown);
			the label is the name, if none is given
			-- icon: one of ICONS. isRight: beside the button to close.
		shell:AddLine(isRight?)          -- Between one tab and the next.
		shell:SetHelp(text)              -- At the bottom.
		shell:Say(text, isGood)          -- The same, for a while.
		shell:Owns(guiObject)
		shell:SelectForGamepad(button)   -- If there is nothing selected.
		shell:Destroy()
]]

local GuiService = game:GetService("GuiService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Theme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Theme"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local MenuShell = {}
MenuShell.__index = MenuShell

local POINTER_REASON = "Menu"
local MESSAGE_SECONDS = 2.5
local SHADE, SHADE_TRANSPARENCY = Theme.CHARCOAL, 0.22
local STRIP_TRANSPARENCY = 0.22
local BLUR = 18

-- The least that the canvas measures on a normal screen, and on a small one: one where, below the
-- bar, there are fewer than SMALL_ROOM pixels. It grows with the shape of the screen.
local LEAST, LEAST_SMALL = Vector2.new(1180, 508), Vector2.new(840, 404)
local SMALL_ROOM = 430
local MAX_SCALE = 1.7
local MIN_BAR = 40 -- The least height of the bar.
local SIDE, SMALL_SIDE, BELOW_BAR = 24, 8, 12 -- What is left around the canvas.
local HELP_HEIGHT = 22
local TAB_PADDING, NARROW_PADDING = 14, 8
local NARROW_BAR = 720 -- Narrower than this, its tabs have no icon.

local player = Players.LocalPlayer
local controller -- CameraController

------------------------------------------------------------------------------- The icons

-- Drawn with frames, in a square of 14 pixels. Each one returns what gives it another colour.
local ICONS = {}

local function block(parent, x, y, width, height, radius)
	local frame = create("Frame", parent, {
		Position = UDim2.fromOffset(x, y),
		Size = UDim2.fromOffset(width, height),
		BorderSizePixel = 0,
	})
	if radius then
		UiKit.round(frame, radius)
	end
	return frame
end

local function painter(...)
	local frames = { ... }
	return function(color)
		for _, frame in ipairs(frames) do
			frame.BackgroundColor3 = color
		end
	end
end

function ICONS.Bag(parent)
	return painter(block(parent, 4, 0, 6, 2), block(parent, 2, 3, 10, 4, 1), block(parent, 2, 8, 10, 6, 1))
end

function ICONS.Coin(parent)
	local coin = label(parent, "V", 9, Theme.FONT_TECH)
	coin.Size = UDim2.fromOffset(14, 14)
	coin.TextXAlignment = Enum.TextXAlignment.Center
	coin.TextColor3 = Theme.CHARCOAL
	coin.BackgroundTransparency = 0
	return painter(coin)
end

function ICONS.List(parent)
	return painter(block(parent, 1, 1, 12, 2), block(parent, 1, 6, 12, 2), block(parent, 1, 11, 8, 2))
end

function ICONS.Bars(parent)
	return painter(block(parent, 1, 9, 3, 5), block(parent, 6, 5, 3, 9), block(parent, 11, 0, 3, 14))
end

-- A big diamond, and a small one.
function ICONS.Spark(parent)
	local big, small = block(parent, 1, 5, 8, 8), block(parent, 10, 1, 4, 4)
	big.Rotation, small.Rotation = 45, 45
	return painter(big, small)
end

-- Two lines, with a knob on each one.
function ICONS.Sliders(parent)
	return painter(
		block(parent, 0, 3, 14, 2), block(parent, 8, 1, 4, 6, 1),
		block(parent, 0, 10, 14, 2), block(parent, 2, 8, 4, 6, 1)
	)
end

-- An arrow to the left.
function ICONS.Exit(parent)
	local up, down = block(parent, 1, 4, 7, 2), block(parent, 1, 8, 7, 2)
	up.Rotation, down.Rotation = -45, 45
	return painter(up, down, block(parent, 3, 6, 11, 2))
end

------------------------------------------------------------------------------- The bar

function MenuShell:AddTab(name, icon, onPressed, isRight, labelText)
	self.tabCount += 1
	local tab = create("TextButton", isRight and self.right or self.tabs, {
		Name = name,
		Text = "",
		AutoButtonColor = false,
		LayoutOrder = self.tabCount,
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		BackgroundColor3 = Theme.PANEL,
		BorderSizePixel = 0,
		Modal = true,
	})
	-- 2px Hazard Amber bottom accent bar on active tab
	local activeBar = create("Frame", tab, {
		Name = "ActiveBar",
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.fromScale(0, 1),
		Size = UDim2.new(1, 0, 0, 2),
		BackgroundColor3 = Theme.AMBER,
		BorderSizePixel = 0,
		Visible = false,
		ZIndex = 3,
	})
	local content = create("Frame", tab, {
		Name = "Content",
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		BackgroundTransparency = 1,
	})
	local isNarrow = self.bar.AbsoluteSize.X < NARROW_BAR
	local padding = UDim.new(0, isNarrow and NARROW_PADDING or TAB_PADDING)
	create("UIPadding", content, { PaddingLeft = padding, PaddingRight = padding })
	create("UIListLayout", content, {
		FillDirection = Enum.FillDirection.Horizontal,
		VerticalAlignment = Enum.VerticalAlignment.Center,
		Padding = UDim.new(0, 8),
		SortOrder = Enum.SortOrder.LayoutOrder,
	})
	local picture = create("Frame", content, {
		LayoutOrder = 1,
		Size = UDim2.fromOffset(14, 14),
		BackgroundTransparency = 1,
		Visible = not isNarrow,
	})
	local paint = ICONS[icon](picture)
	local text = label(content, string.upper(labelText or name), 11, Theme.FONT_TECH)
	text.Name = "Title"
	text.LayoutOrder = 2
	text.AutomaticSize = Enum.AutomaticSize.X
	text.Size = UDim2.fromOffset(0, 16)

	local isLit, isHovered = false, false
	local function update()
		local isBright = isLit or isHovered
		tab.BackgroundTransparency = isLit and 0.35 or isHovered and 0.65 or 1
		activeBar.Visible = isLit
		text.TextColor3 = isLit and Theme.AMBER or isBright and Theme.BONE or Theme.MUTED
		paint(isLit and Theme.AMBER or isBright and Theme.BONE or Theme.MUTED)
	end
	tab.MouseEnter:Connect(function()
		isHovered = true
		update()
	end)
	tab.MouseLeave:Connect(function()
		isHovered = false
		update()
	end)
	if onPressed then
		tab.Activated:Connect(onPressed)
	end
	update()
	return tab, function(shown)
		isLit = shown
		update()
	end
end

function MenuShell:AddLine(isRight)
	self.tabCount += 1
	local space = create("Frame", isRight and self.right or self.tabs, {
		LayoutOrder = self.tabCount,
		Size = UDim2.new(0, 13, 1, 0),
		BackgroundTransparency = 1,
	})
	create("Frame", space, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.new(0, 1, 0, 18),
		BackgroundColor3 = UiKit.LINE,
		BackgroundTransparency = 0.5,
		BorderSizePixel = 0,
	})
end

-- The bar is beside Roblox's own buttons.
function MenuShell:_buildBar(onClose)
	local function newSide(name, alignment)
		local side = create("Frame", self.bar, { Name = name, BackgroundTransparency = 1 })
		create("UIListLayout", side, {
			FillDirection = Enum.FillDirection.Horizontal,
			HorizontalAlignment = alignment,
			SortOrder = Enum.SortOrder.LayoutOrder,
		})
		return side
	end
	self.tabs = newSide("Tabs", Enum.HorizontalAlignment.Left)
	self.right = newSide("Right", Enum.HorizontalAlignment.Right)
	self.tabCount = 0
	self.close = create("TextButton", self.right, {
		Name = "Close",
		LayoutOrder = 1000, -- The last one.
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		BackgroundTransparency = 1,
		TextSize = 11,
		Font = Theme.FONT_TECH,
		TextColor3 = Theme.BONE,
	})
	create("UIPadding", self.close, { PaddingLeft = UDim.new(0, TAB_PADDING), PaddingRight = UDim.new(0, TAB_PADDING) })
	self.close.Activated:Connect(onClose)
	local function nameClose()
		local key = Inputs.NameOf("Close") or Inputs.NameOf("Inventory")
		self.close.Text = key and ("CLOSE  [%s]"):format(string.upper(key)) or "CLOSE"
	end
	nameClose()
	table.insert(self.connections, UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(nameClose))
end

------------------------------------------------------------------------------- Building it

function MenuShell:_newGui(name, order, insets)
	local gui = create("ScreenGui", player:WaitForChild("PlayerGui"), {
		Name = name,
		ResetOnSpawn = false,
		DisplayOrder = order,
		ScreenInsets = insets,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	})
	table.insert(self.guis, gui)
	return gui
end

-- Each ScreenGui starts at a different height, on some devices.
function MenuShell:_fit()
	local bar, back, gui = self.bar, self.back, self.gui
	local barHeight = math.max(MIN_BAR, bar.AbsoluteSize.Y)
	local barEnd = bar.AbsolutePosition.Y + barHeight
	self.strip.Size = UDim2.new(1, 0, 0, barEnd - back.AbsolutePosition.Y)

	local top = barEnd - gui.AbsolutePosition.Y + BELOW_BAR
	local screen = gui.AbsoluteSize
	local height = screen.Y - top - HELP_HEIGHT
	local isSmall = height < SMALL_ROOM
	local side = isSmall and SMALL_SIDE or SIDE
	local room = Vector2.new(screen.X - 2 * side, height)
	local least = self.fixedSize or (isSmall and LEAST_SMALL or LEAST)
	local scale = math.clamp(math.min(room.X / least.X, room.Y / least.Y), 0.1, MAX_SCALE)
	local size = self.fixedSize or (room / scale):Floor()

	self.scale.Scale = scale
	self.canvas.Size = UDim2.fromOffset(size.X, size.Y)
	self.canvas.Position = UDim2.new(0.5, 0, 0, top + (room.Y - size.Y * scale) / 2)
	self.tabs.Size = UDim2.new(1, 0, 0, barHeight)
	self.right.Size = UDim2.new(1, -side + TAB_PADDING, 0, barHeight)
	if size ~= self.size or isSmall ~= self.isSmall then
		self.size, self.isSmall = size, isSmall
		return true
	end
	return false
end

function MenuShell.Init(cameraController)
	controller = cameraController
end

function MenuShell.New(info)
	local self = setmetatable({ guis = {}, connections = {}, fixedSize = info.size }, MenuShell)
	-- What goes from one edge of the screen to the other.
	self.back = self:_newGui("Visionary" .. info.name .. "Back", 4, Enum.ScreenInsets.None)
	create("Frame", self.back, {
		Name = "Shade",
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = SHADE,
		BackgroundTransparency = SHADE_TRANSPARENCY,
		BorderSizePixel = 0,
	})
	self.strip = create("Frame", self.back, {
		Name = "Strip",
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = STRIP_TRANSPARENCY,
		BorderSizePixel = 0,
		ZIndex = 2, -- Over whatever a menu adds there.
	})
	self.bar = self:_newGui("Visionary" .. info.name .. "Bar", 6, Enum.ScreenInsets.TopbarSafeInsets)
	self:_buildBar(info.onClose)

	self.gui = self:_newGui("Visionary" .. info.name, 5, Enum.ScreenInsets.DeviceSafeInsets)
	self.canvas = create("Frame", self.gui, {
		Name = "Canvas",
		AnchorPoint = Vector2.new(0.5, 0),
		BackgroundTransparency = 1,
	})
	self.scale = create("UIScale", self.canvas, {})
	self.help = label(self.gui, "", 13, Theme.FONT_BODY)
	self.help.AnchorPoint = Vector2.new(0, 1)
	self.help.Position = UDim2.fromScale(0, 1)
	self.help.Size = UDim2.new(1, 0, 0, HELP_HEIGHT)
	self.help.TextXAlignment = Enum.TextXAlignment.Center
	self:SetHelp("")

	local function fit()
		if self:_fit() and info.onFit then
			info.onFit()
		end
	end
	for _, each in ipairs(self.guis) do
		each:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
		each:GetPropertyChangedSignal("AbsolutePosition"):Connect(fit)
	end
	self:_fit()

	self.blur = create("BlurEffect", Lighting, { Name = "VisionaryMenuBlur", Size = BLUR })
	controller.SetPointerUnlocked(POINTER_REASON, true)
	ProximityPromptService.Enabled = false
	GuiService.TouchControlsEnabled = false -- The ones to move and jump.
	return self
end

function MenuShell:Destroy()
	local selected = GuiService.SelectedObject
	if selected and self:Owns(selected) then
		GuiService.SelectedObject = nil
	end
	for _, connection in ipairs(self.connections) do
		connection:Disconnect()
	end
	for _, gui in ipairs(self.guis) do
		gui:Destroy()
	end
	self.blur:Destroy()
	controller.SetPointerUnlocked(POINTER_REASON, false)
	ProximityPromptService.Enabled = true
	GuiService.TouchControlsEnabled = true
end

-------------------------------------------------------------------------------

function MenuShell:_showHelp()
	local message = self.message
	self.help.Text = message and message.text or self.helpText
	self.help.TextColor3 = not message and UiKit.TEXT_DIM or message.isGood and UiKit.TEXT or UiKit.WARNING
	self.help.TextTransparency = message and 0 or 0.35
	self.help.Font = message and Theme.FONT_TECH or Theme.FONT_BODY
	self.help.TextSize = message and 11 or 13
end

function MenuShell:SetHelp(text)
	self.helpText = text
	self:_showHelp()
end

function MenuShell:Say(text, isGood)
	local message = { text = text, isGood = isGood }
	self.message = message
	self:_showHelp()
	task.delay(MESSAGE_SECONDS, function()
		if self.message == message then
			self.message = nil
			self:_showHelp()
		end
	end)
end

function MenuShell:Owns(guiObject)
	for _, gui in ipairs(self.guis) do
		if guiObject:IsDescendantOf(gui) then
			return true
		end
	end
	return false
end

function MenuShell:SelectForGamepad(button)
	local selected = GuiService.SelectedObject
	if Inputs.IsGamepad() and not (selected and self:Owns(selected)) then
		GuiService.SelectedObject = button
	end
end

return MenuShell
