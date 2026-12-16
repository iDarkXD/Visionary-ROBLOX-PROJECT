--[[
	AchievementList (ModuleScript, client only)

	The achievements of AchievementCatalog, in cards: what each asks, how far the player is, what it
	pays, and whether they have it.

		local list = AchievementList.New(parent, size)  -- size: Vector2
		list.frame
		list:Update()
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local AchievementCatalog = require(Shared:WaitForChild("AchievementCatalog"))
local Currencies = require(Shared:WaitForChild("Currencies"))
local LevelCatalog = require(Shared:WaitForChild("LevelCatalog"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local AchievementList = {}
AchievementList.__index = AchievementList

local COLUMNS, GAP, HEIGHT, EDGE = 2, 8, 92, 14
local SUMMARY = 24 -- The line on top: how many they have.
local DONE_COLOR = UiKit.GOLD

local player = Players.LocalPlayer

local function rewardOf(achievement)
	local parts = {}
	if achievement.virions > 0 then
		table.insert(parts, ("+%s Virions"):format(Currencies.Write(achievement.virions)))
	end
	if achievement.xp > 0 then
		table.insert(parts, ("+%s XP"):format(Currencies.Write(achievement.xp)))
	end
	return table.concat(parts, "  ·  ")
end

local function writeGoal(achievement, value)
	if achievement.stat and LevelCatalog.IsTime(achievement.stat) then
		if achievement.goal < 3600 then
			return ("%d / %d min"):format(value // 60, achievement.goal // 60)
		end
		return ("%d / %d h"):format(value // 3600, achievement.goal // 3600)
	end
	return ("%s / %s"):format(Currencies.Write(value), Currencies.Write(achievement.goal))
end

function AchievementList.New(parent, size)
	local self = setmetatable({ cards = {} }, AchievementList)
	self.frame = UiKit.scroller(parent, "Achievements")
	self.frame.Size = UDim2.fromOffset(size.X, size.Y)
	self.summary = label(self.frame, "", 13, UiKit.FONT_TECH)
	self.summary.Size = UDim2.new(1, 0, 0, 18)
	self.summary.TextColor3 = UiKit.TEXT_DIM
	local width = (size.X - 6 + GAP) / COLUMNS - GAP
	for index, achievement in ipairs(AchievementCatalog.LIST) do
		local card = create("Frame", self.frame, {
			Name = achievement.id,
			Position = UDim2.fromOffset((index - 1) % COLUMNS * (width + GAP), SUMMARY + (index - 1) // COLUMNS * (HEIGHT + GAP)),
			Size = UDim2.fromOffset(width, HEIGHT),
			BackgroundColor3 = UiKit.DARK,
			BackgroundTransparency = 0.5,
			BorderSizePixel = 0,
		})
		local stroke = UiKit.outline(card, UiKit.LINE, 0.6, 1)
		local name = label(card, string.upper(achievement.name), 18, UiKit.FONT_DISPLAY)
		name.Position = UDim2.fromOffset(EDGE, 8)
		name.Size = UDim2.new(1, -2 * EDGE - 70, 0, 22)
		local done = label(card, "", 10, UiKit.FONT_TECH)
		done.Position = UDim2.new(1, -EDGE - 70, 0, 12)
		done.Size = UDim2.fromOffset(70, 14)
		done.TextXAlignment = Enum.TextXAlignment.Right
		done.TextColor3 = DONE_COLOR
		local description = label(card, achievement.description, 13, UiKit.FONT_BODY)
		description.Position = UDim2.fromOffset(EDGE, 31)
		description.Size = UDim2.new(1, -2 * EDGE, 0, 16)
		description.TextColor3 = UiKit.TEXT_DIM
		local track, fill = UiKit.bar(card, UiKit.GREEN)
		track.Position = UDim2.fromOffset(EDGE, 56)
		track.Size = UDim2.new(0.5, -EDGE, 0, 6)
		local progress = label(card, "", 12, UiKit.FONT_BODY)
		progress.Position = UDim2.new(0.5, 8, 0, 50)
		progress.Size = UDim2.new(0.5, -8 - EDGE, 0, 16)
		progress.TextXAlignment = Enum.TextXAlignment.Right
		local reward = label(card, rewardOf(achievement), 12, UiKit.FONT_BODY)
		reward.Position = UDim2.fromOffset(EDGE, 68)
		reward.Size = UDim2.new(1, -2 * EDGE, 0, 16)
		reward.TextColor3 = UiKit.GREEN
		table.insert(self.cards, { achievement = achievement, name = name, done = done, fill = fill, progress = progress, stroke = stroke, reward = reward })
	end
	self.frame.CanvasSize = UDim2.fromOffset(0, SUMMARY + math.ceil(#AchievementCatalog.LIST / COLUMNS) * (HEIGHT + GAP))
	self:Update()
	return self
end

function AchievementList:Update()
	local count = 0
	for _, card in ipairs(self.cards) do
		local achievement = card.achievement
		local has = AchievementCatalog.Has(player, achievement.id)
		local value, goal = AchievementCatalog.Progress(player, achievement)
		if has then
			count += 1
			value = goal
		end
		card.name.TextColor3 = has and DONE_COLOR or UiKit.TEXT
		card.done.Text = has and "✓ DONE" or ""
		card.stroke.Color = has and DONE_COLOR or UiKit.LINE
		card.fill.Size = UDim2.fromScale(value / goal, 1)
		card.fill.BackgroundColor3 = has and DONE_COLOR or UiKit.GREEN
		card.progress.Text = writeGoal(achievement, value)
		card.progress.TextColor3 = has and DONE_COLOR or UiKit.TEXT_DIM
		card.reward.TextTransparency = has and 0.5 or 0
	end
	self.summary.Text = ("%d OF %d ACHIEVEMENTS"):format(count, #self.cards)
end

return AchievementList
