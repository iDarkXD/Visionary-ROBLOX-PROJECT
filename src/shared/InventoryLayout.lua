--[[
	InventoryLayout (ModuleScript, shared)

	The slots a player has and what fits in each. The server enforces it; the client uses it to
	draw the inventory. Containers:
		Bag                             what the player carries, whatever they wear
		Backpack, Vest, Pants, Shirt    the pockets of what the player wears there
		Equipment                       what the player wears
		Hotbar                          weapons (slots 1 to 4) and quick access (5 to 9)
		Crate                           what the player has open: a crate, or the vault with their
		                                stash; as big as its contents
]]

local ItemCatalog = require(script.Parent:WaitForChild("ItemCatalog"))

local InventoryLayout = {}

-- TODO: decision pending (inventory capacity; the pockets of each item are in ItemCatalog).
InventoryLayout.BAG_SLOTS = 18
InventoryLayout.CRATE_SLOTS = 10
InventoryLayout.STASH_SLOTS = 30
InventoryLayout.LOCKED_STASH_SLOTS = 6 -- Shown after those, for when it can grow.

local ANY = "Any"

-- What each slot takes, in order. Vest goes over Shirt, and LegArmor over Pants.
InventoryLayout.EQUIPMENT = { "Helmet", "Shirt", "Vest", "Chest", "Gloves", "Backpack", "Pants", "LegArmor", "Boots" }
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
	if item.pockets then
		InventoryLayout.SIZES[item.slot] = math.max(InventoryLayout.SIZES[item.slot], item.pockets)
	end
end

function InventoryLayout.IsStorage(container)
	return isStorage[container] == true
end

-- How many slots of that container can be used, given what the player wears.
function InventoryLayout.Usable(container, equipment)
	local slot = wornIn[container]
	if not slot then
		return InventoryLayout.SIZES[container]
	end
	local worn = equipment[slot]
	return worn and ItemCatalog.ITEMS[worn.id].pockets or 0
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
	return container == "Crate"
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
