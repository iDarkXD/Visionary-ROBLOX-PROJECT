--[[
	PlayerInventory (ModuleScript, server only)

	What each player carries. Clients only ask for changes, through the RemoteEvent
	InventoryAction; everything is checked here and the result is sent back through
	InventoryState. An item in a slot is { id, rarity?, amount? (if it stacks) }; an empty slot
	is false. The containers are explained in InventoryLayout.

	It lasts until the player leaves or dies (see DeathLoot): nothing is saved yet.

	InventoryAction, from the client:
		"Move", fromContainer, fromSlot, toContainer, toSlot
		"Quick", container, slot    equips it, or puts it where loot is carried
		"TakeAll"                   everything in the crate, to where loot is carried
		"CloseCrate"
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))

local PlayerInventory = {}

local FULL = "Inventory full"
local POCKETS_FULL = "No room for what is in its pockets"

local inventories = {} -- [player] = { [container] = { entry or false... }, crate (the one open, see Crates) }
local listeners = {}
local actionRemote, stateRemote

local function send(player, message)
	local inventory = inventories[player]
	if not inventory then
		return
	end
	local crate = inventory.crate
	local state = {
		Crate = crate and crate.contents or nil,
		crateRarity = crate and crate.rarity or nil,
		crateTitle = crate and crate.title or nil,
	}
	for container in pairs(InventoryLayout.SIZES) do
		state[container] = inventory[container]
	end
	stateRemote:FireClient(player, state, message)
	for _, listener in ipairs(listeners) do
		task.spawn(listener, player)
	end
end

local function contentsOf(inventory, container)
	if container == "Crate" then
		return inventory.crate and inventory.crate.contents
	end
	return InventoryLayout.SIZES[container] and inventory[container]
end

-- Turns what a client sent into a spot, or nil if there is no such slot.
local function readSpot(inventory, container, slot)
	local contents = type(container) == "string" and contentsOf(inventory, container)
	if not contents or type(slot) ~= "number" or slot % 1 ~= 0 or slot < 1 or slot > #contents then
		return nil
	end
	return { container = container, slot = slot, contents = contents }
end

local function accepts(inventory, spot, entry)
	return InventoryLayout.Accepts(spot.container, spot.slot, entry.id, inventory.Equipment)
end

-- How many more units of `entry` fit on top of `other`.
local function stackRoom(entry, other)
	local stack = ItemCatalog.ITEMS[entry.id].stack
	if not stack or not other or other.id ~= entry.id or other.rarity ~= entry.rarity then
		return 0
	end
	return stack - other.amount
end

-- Calls fn(spot) for each slot where the player can carry loot, until it returns true.
local function eachStorageSpot(inventory, fn)
	for _, container in ipairs(InventoryLayout.STORAGE) do
		for slot = 1, InventoryLayout.Usable(container, inventory.Equipment) do
			if fn({ container = container, slot = slot, contents = inventory[container] }) then
				return
			end
		end
	end
end

local function emptyStorageSpot(inventory)
	local found
	eachStorageSpot(inventory, function(spot)
		if not spot.contents[spot.slot] then
			found = spot
		end
		return found ~= nil
	end)
	return found
end

-- After changing clothes, moves what was in pockets that are gone to wherever it fits.
-- Returns false, leaving everything as it was, if it does not fit.
local function settlePockets(inventory)
	local moves = {}
	for _, container in ipairs(InventoryLayout.STORAGE) do
		local contents = inventory[container]
		for slot = InventoryLayout.Usable(container, inventory.Equipment) + 1, #contents do
			local entry = contents[slot]
			local spot = entry and emptyStorageSpot(inventory)
			if spot then
				spot.contents[spot.slot], contents[slot] = entry, false
				table.insert(moves, { spot = spot, contents = contents, slot = slot })
			elseif entry then
				for i = #moves, 1, -1 do
					local done = moves[i]
					done.contents[done.slot] = done.spot.contents[done.spot.slot]
					done.spot.contents[done.spot.slot] = false
				end
				return false
			end
		end
	end
	return true
end

-- Moves what is in a slot to another: stacks it, or swaps it with what was there. Returns
-- whether anything changed, and why not if there is something to tell the player.
local function move(inventory, from, to)
	local entry = from.contents[from.slot]
	if not entry or (from.contents == to.contents and from.slot == to.slot) or not accepts(inventory, to, entry) then
		return false
	end

	local other = to.contents[to.slot]
	local moved = math.min(stackRoom(entry, other), entry.amount or 0)
	if moved > 0 then
		other.amount += moved
		entry.amount -= moved
		if entry.amount == 0 then
			from.contents[from.slot] = false
		end
		return true
	end

	if other and not accepts(inventory, from, other) then
		return false
	end
	from.contents[from.slot], to.contents[to.slot] = other, entry
	if (from.container == "Equipment" or to.container == "Equipment") and not settlePockets(inventory) then
		from.contents[from.slot], to.contents[to.slot] = entry, other
		return false, POCKETS_FULL
	end
	return true
end

-- Stacks it on what the player carries and puts the rest in the first empty slot.
local function moveToStorage(inventory, from)
	local changed = false
	eachStorageSpot(inventory, function(spot)
		local entry = from.contents[from.slot]
		if entry and stackRoom(entry, spot.contents[spot.slot]) > 0 then
			changed = move(inventory, from, spot) or changed
		end
		return not from.contents[from.slot]
	end)
	if not from.contents[from.slot] then
		return true
	end
	local spot = emptyStorageSpot(inventory)
	if not spot then
		return changed, FULL
	end
	local moved, reason = move(inventory, from, spot)
	return moved or changed, reason
end

-- From where loot is carried to where it is used: an empty slot if there is one, or in
-- exchange for another.
local function moveToReady(inventory, from)
	local entry = from.contents[from.slot]
	local item = ItemCatalog.ITEMS[entry.id]
	local spots = InventoryLayout.ReadySpots(entry.id)
	for _, spot in ipairs(spots) do
		spot.contents = inventory[spot.container]
		if stackRoom(entry, spot.contents[spot.slot]) > 0 then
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
	elseif InventoryLayout.IsStorage(from.container) then
		return moveToReady(inventory, from)
	end
	return moveToStorage(inventory, from)
end

local function takeAll(inventory)
	local changed, reason = false, nil
	local contents = inventory.crate and inventory.crate.contents or {}
	for slot = 1, #contents do
		if contents[slot] then
			local moved, why = moveToStorage(inventory, { container = "Crate", slot = slot, contents = contents })
			changed = moved or changed
			reason = reason or why
		end
	end
	return changed, reason
end

-- Everyone looting the crate sees what is taken from it or left in it.
local function sendCrate(crate, except)
	for player, inventory in pairs(inventories) do
		if inventory.crate == crate and player ~= except then
			send(player)
		end
	end
end

local function onAction(player, action, container, slot, toContainer, toSlot)
	local inventory = inventories[player]
	if not inventory then
		return
	elseif action == "CloseCrate" then
		PlayerInventory.CloseCrate(player)
		return
	end

	local crate = inventory.crate
	local changed, message
	if action == "TakeAll" then
		changed, message = takeAll(inventory)
	else
		local from = readSpot(inventory, container, slot)
		if not from then
			return
		elseif action == "Quick" then
			changed, message = quickMove(inventory, from)
		elseif action == "Move" then
			local to = readSpot(inventory, toContainer, toSlot)
			if to then
				changed, message = move(inventory, from, to)
			end
		end
	end

	if changed or message then
		send(player, message)
	end
	if changed and crate then
		sendCrate(crate, player)
		crate.onChanged()
	end
end

-- Calls listener(player) whenever what a player carries changes.
function PlayerInventory.OnChanged(listener)
	table.insert(listeners, listener)
end

-- Shows the player a short message.
function PlayerInventory.Notify(player, message)
	send(player, message)
end

-- Starts looting a crate: { rarity, title, contents, onChanged() }.
function PlayerInventory.OpenCrate(player, crate)
	local inventory = inventories[player]
	if inventory then
		inventory.crate = crate
		send(player)
	end
end

function PlayerInventory.CloseCrate(player)
	local inventory = inventories[player]
	if inventory and inventory.crate then
		inventory.crate = nil
		send(player)
	end
end

-- The crate the player is looting, or nil.
function PlayerInventory.GetCrate(player)
	local inventory = inventories[player]
	return inventory and inventory.crate
end

-- What is in a slot of the hotbar, or nil.
function PlayerInventory.GetHotbar(player, slot)
	local inventory = inventories[player]
	return inventory and inventory.Hotbar[slot] or nil
end

-- Spends one unit of what is in a slot of the hotbar.
function PlayerInventory.ConsumeHotbar(player, slot)
	local entry = PlayerInventory.GetHotbar(player, slot)
	if not entry then
		return
	end
	if (entry.amount or 1) > 1 then
		entry.amount -= 1
	else
		inventories[player].Hotbar[slot] = false
	end
	send(player)
end

-- Takes from the player everything they have. Returns it as a list.
function PlayerInventory.Empty(player)
	local inventory = inventories[player]
	local entries = {}
	if not inventory then
		return entries
	end
	inventory.crate = nil
	for _, container in ipairs({ "Hotbar", "Equipment", table.unpack(InventoryLayout.STORAGE) }) do
		for slot, entry in ipairs(inventory[container]) do
			if entry then
				table.insert(entries, entry)
				inventory[container][slot] = false
			end
		end
	end
	send(player)
	return entries
end

local function onPlayerAdded(player)
	if inventories[player] then
		return
	end
	local inventory = {}
	for container, size in pairs(InventoryLayout.SIZES) do
		inventory[container] = table.create(size, false)
	end
	inventories[player] = inventory
	send(player)
end

function PlayerInventory.Start()
	actionRemote = ReplicatedStorage:WaitForChild("InventoryAction")
	stateRemote = ReplicatedStorage:WaitForChild("InventoryState")
	actionRemote.OnServerEvent:Connect(onAction)
	Players.PlayerAdded:Connect(onPlayerAdded)
	Players.PlayerRemoving:Connect(function(player)
		inventories[player] = nil
	end)
	for _, player in ipairs(Players:GetPlayers()) do
		onPlayerAdded(player)
	end
end

return PlayerInventory
