--[[
	SettingsPage (ModuleScript, client only)

	The page of the InventoryMenu with the settings (see OptionList).
]]

local OptionList = require(script.Parent:WaitForChild("OptionList"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create = UiKit.create

local SettingsPage = {}
SettingsPage.__index = SettingsPage

SettingsPage.HELP = {}

local TITLE_HEIGHT = 42 -- There is none on small screens.
local WIDTH = 460
local SMALL_SCALE = 1.6 -- Bigger for the fingers, on small screens.

function SettingsPage.New(shell)
	local frame = create("Frame", shell.canvas, { Name = "Settings", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
	local top, scale = 0, shell.isSmall and SMALL_SCALE or 1
	if not shell.isSmall then
		UiKit.title(frame, "Settings")
		top = TITLE_HEIGHT
	end
	local body = create("Frame", frame, {
		Name = "Body",
		Position = UDim2.fromOffset(0, top),
		Size = UDim2.new(0, WIDTH, 1 / scale, -top),
		BackgroundTransparency = 1,
	})
	create("UIScale", body, { Scale = scale })
	return setmetatable({ frame = frame, list = OptionList.New(body) }, SettingsPage)
end

function SettingsPage:Refresh()
	self.list:Refresh()
end

function SettingsPage:GetFirst()
	return self.list.first
end

function SettingsPage:Destroy()
	self.frame:Destroy()
end

return SettingsPage
