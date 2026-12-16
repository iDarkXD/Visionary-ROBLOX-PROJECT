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

local SkillCatalog = require(Shared:WaitForChild("SkillCatalog"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local SkillWheel = require(script.Parent:WaitForChild("SkillWheel"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local View = require(script.Parent:WaitForChild("Progression"):WaitForChild("SkillTreeView"))

local SkillTree = {}
SkillTree.__index = SkillTree

local MEASURES = { details = 236, gap = 24, list = 176, row = 34 }
local SMALL_MEASURES = { details = 184, gap = 10, list = 144, row = 32 }

local WHOLE_MARGIN = 12 -- On the map, around the wheel.

local SURE_SECONDS = 3
local MET = Color3.fromRGB(150, 226, 60)
local SURE = "Press again"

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
		frame = UiKit.create("Frame", parent, {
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
	View.List(self)
	View.Header(self)
	View.Details(self)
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
		self.earns.Text = SkillCatalog.EARNS[branch.name] or ""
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
	details.cost.Text = isLearned and "" or skill.cost == 0 and "Free"
		or ("Costs %d of your %d points"):format(skill.cost, math.max(0, SkillCatalog.PointsLeft(state, class)))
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
	self.leave.Text = self.sureOf == "Leave" and SURE or View.LEAVE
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
