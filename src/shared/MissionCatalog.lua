--[[
	MissionCatalog (ModuleScript, shared)

	The missions that the captain of the town gives. They can be repeated. Each one has:
		id, name
		description   with %d where the goal goes
		goal        how many times...
		event       ...this has to happen: a name that Missions, on the server, gives to things...
		deliver     ...or an item, of which that many have to be handed in
		virions     the reward, and besides...
		items       ...a list of { id, rarity?, amount? }

	TODO: decision pending. The missions and the rewards are a first proposal for the team.
]]

local MissionCatalog = {}

MissionCatalog.MOST = 3 -- At the same time.

MissionCatalog.LIST = {
	{ id = "CleanUp", name = "Clean-up", description = "Kill %d zombies outside the walls.",
		event = "Kill", goal = 10, virions = 120 },
	{ id = "Headhunter", name = "Headhunter", description = "Kill %d zombies with a hit in the head.",
		event = "HeadKill", goal = 5, virions = 150 },
	{ id = "UpClose", name = "Up Close", description = "Kill %d zombies with a melee weapon.",
		event = "MeleeKill", goal = 5, virions = 160 },
	{ id = "Scavenger", name = "Scavenger", description = "Search %d of the bags that zombies leave.",
		event = "Bag", goal = 6, virions = 100, items = { { id = "FirstAidKit", amount = 1 } } },
	{ id = "Canteen", name = "Empty Canteen", description = "The refuge is hungry. Bring %d cans of food.",
		deliver = "CannedFood", goal = 4, virions = 140 },
	{ id = "NightShift", name = "Night Shift", description = "Kill %d zombies at night. Take a light.",
		event = "NightKill", goal = 12, virions = 220, items = { { id = "Flashlight" } } },
	{ id = "BigGame", name = "Big Game", description = "Bring down the Juggernaut that comes out at night.",
		event = "Juggernaut", goal = 1, virions = 600, items = { { id = "SniperRifle", rarity = "Legendary" }, { id = "RifleAmmo", amount = 60 } } },
}

MissionCatalog.BY_ID = {}
for _, mission in ipairs(MissionCatalog.LIST) do
	MissionCatalog.BY_ID[mission.id] = mission
end

return MissionCatalog
