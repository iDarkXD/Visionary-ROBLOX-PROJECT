--[[
	PlayerInventory (ModuleScript, server only)

	What each player carries, and their stash: what they keep in the vault. Clients only ask for
	changes, through the RemoteEvent InventoryAction; everything is checked here and the result
	is sent back through InventoryState. An item in a slot is { id, rarity?, amount? (if it
	stacks), loaded? (the shots in a weapon: see ItemCatalog.GetLoaded) }; an empty slot is
	false. The containers are explained in InventoryLayout.

	It is all saved from one visit to the next (see PlayerData). Whoever dies loses what they
	carry, but not their stash (see DeathLoot).

	InventoryAction, from the client:
		"Move", fromContainer, fromSlot, toContainer, toSlot
		"Quick", container, slot    equips it, or puts it where loot is carried; with the vault
		                            open, from where loot is carried to the vault
		"TakeAll"                   everything in the crate, to where loot is carried
		"StoreAll"                  and the other way round, with the vault open
		"CloseCrate"
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local PlayerData = require(script.Parent.PlayerData)

local PlayerInventory = {}

local FULL, VAULT_FULL = "Inventory full", "The vault is full"
local POCKETS_FULL = "No room for what is in its pockets"
local NOT_LOADED = "Your things could not be loaded. What you get this time will not be saved"
local SAVE_SECONDS = 120
local SHOTS_SECONDS = 0.2 -- How often, at most, the player is told about the shots they make.

-- [player] = { [container] = { entry or false... }, Stash = the same, crate (what is open: see
-- OpenCrate) }, once loaded.
local inventories = {}
local listeners, leavingListeners = {}, {}
local isClosing = false -- The server.
local actionRemote, stateRemote

-- isGood: the message is good news.
local function send(player, message, isGood)
	local inventory = inventories[player]
	if not inventory then
		return
	end
	local crate = inventory.crate
	local state = {
		Crate = crate and crate.contents or nil,
		crateRarity = crate and crate.rarity or nil,
		crateTitle = crate and crate.title or nil,
		atVault = crate and crate.isVault or nil,
		Stash = inventory.Stash,
	}
	for container in pairs(InventoryLayout.SIZES) do
		state[container] = inventory[container]
	end
	stateRemote:FireClient(player, state, message, isGood)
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

local function isAtVault(inventory)
	return inventory.crate ~= nil and inventory.crate.isVault == true
end

-- Calls fn(spot) for each slot where the player can carry loot, or for those of the vault,
-- until it returns true.
local function eachSpot(inventory, ofVault, fn)
	if ofVault then
		for slot = 1, #inventory.Stash do
			if fn({ container = "Crate", slot = slot, contents = inventory.Stash }) then
				return
			end
		end
		return
	end
	for _, container in ipairs(InventoryLayout.STORAGE) do
		for slot = 1, InventoryLayout.Usable(container, inventory.Equipment) do
			if fn({ container = container, slot = slot, contents = inventory[container] }) then
				return
			end
		end
	end
end

local function emptySpot(inventory, ofVault)
	local found
	eachSpot(inventory, ofVault, function(spot)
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
			local spot = entry and emptySpot(inventory, false)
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

-- To where loot is carried, or to the vault: stacks it on what there is and puts the rest in
-- the first empty slot.
local function store(inventory, from, inVault)
	local changed = false
	eachSpot(inventory, inVault, function(spot)
		local entry = from.contents[from.slot]
		if entry and stackRoom(entry, spot.contents[spot.slot]) > 0 then
			changed = move(inventory, from, spot) or changed
		end
		return not from.contents[from.slot]
	end)
	if not from.contents[from.slot] then
		return true
	end
	local spot = emptySpot(inventory, inVault)
	if not spot then
		return changed, inVault and VAULT_FULL or FULL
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
	elseif not InventoryLayout.IsStorage(from.container) then
		return store(inventory, from, false)
	elseif isAtVault(inventory) then
		return store(inventory, from, true)
	end
	return moveToReady(inventory, from)
end

-- Everything in that container, to where loot is carried or to the vault.
local function storeAll(inventory, container, inVault)
	local changed, reason = false, nil
	local contents = contentsOf(inventory, container) or {}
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
	if isAtVault(inventory) then
		for _, container in ipairs(InventoryLayout.STORAGE) do
			local moved, why = storeAll(inventory, container, true)
			changed = moved or changed
			reason = reason or why
		end
	end
	return changed, reason
end

------------------------------------------------------------------------------- Saving

-- What was saved in a slot, as long as it still makes sense.
local function readEntry(saved)
	local item = type(saved) == "table" and ItemCatalog.ITEMS[saved.id]
	if not item then
		return nil
	end
	local amount = type(saved.amount) == "number" and math.floor(saved.amount) or 1
	local magazine = item.attack and item.attack.magazine
	local loaded = type(saved.loaded) == "number" and math.floor(saved.loaded) or magazine
	return {
		id = saved.id,
		rarity = ItemCatalog.RARITIES[saved.rarity] and saved.rarity or nil,
		amount = item.stack and math.clamp(amount, 1, item.stack) or nil,
		loaded = magazine and math.clamp(loaded, 0, magazine) or nil,
	}
end

-- The inventory that was saved. What does not fit where it was, because the game has changed,
-- goes to the stash.
local function fromSaved(saved)
	local inventory, misplaced = { Equipment = {} }, {}
	local function read(container, size)
		local contents = table.create(size, false)
		for slot, value in ipairs(type(saved[container]) == "table" and saved[container] or {}) do
			local entry = readEntry(value)
			if entry and slot <= size
				and (container == "Stash" or InventoryLayout.Accepts(container, slot, entry.id, inventory.Equipment)) then
				contents[slot] = entry
			elseif entry then
				table.insert(misplaced, entry)
			end
		end
		inventory[container] = contents
	end
	read("Stash", InventoryLayout.STASH_SLOTS)
	read("Equipment", InventoryLayout.SIZES.Equipment)
	for container, size in pairs(InventoryLayout.SIZES) do
		if container ~= "Equipment" then
			read(container, size) -- What it takes depends on the equipment.
		end
	end
	for _, entry in ipairs(misplaced) do
		local spot = emptySpot(inventory, true)
		if spot then
			spot.contents[spot.slot] = entry
		else
			warn("PlayerInventory: no room for a saved " .. entry.id)
		end
	end
	return inventory
end

local function toSave(inventory)
	local data = { Stash = inventory.Stash }
	for container in pairs(InventoryLayout.SIZES) do
		data[container] = inventory[container]
	end
	return data
end

local function save(player)
	local inventory = inventories[player]
	if inventory then
		PlayerData.Save(player, toSave(inventory))
	end
end

-------------------------------------------------------------------------------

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
		changed, message = storeAll(inventory, "Crate", false)
	elseif action == "StoreAll" then
		changed, message = storeEverything(inventory)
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

-- Calls listener(player) when a player leaves, in time to change what is saved: it cannot yield.
-- Not when it is the server that closes.
function PlayerInventory.OnLeaving(listener)
	table.insert(leavingListeners, listener)
end

-- Shows the player a short message.
function PlayerInventory.Notify(player, message)
	send(player, message)
end

-- Starts looting a crate: { rarity, title, hitbox (the part it is in), contents, onChanged() }.
function PlayerInventory.OpenCrate(player, crate)
	local inventory = inventories[player]
	if inventory then
		inventory.crate = crate
		send(player)
	end
end

-- Opens their stash, at the vault with that hitbox.
function PlayerInventory.OpenVault(player, hitbox)
	local inventory = inventories[player]
	if inventory then
		PlayerInventory.OpenCrate(player, {
			isVault = true,
			title = "Vault",
			hitbox = hitbox,
			contents = inventory.Stash,
			onChanged = function() end,
		})
	end
end

function PlayerInventory.CloseCrate(player)
	local inventory = inventories[player]
	if inventory and inventory.crate then
		local wasVault = isAtVault(inventory)
		inventory.crate = nil
		send(player)
		if wasVault then
			save(player)
		end
	end
end

-- The crate the player is looting, or nil.
function PlayerInventory.GetCrate(player)
	local inventory = inventories[player]
	return inventory and inventory.crate
end

-- What the player wears: { entry or false... }, or nil.
function PlayerInventory.GetEquipment(player)
	local inventory = inventories[player]
	return inventory and inventory.Equipment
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

-- Calls fn(contents, slot, entry) for each item with that id that the player carries.
local function eachCarried(inventory, itemId, fn)
	for _, container in ipairs({ "Hotbar", table.unpack(InventoryLayout.STORAGE) }) do
		for slot, entry in ipairs(inventory[container]) do
			if entry and entry.id == itemId then
				fn(inventory[container], slot, entry)
			end
		end
	end
end

-- How many units of an item the player carries.
function PlayerInventory.Count(player, itemId)
	local inventory, total = inventories[player], 0
	if inventory then
		eachCarried(inventory, itemId, function(_, _, entry)
			total += entry.amount or 1
		end)
	end
	return total
end

-- Puts up to that many shots in a weapon of the player (what is in some slot of theirs), from
-- the ammo they carry.
function PlayerInventory.Load(player, weapon, most)
	local inventory = inventories[player]
	local attack = ItemCatalog.ITEMS[weapon.id].attack
	local loaded = ItemCatalog.GetLoaded(weapon)
	local goal = math.min(attack.magazine, loaded + most)
	if not inventory then
		return
	end
	eachCarried(inventory, attack.ammo, function(contents, slot, entry)
		local taken = math.min(goal - loaded, entry.amount)
		loaded += taken
		entry.amount -= taken
		if entry.amount == 0 then
			contents[slot] = false
		end
	end)
	weapon.loaded = loaded
	send(player)
end

-- Spends a shot of a weapon of the player. Returns whether it had any.
function PlayerInventory.Shoot(player, weapon)
	local inventory, loaded = inventories[player], ItemCatalog.GetLoaded(weapon)
	if not inventory or loaded == 0 then
		return false
	end
	weapon.loaded = loaded - 1
	if not inventory.shooting then
		inventory.shooting = true
		task.delay(SHOTS_SECONDS, function()
			inventory.shooting = false
			if inventories[player] == inventory then
				send(player)
			end
		end)
	end
	return true
end

-- Gives something to the player, where they carry loot or on top of what they have of it at
-- hand. What does not fit is left in `entry`. Returns whether it all did.
function PlayerInventory.Give(player, entry)
	local inventory = inventories[player]
	if not inventory then
		return false
	end
	local news = ("+%d %s"):format(entry.amount or 1, ItemCatalog.ITEMS[entry.id].name)
	local from = { container = "Crate", slot = 1, contents = { entry } }
	for slot, other in ipairs(inventory.Hotbar) do
		if stackRoom(entry, other) > 0 then
			move(inventory, from, { container = "Hotbar", slot = slot, contents = inventory.Hotbar })
		end
	end
	if from.contents[1] then
		store(inventory, from, false)
	end
	local fits = not from.contents[1]
	send(player, fits and news or FULL, fits)
	return fits
end

-- Takes from the player everything they carry. Returns it as a list.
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
	save(player)
	return entries
end

-- Waits until what the player has is loaded, or they leave.
function PlayerInventory.WaitUntilLoaded(player)
	while not inventories[player] and player.Parent == Players do
		task.wait()
	end
end

local function onPlayerAdded(player)
	local saved = PlayerData.Load(player)
	if player.Parent ~= Players then
		PlayerData.Leave(player, saved)
		return
	end
	inventories[player] = fromSaved(saved or {})
	send(player, not saved and NOT_LOADED or nil)
end

local function onPlayerLeft(player)
	local inventory = inventories[player]
	if inventory then
		for _, listener in ipairs(isClosing and {} or leavingListeners) do
			listener(player)
		end
		inventories[player] = nil
		PlayerData.Leave(player, toSave(inventory))
	end
end

function PlayerInventory.Start()
	actionRemote = ReplicatedStorage:WaitForChild("InventoryAction")
	stateRemote = ReplicatedStorage:WaitForChild("InventoryState")
	actionRemote.OnServerEvent:Connect(onAction)
	Players.PlayerAdded:Connect(onPlayerAdded)
	Players.PlayerRemoving:Connect(onPlayerLeft)
	for _, player in ipairs(Players:GetPlayers()) do
		task.spawn(onPlayerAdded, player)
	end
	game:BindToClose(function()
		isClosing = true
		for player in pairs(inventories) do
			onPlayerLeft(player)
		end
	end)
	task.spawn(function()
		while true do
			task.wait(SAVE_SECONDS)
			for _, player in ipairs(Players:GetPlayers()) do
				save(player)
				task.wait()
			end
		end
	end)
end

return PlayerInventory
