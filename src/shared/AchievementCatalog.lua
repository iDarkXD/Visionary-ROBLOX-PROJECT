--[[
	AchievementCatalog (ModuleScript, shared)

	The achievements: each one is reached when one of the stats of the player (see LevelCatalog.STATS)
	gets to `goal`, or their Military experience to `level`. Each is paid once, in Virions and XP
	(see Achievements, on the server). The player's attribute "Achievements" has the ids of those
	they have, with commas between them.

		AchievementCatalog.LIST                      -- In the order they are shown.
		AchievementCatalog.Progress(player, achievement) -> how far they are, and the goal
		AchievementCatalog.Has(player, id)           -> boolean

	TODO: decision pending. The list and its rewards are a first proposal for the team.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local LevelCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("LevelCatalog"))

local AchievementCatalog = {}

AchievementCatalog.ATTRIBUTE = "Achievements"

local HOUR = 3600

local function stat(id, name, description, statId, goal, virions, xp)
	return { id = id, name = name, description = description, stat = statId, goal = goal, virions = virions, xp = xp }
end

local function rank(id, name, level, virions)
	return { id = id, name = name, description = ("Reach Military experience %d"):format(level), level = level, goal = level, virions = virions, xp = 0 }
end

AchievementCatalog.LIST = {
	stat("FirstBlood", "First Blood", "Kill your first zombie", "Kills", 1, 50, 20),
	stat("Exterminator", "Exterminator", "Kill 100 zombies", "Kills", 100, 300, 100),
	stat("EndOfThePlague", "End of the Plague", "Kill 1,000 zombies", "Kills", 1000, 2000, 500),
	stat("Marksman", "Marksman", "Kill 50 zombies with headshots", "HeadKills", 50, 300, 100),
	stat("DeadEye", "Dead Eye", "Kill 500 zombies with headshots", "HeadKills", 500, 1500, 400),
	stat("UpClose", "Up Close", "Kill 25 zombies in melee", "MeleeKills", 25, 250, 80),
	stat("NightShift", "Night Shift", "Kill 100 zombies at night", "NightKills", 100, 400, 150),
	stat("GiantSlayer", "Giant Slayer", "Bring down a Juggernaut", "Juggernauts", 1, 500, 200),
	stat("TitanHunter", "Titan Hunter", "Bring down 10 Juggernauts", "Juggernauts", 10, 2500, 600),
	stat("Errands", "Running Errands", "Complete a mission", "Missions", 1, 100, 50),
	stat("Contractor", "Contractor", "Complete 25 missions", "Missions", 25, 1000, 300),
	stat("Scavenger", "Scavenger", "Open 25 crates", "Crates", 25, 200, 80),
	stat("Hoarder", "Hoarder", "Open 250 crates", "Crates", 250, 1200, 300),
	stat("BagPicker", "Bag Picker", "Search 100 bags", "Bags", 100, 300, 100),
	stat("OldHand", "Old Hand", "Play for 3 hours", "Seconds", 3 * HOUR, 500, 200),
	stat("Lifer", "Lifer", "Play for 24 hours", "Seconds", 24 * HOUR, 3000, 800),
	-- Survival.
	stat("Survivor", "Survivor", "Stay alive for 30 minutes in the wild", "BestLife", HOUR / 2, 300, 120),
	stat("Hardened", "Hardened", "Stay alive for 2 hours in the wild", "BestLife", 2 * HOUR, 1500, 400),
	stat("Outdoorsman", "Outdoorsman", "Spend 10 hours in the wild", "Wild", 10 * HOUR, 2000, 500),
	stat("Firestarter", "Firestarter", "Light 5 campfires", "Fires", 5, 150, 60),
	stat("CampCook", "Camp Cook", "Cook or boil 25 things at a campfire", "Cooked", 25, 300, 100),
	stat("PatchedUp", "Patched Up", "Treat 25 wounds or ills", "Cured", 25, 300, 100),
	rank("Sergeant", "Sergeant", 10, 500),
	rank("Lieutenant", "Lieutenant", 25, 1500),
	rank("Major", "Major", 50, 4000),
}

AchievementCatalog.BY_ID = {}
for _, achievement in ipairs(AchievementCatalog.LIST) do
	AchievementCatalog.BY_ID[achievement.id] = achievement
end

function AchievementCatalog.Progress(player, achievement)
	local value
	if achievement.level then
		value = LevelCatalog.Read(player:GetAttribute("Xp") or 0)
	else
		value = player:GetAttribute(LevelCatalog.STAT .. achievement.stat) or 0
	end
	return math.min(value, achievement.goal), achievement.goal
end

function AchievementCatalog.Has(player, id)
	local list = player:GetAttribute(AchievementCatalog.ATTRIBUTE)
	return type(list) == "string" and table.find(list:split(","), id) ~= nil
end

return AchievementCatalog
