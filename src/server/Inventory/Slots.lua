local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Currencies = require(Shared:WaitForChild("Currencies"))
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Perks = require(Shared:WaitForChild("Perks"))
local MEDICAL = "Medical"
local Guard = require(script.Parent.Parent.Guard)
local lootRange = require(Shared.LootChest).SEARCH_DISTANCE

-- The crate with that name, if the player can reach it.
local function crateNamed(inventory, container)
	for _, crate in ipairs(inventory.crates) do
		if crate.key == container and (not inventory.player or (crate.hitbox and crate.hitbox:IsDescendantOf(workspace)
			and Guard.Near(inventory.player,crate.hitbox.Position,lootRange))) then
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

return {
	crateNamed = crateNamed,
	contentsOf = contentsOf,
	readSpot = readSpot,
	accepts = accepts,
	stackRoom = stackRoom,
	isLightFor = isLightFor,
	eachSpot = eachSpot,
	emptySpot = emptySpot,
}
