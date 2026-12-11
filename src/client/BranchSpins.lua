--[[
	BranchSpins (ModuleScript, client only)

	The menu of the Branch Spins (see SpinCatalog and SpinPage): the reel, the chances of each prize, the
	latest ones, and the level of the branch of the player's class. It is the server that says what comes out
	(see Spins there); here, it is kept secret until the reel stops.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local SkillCatalog = require(Shared:WaitForChild("SkillCatalog"))
local SpinCatalog = require(Shared:WaitForChild("SpinCatalog"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local SpinReel = require(script.Parent:WaitForChild("SpinReel"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local BranchSpins = {}
BranchSpins.__index = BranchSpins

local KIND = SpinCatalog.BY_ID.Branch
local MEASURES = { card = Vector2.new(128, 136), margin = 14, gap = 16, side = 280, row = 22, branch = 68 }
local SMALL_MEASURES = { card = Vector2.new(104, 100), margin = 11, gap = 8, side = 240, row = 18, branch = 56 }
local HEADING = 26 -- From a heading to what goes under it.
local BUTTON = Vector2.new(230, 40)
local TREE = Vector2.new(110, 28) -- The button to the skills.
local SPARKS = 10 -- For each rarity.
local LATEST = 5 -- How many of the latest ones are shown.
local FILL_SECONDS = 1.2 -- What the bar takes to go to another place.
local ANSWER_SECONDS = 5 -- The most that the server is waited for.

local player = Players.LocalPlayer
local remote = ReplicatedStorage:WaitForChild("Spin")
local random = Random.new()

local latest = {} -- The prizes that have come out, the last one first.

local function writeXp(prize)
	return ("+%d XP"):format(prize.xp)
end

local function colorOf(prize)
	return ItemCatalog.RARITIES[prize.rarity].color
end

local function newItem(prize)
	return {
		icon = prize.icon,
		name = prize.name,
		note = writeXp(prize),
		color = colorOf(prize),
		sparks = SPARKS * ItemCatalog.RARITIES[prize.rarity].order,
	}
end

local function randomItem()
	return newItem(KIND.prizes[SpinCatalog.Roll(random, KIND)])
end

------------------------------------------------------------------------------- Building it

local function newText(parent, size, font, x, y, width, height, color)
	local text = label(parent, "", size, font)
	text.Position = UDim2.fromOffset(x, y)
	text.Size = UDim2.fromOffset(width, height)
	text.TextColor3 = color
	return text
end

function BranchSpins:_newBlock(name, x, y, title)
	local block = create("Frame", self.frame, {
		Name = name,
		Position = UDim2.fromOffset(x, y),
		Size = UDim2.fromOffset(self.measures.side, 0),
		BackgroundTransparency = 1,
	})
	UiKit.heading(block, title)
	return block
end

function BranchSpins:_buildChances(y)
	local m = self.measures
	local block = self:_newBlock("Chances", 0, y, "Chances")
	for index, prize in ipairs(KIND.prizes) do
		local rowY = HEADING + (index - 1) * m.row
		newText(block, 12, Enum.Font.GothamBold, 0, rowY, 110, m.row, colorOf(prize)).Text = prize.icon .. "  " .. prize.name
		newText(block, 12, Enum.Font.Gotham, 96, rowY, 70, m.row, UiKit.TEXT_DIM).Text = prize.rarity
		newText(block, 12, Enum.Font.GothamBold, 168, rowY, 56, m.row, UiKit.TEXT).Text = writeXp(prize)
		local chance = newText(block, 12, Enum.Font.GothamBold, 0, rowY, m.side, m.row, UiKit.TEXT)
		chance.TextXAlignment = Enum.TextXAlignment.Right
		chance.Text = prize.chance .. "%"
	end
end

function BranchSpins:_buildLatest(y)
	local m = self.measures
	self.latest = self:_newBlock("Latest", self.size.X - m.side, y, "Latest spins")
	self.latestRows = {}
	for index = 1, LATEST do
		local rowY = HEADING + (index - 1) * m.row
		local xp = newText(self.latest, 12, Enum.Font.GothamBold, 0, rowY, m.side, m.row, UiKit.TEXT_DIM)
		xp.TextXAlignment = Enum.TextXAlignment.Right
		self.latestRows[index] = {
			name = newText(self.latest, 12, Enum.Font.GothamMedium, 0, rowY, m.side - 80, m.row, UiKit.TEXT),
			xp = xp,
		}
	end
end

-- What has come out, and the button.
function BranchSpins:_buildMiddle(y)
	local width = self.size.X - 2 * (self.measures.side + 10)
	local x = (self.size.X - width) / 2
	local function centered(size, font, top, height, color)
		local text = newText(self.frame, size, font, x, top, width, height, color)
		text.TextXAlignment = Enum.TextXAlignment.Center
		return text
	end
	self.result = centered(18, Enum.Font.GothamBold, y, 24, UiKit.TEXT)
	local button, title = UiKit.button(self.frame, "Spin", nil, true)
	button.Position = UDim2.fromOffset((self.size.X - BUTTON.X) / 2, y + 32)
	button.Size = UDim2.fromOffset(BUTTON.X, BUTTON.Y)
	title.Position, title.Size = UDim2.new(), UDim2.fromScale(1, 1)
	title.TextXAlignment = Enum.TextXAlignment.Center
	title.TextSize = 15
	button.Activated:Connect(function()
		self:_press()
	end)
	self.first, self.buttonTitle = button, title
	self.note = centered(12, Enum.Font.Gotham, y + 32 + BUTTON.Y + 8, 16, UiKit.TEXT_DIM)
end

-- The level of the branch.
function BranchSpins:_buildBranch()
	local m = self.measures
	local block = create("Frame", self.frame, {
		Name = "Branch",
		Position = UDim2.fromOffset(0, self.size.Y - m.branch),
		Size = UDim2.fromOffset(self.size.X, m.branch),
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.35,
		BorderSizePixel = 0,
	})
	local PAD = 16
	local width = self.size.X - 2 * PAD
	local middle = (m.branch - 10) / 2
	local name = newText(block, 17, Enum.Font.GothamBold, PAD, 0, width, middle * 2, UiKit.TEXT)
	local info = newText(block, 13, Enum.Font.GothamBold, PAD, 0, width - TREE.X - 16, middle * 2, UiKit.TEXT_DIM)
	info.TextXAlignment = Enum.TextXAlignment.Right
	info.RichText = true
	local tree = UiKit.pill(block, "Skill tree  ›", TREE.X, TREE.Y)
	tree.Position = UDim2.fromOffset(PAD + width - TREE.X, middle - TREE.Y / 2)
	tree.Activated:Connect(function()
		self.goTo("Levels")
	end)
	local track, fill = UiKit.bar(block, UiKit.TEXT)
	track.Position = UDim2.new(0, 0, 1, -6)
	track.Size = UDim2.new(1, 0, 0, 6)
	self.branch = { frame = block, name = name, info = info, fill = fill }
end

function BranchSpins.New(parent, info)
	local m = info.isSmall and SMALL_MEASURES or MEASURES
	local self = setmetatable({
		frame = create("Frame", parent, { Name = "BranchSpins", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 }),
		size = info.size,
		goTo = info.goTo,
		measures = m,
	}, BranchSpins)
	local reelSize = Vector2.new(self.size.X, m.card.Y + 2 * m.margin)
	self.reel = SpinReel.New(self.frame, { size = reelSize, card = m.card })
	self.reel.frame.Position = UDim2.fromOffset(0, 8)
	self.reel:Fill(randomItem)
	local y = 8 + reelSize.Y + m.gap
	self:_buildChances(y)
	self:_buildLatest(y)
	self:_buildMiddle(y)
	self:_buildBranch()

	self.connections = {
		player.AttributeChanged:Connect(function()
			self:_update()
		end),
		remote.OnClientEvent:Connect(function(id, index)
			if id == KIND.id and self.waiting then
				self.waiting = nil
				self:_spin(index and KIND.prizes[index])
			end
		end),
	}
	self:_update()
	return self
end

function BranchSpins:Destroy()
	for _, connection in ipairs(self.connections) do
		connection:Disconnect()
	end
	self:_stopFilling()
	self.reel:Destroy()
	self.frame:Destroy()
end

------------------------------------------------------------------------------- The spins

function BranchSpins:_press()
	if self.reel.isSpinning then
		self.reel:Skip()
	elseif self.action then
		self.action()
	end
end

-- Asks the server for one.
function BranchSpins:_ask()
	local mark = {}
	self.waiting = mark
	self.result.Text = ""
	self:_update()
	remote:FireServer(KIND.id)
	task.delay(ANSWER_SECONDS, function()
		if self.waiting == mark then
			self.waiting = nil
			self:_update()
		end
	end)
end

function BranchSpins:_spin(prize)
	if not prize then
		self:_update()
		return
	end
	self.reel:Spin(newItem(prize), randomItem, function()
		table.insert(latest, 1, prize)
		latest[LATEST + 1] = nil
		self.result.Text = ("%s  %s %s  %s"):format(prize.icon, prize.rarity, prize.name, writeXp(prize))
		self.result.TextColor3 = colorOf(prize)
		self:_update()
	end)
	self:_update()
end

------------------------------------------------------------------------------- The level

function BranchSpins:_stopFilling()
	if self.filling then
		self.filling:Disconnect()
		self.filling = nil
	end
end

function BranchSpins:_showXp(class, xp)
	self.xp = xp
	local level, since, needed = SkillCatalog.ReadXp(xp)
	local branch = self.branch
	branch.name.Text = ("%s branch  ·  Level %d"):format(class.name, level)
	branch.fill.Size = UDim2.fromScale(since / needed, 1)
	self.progress = level == SkillCatalog.MAX_LEVEL and "Highest level" or ("%d / %d XP"):format(since, needed)
	branch.info.Text = self.progress .. self.pointsText
	if self.level and level > self.level then
		branch.frame.BackgroundColor3 = class.color
		TweenService:Create(branch.frame, TweenInfo.new(1.2), { BackgroundColor3 = UiKit.DARK }):Play()
	end
	self.level = level
end

-- Little by little.
function BranchSpins:_fillTo(class, goal)
	if self.goal == goal then
		return
	end
	self.goal = goal
	self:_stopFilling()
	local from, startedAt = self.xp, os.clock()
	self.filling = RunService.RenderStepped:Connect(function()
		local amount = math.min(1, (os.clock() - startedAt) / FILL_SECONDS)
		self:_showXp(class, math.round(from + (goal - from) * TweenService:GetValue(amount, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)))
		if amount == 1 then
			self:_stopFilling()
		end
	end)
end

------------------------------------------------------------------------------- Keeping it up to date

function BranchSpins:_updateBranch(state, class)
	local points = math.max(0, SkillCatalog.PointsLeft(state, class))
	self.pointsText = points > 0
		and ('     <font color="#F0C454">%s</font>'):format(points == 1 and "1 skill point" or points .. " skill points")
		or ""
	local xp = state.branchXp[class.name]
	if class ~= self.class then -- It has just been opened, or they have another class.
		self:_stopFilling()
		self.class, self.level, self.goal = class, nil, xp
		self.branch.name.TextColor3 = class.color
		self.branch.fill.BackgroundColor3 = class.color
		self:_showXp(class, xp)
	else
		self:_fillTo(class, xp)
		self.branch.info.Text = self.progress .. self.pointsText
	end
end

-- The button: what it says, what it does (nil if nothing), and what is under it.
function BranchSpins:_setButton(text, action, note)
	self.buttonTitle.Text = text
	self.action = action
	self.note.Text = note
	local isOn = action ~= nil or self.reel.isSpinning
	self.first.BackgroundColor3 = isOn and UiKit.TEXT or UiKit.DARK
	self.first.BackgroundTransparency = isOn and 0.05 or 0.3
	self.first.AutoButtonColor = isOn
	self.buttonTitle.TextColor3 = isOn and UiKit.DARK or UiKit.TEXT_DIM
end

function BranchSpins:_updateButton(state, class)
	if self.reel.isSpinning then
		self:_setButton("Skip", nil, "")
	elseif self.waiting then
		self:_setButton("...", nil, "")
	elseif not class then
		self:_setButton("Choose a class", function()
			self.goTo("Levels")
		end, "The first one is free, and its branch is yours to level up")
	elseif (SkillCatalog.LevelOf(state, class)) == SkillCatalog.MAX_LEVEL then
		self:_setButton("Highest level", nil, "There is nothing left to raise in this branch")
	elseif InventoryClient.CountAll(KIND.item) == 0 then
		self:_setButton("No spins left", nil, "You find them in crates, and zombies leave some")
	else
		self:_setButton("Spin", function()
			self:_ask()
		end, "It takes 1 Branch Spin")
	end
end

function BranchSpins:_update()
	local state = SkillCatalog.StateOf(player)
	local class = state.class and SkillCatalog.ClassOf(state.class)
	-- What has come out is not seen before the reel stops.
	local isSecret = self.waiting or self.reel.isSpinning
	self.branch.frame.Visible = class ~= nil
	if class and not (isSecret and class == self.class) then
		self:_updateBranch(state, class)
	elseif not class then
		self.class = nil
	end
	self:_updateButton(state, class)
	self.latest.Visible = #latest > 0
	for index, row in ipairs(self.latestRows) do
		local prize = latest[index]
		row.name.Text = prize and prize.icon .. "  " .. prize.name or ""
		row.name.TextColor3 = prize and colorOf(prize) or UiKit.TEXT
		row.xp.Text = prize and writeXp(prize) or ""
	end
end

function BranchSpins:Refresh()
	self:_update()
end

return BranchSpins
