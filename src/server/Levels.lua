--[[
	Levels (ModuleScript, server only)

	The experience of the players, and what is known of what they have done (see LevelCatalog). It is
	saved with what they carry, and it is in attributes of the player: "Xp", and one for each of
	the LevelCatalog.STATS.

		Levels.GiveXp(player, amount)  -- Besides the rewards of LevelCatalog (boosts count too).
	Time in the wild is what they spend alive out of the safe zone; BestLife, the most of it in one life.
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
local Boosts = require(script.Parent.Boosts)
local Campfires = require(script.Parent.Campfires)
local PlayerInventory = require(script.Parent.PlayerInventory)
local PvP = require(script.Parent.PvP)
local Survival = require(script.Parent.Survival)
local TestWorld = require(script.Parent.TestWorld)
local Workshop = require(script.Parent.Workshop)

local Levels = {}

local CLOCK_SECONDS = 10 -- How often the time they play is counted.
local wildLife = {} -- [player] = seconds in the wild in this life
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
	if player:GetAttribute("OpsDuty") then return end
	local data = dataOf(player)
	if data then
		data.stats[id] = (tonumber(data.stats[id]) or 0) + (amount or 1)
		player:SetAttribute(LevelCatalog.STAT .. id, data.stats[id])
	end
end

-- Only if it is more than it was.
local function setBest(player, id, value)
	if player:GetAttribute("OpsDuty") then return end
	local data = dataOf(player)
	if data and value > (tonumber(data.stats[id]) or 0) then
		addStat(player, id, value - (tonumber(data.stats[id]) or 0))
	end
end

local function giveXp(player, amount)
	if player:GetAttribute("OpsDuty") then return end
	local data = dataOf(player)
	if not data then
		return
	end
	local before = LevelCatalog.Read(data.xp)
	data.xp += math.round(amount * (1 + Boosts.Share(player, "Xp")))
	player:SetAttribute("Xp", data.xp)
	local level = LevelCatalog.Read(data.xp)
	if level > before then
		task.delay(NEWS_DELAY, function()
			local points = LevelCatalog.TraitPoints(level) - LevelCatalog.TraitPoints(before)
			PlayerInventory.Notify(player, ("Military experience %d!   +%d trait points"):format(level, points), true)
		end)
	end
end

-- times: the usual amount, if it is not that.
local function addXp(player, rewardId, times)
	giveXp(player, LevelCatalog.XpOf(rewardId) * (times or 1))
end

Levels.GiveXp = giveXp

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
		wildLife[player] = 0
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
	PvP.OnKill(function(killer, assists)
		addStat(killer, "PvPKills")
		for _, helper in ipairs(assists) do addStat(helper, "PvPAssists") end
	end)
	Crates.OnOpened(function(player)
		addStat(player, "Crates")
	end)
	Drops.OnSearched(function(player)
		addStat(player, "Bags")
	end)
	Campfires.OnLit(function(player)
		addStat(player, "Fires")
	end)
	Workshop.OnCrafted(function(player, recipe)
		if recipe.station == "Campfire" then
			addStat(player, "Cooked")
		end
	end)
	Survival.OnCured(function(player)
		addStat(player, "Cured")
	end)
	Players.PlayerRemoving:Connect(function(player)
		wildLife[player] = nil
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
				local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
				local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
				if humanoid and root and humanoid.Health > 0 and not TestWorld.IsSafePosition(root.Position) then
					addStat(player, "Wild", CLOCK_SECONDS)
					wildLife[player] = (wildLife[player] or 0) + CLOCK_SECONDS
					setBest(player, "BestLife", wildLife[player])
				end
			end
		end
	end)
end

return Levels
