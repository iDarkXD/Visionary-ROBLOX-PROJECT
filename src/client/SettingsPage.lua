--[[
	SettingsPage (ModuleScript, client only)

	The page of the InventoryMenu with the settings: a menu down the left with its sections
	(Controls, Camera, Sights, HUD, Graphics: see OptionList) and the panel to report a player (see
	ReportPanel), and for the team the reports (see ReportViewer); and, beside it, the one chosen.
]]

local OptionList = require(script.Parent:WaitForChild("OptionList"))
local ReportPanel = require(script.Parent:WaitForChild("ReportPanel"))
local ReportViewer = require(script.Parent:WaitForChild("ReportViewer"))
local Screen = require(script.Parent:WaitForChild("Screen"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create = UiKit.create

local SettingsPage = {}
SettingsPage.__index = SettingsPage

SettingsPage.HELP = {}

local TITLE_HEIGHT = 42 -- There is none on small screens.
local WIDTH = 460 -- Of a section of options.
local MENU_WIDTH, MENU_ROW, MENU_GAP, MENU_SPACE = 150, 34, 6, 28 -- The menu, and from it to the section.
local SMALL_SCALE = 1.6 -- Bigger for the fingers, on small screens.
local REPORT_WIDTH = 380
local REPORT = "Report a Player"
local REPORTS, REPORTS_WIDTH = "Reports (Team)", 720
local ADMIN = "Admin" -- Attribute of the player, for the team (see ReportCatalog.ADMIN_ATTRIBUTE).

function SettingsPage:_show(name)
	self.shown = name
	for other, section in pairs(self.sections) do
		section.frame.Visible = other == name
		section.light(other == name)
	end
end

-- A section: its entry in the menu, and its frame, as wide as that and as high as the page.
function SettingsPage:_addSection(name, width)
	local index = #self.order + 1
	table.insert(self.order, name)
	local tab, light = Screen.Tab(self.menu, name)
	tab.LayoutOrder = index
	tab.Size = UDim2.new(1, 0, 0, MENU_ROW)
	tab.Activated:Connect(function()
		self:_show(name)
		if name == REPORTS and not self.viewerAsked then
			self.viewerAsked = true
			self.viewer:Refresh()
		end
	end)
	local frame = create("Frame", self.content, {
		Name = name,
		Size = UDim2.new(0, width, 1, 0),
		BackgroundTransparency = 1,
		Visible = false,
	})
	self.sections[name] = { frame = frame, light = light, tab = tab }
	return frame
end

function SettingsPage.New(shell)
	local frame = create("Frame", shell.canvas, { Name = "Settings", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
	local top, scale = 0, shell.isSmall and SMALL_SCALE or 1
	if not shell.isSmall then
		UiKit.title(frame, "Settings")
		top = TITLE_HEIGHT
	end
	-- Everything at its size, made bigger on small screens.
	local body = create("Frame", frame, {
		Name = "Body",
		Position = UDim2.fromOffset(0, top),
		Size = UDim2.new(1 / scale, 0, 1 / scale, -top / scale),
		BackgroundTransparency = 1,
	})
	create("UIScale", body, { Scale = scale })
	local self = setmetatable({ frame = frame, sections = {}, order = {}, lists = {} }, SettingsPage)
	self.menu = create("Frame", body, {
		Name = "Menu",
		Size = UDim2.new(0, MENU_WIDTH, 1, 0),
		BackgroundTransparency = 1,
	})
	create("UIListLayout", self.menu, { Padding = UDim.new(0, MENU_GAP), SortOrder = Enum.SortOrder.LayoutOrder })
	self.content = create("Frame", body, {
		Name = "Content",
		Position = UDim2.fromOffset(MENU_WIDTH + MENU_SPACE, 0),
		Size = UDim2.new(1, -(MENU_WIDTH + MENU_SPACE), 1, 0),
		BackgroundTransparency = 1,
	})
	for _, section in ipairs(OptionList.SECTIONS) do
		local holder = self:_addSection(section.name, WIDTH)
		table.insert(self.lists, OptionList.New(holder, section.name))
	end
	self.report = ReportPanel.New(self:_addSection(REPORT, REPORT_WIDTH))
	-- Only for the team: the server says who is in it.
	self.viewer = ReportViewer.New(self:_addSection(REPORTS, REPORTS_WIDTH))
	local player = game:GetService("Players").LocalPlayer
	local function showViewer()
		self.sections[REPORTS].tab.Visible = player:GetAttribute(ADMIN) == true
	end
	self.adminConnection = player:GetAttributeChangedSignal(ADMIN):Connect(showViewer)
	showViewer()
	self:_show(self.order[1])
	return self
end

function SettingsPage:Refresh()
	for _, list in ipairs(self.lists) do
		list:Refresh()
	end
	self.report:Refresh()
end

function SettingsPage:GetFirst()
	return self.sections[self.shown].tab
end

function SettingsPage:Destroy()
	self.adminConnection:Disconnect()
	self.report:Destroy()
	self.frame:Destroy()
end

return SettingsPage
