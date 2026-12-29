--[[
	ReportPanel (ModuleScript, client only)

	In the settings (see SettingsPage): to report another player of the server to the team, for
	one of the reasons of ReportCatalog, with a few words if they want (see Reports, on the server).

		local panel = ReportPanel.New(parent)  -- It fills it.
		panel:Refresh()                         -- When it is shown: who is in the server.
		panel:Destroy()                         -- Before its parent is.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ReportCatalog = require(Shared:WaitForChild("ReportCatalog"))
local Theme = require(Shared:WaitForChild("Theme"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local ReportPanel = {}
ReportPanel.__index = ReportPanel

local ROW, GAP = 30, 6
local LIST_HEIGHT = 4 * (ROW + GAP)
local DETAILS_HEIGHT = 52
local NOBODY = "Nobody else is in this server"

local player = Players.LocalPlayer

local function light(button, isOn)
	button.BackgroundColor3 = isOn and Theme.AMBER or Theme.SLOT
	button.TextColor3 = isOn and Theme.CHARCOAL or Theme.BONE
end

function ReportPanel.New(parent)
	local self = setmetatable({ playerButtons = {}, reasonButtons = {} }, ReportPanel)
	self.frame = parent
	local y = 0
	local function heading(text)
		local title = UiKit.heading(parent, text)
		title.Position = UDim2.fromOffset(0, y)
		y += 24
	end

	heading("Report a player")
	local about = label(parent, "Only the team reads it. To report to Roblox, use the Roblox menu too.", 13, UiKit.FONT_BODY)
	about.Position = UDim2.fromOffset(0, y)
	about.Size = UDim2.new(1, 0, 0, 16)
	about.TextColor3 = Theme.MUTED
	y += 26

	self.players = UiKit.scroller(parent, "Players")
	self.players.Position = UDim2.fromOffset(0, y)
	self.players.Size = UDim2.new(1, 0, 0, LIST_HEIGHT)
	create("UIListLayout", self.players, { Padding = UDim.new(0, GAP), SortOrder = Enum.SortOrder.Name })
	self.nobody = label(self.players, NOBODY, 13, UiKit.FONT_BODY)
	self.nobody.Size = UDim2.new(1, 0, 0, ROW)
	self.nobody.TextColor3 = Theme.MUTED
	y += LIST_HEIGHT + 10

	heading("Reason")
	local reasons = create("Frame", parent, { Name = "Reasons", Position = UDim2.fromOffset(0, y), Size = UDim2.new(1, 0, 0, 3 * ROW + 2 * GAP), BackgroundTransparency = 1 })
	create("UIGridLayout", reasons, { CellSize = UDim2.new(0.5, -GAP / 2, 0, ROW), CellPadding = UDim2.fromOffset(GAP, GAP), SortOrder = Enum.SortOrder.LayoutOrder })
	for index, reason in ipairs(ReportCatalog.REASONS) do
		local button = UiKit.pill(reasons, string.upper(reason.name), 0, ROW)
		button.LayoutOrder = index
		button.TextSize = 10
		button.Activated:Connect(function()
			self.reason = reason.id
			self:_light()
		end)
		self.reasonButtons[reason.id] = button
	end
	y += 3 * ROW + 2 * GAP + 4

	self.details = create("TextBox", parent, {
		Name = "Details",
		Position = UDim2.fromOffset(0, y),
		Size = UDim2.new(1, 0, 0, DETAILS_HEIGHT),
		BackgroundColor3 = Theme.SLOT,
		BackgroundTransparency = 0.15,
		BorderSizePixel = 0,
		ClearTextOnFocus = false,
		MultiLine = true,
		TextWrapped = true,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextYAlignment = Enum.TextYAlignment.Top,
		Font = Theme.FONT_BODY,
		TextSize = 14,
		TextColor3 = Theme.BONE,
		PlaceholderText = ("What happened? (optional, %d characters at most)"):format(ReportCatalog.MAX_DETAILS),
		PlaceholderColor3 = Theme.MUTED,
		Text = "",
	})
	create("UIPadding", self.details, { PaddingLeft = UDim.new(0, 8), PaddingRight = UDim.new(0, 8), PaddingTop = UDim.new(0, 6) })
	UiKit.outline(self.details, Theme.BORDER, 0.1, 1)
	self.details:GetPropertyChangedSignal("Text"):Connect(function()
		if #self.details.Text > ReportCatalog.MAX_DETAILS then
			self.details.Text = self.details.Text:sub(1, ReportCatalog.MAX_DETAILS)
		end
	end)
	y += DETAILS_HEIGHT + 10

	self.send = UiKit.pill(parent, "SEND REPORT", 0, ROW + 4)
	self.send.Position = UDim2.fromOffset(0, y)
	self.send.Size = UDim2.new(1, 0, 0, ROW + 4)
	self.send.Activated:Connect(function()
		self:_send()
	end)
	y += ROW + 12
	self.status = label(parent, "", 13, UiKit.FONT_BODY)
	self.status.Position = UDim2.fromOffset(0, y)
	self.status.Size = UDim2.new(1, 0, 0, 18)

	self.connections = {
		Players.PlayerAdded:Connect(function()
			self:Refresh()
		end),
		Players.PlayerRemoving:Connect(function(other)
			if other.UserId == self.target then
				self.target = nil
			end
			task.defer(self.Refresh, self)
		end),
	}
	self:Refresh()
	return self
end

function ReportPanel:Destroy()
	for _, connection in ipairs(self.connections) do
		connection:Disconnect()
	end
end

function ReportPanel:_light()
	for userId, button in pairs(self.playerButtons) do
		light(button, userId == self.target)
	end
	for id, button in pairs(self.reasonButtons) do
		light(button, id == self.reason)
	end
	light(self.send, self.target ~= nil and self.reason ~= nil and not self.sending)
end

function ReportPanel:Refresh()
	for _, button in pairs(self.playerButtons) do
		button:Destroy()
	end
	self.playerButtons = {}
	local count = 0
	for _, other in ipairs(Players:GetPlayers()) do
		if other ~= player then
			count += 1
			local text = other.DisplayName == other.Name and other.Name or ("%s  (@%s)"):format(other.DisplayName, other.Name)
			local button = UiKit.pill(self.players, text, 0, ROW)
			button.Name = string.lower(other.DisplayName)
			button.Size = UDim2.new(1, -6, 0, ROW)
			button.Font = Theme.FONT_BODY
			button.TextSize = 14
			button.Activated:Connect(function()
				self.target = other.UserId
				self:_light()
			end)
			self.playerButtons[other.UserId] = button
		end
	end
	self.nobody.Visible = count == 0
	self.players.CanvasSize = UDim2.fromOffset(0, count * (ROW + GAP))
	self:_light()
end

function ReportPanel:_say(text, isGood)
	self.status.Text = text
	self.status.TextColor3 = isGood and Theme.GREEN or Theme.AMBER
end

function ReportPanel:_send()
	if self.sending then
		return
	elseif not (self.target and self.reason) then
		self:_say("Choose a player and a reason")
		return
	end
	self.sending = true
	self:_light()
	self:_say("Sending...", true)
	local ok, sent, text = pcall(function()
		return ReplicatedStorage:WaitForChild("Report"):InvokeServer(self.target, self.reason, self.details.Text)
	end)
	self.sending = false
	if ok and sent then
		self.details.Text = ""
		self.target, self.reason = nil, nil
	end
	self:_say(ok and text or "The report could not be sent. Try again later", ok and sent)
	self:_light()
end

return ReportPanel
