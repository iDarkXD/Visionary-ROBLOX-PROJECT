--[[
	OptionList (ModuleScript, client only)

	What the player can choose, each thing on or off: a list of buttons, the same in the start menu and
	in the menu of the world (see StartMenu and SettingsPage). To add one, add it to OPTIONS.

		local list = OptionList.New(parent)   -- It fills it up.
		list.first       -- What is selected first with a gamepad.
		list:Refresh()   -- When it is shown: they may have been changed somewhere else.
]]

local CameraController = require(script.Parent:WaitForChild("CameraController"))
local Graphics = require(script.Parent:WaitForChild("Graphics"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local OptionList = {}
OptionList.__index = OptionList

local OPTIONS = {
	{
		title = "Camera Drag",
		about = "The view falls a little behind when you turn fast.",
		isOn = CameraController.IsDragEnabled,
		set = CameraController.SetDragEnabled,
	},
	{
		title = "Low Graphics",
		about = "Uses basic surfaces, disables shadows and reduces distant detail.",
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
}

local BUTTON_HEIGHT, ABOUT_HEIGHT, GAP = 40, 32, 6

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

	item.Activated:Connect(function()
		if option.surface and Graphics.IsLow() then return end
		option.set(not option.isOn())
		self:Refresh()
	end)
	self.first = self.first or item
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

function OptionList.New(parent)
	local self = setmetatable({ rows = {}, frame = UiKit.scroller(parent, "Options") }, OptionList)
	self.frame.Size = UDim2.fromScale(1, 1)
	self.frame.AutomaticCanvasSize = Enum.AutomaticSize.Y
	create("UIListLayout", self.frame, { Padding = UDim.new(0, GAP), SortOrder = Enum.SortOrder.LayoutOrder })
	for index, option in ipairs(OPTIONS) do
		self:_addRow(index, option)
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
