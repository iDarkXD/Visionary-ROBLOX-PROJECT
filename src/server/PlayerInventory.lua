--[[
	PlayerInventory (ModuleScript, server only)

	What each player carries, and their stash: what they keep in the vault. Clients only ask for
	changes, through the RemoteEvent InventoryAction; everything is checked here and the result
	is sent back through InventoryState. An item in a slot is { id, rarity?, amount? (if it
	stacks), loaded? (the shots in a weapon: see ItemCatalog.GetLoaded), build? (what a weapon or
	a piece of gear has on it: see WeaponBuild) }; an empty slot is false. The containers are explained in InventoryLayout.

	It is all saved from one visit to the next (see PlayerData). Whoever dies loses what they
	carry, but not their stash (see DeathLoot), nor their money (see Currencies).

	InventoryAction, from the client:
		"Move", fromContainer, fromSlot, toContainer, toSlot
		"Quick", container, slot    equips it, or puts it where loot is carried; with the vault
		                            open, from where loot is carried to the vault
		"TakeAll", crate            everything in it, to where loot is carried
		"StoreAll"                  from there to the vault, if it is open
		"Sort"                      puts in order what they carry there
		"Drop", container, slot     leaves it on the ground, in a bag
		"CloseVault"

	InventoryState, to the client: state, message?, isGood? (it is good news). The state has each
	container of InventoryLayout, and besides:
		Crates    a list of { key (its name as a container), title, rarity, contents }
		atVault   whether the vault is open
		show      the container that the player has just opened, to show it to them
		wallet    { earned = { [currency] = amount }, spent = the same,
		          log = { { currency, amount, what, at }... } }, only if it has changed
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Currencies = require(Shared:WaitForChild("Currencies"))
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Perks = require(Shared:WaitForChild("Perks"))
local WeaponBuild = require(Shared:WaitForChild("WeaponBuild"))
local PlayerData = require(script.Parent.PlayerData)

local PlayerInventory = {}

local FULL, VAULT_FULL = "Inventory full", "The vault is full"
local POCKETS_FULL = "No room for what is in its pockets"
local NOT_LOADED = "Your things could not be loaded. What you get this time will not be saved"
local START_MONEY = { Virions = 150 } -- TODO: decision pending.
local SAVE_SECONDS = 120
local OLD_EQUIPMENT_SLOTS, OLD_CHEST_SLOT = 9, 4
-- Skills make some stacks and magazines bigger. The most, to know whether what was saved makes sense.
local MEDICAL, MOST_SKILL = "Medical", 2
local SHOTS_SECONDS = 0.2 -- How often, at most, the player is told about the shots they make.
-- Of what the player earns and spends: how much is remembered, and the seconds between two things
-- of the same kind to count as one.
local LOG_LENGTH, LOG_TOGETHER = 30, 120

-- [player] = { player, [container] = { entry or false... }, Stash = the same, crates (the ones they can
-- reach: see SetCrates), vault (the hitbox of the one they have open), money ({ [currency] =
-- amount }), wallet (see the state), hasNewWallet, record (see GetRecord) }, once loaded.
local inventories = {}
local listeners, leavingListeners = {}, {}
local isClosing = false -- The server.
local placeBag -- See OnDropped.
local actionRemote, stateRemote

-- isGood: the message is good news. show: a container that they have just opened.
local function send(player, message, isGood, show)
	local inventory = inventories[player]
	if not inventory then
		return
	end
	local state = {
		Crates = {},
		Stash = inventory.Stash,
		atVault = inventory.vault ~= nil,
		show = show,
		wallet = inventory.hasNewWallet and inventory.wallet or nil,
	}
	inventory.hasNewWallet = false
	for _, crate in ipairs(inventory.crates) do
		table.insert(state.Crates, { key = crate.key, title = crate.title, rarity = crate.rarity, contents = crate.contents })
	end
	for container in pairs(InventoryLayout.SIZES) do
		state[container] = inventory[container]
	end
	stateRemote:FireClient(player, state, message, isGood)
	for _, listener in ipairs(listeners) do
		task.spawn(listener, player)
	end
end

-- The crate with that name, if the player can reach it.
local function crateNamed(inventory, container)
	for _, crate in ipairs(inventory.crates) do
		if crate.key == container then
			return crate
		end
	end
	return nil
end

local function contentsOf(inventory, container)
	if container == "Stash" then
		return inventory.vault and inventory.Stash
	elseif InventoryLayout.SIZES[container] then
		return inventory[container]
	end
	local crate = crateNamed(inventory, container)
	return crate and crate.contents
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
local function stackRoom(inventory, entry, other)
	local item = ItemCatalog.ITEMS[entry.id]
	local stack = item.stack
	if not stack or not other or other.id ~= entry.id or other.rarity ~= entry.rarity then
		return 0
	end
	if item.category == MEDICAL then
		stack = math.floor(stack * (1 + Perks.Share(inventory.player, "Med Bag")))
	end
	return math.max(0, stack - other.amount)
end

-- Whether `entry` fits where that spot is without going over the weight that place is for.
local function isLightFor(inventory, spot, entry)
	local most = InventoryLayout.MostWeight(spot.container, inventory.Equipment, inventory.player)
	return InventoryLayout.GetWeight(spot.contents) + ItemCatalog.GetWeight(entry) <= most
end

-- Calls fn(spot) for each slot where the player can carry loot, or for those of the vault,
-- until it returns true.
local function eachSpot(inventory, ofVault, fn)
	if ofVault then
		for slot = 1, #inventory.Stash do
			if fn({ container = "Stash", slot = slot, contents = inventory.Stash }) then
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

-- One that `entry` is not too heavy for, if there is any.
local function emptySpot(inventory, ofVault, entry)
	local light, heavy
	eachSpot(inventory, ofVault, function(spot)
		if not spot.contents[spot.slot] then
			light = isLightFor(inventory, spot, entry) and spot or nil
			heavy = heavy or spot
		end
		return light ~= nil
	end)
	return light or heavy
end

-- After changing clothes, moves what was in pockets that are gone to wherever it fits.
-- Returns false, leaving everything as it was, if it does not fit.
local function settlePockets(inventory)
	local moves = {}
	-- Returns whether it fits somewhere else.
	local function moveOut(contents, slot)
		local entry = contents[slot]
		local spot = emptySpot(inventory, false, entry)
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
	if not entry or (from.contents == to.contents and from.slot == to.slot) or not accepts(inventory, to, entry) then
		return false
	end

	local other = to.contents[to.slot]
	local stacked = stackRoom(inventory, entry, other)
	if stacked > 0 then
		local moved = math.min(stacked, entry.amount)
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
-- the first empty slots, better where it is not too heavy.
local function store(inventory, from, inVault)
	local changed, reason = false, nil
	local function try(isFor)
		eachSpot(inventory, inVault, function(spot)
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
		return stackRoom(inventory, entry, other) > 0
	end)
	try(function(entry, other, spot)
		return not other and isLightFor(inventory, spot, entry)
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
		if stackRoom(inventory, entry, spot.contents[spot.slot]) > 0 then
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
	if inventory.vault then
		for _, container in ipairs(InventoryLayout.STORAGE) do
			local moved, why = storeAll(inventory, container, true)
			changed = moved or changed
			reason = reason or why
		end
	end
	return changed, reason
end

-- What the player carries in a slot, to the ground: to an open bag next to them, or to a new one.
-- Returns whether it could be done, why not, and the container where it is if it is not new.
local function drop(player, inventory, from)
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	if not InventoryLayout.SIZES[from.container] or not humanoid or humanoid.Health <= 0 then
		return false -- It is not on them, or there is nobody to drop it.
	end
	for _, crate in ipairs(inventory.crates) do
		local slot = crate.isBag and crate.contents and table.find(crate.contents, false)
		if slot then
			local changed, why = move(inventory, from, { container = crate.key, slot = slot, contents = crate.contents })
			return changed, why, crate.key
		end
	end
	local entries = { false }
	local changed, why = move(inventory, from, { container = InventoryLayout.CRATE, slot = 1, contents = entries })
	if changed then
		placeBag(player, entries)
	end
	return changed, why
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
				local moved = entry and math.min(stackRoom(inventory, entry, other), entry.amount or 0) or 0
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

------------------------------------------------------------------------------- Saving

-- What was saved in a slot, as long as it still makes sense.
local function readEntry(saved)
	local id = type(saved) == "table" and (ItemCatalog.RENAMED[saved.id] or saved.id)
	local item = id and ItemCatalog.ITEMS[id]
	if not item then
		return nil
	end
	local amount = type(saved.amount) == "number" and math.floor(saved.amount) or 1
	local entry = {
		id = id,
		rarity = ItemCatalog.RARITIES[saved.rarity] and saved.rarity or nil,
		amount = item.stack and math.clamp(amount, 1, item.stack * (item.category == MEDICAL and MOST_SKILL or 1)) or nil,
		build = WeaponBuild.Read(id, saved.build),
	}
	local attack = ItemCatalog.GetAttack(entry)
	local magazine = attack and attack.magazine
	local loaded = type(saved.loaded) == "number" and math.floor(saved.loaded) or magazine
	entry.loaded = magazine and math.clamp(loaded, 0, magazine * MOST_SKILL) or nil
	return entry
end

local function readWallet(saved)
	saved = type(saved) == "table" and saved or {}
	local wallet = { earned = {}, spent = {}, log = {} }
	for _, name in ipairs({ "earned", "spent" }) do
		for _, currency in ipairs(Currencies.LIST) do
			wallet[name][currency.id] = type(saved[name]) == "table" and tonumber(saved[name][currency.id]) or 0
		end
		if type(saved[name]) == "number" then
			wallet[name].Virions = saved[name] -- From when there was only that.
		end
	end
	for _, line in ipairs(type(saved.log) == "table" and saved.log or {}) do
		if type(line) == "table" and type(line.amount) == "number" and type(line.what) == "string" and type(line.at) == "number" then
			line.currency = Currencies.BY_ID[line.currency] and line.currency or "Virions"
			table.insert(wallet.log, line)
		end
	end
	return wallet
end

local function readMoney(saved)
	local amounts = type(saved.money) == "table" and saved.money or { Virions = saved.cash }
	local money = {}
	for _, currency in ipairs(Currencies.LIST) do
		local amount = amounts[currency.id]
		money[currency.id] = type(amount) == "number" and math.max(0, math.floor(amount)) or START_MONEY[currency.id] or 0
	end
	return money
end

-- The inventory that was saved. What does not fit where it was, because the game has changed,
-- goes to the stash.
local function fromSaved(saved)
	local inventory, misplaced = { Equipment = {}, crates = {}, hasNewWallet = true }, {}
	inventory.money = readMoney(saved)
	inventory.wallet = readWallet(saved.wallet)
	inventory.record = type(saved.record) == "table" and saved.record or {}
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
	-- From when there was a Chest slot, the 4th of 9: what was in it goes somewhere else.
	if type(saved.Equipment) == "table" and #saved.Equipment == OLD_EQUIPMENT_SLOTS then
		saved = table.clone(saved)
		saved.Equipment = table.clone(saved.Equipment)
		local entry = readEntry(table.remove(saved.Equipment, OLD_CHEST_SLOT))
		if entry then
			table.insert(misplaced, entry)
		end
	end
	read("Equipment", InventoryLayout.SIZES.Equipment)
	for container, size in pairs(InventoryLayout.SIZES) do
		if container ~= "Equipment" then
			read(container, size) -- What it takes depends on the equipment.
		end
	end
	for _, entry in ipairs(misplaced) do
		local spot = emptySpot(inventory, true, entry)
		if spot then
			spot.contents[spot.slot] = entry
		else
			warn("PlayerInventory: no room for a saved " .. entry.id)
		end
	end
	return inventory
end

local function toSave(inventory)
	local data = { Stash = inventory.Stash, money = inventory.money, wallet = inventory.wallet, record = inventory.record }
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

-- What is in one of those containers, if it is a crate, has changed: everybody around it sees it.
local function tellOfCrates(player, containers)
	for container in pairs(containers) do
		local crate = crateNamed(inventories[player], container)
		if crate then
			for other, inventory in pairs(inventories) do
				if other ~= player and table.find(inventory.crates, crate) then
					send(other)
				end
			end
			crate.onChanged()
		end
	end
end

local function onAction(player, action, container, slot, toContainer, toSlot)
	local inventory = inventories[player]
	if not inventory then
		return
	elseif action == "CloseVault" then
		PlayerInventory.CloseVault(player)
		return
	end

	local changed, message
	if action == "TakeAll" then
		if crateNamed(inventory, container) then
			changed, message = storeAll(inventory, container, false)
		end
	elseif action == "StoreAll" then
		changed, message = storeEverything(inventory)
	elseif action == "Sort" then
		changed = sort(inventory)
	else
		local from = readSpot(inventory, container, slot)
		if not from then
			return
		elseif action == "Quick" then
			changed, message = quickMove(inventory, from)
		elseif action == "Drop" then
			changed, message, toContainer = drop(player, inventory, from)
		elseif action == "Move" then
			local to = readSpot(inventory, toContainer, toSlot)
			if to then
				changed, message = move(inventory, from, to)
			end
		end
	end

	if changed then
		local taking = action == "TakeAll" or action == "Quick"
			or (action == "Move" and InventoryLayout.SIZES[toContainer] ~= nil)
		if taking and player.Character and crateNamed(inventory, container) then
			player.Character:SetAttribute("PickedUpAt", workspace:GetServerTimeNow())
		end
		tellOfCrates(player, { [container or ""] = true, [toContainer or ""] = true })
	end
	if changed or message then
		send(player, message)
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

-- place(player, entries) is how what a player drops is left on the ground (see Drops).
function PlayerInventory.OnDropped(place)
	placeBag = place
end

-- Shows the player a short message. isGood: it is good news.
function PlayerInventory.Notify(player, message, isGood)
	send(player, message, isGood)
end

local function areSame(list, other)
	if #list ~= #other then
		return false
	end
	for i, value in ipairs(list) do
		if value ~= other[i] then
			return false
		end
	end
	return true
end

-- The crates that the player can take things from, and leave them in: a list of { key (a name of
-- its own, that starts with InventoryLayout.CRATE), title, rarity, contents, onChanged() }.
function PlayerInventory.SetCrates(player, crates)
	local inventory = inventories[player]
	if inventory and not areSame(inventory.crates, crates) then
		inventory.crates = crates
		send(player)
	end
end

-- Opens their inventory, with that container in sight.
function PlayerInventory.Show(player, container)
	send(player, nil, nil, container)
end

-- Opens their stash, at the vault with that hitbox.
function PlayerInventory.OpenVault(player, hitbox)
	local inventory = inventories[player]
	if inventory then
		inventory.vault = hitbox
		if player.Character then
			player.Character:SetAttribute("VaultUsing", workspace:GetServerTimeNow())
		end
		PlayerInventory.Show(player, "Stash")
	end
end

function PlayerInventory.CloseVault(player)
	local inventory = inventories[player]
	if inventory and inventory.vault then
		inventory.vault = nil
		if player.Character then
			player.Character:SetAttribute("VaultUsing", nil)
			player.Character:SetAttribute("VaultClosing", workspace:GetServerTimeNow())
		end
		send(player)
		save(player)
	end
end

-- The hitbox of the vault that the player has open, or nil.
function PlayerInventory.GetVault(player)
	local inventory = inventories[player]
	return inventory and inventory.vault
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

-- Takes that many units of an item from the player. Returns whether they had them.
function PlayerInventory.Take(player, itemId, amount)
	if PlayerInventory.Count(player, itemId) < amount then
		return false
	end
	eachCarried(inventories[player], itemId, function(contents, slot, entry)
		local taken = math.min(amount, entry.amount or 1)
		amount -= taken
		if taken == (entry.amount or 1) then
			contents[slot] = false
		else
			entry.amount -= taken
		end
	end)
	send(player)
	return true
end

-- Takes one unit of an item from what the player carries or, if there is none, from their stash. Returns
-- whether there was any.
function PlayerInventory.TakeOne(player, itemId)
	if PlayerInventory.Take(player, itemId, 1) then
		return true
	end
	local stash = inventories[player] and inventories[player].Stash or {}
	for slot, entry in ipairs(stash) do
		if entry and entry.id == itemId then
			if (entry.amount or 1) > 1 then
				entry.amount -= 1
			else
				stash[slot] = false
			end
			send(player)
			return true
		end
	end
	return false
end

-- Takes from the player what they carry in a slot, if it is that item. Returns it, or nil.
function PlayerInventory.TakeFrom(player, container, slot, itemId)
	local inventory = inventories[player]
	local isCarried = container == "Hotbar" or InventoryLayout.IsStorage(container)
	local spot = inventory and isCarried and readSpot(inventory, container, slot)
	local entry = spot and spot.contents[spot.slot]
	if not entry or entry.id ~= itemId then
		return nil
	end
	spot.contents[spot.slot] = false
	send(player)
	return entry
end

-- What the player carries or wears in a slot, if it is that item; or nil. It must not be changed:
-- see SetBuild.
function PlayerInventory.GetCarried(player, container, slot, itemId)
	local inventory = inventories[player]
	local isCarried = container == "Hotbar" or container == "Equipment" or InventoryLayout.IsStorage(container)
	local spot = inventory and isCarried and readSpot(inventory, container, slot)
	local entry = spot and spot.contents[spot.slot]
	return entry and entry.id == itemId and entry or nil
end

-- Puts up to that many shots in a weapon of the player (what is in some slot of theirs), from
-- the ammo they carry.
function PlayerInventory.Load(player, weapon, most)
	local inventory = inventories[player]
	local attack = ItemCatalog.GetAttack(weapon)
	local loaded = ItemCatalog.GetLoaded(weapon)
	local goal = math.min(math.max(loaded, Perks.Magazine(player, attack)), loaded + most)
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
	weapon.loaded = loaded - (Perks.Roll(player, "Thrifty") and 0 or 1)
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

-- Where they carry loot, or on top of what they have of it at hand. Returns why not all of it,
-- if that is so.
local function give(inventory, entry)
	local from = { container = InventoryLayout.CRATE, slot = 1, contents = { entry } }
	for slot, other in ipairs(inventory.Hotbar) do
		if stackRoom(inventory, entry, other) > 0 then
			move(inventory, from, { container = "Hotbar", slot = slot, contents = inventory.Hotbar })
		end
	end
	local _, reason
	if from.contents[1] then
		_, reason = store(inventory, from, false)
	end
	return reason
end

-- Gives the player a list of things. What does not fit is left in it. Returns whether it all did.
-- `extra`, if there is any, is told with the news.
function PlayerInventory.GiveAll(player, entries, extra)
	local inventory = inventories[player]
	if not inventory then
		return false
	end
	local news, problem = { extra }, nil
	for i = #entries, 1, -1 do
		local entry = entries[i]
		local had = entry.amount or 1
		local reason = give(inventory, entry)
		local fits = not reason
		problem = reason or problem
		local given = fits and had or had - (entry.amount or 1)
		if fits then
			table.remove(entries, i)
		end
		if given > 0 then
			table.insert(news, ("+%d %s"):format(given, ItemCatalog.ITEMS[entry.id].name))
		end
	end
	local fits = #entries == 0
	send(player, problem or table.concat(news, "   "), fits)
	return fits
end

-- The same with one thing.
function PlayerInventory.Give(player, entry)
	return PlayerInventory.GiveAll(player, { entry })
end

-- Changes what a weapon or a piece of gear that the player carries or wears has on it (see
-- WeaponBuild). What does not fit in its pockets or its magazine any more goes somewhere else; if
-- there is no room for it, nothing changes. Returns whether it did.
function PlayerInventory.SetBuild(player, container, slot, itemId, build)
	local inventory = inventories[player]
	local old = PlayerInventory.GetCarried(player, container, slot, itemId)
	if not old then
		return false
	end
	local contents = readSpot(inventory, container, slot).contents
	-- Another table, so that what holds the old one lets it go (one in the hand is put away).
	local new = table.clone(old)
	new.build = build
	contents[slot] = new
	if container == "Equipment" and not settlePockets(inventory) then
		contents[slot] = old
		return false
	end
	local attack = ItemCatalog.GetAttack(new)
	local most = attack and attack.magazine and Perks.Magazine(player, attack)
	if most and new.loaded and new.loaded > most then
		local left = { id = attack.ammo, amount = new.loaded - most }
		new.loaded = most
		give(inventory, left)
	end
	send(player)
	return true
end

-- currency: the id of one (see Currencies).
function PlayerInventory.GetMoney(player, currency)
	local inventory = inventories[player]
	return inventory and inventory.money[currency] or 0
end

-- Gives money to the player, or takes it if `amount` is negative. `what`: what for, for them to
-- read. Returns false, without doing it, if they do not have that much.
function PlayerInventory.AddMoney(player, currency, amount, what)
	local inventory = inventories[player]
	if not inventory or inventory.money[currency] + amount < 0 then
		return false
	end
	inventory.money[currency] += amount
	player:SetAttribute(currency, inventory.money[currency])

	local wallet, now = inventory.wallet, os.time()
	wallet.earned[currency] += math.max(0, amount)
	wallet.spent[currency] += math.max(0, -amount)
	local last = wallet.log[1]
	if last and last.currency == currency and last.what == what and (last.amount > 0) == (amount > 0) and now - last.at < LOG_TOGETHER then
		last.amount += amount
		last.at = now
	elseif amount ~= 0 then
		table.insert(wallet.log, 1, { currency = currency, amount = amount, what = what, at = now })
		wallet.log[LOG_LENGTH + 1] = nil
	end
	inventory.hasNewWallet = true
	send(player)
	return true
end

-- What others want to keep of the player, saved with what they carry: a table they can change. Nil
-- until it is loaded.
function PlayerInventory.GetRecord(player)
	local inventory = inventories[player]
	return inventory and inventory.record
end

-- Takes from the player everything they carry. Returns it as a list.
function PlayerInventory.Empty(player)
	local inventory = inventories[player]
	local entries = {}
	if not inventory then
		return entries
	end
	inventory.vault = nil
	if player.Character then player.Character:SetAttribute("VaultUsing", nil) end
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
	inventories[player].player = player
	for currency, amount in pairs(inventories[player].money) do
		player:SetAttribute(currency, amount)
	end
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
