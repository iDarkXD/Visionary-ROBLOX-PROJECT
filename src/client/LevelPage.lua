--[[
	LevelPage (ModuleScript, client only)

	The page of the InventoryMenu about the level of the player: how far they are from the next one
	and, in some tabs, the skills (see SkillTree), the traits of their character, which get better with each
	level (see TraitList), what they have done so far, and their achievements (see AchievementList).
	What they are is in LevelCatalog, and the numbers are attributes of the player (see Levels, on the
	server).

	The skills are drawn over a sky that takes the whole screen. As it is a lot to draw, they are not made
	until they are seen.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Currencies = require(Shared:WaitForChild("Currencies"))
local LevelCatalog = require(Shared:WaitForChild("LevelCatalog"))
local SkillCatalog = require(Shared:WaitForChild("SkillCatalog"))
local TraitCatalog = require(Shared:WaitForChild("TraitCatalog"))
local AchievementList = require(script.Parent:WaitForChild("AchievementList"))
local ProgressRing = require(script.Parent:WaitForChild("ProgressRing"))
local Screen = require(script.Parent:WaitForChild("Screen"))
local SkillTree = require(script.Parent:WaitForChild("SkillTree"))
local StarrySky = require(script.Parent:WaitForChild("StarrySky"))
local TraitList = require(script.Parent:WaitForChild("TraitList"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local LevelPage = {}
LevelPage.__index = LevelPage

LevelPage.HELP = {}

local XP_COLOR = UiKit.GREEN
local TITLE_HEIGHT = 42 -- There is none on small screens.
local MEASURES = { left = 270, gap = 36, ring = 132, cell = 78 }
local SMALL_MEASURES = { left = 196, gap = 20, ring = 104, cell = 66 }
local RING_TOP = 8 -- Its line is drawn around it.
local TAB, TAB_GAP, UNDER_TABS = Vector2.new(110, 30), 6, 14
local STAT_COLUMNS, CELL_GAP = 3, 8
local HEADING, LINE_HEIGHT = 26, 22
local SKILLS, TRAITS, STATS, ACHIEVEMENTS = "Skill Tree", "Traits", "Stats", "Achievements" -- The tabs.
local REWARDS_Y = 118 -- Under the name.

local player = Players.LocalPlayer

local function statOf(id)
	return player:GetAttribute(LevelCatalog.STAT .. id) or 0
end

local function writeTime(seconds)
	local minutes = seconds // 60
	if minutes < 60 then
		return ("%d min"):format(minutes)
	end
	return ("%d h %d min"):format(minutes // 60, minutes % 60)
end

-- What is shown of each of the STATS, and of what is worked out from them: { name, read(state) }.
local function listStats()
	local list = {}
	for _, stat in ipairs(LevelCatalog.STATS) do
		table.insert(list, {
			name = stat.name,
			read = function()
				local value = statOf(stat.id)
				return stat.time and writeTime(value) or Currencies.Write(value)
			end,
		})
	end
	table.insert(list, 7, {
		name = "Kills per death",
		read = function()
			return ("%.1f"):format(statOf("Kills") / math.max(1, statOf("Deaths")))
		end,
	})
	table.insert(list, 11, {
		name = "Virions earned",
		read = function(state)
			return Currencies.Write(state and state.wallet and state.wallet.earned.Virions or 0)
		end,
	})
	return list
end

------------------------------------------------------------------------------- Building it

-- On the left: the level, the experience, and how to get more.
function LevelPage:_buildLevel(top)
	local m = self.measures
	local ring = ProgressRing.New(self.info, m.ring, XP_COLOR)
	ring.frame.Position = UDim2.fromOffset((m.left - m.ring) / 2, top + RING_TOP)
	self.ring = ring
	local function centered(parent, size, font, y, height, color)
		local text = label(parent, "", size, font)
		text.Position = UDim2.fromOffset(0, y)
		text.Size = UDim2.new(1, 0, 0, height)
		text.TextXAlignment = Enum.TextXAlignment.Center
		text.TextColor3 = color
		return text
	end
	centered(ring.frame, 10, UiKit.FONT_TECH, m.ring / 2 - 36, 14, UiKit.TEXT_DIM).Text = "MILITARY EXP."
	self.level = centered(ring.frame, 46, UiKit.FONT_DISPLAY, m.ring / 2 - 22, 46, UiKit.TEXT)

	local y = top + RING_TOP + m.ring + 16
	local column = create("Frame", self.info, {
		Name = "Level",
		Position = UDim2.fromOffset(0, y),
		Size = UDim2.fromOffset(m.left, 0),
		BackgroundTransparency = 1,
	})
	centered(column, 18, UiKit.FONT_DISPLAY, 0, 20, UiKit.TEXT).Text = string.upper(player.DisplayName)
	self.traitPoints = centered(column, 14, UiKit.FONT_BODY, 38, 18, UiKit.GOLD)
	self.class = centered(column, 14, UiKit.FONT_BODY, 64, 18, UiKit.TEXT_DIM)
	self.xp = centered(column, 14, UiKit.FONT_BODY, 20, 18, UiKit.TEXT_DIM)
	self.points = centered(column, 14, UiKit.FONT_BODY, 82, 18, UiKit.CYAN)

	local heading = UiKit.heading(column, "How to earn XP")
	heading.Position = UDim2.fromOffset(0, REWARDS_Y)
	for index, reward in ipairs(LevelCatalog.REWARDS) do
		local lineY = REWARDS_Y + HEADING + (index - 1) * LINE_HEIGHT
		local name = label(column, reward.name, 13, UiKit.FONT_BODY)
		name.Position = UDim2.fromOffset(0, lineY)
		name.Size = UDim2.new(1, -40, 0, 16)
		name.TextColor3 = UiKit.TEXT_DIM
		local xp = label(column, "+" .. reward.xp, 14, UiKit.FONT_DISPLAY)
		xp.Position = UDim2.fromOffset(0, lineY)
		xp.Size = UDim2.new(1, 0, 0, 16)
		xp.TextXAlignment = Enum.TextXAlignment.Right
		xp.TextColor3 = XP_COLOR
	end
end

function LevelPage:_newStats(size)
	local frame = UiKit.scroller(self.frame, "Stats")
	frame.Size = UDim2.fromOffset(size.X, size.Y)
	local width = (size.X + CELL_GAP) / STAT_COLUMNS - CELL_GAP
	local height = self.measures.cell
	local stats = listStats()
	for index, stat in ipairs(stats) do
		local cell = create("Frame", frame, {
			Name = stat.name,
			Position = UDim2.fromOffset((index - 1) % STAT_COLUMNS * (width + CELL_GAP), (index - 1) // STAT_COLUMNS * (height + CELL_GAP)),
			Size = UDim2.fromOffset(width, height),
			BackgroundColor3 = UiKit.DARK,
			BackgroundTransparency = 0.5,
			BorderSizePixel = 0,
		})
		local name = label(cell, string.upper(stat.name), 10, UiKit.FONT_TECH)
		name.Position = UDim2.new(0, 16, 0.5, -24)
		name.Size = UDim2.new(1, -24, 0, 16)
		name.TextColor3 = UiKit.TEXT_DIM
		local value = label(cell, "", 26, UiKit.FONT_DISPLAY)
		value.Position = UDim2.new(0, 16, 0.5, -5)
		value.Size = UDim2.new(1, -24, 0, 28)
		table.insert(self.stats, { read = stat.read, label = value })
	end
	frame.CanvasSize = UDim2.fromOffset(0, math.ceil(#stats / STAT_COLUMNS) * (height + CELL_GAP))
	return frame
end

-- The skills and the sky behind them, if they are seen.
function LevelPage:_showSkills()
	local isSeen = self.frame.Visible and self.shown == SKILLS
	if isSeen and not self.tree then
		self.sky = StarrySky.New(self.shell.back)
		self.tree = SkillTree.New(self.sections[SKILLS].frame, {
			size = self.shell.size,
			isSmall = self.shell.isSmall,
			left = self.measures.left,
			onNear = function(isNear)
				self.info.Visible = not isNear
			end,
		})
		self:_update()
	end
	if self.tree then
		self.sky.Visible = isSeen
	end
end

function LevelPage:_show(name)
	self.shown = name
	for other, section in pairs(self.sections) do
		section.frame.Visible = other == name
		section.light(other == name)
	end
	self:_showSkills()
end

function LevelPage:_addSection(index, name, x, top, frame)
	local tab, light = Screen.Tab(self.info, name)
	tab.Position = UDim2.fromOffset(x + (index - 1) * (TAB.X + TAB_GAP), top)
	tab.Size = UDim2.fromOffset(TAB.X, TAB.Y)
	tab.Activated:Connect(function()
		self:_show(name)
	end)
	self.sections[name] = { frame = frame, light = light }
	self.first = self.first or tab
end

function LevelPage.New(shell)
	local self = setmetatable({
		frame = create("Frame", shell.canvas, { Name = "Levels", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 }),
		shell = shell,
		measures = shell.isSmall and SMALL_MEASURES or MEASURES,
		sections = {},
		stats = {},
	}, LevelPage)
	local skills = create("Frame", self.frame, { Name = SKILLS, Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
	-- All that is not seen while the skills of a branch are.
	self.info = create("Frame", self.frame, { Name = "Info", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
	local m, top = self.measures, 0
	if not shell.isSmall then
		UiKit.title(self.info, "Military Experience")
		top = TITLE_HEIGHT
	end
	self:_buildLevel(top)
	local x = m.left + m.gap
	local statsTop = top + TAB.Y + UNDER_TABS
	local stats = self:_newStats(Vector2.new(shell.size.X - x, shell.size.Y - statsTop))
	stats.Position = UDim2.fromOffset(x, statsTop)
	self:_addSection(1, SKILLS, x, top, skills)
	self.traits = TraitList.New(self.frame, Vector2.new(shell.size.X - x, shell.size.Y - top))
	self.traits.frame.Position = UDim2.fromOffset(x, top) -- Its header is beside the tabs.
	self:_addSection(2, TRAITS, x, top, self.traits.frame)
	self:_addSection(3, STATS, x, top, stats)
	self.achievements = AchievementList.New(self.frame, Vector2.new(shell.size.X - x, shell.size.Y - statsTop))
	self.achievements.frame.Position = UDim2.fromOffset(x, statsTop)
	self:_addSection(4, ACHIEVEMENTS, x, top, self.achievements.frame)
	for name, section in pairs(self.sections) do
		section.frame.Visible = name == SKILLS
		section.light(name == SKILLS)
	end
	self.shown = SKILLS -- They will be made when the page is seen.
	self.frame:GetPropertyChangedSignal("Visible"):Connect(function()
		self:_showSkills()
	end)
	self.connection = player.AttributeChanged:Connect(function()
		if self.frame.Visible then
			self:_update()
		end
	end)
	self:_update()
	return self
end

function LevelPage:Destroy()
	self.connection:Disconnect()
	if self.tree then
		self.tree:Destroy()
		self.sky:Destroy()
	end
	self.frame:Destroy()
end

------------------------------------------------------------------------------- Keeping it up to date

function LevelPage:_update()
	local level, xp, needed = LevelCatalog.Read(player:GetAttribute("Xp") or 0)
	local state = SkillCatalog.StateOf(player)
	local class = state.class and SkillCatalog.ClassOf(state.class)
	self.ring:Set(xp / needed)
	self.level.Text = tostring(level)
	self.xp.Text = level == LevelCatalog.MAX_LEVEL and "Highest level"
		or ("%s / %s XP"):format(Currencies.Write(xp), Currencies.Write(needed))
	local traitPoints = math.max(0, TraitCatalog.PointsLeft(player))
	self.traitPoints.Text = traitPoints == 1 and "1 trait point" or ("%d trait points"):format(traitPoints)
	self.traits:Update()
	if class then
		local points = SkillCatalog.PointsLeft(state, class)
		self.points.Text = points == 1 and "1 skill point" or ("%d skill points"):format(math.max(0, points))
		self.class.Text = ("%s  ·  Branch level %d"):format(class.name, (SkillCatalog.LevelOf(state, class)))
	else
		self.points.Text = "Choose your first class"
		self.class.Text = SkillCatalog.COMMONER
	end
	self.class.TextColor3 = class and class.color or UiKit.TEXT_DIM
	if self.tree then
		self.tree:SetState(state)
	end
	for _, stat in ipairs(self.stats) do
		stat.label.Text = stat.read(self.state)
	end
	self.achievements:Update()
end

function LevelPage:Refresh(state)
	self.state = state
	self:_update()
	self:_showSkills()
end

function LevelPage:GetFirst()
	return self.first
end

return LevelPage
