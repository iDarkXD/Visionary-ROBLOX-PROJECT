local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Currencies = require(Shared:WaitForChild("Currencies"))
local SkillCatalog = require(Shared:WaitForChild("SkillCatalog"))
local UiKit = require(script.Parent.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label
local ROW_GAP, LIST_HEADING = 4, 26
local BACK, ARROW, PILL_HEIGHT = 112, 34, 30
local NAME_Y, ROLE_Y, LEAVE_Y = 40, 74, 116 -- Of the class, under the buttons.
local COIN = 20 -- Of the price of leaving it.
local View = { LEAVE = "Leave this class" }
------------------------------------------------------------------------------- Building it

function View.List(self)
	local m, size = self.measures, self.size
	local count = #SkillCatalog.CLASSES
	local height = LIST_HEADING + count * (m.row + ROW_GAP)
	self.list = create("Frame", self.frame, {
		Name = "Classes",
		Position = UDim2.fromOffset(size.X - m.list, math.max(0, (size.Y - height) / 2)),
		Size = UDim2.fromOffset(m.list, height),
		BackgroundTransparency = 1,
	})
	UiKit.heading(self.list, "Classes")
	self.rows = {}
	for index, branch in ipairs(SkillCatalog.CLASSES) do
		local row = create("TextButton", self.list, {
			Name = branch.name,
			Position = UDim2.fromOffset(0, LIST_HEADING + (index - 1) * (m.row + ROW_GAP)),
			Size = UDim2.fromOffset(m.list, m.row),
			BackgroundColor3 = UiKit.DARK,
			BackgroundTransparency = 0.4,
			BorderSizePixel = 0,
			AutoButtonColor = false,
			Text = "",
		})
		create("Frame", row, { Size = UDim2.new(0, 3, 1, 0), BackgroundColor3 = branch.color, BorderSizePixel = 0 })
		local name = label(row, string.upper(branch.name), 11, UiKit.FONT_TECH)
		name.Position = UDim2.fromOffset(16, 0)
		name.Size = UDim2.new(1, -20, 1, 0)
		local yours = label(row, "YOURS", 10, UiKit.FONT_TECH)
		yours.Name = "Yours"
		yours.Size = UDim2.new(1, -12, 1, 0)
		yours.TextXAlignment = Enum.TextXAlignment.Right
		yours.TextColor3 = branch.color
		yours.Visible = false
		self.rows[index] = row
		row.Activated:Connect(function()
			self:_goTo(index)
		end)
		local function enter()
			self:_hover(index)
		end
		local function leave()
			if self.hovered == index then
				self:_hover(nil)
			end
		end
		row.MouseEnter:Connect(enter)
		row.MouseLeave:Connect(leave)
		row.SelectionGained:Connect(enter)
		row.SelectionLost:Connect(leave)
	end
end

-- What there is near a branch: to go back, or to the next ones, what it is, and to leave it.
function View.Header(self)
	self.header = create("Frame", self.frame, { Name = "Header", Size = UDim2.fromOffset(0, 0), BackgroundTransparency = 1, Visible = false })
	local back = UiKit.pill(self.header, "‹  All classes", BACK, PILL_HEIGHT)
	back.Activated:Connect(function()
		self:_goTo(nil)
	end)
	self.back = back
	for number, text in ipairs({ "‹", "›" }) do
		local arrow = UiKit.pill(self.header, text, ARROW, PILL_HEIGHT)
		arrow.TextSize = 18
		arrow.Position = UDim2.fromOffset(BACK + 8 + (number - 1) * (ARROW + 6), 0)
		arrow.Activated:Connect(function()
			self:_goTo((self.near - 1 + (number == 1 and -1 or 1)) % #SkillCatalog.CLASSES + 1)
		end)
	end
	self.name = UiKit.title(self.header, "")
	self.name.Position = UDim2.fromOffset(0, NAME_Y)
	self.name.Size = UDim2.fromOffset(300, 32)
	self.role = label(self.header, "", 13, UiKit.FONT_BODY)
	self.role.Position = UDim2.fromOffset(0, ROLE_Y)
	self.role.Size = UDim2.fromOffset(190, 34)
	self.role.TextWrapped = true
	self.role.TextYAlignment = Enum.TextYAlignment.Top
	self.role.TextStrokeColor3 = UiKit.DARK
	self.role.TextStrokeTransparency = 0.5

	self.leave = UiKit.pill(self.header, View.LEAVE, BACK, PILL_HEIGHT)
	self.leave.Position = UDim2.fromOffset(0, LEAVE_Y)
	-- How the branch gets XP (see SkillCatalog.EARNS).
	self.earns = label(self.header, "", 11, UiKit.FONT_BODY)
	self.earns.Position = UDim2.fromOffset(0, LEAVE_Y + PILL_HEIGHT + 8)
	self.earns.Size = UDim2.fromOffset(240, 30)
	self.earns.TextWrapped = true
	self.earns.TextYAlignment = Enum.TextYAlignment.Top
	self.earns.TextColor3 = UiKit.TEXT_DIM
	self.earns.TextStrokeColor3 = UiKit.DARK
	self.earns.TextStrokeTransparency = 0.5
	local price = SkillCatalog.LEAVE_PRICE
	local currency = Currencies.BY_ID[price.currency]
	local coin = UiKit.coin(self.leave, currency, COIN)
	coin.AnchorPoint = Vector2.new(0, 0.5)
	coin.Position = UDim2.new(1, 10, 0.5, 0)
	local amount = label(self.leave, Currencies.Write(price.amount), 16, UiKit.FONT_DISPLAY)
	amount.Position = UDim2.new(1, 10 + COIN + 6, 0, 0)
	amount.Size = UDim2.new(0, 60, 1, 0)
	amount.TextColor3 = currency.color
	amount.TextStrokeColor3 = UiKit.DARK
	amount.TextStrokeTransparency = 0.5
	self.leave.Activated:Connect(function()
		if self:_isSure("Leave") then
			self.remote:FireServer("Leave")
		end
		self:_showDetails(self)
	end)
end

function View.Details(self)
	local width = self.measures.details
	local panel = create("Frame", self.frame, {
		Name = "Details",
		Position = UDim2.fromOffset(self.size.X - width, 0),
		Size = UDim2.fromOffset(width, self.size.Y),
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.12,
		BorderSizePixel = 0,
		Active = true, -- What is behind is not pressed.
		Visible = false,
	})
	local function text(size, font, y, lineHeight, color)
		local part = label(panel, "", size, font)
		part.Position = UDim2.fromOffset(16, y)
		part.Size = UDim2.new(1, -32, 0, lineHeight)
		part.TextColor3 = color
		return part
	end
	local details = {
		panel = panel,
		icon = text(34, UiKit.FONT_DISPLAY, 14, 42, UiKit.TEXT),
		name = text(20, UiKit.FONT_DISPLAY, 64, 22, UiKit.TEXT),
		branch = text(10, UiKit.FONT_TECH, 87, 14, UiKit.TEXT_DIM),
		description = text(14, UiKit.FONT_BODY, 110, 66, UiKit.TEXT_DIM),
		level = text(13, UiKit.FONT_BODY, 182, 16, UiKit.TEXT),
		cost = text(13, UiKit.FONT_BODY, 202, 16, UiKit.TEXT),
		after = text(13, UiKit.FONT_BODY, 222, 16, UiKit.TEXT_DIM),
	}
	details.description.TextWrapped = true
	details.description.TextYAlignment = Enum.TextYAlignment.Top

	local button, title = UiKit.button(panel, "Learn", nil, false)
	button.AnchorPoint = Vector2.new(0, 1)
	button.Position = UDim2.new(0, 16, 1, -16)
	button.Size = UDim2.new(1, -32, 0, 34)
	title.Position, title.Size = UDim2.new(), UDim2.fromScale(1, 1)
	title.TextXAlignment = Enum.TextXAlignment.Center
	details.button, details.title = button, title
	button.Activated:Connect(function()
		self:_learn()
	end)
	self.details = details
end

return View
