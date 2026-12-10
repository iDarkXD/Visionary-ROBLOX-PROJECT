--[[
	LootTable (ModuleScript, server only)

	What comes out of a crate. The first item is always a weapon or a piece of gear of the
	crate's own rarity; the rest are a mix of gear, which can be worse, and supplies. And what
	there is in the bag that a zombie leaves, if it leaves any.

	TODO: decision pending. Every number here is a first proposal for the team to balance.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ItemCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ItemCatalog"))

local LootTable = {}

-- Fewest and most items per crate.
local COUNTS = {
	Common = { 2, 3 },
	Uncommon = { 2, 4 },
	Rare = { 3, 4 },
	Epic = { 3, 5 },
	Legendary = { 4, 5 },
	Mythic = { 4, 6 },
	Outworldly = { 5, 7 },
	Godly = { 6, 8 },
}
local GEAR_CHANCE = 0.45 -- For the items after the first.
local KEEP_RARITY_CHANCE = 0.35 -- Otherwise one rarity less, and it is tried again.
-- Fewest and most units of the items that stack.
local AMOUNTS = {
	Ammo = { 15, 60 },
	Medical = { 1, 3 },
	Supplies = { 1, 3 },
	Weapons = { 1, 2 },
}
-- The bags of each kind of zombie (see ZombieKinds): the chance that they leave it, the fewest and
-- most things from its list, the Virions, and what is always in it. Of the things, how likely each one
-- is and an item, or gear of that rarity; some have the fewest and most units.
local ZOMBIE_THINGS = {
	{ chance = 14, id = "PistolAmmo", amount = { 8, 20 } },
	{ chance = 12, id = "RifleAmmo", amount = { 8, 20 } },
	{ chance = 8, id = "ShotgunShells", amount = { 3, 8 } },
	{ chance = 12, id = "Bandage", amount = { 1, 2 } },
	{ chance = 6, id = "CannedFood", amount = { 1, 1 } },
	{ chance = 5, id = "WaterBottle", amount = { 1, 1 } },
	{ chance = 3, id = "Flashlight" },
	{ chance = 3, gear = "Common" },
	{ chance = 1, gear = "Uncommon" },
}
local BAGS = {
	Zombie = { chance = 0.6, count = { 1, 2 }, virions = { 3, 9 }, things = ZOMBIE_THINGS, always = {} },
	Juggernaut = { chance = 1, count = { 0, 0 }, virions = { 200, 300 }, things = ZOMBIE_THINGS, always = {
		{ gear = "Legendary" },
		{ gear = "Epic" },
		{ id = "RifleAmmo", amount = { 60, 120 } },
		{ id = "ShotgunShells", amount = { 15, 25 } },
		{ id = "FirstAidKit", amount = { 2, 3 } },
	} },
}

local random = Random.new()

local gear, supplies = {}, {} -- Item ids.
for id, item in pairs(ItemCatalog.ITEMS) do
	table.insert(item.slot and gear or supplies, id)
end

local rarities = {} -- Names, from worst to best.
for name, rarity in pairs(ItemCatalog.RARITIES) do
	rarities[rarity.order] = name
end

local function pick(list)
	return list[random:NextInteger(1, #list)]
end

local function rollRarity(best)
	local order = ItemCatalog.RARITIES[best].order
	while order > 1 and random:NextNumber() > KEEP_RARITY_CHANCE do
		order -= 1
	end
	return rarities[order]
end

local function rollSupplies()
	local id = pick(supplies)
	local item = ItemCatalog.ITEMS[id]
	local range = AMOUNTS[item.category]
	return { id = id, amount = item.stack and math.min(item.stack, random:NextInteger(range[1], range[2])) or nil }
end

-- Returns a list of { id, rarity?, amount? }.
function LootTable.Roll(crateRarity)
	local range = COUNTS[crateRarity]
	local loot = { { id = pick(gear), rarity = crateRarity } }
	for _ = 2, random:NextInteger(range[1], range[2]) do
		if random:NextNumber() < GEAR_CHANCE then
			table.insert(loot, { id = pick(gear), rarity = rollRarity(crateRarity) })
		else
			table.insert(loot, rollSupplies())
		end
	end
	return loot
end

-- One of a list of things, as likely as each one's chance.
local function pickThing(things)
	local total = 0
	for _, thing in ipairs(things) do
		total += thing.chance
	end
	local roll = random:NextNumber(0, total)
	for _, thing in ipairs(things) do
		roll -= thing.chance
		if roll <= 0 then
			return thing
		end
	end
	return things[#things]
end

local function newEntry(thing)
	if thing.gear then
		return { id = pick(gear), rarity = thing.gear }
	end
	return { id = thing.id, amount = thing.amount and random:NextInteger(thing.amount[1], thing.amount[2]) or nil }
end

-- What a zombie of that kind leaves: a list of { id, rarity?, amount? } and some Virions; or nil.
function LootTable.RollBag(kind)
	local bag = BAGS[kind]
	if random:NextNumber() > bag.chance then
		return nil
	end
	local entries = {}
	for _, thing in ipairs(bag.always) do
		table.insert(entries, newEntry(thing))
	end
	for _ = 1, random:NextInteger(bag.count[1], bag.count[2]) do
		table.insert(entries, newEntry(pickThing(bag.things)))
	end
	return entries, random:NextInteger(bag.virions[1], bag.virions[2])
end

return LootTable
