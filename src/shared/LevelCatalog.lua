--[[
	LevelCatalog (ModuleScript, shared)

	The levels of the players: the experience (XP) they get, what is known of each one, and the
	skills there will be. Levels, on the server, keeps count of it; LevelPage, on the client, shows it.

		LevelCatalog.REWARDS                -- A list of { id, name, xp }.
		LevelCatalog.XpOf(id)               -> xp
		LevelCatalog.Read(xp)               -> level, XP since it began, XP it takes to pass it
		LevelCatalog.Points(level)          -> the skill points that they have got
		LevelCatalog.STATS                  -- A list of { id, name }.
		LevelCatalog.STAT                   -- How the names of their attributes start.
		LevelCatalog.BRANCHES               -- Of the skill tree: a list of { name, color, skills }.
			-- skills: the first one; the two that come out of it; and the one that joins them. Each
			-- one has: name, icon, level (the least to learn it), cost (in points), description.

	TODO: decision pending. The numbers and the skills are a first proposal for the team; the skills
	are only shown: they cannot be learnt yet.
]]

local LevelCatalog = {}

local XP_PER_LEVEL = 100 -- Passing level 1 takes that much, level 2 twice as much, and so on.

LevelCatalog.REWARDS = {
	{ id = "Kill", name = "Kill a zombie", xp = 10 },
	{ id = "HeadKill", name = "With a headshot", xp = 5 }, -- Besides.
	{ id = "Juggernaut", name = "Bring down a Juggernaut", xp = 200 },
	{ id = "Mission", name = "Complete a mission", xp = 100 },
}

-- In the order they are shown. The attributes are StatKills, StatHeadKills...
LevelCatalog.STAT = "Stat"
LevelCatalog.STATS = {
	{ id = "Kills", name = "Zombies killed" },
	{ id = "HeadKills", name = "Headshot kills" },
	{ id = "MeleeKills", name = "Melee kills" },
	{ id = "NightKills", name = "Night kills" },
	{ id = "Juggernauts", name = "Juggernauts defeated" },
	{ id = "Deaths", name = "Deaths" },
	{ id = "Missions", name = "Missions completed" },
	{ id = "Crates", name = "Crates opened" },
	{ id = "Bags", name = "Bags searched" },
	{ id = "Seconds", name = "Time played" },
}

LevelCatalog.BRANCHES = {
	{ name = "Survival", color = Color3.fromRGB(120, 214, 92), skills = {
		{ name = "Tough", icon = "❤️", level = 2, cost = 1, description = "You have more health." },
		{ name = "Runner", icon = "⚡", level = 4, cost = 1, description = "You have more stamina." },
		{ name = "Medic", icon = "💊", level = 4, cost = 1, description = "You heal yourself faster." },
		{ name = "Last Breath", icon = "🛡️", level = 10, cost = 3, description = "Once in a while, you survive a blow that would kill you." },
	} },
	{ name = "Combat", color = Color3.fromRGB(255, 104, 92), skills = {
		{ name = "Steady", icon = "🎯", level = 2, cost = 1, description = "Your weapons kick less." },
		{ name = "Reloader", icon = "🔄", level = 4, cost = 1, description = "You reload faster." },
		{ name = "Butcher", icon = "🔪", level = 4, cost = 1, description = "Your blades hurt more." },
		{ name = "Executioner", icon = "💀", level = 10, cost = 3, description = "Your headshots hurt more." },
	} },
	{ name = "Scavenger", color = Color3.fromRGB(242, 196, 84), skills = {
		{ name = "Strong Back", icon = "🎒", level = 2, cost = 1, description = "You can carry more weight." },
		{ name = "Crowbar", icon = "🔧", level = 4, cost = 1, description = "You break crates open faster." },
		{ name = "Haggler", icon = "💰", level = 4, cost = 1, description = "The trader pays you more for your loot." },
		{ name = "Lucky", icon = "🍀", level = 10, cost = 3, description = "You find better things in crates." },
	} },
}

function LevelCatalog.XpOf(id)
	for _, reward in ipairs(LevelCatalog.REWARDS) do
		if reward.id == id then
			return reward.xp
		end
	end
	error("LevelCatalog: there is no reward named " .. id)
end

function LevelCatalog.Read(xp)
	local level = 1
	while xp >= level * XP_PER_LEVEL do
		xp -= level * XP_PER_LEVEL
		level += 1
	end
	return level, xp, level * XP_PER_LEVEL
end

-- One for each level that they have passed.
function LevelCatalog.Points(level)
	return level - 1
end

return LevelCatalog
