--[[
	SkillTree (ModuleScript, client only)

	The skills that there are (see LevelCatalog): a small tree for each branch and, on the right, the
	details of the one that is selected.

		local tree = SkillTree.New(parent, size, isSmall)  -- size: Vector2, in pixels.
		tree.frame              -- Place it.
		tree:SetLevel(level)    -- The one of the player.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local LevelCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("LevelCatalog"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local SkillTree = {}
SkillTree.__index = SkillTree

local MEASURES = { node = 60, row = 124, details = 236, gap = 24, text = 11 }
local SMALL_MEASURES = { node = 58, row = 120, details = 184, gap = 12, text = 13 }
local NODES_Y = 32 -- Under the name of the branch.
local NAME_HEIGHT = 18 -- Of each skill, under it.
local SPREAD = 0.25 -- Of the width of the branch, that the two in the middle are away from its centre.
local LINE = 2
-- Where each of the four goes: to the sides, and its row.
local PLACES = { { 0, 0 }, { -1, 1 }, { 1, 1 }, { 0, 2 } }
local MET, SOON = Color3.fromRGB(150, 226, 60), "Coming soon"

local function line(parent, x, y, width, height)
	create("Frame", parent, {
		Position = UDim2.fromOffset(x, y),
		Size = UDim2.fromOffset(width, height),
		BackgroundColor3 = UiKit.LINE,
		BackgroundTransparency = 0.5,
		BorderSizePixel = 0,
	})
end

function SkillTree:_newNode(branch, skill, x, y)
	local size = self.measures.node
	local button = create("TextButton", self.frame, {
		Name = skill.name,
		Position = UDim2.fromOffset(x - size / 2, y),
		Size = UDim2.fromOffset(size, size),
		BackgroundColor3 = UiKit.DARK,
		AutoButtonColor = false,
		Text = skill.icon,
		TextSize = size * 0.42,
		TextColor3 = UiKit.TEXT,
	})
	UiKit.round(button, 6)
	local node = { branch = branch, skill = skill, button = button, stroke = UiKit.outline(button, UiKit.LINE, 0) }
	node.name = label(self.frame, skill.name, self.measures.text, Enum.Font.GothamBold)
	node.name.Position = UDim2.fromOffset(x - 50, y + size + 3)
	node.name.Size = UDim2.fromOffset(100, 14)
	node.name.TextXAlignment = Enum.TextXAlignment.Center
	node.level = label(button, "LV " .. skill.level, self.measures.text - 2, Enum.Font.GothamBold)
	node.level.Position = UDim2.fromOffset(0, 3)
	node.level.Size = UDim2.new(1, -5, 0, 10)
	node.level.TextXAlignment = Enum.TextXAlignment.Right

	local function choose()
		self.selected = node
		self:_update()
	end
	button.Activated:Connect(choose)
	button.SelectionGained:Connect(choose)
	button.MouseEnter:Connect(function()
		self.hovered = node
		self:_update()
	end)
	button.MouseLeave:Connect(function()
		if self.hovered == node then
			self.hovered = nil
			self:_update()
		end
	end)
	table.insert(self.nodes, node)
end

function SkillTree:_newBranch(branch, x, width)
	local m = self.measures
	local name = UiKit.heading(self.frame, branch.name)
	name.Position = UDim2.fromOffset(x, 0)
	name.Size = UDim2.fromOffset(width, 20)
	name.TextXAlignment = Enum.TextXAlignment.Center
	name.TextColor3 = branch.color

	local center, spread = x + width / 2, width * SPREAD
	for index, skill in ipairs(branch.skills) do
		local place = PLACES[index]
		self:_newNode(branch, skill, center + place[1] * spread, NODES_Y + place[2] * m.row)
	end
	-- From each row to the next: the two in the middle hang from a line across.
	for row = 0, 1 do
		local top, bottom = NODES_Y + row * m.row + m.node + NAME_HEIGHT, NODES_Y + (row + 1) * m.row
		local middle = math.round((top + bottom) / 2)
		local sides = { -spread, spread }
		line(self.frame, center - spread, middle, 2 * spread + LINE, LINE)
		for _, offset in ipairs(row == 0 and { 0 } or sides) do
			line(self.frame, center + offset, top, LINE, middle - top)
		end
		for _, offset in ipairs(row == 0 and sides or { 0 }) do
			line(self.frame, center + offset, middle, LINE, bottom - middle)
		end
	end
end

function SkillTree:_buildDetails(x, width, height)
	local panel = create("Frame", self.frame, {
		Name = "Details",
		Position = UDim2.fromOffset(x, 0),
		Size = UDim2.fromOffset(width, height),
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.5,
		BorderSizePixel = 0,
	})
	local function text(size, font, y, lineHeight, color)
		local part = label(panel, "", size, font)
		part.Position = UDim2.fromOffset(16, y)
		part.Size = UDim2.new(1, -32, 0, lineHeight)
		part.TextColor3 = color
		return part
	end
	local details = {
		icon = text(34, Enum.Font.GothamBold, 14, 42, UiKit.TEXT),
		name = text(18, Enum.Font.GothamBold, 64, 22, UiKit.TEXT),
		branch = text(11, Enum.Font.GothamBold, 87, 14, UiKit.TEXT_DIM),
		description = text(13, Enum.Font.Gotham, 110, 66, UiKit.TEXT_DIM),
		level = text(12, Enum.Font.GothamBold, 182, 16, UiKit.TEXT),
		cost = text(12, Enum.Font.GothamBold, 202, 16, UiKit.TEXT),
	}
	details.description.TextWrapped = true
	details.description.TextYAlignment = Enum.TextYAlignment.Top
	-- They cannot be learnt yet.
	local button, title = UiKit.button(panel, SOON, nil, false)
	button.AnchorPoint = Vector2.new(0, 1)
	button.Position = UDim2.new(0, 16, 1, -16)
	button.Size = UDim2.new(1, -32, 0, 34)
	button.Selectable = false
	button.AutoButtonColor = false
	title.Position, title.Size = UDim2.new(), UDim2.fromScale(1, 1)
	title.TextXAlignment = Enum.TextXAlignment.Center
	title.TextColor3 = UiKit.TEXT_DIM
	self.details = details
end

function SkillTree:_update()
	for _, node in ipairs(self.nodes) do
		local isReached = self.level >= node.skill.level
		local isLit = node == self.selected or node == self.hovered
		node.button.BackgroundTransparency = isLit and 0.1 or 0.4
		node.button.TextTransparency = isReached and 0 or 0.55
		node.stroke.Color = node == self.selected and UiKit.TEXT or isReached and node.branch.color or UiKit.LINE
		node.stroke.Transparency = (isReached or isLit) and 0 or 0.5
		node.stroke.Thickness = node == self.selected and 2 or 1
		node.name.TextColor3 = isReached and UiKit.TEXT or UiKit.TEXT_DIM
		node.level.TextColor3 = isReached and node.branch.color or UiKit.TEXT_DIM
	end

	local details, skill, branch = self.details, self.selected.skill, self.selected.branch
	details.icon.Text = skill.icon
	details.name.Text = skill.name
	details.branch.Text = branch.name
	details.branch.TextColor3 = branch.color
	details.description.Text = skill.description
	details.level.Text = "Requires level " .. skill.level
	details.level.TextColor3 = self.level >= skill.level and MET or UiKit.WARNING
	details.cost.Text = skill.cost == 1 and "Costs 1 skill point" or ("Costs %d skill points"):format(skill.cost)
end

function SkillTree:SetLevel(level)
	self.level = level
	self:_update()
end

function SkillTree.New(parent, size, isSmall)
	local self = setmetatable({
		frame = create("Frame", parent, {
			Name = "SkillTree",
			Size = UDim2.fromOffset(size.X, size.Y),
			BackgroundTransparency = 1,
		}),
		measures = isSmall and SMALL_MEASURES or MEASURES,
		nodes = {},
		level = 1,
	}, SkillTree)
	local m = self.measures
	local width = (size.X - m.details - m.gap) / #LevelCatalog.BRANCHES
	for index, branch in ipairs(LevelCatalog.BRANCHES) do
		self:_newBranch(branch, (index - 1) * width, width)
	end
	self:_buildDetails(size.X - m.details, m.details, size.Y)
	self.selected = self.nodes[1]
	self:_update()
	return self
end

return SkillTree
