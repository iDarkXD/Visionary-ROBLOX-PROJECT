--[[
	OptionList (ModuleScript, client only)

	What the player can choose, each thing on or off, or a number: a list of buttons, the same in the
	start menu and in the menu of the world (see StartMenu and SettingsPage). To add one, add it to
	OPTIONS. A number goes up with the button (back to the least after the most), and up and down
	with its - and + buttons.

		local list = OptionList.New(parent)   -- It fills it up.
		list.first       -- What is selected first with a gamepad.
		list:Refresh()   -- When it is shown: they may have been changed somewhere else.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CameraController = require(script.Parent:WaitForChild("CameraController"))
local Graphics = require(script.Parent:WaitForChild("Graphics"))
local Sensitivity = require(script.Parent:WaitForChild("Sensitivity"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local OptionList = {}
OptionList.__index = OptionList

local SWORD_ON_PACK = "SwordOnPack" -- See Sheaths, on the server.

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

local OPTIONS = {
	sensitivity("Camera Sensitivity", "How fast the mouse turns the view.", Sensitivity.LOOK),
	sensitivity("Aim Sensitivity", "Times the one of the camera, while aiming down the sights.", Sensitivity.AIM),
	{
		title = "Camera Drag",
		about = "The view falls a little behind when you turn fast.",
		isOn = CameraController.IsDragEnabled,
		set = CameraController.SetDragEnabled,
	},
	{
		title = "Low Graphics",
		about = "For weaker devices: without shadows, and with less detail far away.",
		isOn = Graphics.IsLow,
		set = Graphics.SetLow,
	},
	{
		title = "Sword on the Pack",
		about = "With a heavy pack on, swords go strapped to its side, and not on the hip.",
		isOn = function()
			return Players.LocalPlayer:GetAttribute(SWORD_ON_PACK) == true
		end,
		set = function(isOn)
			Players.LocalPlayer:SetAttribute(SWORD_ON_PACK, isOn)
			ReplicatedStorage.SaveSetting:FireServer(SWORD_ON_PACK, isOn)
		end,
	},
}

local BUTTON_HEIGHT, ABOUT_HEIGHT, GAP = 40, 32, 6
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
	end
	item.Activated:Connect(function()
		option.set(not option.isOn())
		self:Refresh()
	end)
	table.insert(self.rows, function()
		local isOn = option.isOn()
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
