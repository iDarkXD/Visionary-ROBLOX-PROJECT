--[[
	ReportViewer (ModuleScript, client only)

	In the settings, for the team only (see ReportCatalog.ADMINS): the players reported most, and
	what was said about the one chosen, newest first; once dealt with, their reports can be cleared.
	It asks the server through the RemoteFunction "ReportAdmin" (see Reports).

		local viewer = ReportViewer.New(parent)  -- It fills it.
		viewer:Refresh()                          -- When it is shown: asks again.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ReportCatalog = require(Shared:WaitForChild("ReportCatalog"))
local Theme = require(Shared:WaitForChild("Theme"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local ReportViewer = {}
ReportViewer.__index = ReportViewer

local ROW, GAP = 30, 6
local LIST_WIDTH, SPACE = 250, 18
local CARD_HEIGHT = 74
local HEADING = 24

local reasonNames = {}
for _, reason in ipairs(ReportCatalog.REASONS) do
	reasonNames[reason.id] = reason.name
end

local function ask(action, userId)
	local ok, done, result = pcall(function()
		return ReplicatedStorage:WaitForChild("ReportAdmin"):InvokeServer(action, userId)
	end)
	if not ok then
		return false, "The server did not answer"
	end
	return done, result
end

local function light(button, isOn)
	button.BackgroundColor3 = isOn and Theme.AMBER or Theme.SLOT
	button.TextColor3 = isOn and Theme.CHARCOAL or Theme.BONE
end

local function clearList(scroller)
	for _, child in ipairs(scroller:GetChildren()) do
		if child:IsA("GuiObject") then
			child:Destroy()
		end
	end
end

function ReportViewer.New(parent)
	local self = setmetatable({ buttons = {} }, ReportViewer)

	-- Left: the most reported.
	local left = create("Frame", parent, { Name = "Top", Size = UDim2.new(0, LIST_WIDTH, 1, 0), BackgroundTransparency = 1 })
	local title = UiKit.heading(left, "Most reported")
	title.Position = UDim2.fromOffset(0, 0)
	self.refresh = UiKit.pill(left, "REFRESH", 0, ROW)
	self.refresh.Position = UDim2.fromOffset(0, HEADING + 2)
	self.refresh.Size = UDim2.new(1, 0, 0, ROW)
	self.refresh.Activated:Connect(function()
		self:Refresh()
	end)
	self.top = UiKit.scroller(left, "Players")
	self.top.Position = UDim2.fromOffset(0, HEADING + ROW + 12)
	self.top.Size = UDim2.new(1, 0, 1, -(HEADING + ROW + 40))
	self.status = label(left, "", 12, UiKit.FONT_BODY)
	self.status.Position = UDim2.new(0, 0, 1, -22)
	self.status.Size = UDim2.new(1, 0, 0, 20)
	self.status.TextWrapped = true

	-- Right: what was said about the one chosen.
	local right = create("Frame", parent, {
		Name = "Details",
		Position = UDim2.fromOffset(LIST_WIDTH + SPACE, 0),
		Size = UDim2.new(1, -(LIST_WIDTH + SPACE), 1, 0),
		BackgroundTransparency = 1,
	})
	self.title = UiKit.heading(right, "Choose a player")
	self.title.Position = UDim2.fromOffset(0, 0)
	self.clear = UiKit.pill(right, "CLEAR THEIR REPORTS", 0, ROW)
	self.clear.Position = UDim2.fromOffset(0, HEADING + 2)
	self.clear.Size = UDim2.new(0, 200, 0, ROW)
	self.clear.Visible = false
	self.clear.Activated:Connect(function()
		self:_clear()
	end)
	self.reports = UiKit.scroller(right, "Reports")
	self.reports.Position = UDim2.fromOffset(0, HEADING + ROW + 12)
	self.reports.Size = UDim2.new(1, 0, 1, -(HEADING + ROW + 12))
	return self
end

function ReportViewer:_say(text, isGood)
	self.status.Text = text
	self.status.TextColor3 = isGood and Theme.GREEN or Theme.AMBER
end

function ReportViewer:Refresh()
	if self.busy then
		return
	end
	self.busy = true
	self:_say("Reading...", true)
	local ok, rows = ask("Top")
	self.busy = false
	clearList(self.top)
	self.buttons = {}
	if not ok then
		self:_say(rows)
		return
	end
	self:_say(#rows == 0 and "Nobody has been reported" or ("%d players"):format(#rows), true)
	for index, row in ipairs(rows) do
		local button = UiKit.pill(self.top, ("%s  ·  %d"):format(row.name, row.count), 0, ROW)
		button.Position = UDim2.fromOffset(0, (index - 1) * (ROW + GAP))
		button.Size = UDim2.new(1, -6, 0, ROW)
		button.Font = Theme.FONT_BODY
		button.TextSize = 14
		button.Activated:Connect(function()
			self:_choose(row)
		end)
		self.buttons[row.userId] = button
	end
	self.top.CanvasSize = UDim2.fromOffset(0, #rows * (ROW + GAP))
	self:_light()
end

function ReportViewer:_light()
	for userId, button in pairs(self.buttons) do
		light(button, self.chosen ~= nil and userId == self.chosen.userId)
	end
end

function ReportViewer:_choose(row)
	self.chosen = row
	self:_light()
	self.title.Text = string.upper(("%s  (%d)"):format(row.name, row.userId))
	self.clear.Visible = true
	self.clear.Text = "CLEAR THEIR REPORTS"
	clearList(self.reports)
	local ok, list = ask("List", row.userId)
	if not ok then
		self:_say(list)
		return
	end
	for index, report in ipairs(list) do
		local card = create("Frame", self.reports, {
			Name = "Report" .. index,
			Position = UDim2.fromOffset(0, (index - 1) * (CARD_HEIGHT + GAP)),
			Size = UDim2.new(1, -6, 0, CARD_HEIGHT),
			BackgroundColor3 = Theme.SLOT,
			BackgroundTransparency = 0.15,
			BorderSizePixel = 0,
		})
		UiKit.outline(card, Theme.BORDER, 0.2, 1)
		create("UIPadding", card, { PaddingLeft = UDim.new(0, 8), PaddingRight = UDim.new(0, 8), PaddingTop = UDim.new(0, 6) })
		local when = type(report.at) == "number" and os.date("%Y-%m-%d %H:%M", report.at) or "?"
		local head = label(card, ("%s  ·  by %s  ·  %s"):format(reasonNames[report.reason] or tostring(report.reason),
			tostring(report.byName), when), 13, UiKit.FONT_BODY)
		head.Size = UDim2.new(1, 0, 0, 16)
		head.TextColor3 = Theme.AMBER
		local said = label(card, report.details ~= "" and report.details or "(nothing written)", 13, UiKit.FONT_BODY)
		said.Position = UDim2.fromOffset(0, 20)
		said.Size = UDim2.new(1, 0, 1, -26)
		said.TextWrapped = true
		said.TextYAlignment = Enum.TextYAlignment.Top
		said.TextColor3 = report.details ~= "" and Theme.BONE or Theme.MUTED
	end
	self.reports.CanvasSize = UDim2.fromOffset(0, #list * (CARD_HEIGHT + GAP))
	self:_say(("%d reports about them"):format(#list), true)
end

local CLEAR, SURE = "CLEAR THEIR REPORTS", "PRESS AGAIN TO CLEAR"
local SURE_SECONDS = 4

function ReportViewer:_clear()
	local row = self.chosen
	if not row then
		return
	elseif self.clear.Text ~= SURE then
		-- Once more, to be sure: it cannot be undone.
		self.clear.Text = SURE
		task.delay(SURE_SECONDS, function()
			self.clear.Text = CLEAR
		end)
		return
	end
	self.clear.Text = CLEAR
	local ok, text = ask("Clear", row.userId)
	self:_say(text, ok)
	if ok then
		self.chosen = nil
		self.title.Text = "CHOOSE A PLAYER"
		self.clear.Visible = false
		clearList(self.reports)
		self:Refresh()
	end
end

return ReportViewer
