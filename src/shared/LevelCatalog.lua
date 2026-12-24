--[[
	LevelCatalog (ModuleScript, shared)

	The levels of the players: the experience (XP) they get, and what is known of each one. Levels, on
	the server, keeps count of it; LevelPage, on the client, shows it. They have nothing to do with the levels
	of the branches, which are in SkillCatalog.

		LevelCatalog.REWARDS                -- A list of { id, name, xp }.
		LevelCatalog.XpOf(id)               -> xp
		LevelCatalog.MAX_LEVEL
		LevelCatalog.Read(xp)               -> level, XP since it began, XP it takes to pass it
		LevelCatalog.TraitPoints(level)     -> the points for their traits that they have got (see TraitCatalog)
		LevelCatalog.STATS                  -- A list of { id, name, time? }: time, if it counts seconds.
		LevelCatalog.IsTime(statId)         -> whether it counts seconds
		LevelCatalog.STAT                   -- How the names of their attributes start.

	TODO: decision pending. The numbers are a first proposal for the team.
]]

local LevelCatalog = {}

LevelCatalog.MAX_LEVEL = 100
LevelCatalog.POINTS = 3 -- With each level, for their traits.

-- What it takes to pass level 1, and how much more each of the next ones. All of them take 58,410.
local FIRST_XP, MORE_XP = 100, 10

LevelCatalog.REWARDS = {
	{ id = "Kill", name = "Kill a zombie", xp = 10 },
	{ id = "HeadKill", name = "With a headshot", xp = 5 }, -- Besides.
	{ id = "Juggernaut", name = "Bring down a Juggernaut", xp = 200 },
	{ id = "Mission", name = "Complete a mission", xp = 100 },
}

-- In the order they are shown. The attributes are StatKills, StatHeadKills...
LevelCatalog.STAT = "Stat"
LevelCatalog.STATS = {
	{ id = "PvPKills", name = "Players killed" },
	{ id = "PvPAssists", name = "PvP assists" },
	{ id = "Kills", name = "Zombies killed" },
	{ id = "HeadKills", name = "Headshot kills" },
	{ id = "MeleeKills", name = "Melee kills" },
	{ id = "NightKills", name = "Night kills" },
	{ id = "Juggernauts", name = "Juggernauts defeated" },
	{ id = "Deaths", name = "Deaths" },
	{ id = "Missions", name = "Missions completed" },
	{ id = "Crates", name = "Crates opened" },
	{ id = "Bags", name = "Bags searched" },
	{ id = "Seconds", name = "Time played", time = true },
	{ id = "Wild", name = "Time in the wild", time = true }, -- Out of the safe zone.
	{ id = "BestLife", name = "Longest life in the wild", time = true }, -- The most, in one life.
	{ id = "Fires", name = "Campfires lit" },
	{ id = "Cooked", name = "Cooked at a fire" },
	{ id = "Cured", name = "Wounds and ills treated" },
}

function LevelCatalog.IsTime(statId)
	for _, stat in ipairs(LevelCatalog.STATS) do
		if stat.id == statId then
			return stat.time == true
		end
	end
	return false
end

function LevelCatalog.XpOf(id)
	for _, reward in ipairs(LevelCatalog.REWARDS) do
		if reward.id == id then
			return reward.xp
		end
	end
	error("LevelCatalog: there is no reward named " .. id)
end

function LevelCatalog.Read(xp)
	local level, needed = 1, FIRST_XP
	while xp >= needed and level < LevelCatalog.MAX_LEVEL do
		xp -= needed
		level += 1
		needed += MORE_XP
	end
	return level, level == LevelCatalog.MAX_LEVEL and needed or xp, needed
end

function LevelCatalog.TraitPoints(level)
	return (level - 1) * LevelCatalog.POINTS
end

return LevelCatalog
