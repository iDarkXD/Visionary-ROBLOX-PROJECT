--[[
	Achievements (ModuleScript, server only)

	Gives the achievements of AchievementCatalog as the stats of the players grow, and pays each
	one once. Which ones they have is saved with what they carry, in the record, as
	{ [id] = os.time() when it was reached }, and the client sees them in the attribute
	"Achievements". Those that old stats had already reached are given when the player comes in.

		Achievements.Start()
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local AchievementCatalog = require(Shared:WaitForChild("AchievementCatalog"))
local LevelCatalog = require(Shared:WaitForChild("LevelCatalog"))
local Levels = require(script.Parent.Levels)
local PlayerInventory = require(script.Parent.PlayerInventory)

local Achievements = {}

local NEWS_GAP = 2.5 -- Seconds between the news of several at once.

local loaded = {} -- [player] = true, once their record is
local newsAt = {} -- [player] = os.clock() when the last news can be shown

local function reachedOf(player)
	local record = PlayerInventory.GetRecord(player)
	if not record then
		return nil
	end
	if type(record.achievements) ~= "table" then
		record.achievements = {}
	end
	return record.achievements
end

local function show(player, reached)
	local ids = {}
	for _, achievement in ipairs(AchievementCatalog.LIST) do
		if reached[achievement.id] then
			table.insert(ids, achievement.id)
		end
	end
	player:SetAttribute(AchievementCatalog.ATTRIBUTE, table.concat(ids, ","))
end

-- Its news one after the other, not all at once.
local function tell(player, text)
	local now = os.clock()
	local at = math.max(now, newsAt[player] or 0)
	newsAt[player] = at + NEWS_GAP
	task.delay(at - now, function()
		if player.Parent == Players then
			PlayerInventory.Notify(player, text, true)
		end
	end)
end

local function reach(player, reached, achievement)
	reached[achievement.id] = os.time()
	show(player, reached)
	local paid = {}
	if achievement.virions > 0 and PlayerInventory.AddMoney(player, "Virions", achievement.virions, "Achievement: " .. achievement.name) then
		table.insert(paid, ("+%d Virions"):format(achievement.virions))
	end
	if achievement.xp > 0 then
		Levels.GiveXp(player, achievement.xp)
		table.insert(paid, ("+%d XP"):format(achievement.xp))
	end
	tell(player, ("Achievement: %s!   %s"):format(achievement.name, table.concat(paid, "  ")))
end

-- statId: only those of that stat ("Level" for the experience); nil for all.
local function check(player, statId)
	local reached = loaded[player] and reachedOf(player)
	if not reached then
		return
	end
	for _, achievement in ipairs(AchievementCatalog.LIST) do
		local isThat = statId == nil or (achievement.level and statId == "Level") or achievement.stat == statId
		if isThat and not reached[achievement.id] then
			local value, goal = AchievementCatalog.Progress(player, achievement)
			if value >= goal then
				reach(player, reached, achievement)
			end
		end
	end
end

local function onPlayerAdded(player)
	player.AttributeChanged:Connect(function(name)
		if name == "Xp" then
			check(player, "Level")
		elseif name:sub(1, #LevelCatalog.STAT) == LevelCatalog.STAT then
			check(player, name:sub(#LevelCatalog.STAT + 1))
		end
	end)
	PlayerInventory.WaitUntilLoaded(player)
	local reached = reachedOf(player)
	if reached then
		loaded[player] = true
		show(player, reached)
		task.defer(check, player) -- After Levels has put their stats in the attributes.
	end
end

function Achievements.Start()
	Players.PlayerAdded:Connect(onPlayerAdded)
	for _, player in ipairs(Players:GetPlayers()) do
		task.spawn(onPlayerAdded, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		loaded[player], newsAt[player] = nil, nil
	end)
end

return Achievements
