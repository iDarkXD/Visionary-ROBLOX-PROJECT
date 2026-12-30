local Guard = require(script.Parent.Guard)
--[[
	PlayerInventory (ModuleScript, server only)

	What each player carries, and their stash: what they keep in the vault. Clients only ask for
	changes, through the RemoteEvent InventoryAction; everything is checked here and the result
	is sent back through InventoryState. An item in a slot is { id, rarity?, amount? (if it
	stacks), loaded? (the shots in a weapon: see ItemCatalog.GetLoaded), luck? and freeAt? (which of
	them take no ammo: see Shoot), build? (what a weapon or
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
		"GrowVault"                 more slots in the vault (see InventoryLayout.VaultUpgrade)

	InventoryState, to the client: state, message?, isGood? (it is good news). The state has each
	container of InventoryLayout, and besides:
		Crates    a list of { key (its name as a container), title, rarity, contents }
		atVault   whether the vault is open
		vaultLevel  how many times their vault has grown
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
local Slots = require(script.Parent.Inventory.Slots)
local Transfers = require(script.Parent.Inventory.Transfers)
local SaveCodec = require(script.Parent.Inventory.SaveCodec)
local PlayerData = require(script.Parent.PlayerData)

local PlayerInventory = {}

local NOT_LOADED = "Your things could not be loaded. What you get this time will not be saved"
-- Growing the vault (see growVault).
local VAULT_PRICE = "Press Grow again to pay %s Virions. It is free once you have %d kills (you have %d)"
local VAULT_POOR = "You need %s Virions, or %d kills, to make the vault grow"
local VAULT_GREW, VAULT_BIGGEST = "The vault has grown: %d slots", "The vault cannot grow any more"
local SURE_SECONDS = 4

local SAVE_SECONDS = 120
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
		vaultLevel = inventory.record.vaultLevel or 0,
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
			local changed, why = Transfers.move(inventory, from, { container = crate.key, slot = slot, contents = crate.contents })
			return changed, why, crate.key
		end
	end
	local entries = { false }
	local changed, why = Transfers.move(inventory, from, { container = InventoryLayout.CRATE, slot = 1, contents = entries })
	if changed then
		placeBag(player, entries)
	end
	return changed, why
end

local function save(player)
	local inventory = inventories[player]
	if inventory then
		PlayerData.Save(player, SaveCodec.toSave(inventory))
	end
end

-------------------------------------------------------------------------------

-- What is in one of those containers, if it is a crate, has changed: everybody around it sees it.
local function tellOfCrates(player, containers)
	for container in pairs(containers) do
		local crate = Slots.crateNamed(inventories[player], container)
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

-- Makes the vault grow, while the player is at one: free with enough kills, or for Virions, if
-- they press twice. Returns a message for them.
local function growVault(player, inventory)
	local level = inventory.record.vaultLevel or 0
	local upgrade = InventoryLayout.VaultUpgrade(level)
	if not inventory.vault then
		return nil
	elseif not upgrade then
		return VAULT_BIGGEST
	end
	local kills, now = player:GetAttribute("StatKills") or 0, os.clock()
	if kills < upgrade.kills then
		if now - (inventory.vaultAskedAt or -math.huge) > SURE_SECONDS then
			inventory.vaultAskedAt = now
			return VAULT_PRICE:format(Currencies.Write(upgrade.virions), upgrade.kills, kills)
		elseif not PlayerInventory.AddMoney(player, "Virions", -upgrade.virions, "Vault") then
			inventory.vaultAskedAt = nil
			return VAULT_POOR:format(Currencies.Write(upgrade.virions), upgrade.kills)
		end
	end
	inventory.vaultAskedAt = nil
	inventory.record.vaultLevel = level + 1
	for _ = 1, InventoryLayout.StashSize(level + 1) - #inventory.Stash do
		table.insert(inventory.Stash, false)
	end
	return VAULT_GREW:format(#inventory.Stash), true
end

local function onAction(player, action, container, slot, toContainer, toSlot)
	if type(action) ~= "string" or (container ~= nil and type(container) ~= "string")
		or (toContainer ~= nil and type(toContainer) ~= "string") then return end
	local inventory = inventories[player]
	if not inventory then
		return
	elseif action == "CloseVault" then
		PlayerInventory.CloseVault(player)
		return
	elseif inventory.vault and (not inventory.vault:IsDescendantOf(workspace) or not Guard.Near(player,inventory.vault.Position,18)) then
		PlayerInventory.CloseVault(player)
		return
	elseif action == "GrowVault" then
		local message, isGood = growVault(player, inventory)
		if message then
			send(player, message, isGood)
		end
		return
	end

	local changed, message
	if action == "TakeAll" then
		if Slots.crateNamed(inventory, container) then
			changed, message = Transfers.storeAll(inventory, container, false)
		end
	elseif action == "StoreAll" then
		changed, message = Transfers.storeEverything(inventory)
	elseif action == "Sort" then
		changed = Transfers.sort(inventory)
	else
		local from = Slots.readSpot(inventory, container, slot)
		if not from then
			return
		elseif action == "Quick" then
			changed, message = Transfers.quickMove(inventory, from)
		elseif action == "Drop" then
			changed, message, toContainer = drop(player, inventory, from)
		elseif action == "Move" then
			local to = Slots.readSpot(inventory, toContainer, toSlot)
			if to then
				changed, message = Transfers.move(inventory, from, to)
			end
		end
	end

	if changed then
		local taking = action == "TakeAll" or action == "Quick"
			or (action == "Move" and InventoryLayout.SIZES[toContainer] ~= nil)
		if taking and player.Character and Slots.crateNamed(inventory, container) then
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
function PlayerInventory.Refresh(player)
	send(player)
end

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
	if type(amount)~="number" or amount%1~=0 or amount<=0 or not inventories[player] then return false end
	if PlayerInventory.Count(player, itemId) < amount then
		return false
	end
	eachCarried(inventories[player], itemId, function(contents, slot, entry)
		if amount == 0 then
			return -- Already taken: the rest stays.
		end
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
	local spot = inventory and isCarried and Slots.readSpot(inventory, container, slot)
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
	local spot = inventory and isCarried and Slots.readSpot(inventory, container, slot)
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
	weapon.luck, weapon.freeAt = math.random(1, 2 ^ 20), nil -- Which shots take no ammo (see Shoot).
	send(player)
end

-- Spends a shot of a weapon of the player. Returns whether it had any.
function PlayerInventory.Shoot(player, weapon)
	local inventory, loaded = inventories[player], ItemCatalog.GetLoaded(weapon)
	if not inventory or loaded == 0 then
		return false
	end
	-- With so many shots left, one shot at most takes no ammo; it is the same on the client.
	local free = player.Character:GetAttribute("OpsAmmo") or weapon.freeAt ~= loaded and Perks.RollAt(player, "Thrifty", weapon.luck or 0, loaded)
	weapon.loaded, weapon.freeAt = free and loaded or loaded - 1, free and loaded or nil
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
	local item = ItemCatalog.ITEMS[entry.id]
	if item and item.stack and not entry.amount then
		entry.amount = 1 -- Things that stack always say how many (made at a station, for one).
	end
	local from = { container = InventoryLayout.CRATE, slot = 1, contents = { entry } }
	for slot, other in ipairs(inventory.Hotbar) do
		if Slots.stackRoom(inventory, entry, other) > 0 then
			Transfers.move(inventory, from, { container = "Hotbar", slot = slot, contents = inventory.Hotbar })
		end
	end
	local _, reason
	if from.contents[1] then
		_, reason = Transfers.store(inventory, from, false)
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
	local contents = Slots.readSpot(inventory, container, slot).contents
	-- Another table, so that what holds the old one lets it go (one in the hand is put away).
	local new = table.clone(old)
	new.build = build
	contents[slot] = new
	if container == "Equipment" and not Transfers.settlePockets(inventory) then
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

-- Takes a weapon or a piece of gear that the player carries or wears to that tier (see
-- ItemCatalog.TierOf). Returns whether it did.
function PlayerInventory.SetTier(player, container, slot, itemId, tier)
	local inventory = inventories[player]
	local old = PlayerInventory.GetCarried(player, container, slot, itemId)
	if not old or not ItemCatalog.HasTiers(itemId) or tier < 1 or tier > ItemCatalog.MostTier(itemId) then
		return false
	end
	local new = table.clone(old) -- Another table, as in SetBuild.
	new.tier = tier > 1 and tier or nil
	Slots.readSpot(inventory, container, slot).contents[slot] = new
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
	if not inventory or type(inventory.money[currency]) ~= "number" or type(amount) ~= "number"
		or amount % 1 ~= 0 or math.abs(amount) > 1e9 or inventory.money[currency] + amount < 0 then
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
function PlayerInventory.OpsCarried(player,repair)
	local inventory=inventories[player]
	if not inventory then return "Not loaded" end
	local lines={}
	for _,container in {"Hotbar","Equipment",table.unpack(InventoryLayout.STORAGE)} do
		for slot,e in ipairs(inventory[container]) do
			if e and (not repair or (e.condition or 100)<100) then
				if repair then e.condition=100 end
				table.insert(lines,("%s %s %s x%d T%d"):format(container,slot,e.id,e.amount or 1,e.tier or 1))
			end
		end
	end
	if repair then send(player) return #lines end
	return #lines>0 and table.concat(lines,"\n") or "Empty"
end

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
	inventories[player] = SaveCodec.fromSaved(saved or {})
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
		PlayerData.Leave(player, SaveCodec.toSave(inventory))
	end
end

function PlayerInventory.Start()
	actionRemote = ReplicatedStorage:WaitForChild("InventoryAction")
	stateRemote = ReplicatedStorage:WaitForChild("InventoryState")
	Guard.Connect(actionRemote, onAction)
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
