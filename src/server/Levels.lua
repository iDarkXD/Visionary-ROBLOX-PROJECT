--[[
	Levels (ModuleScript, server only)

	The experience of the players, and what is known of what they have done (see LevelCatalog). It is
	saved with what they carry, and it is in attributes of the player: "Xp", and one for each of
	the LevelCatalog.STATS.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local DayCycle = require(Shared:WaitForChild("DayCycle"))
local LevelCatalog = require(Shared:WaitForChild("LevelCatalog"))
local Perks = require(Shared:WaitForChild("Perks"))
local Combat = require(script.Parent.Combat)
local Crates = require(script.Parent.Crates)
local Drops = require(script.Parent.Drops)
local Missions = require(script.Parent.Missions)
local PlayerInventory = require(script.Parent.PlayerInventory)

local Levels = {}

local CLOCK_SECONDS = 10 -- How often the time they play is counted.
local NEWS_DELAY = 1.5 -- For the news of a new level not to be lost among those of what led to it.

-- { xp, stats = { [id] = number } } of the player, or nil if it is not loaded yet.
local function dataOf(player)
	local record = PlayerInventory.GetRecord(player)
	if not record then
		return nil
	end
	local data = type(record.levels) == "table" and record.levels or {}
	data.xp = tonumber(data.xp) or 0
	data.stats = type(data.stats) == "table" and data.stats or {}
	record.levels = data
	return data
end

local function addStat(player, id, amount)
	local data = dataOf(player)
	if data then
		data.stats[id] = (tonumber(data.stats[id]) or 0) + (amount or 1)
		player:SetAttribute(LevelCatalog.STAT .. id, data.stats[id])
	end
end

-- times: the usual amount, if it is not that.
local function addXp(player, rewardId, times)
	local data = dataOf(player)
	if not data then
		return
	end
	local before = LevelCatalog.Read(data.xp)
	data.xp += math.round(LevelCatalog.XpOf(rewardId) * (times or 1))
	player:SetAttribute("Xp", data.xp)
	local level = LevelCatalog.Read(data.xp)
	if level > before then
		task.delay(NEWS_DELAY, function()
			local points = LevelCatalog.TraitPoints(level) - LevelCatalog.TraitPoints(before)
			PlayerInventory.Notify(player, ("You are now level %d!   +%d trait points"):format(level, points), true)
		end)
	end
end

local function onKill(player, zombie, how)
	addStat(player, "Kills")
	local times = 1 + Perks.Share(player, "Instinct")
	addXp(player, "Kill", times)
	if how.isHead then
		addStat(player, "HeadKills")
		addXp(player, "HeadKill", times)
	end
	if how.isMelee then
		addStat(player, "MeleeKills")
	end
	if DayCycle.IsNight() then
		addStat(player, "NightKills")
	end
	if zombie:GetAttribute("Kind") == "Juggernaut" then
		for _, hunter in ipairs(how.hunters) do
			addStat(hunter, "Juggernauts")
			addXp(hunter, "Juggernaut", 1 + Perks.Share(hunter, "Instinct"))
		end
	end
end

local function onPlayerAdded(player)
	local function watchCharacter(character)
		local humanoid = character:WaitForChild("Humanoid", 10)
		if humanoid then
			humanoid.Died:Once(function()
				addStat(player, "Deaths")
			end)
		end
	end
	player.CharacterAdded:Connect(watchCharacter)
	if player.Character then
		task.spawn(watchCharacter, player.Character)
	end

	PlayerInventory.WaitUntilLoaded(player)
	local data = dataOf(player)
	if data then
		player:SetAttribute("Xp", data.xp)
		for _, stat in ipairs(LevelCatalog.STATS) do
			addStat(player, stat.id, 0)
		end
	end
end

function Levels.Start()
	Combat.OnKill(onKill)
	Crates.OnOpened(function(player)
		addStat(player, "Crates")
	end)
	Drops.OnSearched(function(player)
		addStat(player, "Bags")
	end)
	Missions.OnCompleted(function(player)
		addStat(player, "Missions")
		addXp(player, "Mission")
	end)
	Players.PlayerAdded:Connect(onPlayerAdded)
	for _, player in ipairs(Players:GetPlayers()) do
		task.spawn(onPlayerAdded, player)
	end
	task.spawn(function()
		while true do
			task.wait(CLOCK_SECONDS)
			for _, player in ipairs(Players:GetPlayers()) do
				if player.Character then -- Not in the start menu.
					addStat(player, "Seconds", CLOCK_SECONDS)
				end
			end
		end
	end)
end

return Levels
