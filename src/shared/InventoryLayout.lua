--[[
	InventoryLayout (ModuleScript, shared)

	The slots a player has and what fits in each. The server enforces it; the client uses it to
	draw the inventory. Containers:
		Bag                             what the player carries, whatever they wear
		Backpack, Vest, Pants, Shirt    the pockets of what the player wears there
		Equipment                       what the player wears
		Hotbar                          weapons (slots 1 to 4) and quick access (5 to 9)
		Crate:1, Crate:2...             the crates around the player that are open, as big as their
		                                contents. Each one has its own name
		Stash                           what they keep in the vault, while they have it open
]]

local GearCatalog = require(script.Parent:WaitForChild("GearCatalog"))
local ItemCatalog = require(script.Parent:WaitForChild("ItemCatalog"))
local Perks = require(script.Parent:WaitForChild("Perks"))
local TraitCatalog = require(script.Parent:WaitForChild("TraitCatalog"))
local WeaponBuild = require(script.Parent:WaitForChild("WeaponBuild"))

local InventoryLayout = {}

-- TODO: decision pending (inventory capacity; the pockets of each item are in ItemCatalog).
InventoryLayout.BAG_SLOTS = 18
InventoryLayout.CRATE_SLOTS = 10
InventoryLayout.LOOT_BAG_SLOTS = 5
InventoryLayout.STASH_SLOTS = 30 -- In the vault, before it grows.
InventoryLayout.LOCKED_STASH_SLOTS = 6 -- What each time it grows adds: shown, locked, after the rest.
InventoryLayout.MOST_VAULT_LEVEL = 5 -- How many times it can grow.
-- What it takes to make it grow each time: that many Virions, or that many kills in all, for free.
local VAULT_VIRIONS, VAULT_KILLS = 1500, 150

-- What can be carried without trouble, in grams: that much in the Bag, and what fits in the
-- pockets of each item, which is in ItemCatalog. More than that can be carried, but then it shows
-- (see Movement): from each of these shares of it on, the player is slow, or cannot even move.
InventoryLayout.BAG_WEIGHT = 20000
InventoryLayout.HEAVY, InventoryLayout.STUCK = 1, 1.1

-- How the names of the crates start.
InventoryLayout.CRATE = "Crate:"
local ANY = "Any"

-- What each slot takes, in order. Vest goes over Shirt, and LegArmor over Pants.
InventoryLayout.EQUIPMENT = { "Helmet", "Shirt", "Vest", "Gloves", "Backpack", "Pants", "LegArmor", "Boots" }
InventoryLayout.HOTBAR = { "Primary", "Primary", "Secondary", "Melee", ANY, ANY, ANY, ANY, ANY }

-- Where loot is carried, in the order it fills up. All but the first are pockets.
InventoryLayout.STORAGE = { "Bag", "Backpack", "Vest", "Pants", "Shirt" }

-- Slots of each container; of the pockets, the most they can have.
InventoryLayout.SIZES = {
	Bag = InventoryLayout.BAG_SLOTS,
	Equipment = #InventoryLayout.EQUIPMENT,
	Hotbar = #InventoryLayout.HOTBAR,
}

local isStorage = {}
local wornIn = {} -- [pockets container] = slot of the equipment they depend on
for _, container in ipairs(InventoryLayout.STORAGE) do
	isStorage[container] = true
	if container ~= "Bag" then
		wornIn[container] = table.find(InventoryLayout.EQUIPMENT, container)
		InventoryLayout.SIZES[container] = 0
	end
end
for _, item in pairs(ItemCatalog.ITEMS) do
	if item.pockets and InventoryLayout.SIZES[item.slot] then
		local upgrades = item.mounts and GearCatalog.MOST_UPGRADE_POCKETS[item.slot] or 0
		InventoryLayout.SIZES[item.slot] = math.max(InventoryLayout.SIZES[item.slot], item.pockets + upgrades)
	end
end

-- The slots of the vault, after growing that many times.
function InventoryLayout.StashSize(level)
	return InventoryLayout.STASH_SLOTS + InventoryLayout.LOCKED_STASH_SLOTS * math.clamp(level or 0, 0, InventoryLayout.MOST_VAULT_LEVEL)
end

-- What it takes to make the vault grow once more: { virions, kills }, or nil if it cannot.
function InventoryLayout.VaultUpgrade(level)
	level = level or 0
	if level >= InventoryLayout.MOST_VAULT_LEVEL then
		return nil
	end
	return { virions = VAULT_VIRIONS * (level + 1), kills = VAULT_KILLS * (level + 1) }
end

function InventoryLayout.IsStorage(container)
	return isStorage[container] == true
end

function InventoryLayout.IsCrate(container)
	return container:sub(1, #InventoryLayout.CRATE) == InventoryLayout.CRATE
end

-- How many slots of that container can be used, given what the player wears.
function InventoryLayout.Usable(container, equipment)
	local slot = wornIn[container]
	if not slot then
		return InventoryLayout.SIZES[container]
	end
	local worn = equipment[slot]
	return worn and WeaponBuild.GetPockets(worn) or 0
end

-- The weight that container is for, in grams, given what the player wears, their skills and their traits.
function InventoryLayout.MostWeight(container, equipment, player)
	local times = 1 + Perks.Share(player, "Strong Back") + TraitCatalog.Share(player, "Capacity")
	if container == "Bag" then
		return InventoryLayout.BAG_WEIGHT * times
	elseif not wornIn[container] then
		return math.huge
	end
	local worn = equipment[wornIn[container]]
	return (worn and WeaponBuild.GetHolds(worn) or 0) * (times + Perks.Share(player, "Big Pockets"))
end

-- What everything in there weighs, in grams. contents: a list of entries, or false.
function InventoryLayout.GetWeight(contents)
	local total = 0
	for _, entry in ipairs(contents) do
		total += entry and ItemCatalog.GetWeight(entry) or 0
	end
	return total
end

-- And what the player carries altogether: what they wear too. What they wear, and the weapons in
-- the slots for them in the Hotbar, weigh EQUIPPED_SHARE of what they do in a pocket.
-- TODO: decision pending (balance of the weights).
InventoryLayout.EQUIPPED_SHARE = 0.5
function InventoryLayout.GetTotalWeight(inventory)
	local equipped = InventoryLayout.GetWeight(inventory.Equipment)
	local quick = 0
	for slot, entry in ipairs(inventory.Hotbar) do
		local weight = entry and ItemCatalog.GetWeight(entry) or 0
		if InventoryLayout.HOTBAR[slot] == ANY then
			quick += weight
		else
			equipped += weight
		end
	end
	local total = equipped * InventoryLayout.EQUIPPED_SHARE + quick
	for _, container in ipairs(InventoryLayout.STORAGE) do
		total += InventoryLayout.GetWeight(inventory[container])
	end
	return total
end

-- What they can carry without trouble, given what they wear and their skills.
function InventoryLayout.GetCapacity(equipment, player)
	local total = 0
	for _, container in ipairs(InventoryLayout.STORAGE) do
		total += InventoryLayout.MostWeight(container, equipment, player)
	end
	return total
end

-- How much of that the player carries: 1 is all of it, and there can be more.
function InventoryLayout.GetLoad(inventory, player)
	if player and player.Character and player.Character:GetAttribute("OpsWeight") then return 0 end
	return InventoryLayout.GetTotalWeight(inventory) / InventoryLayout.GetCapacity(inventory.Equipment, player)
end

-- Whether an item can be put in that slot, given what the player wears.
function InventoryLayout.Accepts(container, slot, itemId, equipment)
	local item = ItemCatalog.ITEMS[itemId]
	if not item then
		return false
	elseif isStorage[container] then
		return slot <= InventoryLayout.Usable(container, equipment)
	elseif container == "Equipment" then
		return item.slot == InventoryLayout.EQUIPMENT[slot]
	elseif container == "Hotbar" then
		local kind = InventoryLayout.HOTBAR[slot]
		return kind == ANY or kind == item.slot
	end
	return container == "Stash" or InventoryLayout.IsCrate(container)
end

-- Where the item is worn or carried ready to use: a list of { container, slot }, best first.
function InventoryLayout.ReadySpots(itemId)
	local item = ItemCatalog.ITEMS[itemId]
	local spots = {}
	for slot, kind in ipairs(InventoryLayout.EQUIPMENT) do
		if item.slot == kind then
			table.insert(spots, { container = "Equipment", slot = slot })
		end
	end
	for slot, kind in ipairs(InventoryLayout.HOTBAR) do
		if item.slot == kind or (kind == ANY and not item.slot) then
			table.insert(spots, { container = "Hotbar", slot = slot })
		end
	end
	return spots
end

return InventoryLayout
