--[[
	LootTable (ModuleScript, server only)

	What comes out of a crate. The first item is always a weapon or a piece of gear of the
	crate's own rarity; the rest are a mix of gear, which can be worse, and supplies. And what a
	zombie drops, if anything.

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
local EXCLUDED = { DeathToken = true } -- Only dropped by players.
-- What zombies drop: an item and how many, or gear of that rarity, or nothing. Out of 100.
local ZOMBIE_DROPS = {
	{ chance = 40 },
	{ chance = 14, id = "PistolAmmo", amount = { 8, 20 } },
	{ chance = 12, id = "RifleAmmo", amount = { 8, 20 } },
	{ chance = 8, id = "ShotgunShells", amount = { 3, 8 } },
	{ chance = 12, id = "Bandage", amount = { 1, 2 } },
	{ chance = 5, id = "CannedFood", amount = { 1, 1 } },
	{ chance = 5, id = "WaterBottle", amount = { 1, 1 } },
	{ chance = 3, gear = "Common" },
	{ chance = 1, gear = "Uncommon" },
}

local random = Random.new()

local gear, supplies = {}, {} -- Item ids.
for id, item in pairs(ItemCatalog.ITEMS) do
	if not EXCLUDED[id] then
		table.insert(item.slot and gear or supplies, id)
	end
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

-- Returns { id, rarity?, amount? }, or nil.
function LootTable.RollZombie()
	local roll = random:NextNumber(0, 100)
	for _, drop in ipairs(ZOMBIE_DROPS) do
		roll -= drop.chance
		if roll < 0 then
			if drop.gear then
				return { id = pick(gear), rarity = drop.gear }
			elseif drop.id then
				return { id = drop.id, amount = random:NextInteger(drop.amount[1], drop.amount[2]) }
			end
			return nil
		end
	end
	return nil
end

return LootTable
