--[[
	OptionList (ModuleScript, client only)

	What the player can choose, each thing on or off, or a number: a list of buttons, the same in the
	start menu and in the menu of the world (see StartMenu and SettingsPage). They are in sections,
	each a submenu of the settings page. To add one, add it to its section in SECTIONS. A number goes
	up with the button (back to the least after the most), and up and down with its - and + buttons.
	A choice among several (`text` and `next`) goes to the next one.

		OptionList.SECTIONS                    -- { { name, options }... }, in order
		local list = OptionList.New(parent, section?)  -- It fills it up: with that section only, or
		                                       -- with all of them, each under its name.
		list.first       -- What is selected first with a gamepad.
		list:Refresh()   -- When it is shown: they may have been changed somewhere else.
]]

local CameraController = require(script.Parent:WaitForChild("CameraController"))
local Graphics = require(script.Parent:WaitForChild("Graphics"))
local HudOptions = require(script.Parent:WaitForChild("HudOptions"))
local Reticle = require(script.Parent:WaitForChild("Reticle"))
local Sensitivity = require(script.Parent:WaitForChild("Sensitivity"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local OptionList = {}
OptionList.__index = OptionList

-- A number option of Sensitivity.
local function sensitivity(title, about, name)
	return {
		title = title,
		about = about,
		get = function()
			return Sensitivity.Get(name)
		end,
		set = function(value)
			Sensitivity.Set(name, value)
		end,
		least = Sensitivity.LEAST,
		most = Sensitivity.MOST,
		step = Sensitivity.STEP,
	}
end

-- An on/off option of HudOptions.
local function hudPart(title, about, name)
	return {
		title = title,
		about = about,
		isOn = function()
			return HudOptions.IsShown(name)
		end,
		set = function(shown)
			HudOptions.SetShown(name, shown)
		end,
	}
end

OptionList.SECTIONS = {
	{ name = "Controls", options = {
		sensitivity("Camera Sensitivity", "How fast the mouse turns the view.", Sensitivity.LOOK),
		sensitivity("Aim Sensitivity", "Times the one of the camera, while aiming down the sights.", Sensitivity.AIM),
	} },
	{ name = "Camera", options = {
		{
			title = "Camera Drag",
			about = "The view falls a little behind when you turn fast.",
			isOn = CameraController.IsDragEnabled,
			set = CameraController.SetDragEnabled,
		},
	} },
	{ name = "Sights", options = {
		{
			title = "Reticle",
			about = "The mark in red dots and scopes. Auto: each sight its own (dot, holographic ring, chevron, duplex, mil-dot).",
			text = Reticle.StyleName,
			next = Reticle.NextStyle,
		},
		{
			title = "Reticle Color",
			about = "Its colour: what lights up in the sight.",
			text = Reticle.ColorName,
			next = Reticle.NextColor,
		},
	} },
	{ name = "HUD", options = {
		hudPart("Minimap", "The map in the corner of the screen.", "Minimap"),
		hudPart("Compass", "The heading at the top of the screen.", "Compass"),
		hudPart("Key Hints", "The keys under the hotbar.", "KeyHints"),
	} },
	{ name = "Graphics", options = {
		{
			title = "Low Graphics",
			about = "For weaker devices: without shadows, and with less detail far away.",
			isOn = Graphics.IsLow,
			set = Graphics.SetLow,
		},
		{
			title = "Surface Detail",
			about = "Medium keeps architecture. High adds wood, metal and fabrics.",
			isOn = Graphics.HasFineDetail,
			set = Graphics.SetFineDetail,
			surface = true,
		},
	} },
}

local BUTTON_HEIGHT, ABOUT_HEIGHT, GAP = 40, 32, 6
local HEADER_HEIGHT = 26 -- The name of a section, with all of them.
local STEPPER, VALUE_WIDTH = 28, 52 -- The - and + buttons, and the room for the number.

function OptionList:_addRow(index, option)
	local row = create("Frame", self.frame, {
		LayoutOrder = index,
		Size = UDim2.new(1, -8, 0, BUTTON_HEIGHT + 4 + ABOUT_HEIGHT),
		BackgroundTransparency = 1,
	})
	local item = UiKit.button(row, option.title, nil, false)
	item.Position = UDim2.fromOffset(1, 1)
	item.Size = UDim2.new(1, -2, 0, BUTTON_HEIGHT)
	local value = label(item, "", 12, UiKit.FONT_TECH)
	value.Size = UDim2.new(1, -14, 1, 0)
	value.TextXAlignment = Enum.TextXAlignment.Right
	local about = label(row, option.about, 13, UiKit.FONT_BODY)
	about.Position = UDim2.fromOffset(6, BUTTON_HEIGHT + 4)
	about.Size = UDim2.new(1, -12, 0, ABOUT_HEIGHT)
	about.TextColor3 = UiKit.TEXT_DIM
	about.TextWrapped = true
	about.TextYAlignment = Enum.TextYAlignment.Top

	self.first = self.first or item
	if option.get then
		self:_addNumber(item, value, option)
		return
	elseif option.text then
		item.Activated:Connect(function()
			option.next()
			self:Refresh()
		end)
		table.insert(self.rows, function()
			value.Text = string.upper(option.text())
			value.TextColor3 = UiKit.GOLD
		end)
		return
	end
	item.Activated:Connect(function()
		if option.surface and Graphics.IsLow() then return end
		option.set(not option.isOn())
		self:Refresh()
	end)
	table.insert(self.rows, function()
		local isOn = option.isOn()
		if option.surface then
			value.Text = Graphics.IsLow() and "LOW" or isOn and "HIGH" or "MEDIUM"
			about.Text = Graphics.IsLow() and "Disable Low Graphics to choose Medium or High." or option.about
			value.TextColor3 = Graphics.IsLow() and UiKit.TEXT_DIM or UiKit.GOLD
			return
		end
		value.Text = isOn and "ON" or "OFF"
		value.TextColor3 = isOn and UiKit.GOLD or UiKit.TEXT_DIM
	end)
end

function OptionList:_addNumber(item, value, option)
	local function change(steps, wraps)
		local new = option.get() + steps * option.step
		if wraps and new > option.most + option.step / 2 then
			new = option.least
		end
		option.set(math.clamp(new, option.least, option.most))
		self:Refresh()
	end
	value.Size = UDim2.new(1, -14 - STEPPER - 6, 1, 0)
	for index, sign in ipairs({ "+", "-" }) do
		local button = UiKit.pill(item, sign, STEPPER, STEPPER)
		button.TextSize = 16
		button.Position = UDim2.new(1, -index * (STEPPER + 6) - (index == 2 and VALUE_WIDTH or 0), 0.5, -STEPPER / 2)
		button.Activated:Connect(function()
			change(sign == "+" and 1 or -1, false)
		end)
	end
	item.Activated:Connect(function()
		change(1, true)
	end)
	table.insert(self.rows, function()
		value.Text = ("%.1fx"):format(option.get())
		value.TextColor3 = UiKit.GOLD
	end)
end

function OptionList.New(parent, sectionName)
	local self = setmetatable({ rows = {}, frame = UiKit.scroller(parent, "Options") }, OptionList)
	self.frame.Size = UDim2.fromScale(1, 1)
	self.frame.AutomaticCanvasSize = Enum.AutomaticSize.Y
	create("UIListLayout", self.frame, { Padding = UDim.new(0, GAP), SortOrder = Enum.SortOrder.LayoutOrder })
	local index = 0
	for _, section in ipairs(OptionList.SECTIONS) do
		if not sectionName or section.name == sectionName then
			if not sectionName then
				index += 1
				local header = label(self.frame, string.upper(section.name), 13, UiKit.FONT_TECH)
				header.LayoutOrder = index
				header.Size = UDim2.new(1, -8, 0, HEADER_HEIGHT)
				header.TextColor3 = UiKit.GOLD
				header.TextYAlignment = Enum.TextYAlignment.Bottom
			end
			for _, option in ipairs(section.options) do
				index += 1
				self:_addRow(index, option)
			end
		end
	end
	self:Refresh()
	return self
end

function OptionList:Refresh()
	for _, show in ipairs(self.rows) do
		show()
	end
end

return OptionList
