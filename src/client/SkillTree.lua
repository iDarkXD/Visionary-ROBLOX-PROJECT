--[[
	SkillTree (ModuleScript, client only)

	The classes and their skills (see SkillCatalog). At first the whole wheel is seen (see SkillWheel), with
	the list of the classes on the right. Choosing one goes near its branch: then its skills can be chosen
	too, and the details of the chosen one are on the right, with the button to learn it.

		local tree = SkillTree.New(parent, {
			size,              -- Vector2, in pixels.
			isSmall,
			left,              -- The pixels on the left that are taken, when the whole wheel is seen.
			onNear(isNear),    -- When it goes near a branch, or back.
		})
		tree.frame
		tree:SetState(state)   -- The one of the player: see SkillCatalog.
		tree:Destroy()
]]

local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Currencies = require(Shared:WaitForChild("Currencies"))
local SkillCatalog = require(Shared:WaitForChild("SkillCatalog"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local SkillWheel = require(script.Parent:WaitForChild("SkillWheel"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local SkillTree = {}
SkillTree.__index = SkillTree

local MEASURES = { details = 236, gap = 24, list = 176, row = 34 }
local SMALL_MEASURES = { details = 184, gap = 10, list = 144, row = 32 }
local ROW_GAP, LIST_HEADING = 4, 26
local WHOLE_MARGIN = 12 -- On the map, around the wheel.
local BACK, ARROW, PILL_HEIGHT = 112, 34, 30
local NAME_Y, ROLE_Y, LEAVE_Y = 40, 74, 116 -- Of the class, under the buttons.
local COIN = 20 -- Of the price of leaving it.
local SURE_SECONDS = 3
local MET = Color3.fromRGB(150, 226, 60)
local LEAVE, SURE = "Leave this class", "Press again"

------------------------------------------------------------------------------- Building it

function SkillTree:_buildList()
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
		local name = label(row, branch.name, 13, Enum.Font.GothamBold)
		name.Position = UDim2.fromOffset(16, 0)
		name.Size = UDim2.new(1, -20, 1, 0)
		local yours = label(row, "Yours", 11, Enum.Font.GothamBold)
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
function SkillTree:_buildHeader()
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
	self.role = label(self.header, "", 12, Enum.Font.GothamMedium)
	self.role.Position = UDim2.fromOffset(0, ROLE_Y)
	self.role.Size = UDim2.fromOffset(190, 34)
	self.role.TextWrapped = true
	self.role.TextYAlignment = Enum.TextYAlignment.Top
	self.role.TextStrokeColor3 = UiKit.DARK
	self.role.TextStrokeTransparency = 0.5

	self.leave = UiKit.pill(self.header, LEAVE, BACK, PILL_HEIGHT)
	self.leave.Position = UDim2.fromOffset(0, LEAVE_Y)
	local price = SkillCatalog.LEAVE_PRICE
	local currency = Currencies.BY_ID[price.currency]
	local coin = UiKit.coin(self.leave, currency, COIN)
	coin.AnchorPoint = Vector2.new(0, 0.5)
	coin.Position = UDim2.new(1, 10, 0.5, 0)
	local amount = label(self.leave, Currencies.Write(price.amount), 14, Enum.Font.GothamBold)
	amount.Position = UDim2.new(1, 10 + COIN + 6, 0, 0)
	amount.Size = UDim2.new(0, 60, 1, 0)
	amount.TextColor3 = currency.color
	amount.TextStrokeColor3 = UiKit.DARK
	amount.TextStrokeTransparency = 0.5
	self.leave.Activated:Connect(function()
		if self:_isSure("Leave") then
			self.remote:FireServer("Leave")
		end
		self:_showDetails()
	end)
end

function SkillTree:_buildDetails()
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
		icon = text(34, Enum.Font.GothamBold, 14, 42, UiKit.TEXT),
		name = text(18, Enum.Font.GothamBold, 64, 22, UiKit.TEXT),
		branch = text(11, Enum.Font.GothamBold, 87, 14, UiKit.TEXT_DIM),
		description = text(13, Enum.Font.Gotham, 110, 66, UiKit.TEXT_DIM),
		level = text(12, Enum.Font.GothamBold, 182, 16, UiKit.TEXT),
		cost = text(12, Enum.Font.GothamBold, 202, 16, UiKit.TEXT),
		after = text(12, Enum.Font.GothamBold, 222, 16, UiKit.TEXT_DIM),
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

-- Where the wheel goes: seen whole, between what is taken and the list; and near a branch, so that all
-- of it is between the left edge and the details.
function SkillTree:_findViews()
	local m, size = self.measures, self.size
	local whole = {
		center = Vector2.new((self.left + size.X - m.list) / 2, size.Y / 2),
		scale = size.Y / 2 / (SkillWheel.RADIUS + WHOLE_MARGIN),
	}
	local room = size.X - m.details - m.gap
	local from, to = SkillWheel.BRANCH.Min, SkillWheel.BRANCH.Max
	local scale = math.min(room / (to - from), size.Y / SkillWheel.BRANCH_WIDTH)
	local near = { center = Vector2.new(room / 2 - (from + to) / 2 * scale, size.Y / 2), scale = scale }
	return whole, near
end

function SkillTree.New(parent, info)
	local self = setmetatable({
		frame = create("Frame", parent, {
			Name = "SkillTree",
			Size = UDim2.fromOffset(info.size.X, info.size.Y),
			BackgroundTransparency = 1,
		}),
		size = info.size,
		left = info.left,
		onNear = info.onNear,
		measures = info.isSmall and SMALL_MEASURES or MEASURES,
		remote = ReplicatedStorage:WaitForChild("Skills"),
		state = { learned = {}, branchXp = {} },
	}, SkillTree)
	local whole, near = self:_findViews()
	self.wheel = SkillWheel.New(self.frame, {
		whole = whole,
		near = near,
		onBranch = function(index)
			self:_goTo(index)
		end,
		onHover = function(index)
			self:_hover(index)
		end,
		onNode = function(node)
			self:_choose(node)
		end,
		onOutside = function()
			self:_goTo(nil)
		end,
	})
	self:_buildList()
	self:_buildHeader()
	self:_buildDetails()
	return self
end

function SkillTree:Destroy()
	self.wheel:Destroy()
	self.frame:Destroy()
end

------------------------------------------------------------------------------- Going around it

function SkillTree:_hover(index)
	self.hovered = index
	for other, row in ipairs(self.rows) do
		row.BackgroundTransparency = other == index and 0.05 or 0.4
	end
	self.wheel:Highlight(index)
end

-- To a branch, or back to the whole of it.
function SkillTree:_goTo(index)
	local previous = self.near
	self.near = index
	self:_hover(nil)
	self.wheel:LookAt(index)
	self.list.Visible = index == nil
	self.header.Visible = index ~= nil
	self.details.panel.Visible = index ~= nil
	self.onNear(index ~= nil)

	local toSelect = index == nil and previous and self.rows[previous]
	if index then
		local branch = SkillCatalog.CLASSES[index]
		self.name.Text = branch.name
		self.name.TextColor3 = branch.color
		self.role.Text = branch.role
		for _, node in ipairs(self.wheel.nodes) do
			if node.branch == index then
				self:_choose(node) -- The first one.
				toSelect = node.button
				break
			end
		end
	end
	if toSelect and Inputs.IsGamepad() then
		GuiService.SelectedObject = toSelect
	end
end

function SkillTree:_choose(node)
	if node ~= self.selected then
		self.sureOf = nil
	end
	self.selected = node
	self.wheel:Select(node)
	self:_showDetails()
end

-- Some things have to be pressed twice, not to do them by mistake. Returns whether it is the second time.
function SkillTree:_isSure(what)
	local mark = {}
	self.sureMark = mark
	if self.sureOf == what then
		self.sureOf = nil
		return true
	end
	self.sureOf = what
	task.delay(SURE_SECONDS, function()
		if self.sureMark == mark and self.sureOf and self.frame.Parent then
			self.sureOf = nil
			self:_showDetails()
		end
	end)
	return false
end

function SkillTree:_learn()
	local node = self.selected
	local class = SkillCatalog.CLASSES[node.branch]
	if SkillCatalog.Problem(self.state, class, node.skill) then
		return
	end
	-- The first skill decides the class.
	if self.state.class or self:_isSure("Learn") then
		self.remote:FireServer("Learn", class.name, node.skill.place)
	end
	self:_showDetails()
end

function SkillTree:_showDetails()
	if not self.selected then
		return
	end
	local state = self.state
	local details, skill, class = self.details, self.selected.skill, SkillCatalog.CLASSES[self.selected.branch]
	details.icon.Text = skill.icon
	details.name.Text = skill.name
	local level = SkillCatalog.LevelOf(state, class)
	details.branch.Text = ("%s  ·  Branch level %d"):format(class.name, level)
	details.branch.TextColor3 = class.color
	details.description.Text = skill.description
	details.level.Text = "Requires branch level " .. skill.level
	details.level.TextColor3 = level >= skill.level and MET or UiKit.WARNING
	local isLearned = state.class == class.name and state.learned[skill.place] == true
	details.cost.Text = isLearned and "" or ("Costs %d of your %d points"):format(skill.cost, math.max(0, SkillCatalog.PointsLeft(state, class)))
	local needs = #skill.needs
	details.after.Text = needs == 0 and "" or needs == 1 and "After " .. skill.needs[1].name or "After all the others"

	local problem = SkillCatalog.Problem(state, class, skill)
	details.title.Text = problem
		or self.sureOf == "Learn" and SURE
		or not state.class and "Become a " .. class.name
		or "Learn"
	details.title.TextColor3 = problem and UiKit.TEXT_DIM or UiKit.DARK
	details.title.TextSize = problem and 12 or 14
	details.button.BackgroundColor3 = problem and UiKit.DARK or UiKit.TEXT
	details.button.BackgroundTransparency = problem and 0.3 or 0.05
	details.button.AutoButtonColor = problem == nil
	details.button.Selectable = problem == nil

	self.leave.Visible = state.class == class.name
	self.leave.Text = self.sureOf == "Leave" and SURE or LEAVE
end

function SkillTree:SetState(state)
	self.state = state
	self.wheel:SetState(state)
	for index, row in ipairs(self.rows) do
		row.Yours.Visible = SkillCatalog.CLASSES[index].name == state.class
	end
	self:_showDetails()
end

return SkillTree
