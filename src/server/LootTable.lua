--[[
	LootTable (ModuleScript, server only)

	Field cases only roll their category. In standard crates the first item is always a weapon or a piece of gear of the
	crate's own rarity; the rest are a mix of gear, which can be worse, and supplies (ammo, medicine,
	materials, accessories...), and there may be a spin (see SpinCatalog). And what
	there is in the bag that a zombie leaves, if it leaves any. The skills of whoever opens the crate, or
	has hurt the zombie, count (see Perks).

	TODO: decision pending. Every number here is a first proposal for the team to balance.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Perks = require(Shared:WaitForChild("Perks"))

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
-- The chance that there is a spin too.
local SPIN = "BranchSpin"
local BOOSTER = "BoosterSpin" -- Half as likely as the other spins.
local SPIN_CHANCES = {
	Common = 0.15,
	Uncommon = 0.25,
	Rare = 0.4,
	Epic = 0.6,
	Legendary = 0.8,
	Mythic = 1,
	Outworldly = 1,
	Godly = 1,
}
local GEAR_CHANCE = 0.45 -- For the items after the first.
local WEAPON_CHANCE = 0.4 -- Of the gear, how much are weapons; the rest is what is worn.
-- How likely each kind of supplies is. Upgrades: what goes on a helmet or a vest (see GearCatalog).
local SUPPLY_SHARES = { Ammo = 30, Materials = 25, Supplies = 15, Medical = 15, Attachments = 10, Upgrades = 5 }
local FOOD = "CannedFood" -- Of those who know how to get some out of a zombie.
local KEEP_RARITY_CHANCE = 0.35 -- Otherwise one rarity less, and it is tried again.
-- Fewest and most units of the items that stack, when the item does not say (see its found).
local AMOUNTS = {
	Materials = { 1, 4 },
	Ammo = { 15, 60 },
	Medical = { 1, 3 },
	Supplies = { 1, 3 },
	Weapons = { 1, 2 },
}
-- The bags of each kind of zombie (see ZombieKinds) and worm (see WormKinds): the chance that they leave it, the fewest and
-- most things from its list, the Virions, and what is always in it. Of the things, how likely each one
-- is and an item, or gear of that rarity; some have the fewest and most units.
local ZOMBIE_THINGS = {
	{ chance = 10, id = "Ammo_9x19", amount = { 8, 20 } },
	{ chance = 8, id = "Ammo_556x45", amount = { 8, 20 } },
	{ chance = 6, id = "Ammo_762x39", amount = { 8, 20 } },
	{ chance = 6, id = "Ammo_12ga", amount = { 3, 8 } },
	{ chance = 10, supplies = "Materials" },
	{ chance = 12, id = "Bandage", amount = { 1, 2 } },
	{ chance = 6, id = "CannedFood", amount = { 1, 1 } },
	{ chance = 5, id = "WaterBottle", amount = { 1, 1 } },
	{ chance = 3, id = "Flashlight" },
	{ chance = 3, gear = "Common" },
	{ chance = 1, gear = "Uncommon" },
	{ chance = 1, id = SPIN, amount = { 1, 1 } },
	{ chance = 0.5, id = BOOSTER, amount = { 1, 1 } },
}
local BAGS = {
	Zombie = { chance = 0.6, count = { 1, 2 }, virions = { 3, 9 }, things = ZOMBIE_THINGS, always = {} },
	Juggernaut = { chance = 1, count = { 0, 0 }, virions = { 200, 300 }, things = ZOMBIE_THINGS, always = {
		{ gear = "Legendary" },
		{ gear = "Epic" },
		{ id = "Ammo_556x45", amount = { 60, 120 } },
		{ id = "Ammo_12ga", amount = { 15, 25 } },
		{ supplies = "Attachments" },
		{ id = "FirstAidKit", amount = { 2, 3 } },
		{ id = SPIN, amount = { 1, 2 } },
		{ id = BOOSTER, amount = { 1, 1 } },
	} },
	-- The boss of the pyramid leaves one for each of those who have hurt it (see Worms).
	Sandworm = { chance = 1, count = { 0, 0 }, virions = { 500, 700 }, things = ZOMBIE_THINGS, always = {
		{ gear = "Mythic" },
		{ gear = "Legendary" },
		{ gear = "Epic" },
		{ id = "Ammo_762x51", amount = { 60, 120 } },
		{ supplies = "Attachments" },
		{ supplies = "Upgrades" },
		{ id = "FirstAidKit", amount = { 2, 3 } },
		{ id = SPIN, amount = { 2, 3 } },
		{ id = BOOSTER, amount = { 1, 1 } },
	} },
	SandwormHatchling = { chance = 0.25, count = { 1, 1 }, virions = { 3, 8 }, things = ZOMBIE_THINGS, always = {} },
	SandwormSpitter = { chance = 0.6, count = { 1, 2 }, virions = { 10, 20 }, things = ZOMBIE_THINGS, always = {} },
	SandwormArmored = { chance = 1, count = { 1, 2 }, virions = { 50, 80 }, things = ZOMBIE_THINGS, always = {
		{ gear = "Rare" },
		{ supplies = "Ammo" },
	} },
}

local random = Random.new()

-- Item ids: weapons, what is worn, and the supplies of each kind (see SUPPLY_SHARES).
local weapons, worn, supplies = {}, {}, {}
for kind in pairs(SUPPLY_SHARES) do
	supplies[kind] = {}
end
for id, item in pairs(ItemCatalog.ITEMS) do
	local accessory = item.accessory
	if id == SPIN or item.category == "Spins" or (accessory and (accessory.unused or accessory.skin)) then
		continue -- Skins and spins come from elsewhere; some accessories do nothing yet.
	elseif item.slot then
		table.insert(item.category == "Weapons" and weapons or worn, id)
	else
		local kind = item.upgrade and "Upgrades" or item.category
		table.insert(supplies[kind] or supplies.Supplies, id)
	end
end
for _, list in { weapons, worn } do
	table.sort(list) -- So that the same seed gives the same loot.
end
for _, list in pairs(supplies) do
	table.sort(list)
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

-- Supplies of that kind, or of any as likely as its share.
local function rollSupplies(kind)
	if not kind then
		local total = 0
		for _, share in pairs(SUPPLY_SHARES) do
			total += share
		end
		local roll = random:NextNumber(0, total)
		for name, share in pairs(SUPPLY_SHARES) do
			roll -= share
			kind = name
			if roll <= 0 then
				break
			end
		end
	end
	local id = pick(supplies[kind])
	local item = ItemCatalog.ITEMS[id]
	local range = item.found or AMOUNTS[item.category] or { 1, 1 }
	return { id = id, amount = item.stack and math.min(item.stack, random:NextInteger(range[1], range[2])) or nil }
end

-- A better rarity than that one, if there is.
local function better(rarity)
	return rarities[ItemCatalog.RARITIES[rarity].order + 1] or rarity
end

-- Gear of that rarity; or better, with that chance.
local function newGear(rarity, luck)
	local list = random:NextNumber() < WEAPON_CHANCE and weapons or worn
	return { id = pick(list), rarity = random:NextNumber() < luck and better(rarity) or rarity }
end

-- player: who opens it. Returns a list of { id, rarity?, amount? }.
function LootTable.Roll(crateRarity, player, boxKind)
	local range = COUNTS[crateRarity]
	if boxKind == "WeaponLocker" then
		local loot = { { id = pick(weapons), rarity = crateRarity } }
		for i = 2, random:NextInteger(range[1], range[2]) + Perks.Of(player, "Thorough") do
			table.insert(loot, rollSupplies(i == 2 and "Ammo" or "Attachments"))
		end
		return loot
	elseif boxKind == "Drawers" or boxKind == "Trashcan" then
		local kinds = boxKind == "Drawers" and { "Supplies", "Medical", "Materials" } or { "Materials", "Supplies" }
		local count = boxKind == "Drawers" and random:NextInteger(2, 3) or random:NextInteger(1, 2)
		local loot = {}
		for i = 1, count + Perks.Of(player, "Thorough") do
			table.insert(loot, rollSupplies(kinds[(i - 1) % #kinds + 1]))
		end
		return loot
	end
	if boxKind == "Supply" or boxKind == "Ammo" or boxKind == "AmmoLocker" then
		local loot = {}
		local count = random:NextInteger(range[1], range[2]) + Perks.Of(player, "Thorough")
		local kinds = { "Supplies", "Medical", "Materials" }
		for i = 1, count do
			table.insert(loot, rollSupplies(boxKind == "Supply" and kinds[(i - 1) % #kinds + 1] or "Ammo"))
		end
		return loot
	end
	local luck = Perks.Share(player, "Lucky")
	local loot = { newGear(crateRarity, luck) }
	if Perks.Roll(player, "Jackpot") then
		table.insert(loot, newGear(crateRarity, luck))
	end
	for _ = 2, random:NextInteger(range[1], range[2]) + Perks.Of(player, "Thorough") do
		if random:NextNumber() < GEAR_CHANCE then
			table.insert(loot, newGear(rollRarity(crateRarity), luck))
		else
			table.insert(loot, rollSupplies())
		end
	end
	if random:NextNumber() < SPIN_CHANCES[crateRarity] then
		table.insert(loot, { id = SPIN, amount = 1 })
	end
	if random:NextNumber() < SPIN_CHANCES[crateRarity] / 2 then
		table.insert(loot, { id = BOOSTER, amount = 1 })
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

local function newEntry(thing, luck)
	if thing.gear then
		return newGear(thing.gear, luck)
	elseif thing.supplies then
		return rollSupplies(thing.supplies)
	end
	return { id = thing.id, amount = thing.amount and random:NextInteger(thing.amount[1], thing.amount[2]) or nil }
end

-- What a zombie of that kind leaves: a list of { id, rarity?, amount? } and some Virions; or nil.
-- hunters: the players who have hurt it.
function LootTable.RollBag(kind, hunters)
	local bag = BAGS[kind]
	local food = random:NextNumber() < Perks.Best(hunters, "Game Meat") and { id = FOOD, amount = 1 } or nil
	if random:NextNumber() > bag.chance * (1 + Perks.Best(hunters, "Looter")) then
		return food and { food } or nil
	end
	local entries = { food }
	local luck = (kind == "Juggernaut" or kind == "Sandworm") and Perks.Best(hunters, "Trophy") or 0
	for _, thing in ipairs(bag.always) do
		table.insert(entries, newEntry(thing, luck))
	end
	for _ = 1, random:NextInteger(bag.count[1], bag.count[2]) do
		table.insert(entries, newEntry(pickThing(bag.things), luck))
	end
	return entries, random:NextInteger(bag.virions[1], bag.virions[2])
end

return LootTable
