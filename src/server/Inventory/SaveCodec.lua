-- Compatibility with existing saves and legacy equipment and currency layouts.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Currencies = require(Shared:WaitForChild("Currencies"))
local GearColors = require(Shared:WaitForChild("GearColors"))
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local WeaponBuild = require(Shared:WaitForChild("WeaponBuild"))
local Slots = require(script.Parent.Slots)
local START_MONEY = { Virions = 150 } -- TODO: decision pending.
local OLD_EQUIPMENT_SLOTS, OLD_CHEST_SLOT = 9, 4
-- Skills make some stacks and magazines bigger. The most, to know whether what was saved makes sense.
local MEDICAL, MOST_SKILL = "Medical", 2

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
		color = GearColors.Read(id, saved.color),
	}
	if ItemCatalog.HasTiers(id) and type(saved.tier) == "number" and saved.tier > 1 then
		entry.tier = math.min(math.floor(saved.tier), ItemCatalog.MostTier(id))
	end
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
	read("Stash", InventoryLayout.StashSize(inventory.record.vaultLevel))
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
		local spot = Slots.emptySpot(inventory, true, entry)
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

return {
	fromSaved = fromSaved,
	toSave = toSave,
}
