local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Slots = require(script.Parent.Slots)
local FULL, VAULT_FULL = "Inventory full", "The vault is full"
local POCKETS_FULL = "No room for what is in its pockets"
local AUTO_WORN = "Backpack" -- What is put on at once when it is picked up, if nothing is worn there.

-- After changing clothes, moves what was in pockets that are gone to wherever it fits.
-- Returns false, leaving everything as it was, if it does not fit.
local function settlePockets(inventory)
	local moves = {}
	-- Returns whether it fits somewhere else.
	local function moveOut(contents, slot)
		local entry = contents[slot]
		local spot = Slots.emptySpot(inventory, false, entry)
		if spot then
			spot.contents[spot.slot], contents[slot] = entry, false
			table.insert(moves, { spot = spot, contents = contents, slot = slot })
		end
		return spot ~= nil
	end
	local function settle(container)
		local contents = inventory[container]
		local usable = InventoryLayout.Usable(container, inventory.Equipment)
		for slot = #contents, usable + 1, -1 do
			if contents[slot] and not moveOut(contents, slot) then
				return false
			end
		end
		return true
	end
	for _, container in ipairs(InventoryLayout.STORAGE) do
		if container ~= "Bag" and not settle(container) then
			for i = #moves, 1, -1 do
				local done = moves[i]
				done.contents[done.slot] = done.spot.contents[done.spot.slot]
				done.spot.contents[done.spot.slot] = false
			end
			return false
		end
	end
	return true
end

-- Moves what is in a slot to another: stacks it, or swaps it with what was there. Returns whether
-- anything changed, and why not if there is something to tell the player.
local function move(inventory, from, to)
	local entry = from.contents[from.slot]
	if not entry or (from.contents == to.contents and from.slot == to.slot) or not Slots.accepts(inventory, to, entry) then
		return false
	end

	local other = to.contents[to.slot]
	local stacked = Slots.stackRoom(inventory, entry, other)
	if stacked > 0 then
		local moved = math.min(stacked, entry.amount)
		other.amount += moved
		entry.amount -= moved
		if entry.amount == 0 then
			from.contents[from.slot] = false
		end
		return true
	end

	if other and not Slots.accepts(inventory, from, other) then
		return false
	end
	from.contents[from.slot], to.contents[to.slot] = other, entry
	if (from.container == "Equipment" or to.container == "Equipment") and not settlePockets(inventory) then
		from.contents[from.slot], to.contents[to.slot] = entry, other
		return false, POCKETS_FULL
	end
	return true
end

-- Puts on a backpack picked up, if the player wears none. Returns whether it did.
local function wearIfFree(inventory, from)
	local entry = from.contents[from.slot]
	local item = entry and ItemCatalog.ITEMS[entry.id]
	local slot = item and item.slot == AUTO_WORN and table.find(InventoryLayout.EQUIPMENT, item.slot)
	if not slot or from.container == "Equipment" or inventory.Equipment[slot] then
		return false
	end
	return (move(inventory, from, { container = "Equipment", slot = slot, contents = inventory.Equipment }))
end

-- To where loot is carried, or to the vault: stacks it on what there is and puts the rest in
-- the first empty slots, better where it is not too heavy. A backpack is put on, if none is worn.
local function store(inventory, from, inVault)
	if not inVault and wearIfFree(inventory, from) then
		return true
	end
	local changed, reason = false, nil
	local function try(isFor)
		Slots.eachSpot(inventory, inVault, function(spot)
			local entry = from.contents[from.slot]
			if entry and isFor(entry, spot.contents[spot.slot], spot) then
				local moved, why = move(inventory, from, spot)
				changed = moved or changed
				reason = why or reason
			end
			return not from.contents[from.slot]
		end)
	end
	try(function(entry, other)
		return Slots.stackRoom(inventory, entry, other) > 0
	end)
	try(function(entry, other, spot)
		return not other and Slots.isLightFor(inventory, spot, entry)
	end)
	try(function(_, other)
		return not other
	end)
	if not from.contents[from.slot] then
		return true
	end
	return changed, reason or (inVault and VAULT_FULL or FULL)
end

-- From where loot is carried to where it is used: an empty slot if there is one, or in
-- exchange for another.
local function moveToReady(inventory, from)
	local entry = from.contents[from.slot]
	local item = ItemCatalog.ITEMS[entry.id]
	local spots = InventoryLayout.ReadySpots(entry.id)
	for _, spot in ipairs(spots) do
		spot.contents = inventory[spot.container]
		if Slots.stackRoom(inventory, entry, spot.contents[spot.slot]) > 0 then
			return move(inventory, from, spot)
		end
	end
	for _, spot in ipairs(spots) do
		if not spot.contents[spot.slot] then
			return move(inventory, from, spot)
		end
	end
	if item.slot and spots[1] then
		return move(inventory, from, spots[1])
	end
	return false, "Quick access full"
end

local function quickMove(inventory, from)
	if not from.contents[from.slot] then
		return false
	elseif not InventoryLayout.IsStorage(from.container) then
		return store(inventory, from, false)
	elseif inventory.vault then
		return store(inventory, from, true)
	end
	return moveToReady(inventory, from)
end

-- Everything in that container, to where loot is carried or to the vault.
local function storeAll(inventory, container, inVault)
	local changed, reason = false, nil
	local contents = Slots.contentsOf(inventory, container) or {}
	for slot = 1, #contents do
		if contents[slot] then
			local moved, why = store(inventory, { container = container, slot = slot, contents = contents }, inVault)
			changed = moved or changed
			reason = reason or why
		end
	end
	return changed, reason
end

local function storeEverything(inventory)
	local changed, reason = false, nil
	if inventory.vault then
		for _, container in ipairs(InventoryLayout.STORAGE) do
			local moved, why = storeAll(inventory, container, true)
			changed = moved or changed
			reason = reason or why
		end
	end
	return changed, reason
end

-- Weapons first and what is worth less last.
local function goesBefore(entry, other)
	local item, otherItem = ItemCatalog.ITEMS[entry.id], ItemCatalog.ITEMS[other.id]
	local kind, otherKind = table.find(ItemCatalog.CATEGORIES, item.category), table.find(ItemCatalog.CATEGORIES, otherItem.category)
	if kind ~= otherKind then
		return kind < otherKind
	end
	local rarity = ItemCatalog.RARITIES[entry.rarity or item.rarity].order
	local otherRarity = ItemCatalog.RARITIES[other.rarity or otherItem.rarity].order
	if rarity ~= otherRarity then
		return rarity > otherRarity
	elseif entry.id ~= other.id then
		return entry.id < other.id
	end
	return (entry.amount or 1) > (other.amount or 1)
end

-- Where loot is carried: what is in each place, in order and with its stacks together.
local function sort(inventory)
	for _, container in ipairs(InventoryLayout.STORAGE) do
		local contents, entries = inventory[container], {}
		for slot, entry in ipairs(contents) do
			for _, other in ipairs(entries) do
				local moved = entry and math.min(Slots.stackRoom(inventory, entry, other), entry.amount or 0) or 0
				if moved > 0 then
					other.amount += moved
					entry.amount -= moved
				end
			end
			if entry and entry.amount ~= 0 then
				table.insert(entries, entry)
			end
			contents[slot] = false
		end
		table.sort(entries, goesBefore)
		for slot, entry in ipairs(entries) do
			contents[slot] = entry
		end
	end
	return true
end

return {
	settlePockets = settlePockets,
	move = move,
	store = store,
	quickMove = quickMove,
	storeAll = storeAll,
	storeEverything = storeEverything,
	sort = sort,
}
