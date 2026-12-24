--[[
	ShopCatalog (ModuleScript, shared)

	What the stores of the town sell, what they pay for things, and the Virions they take.

		ShopCatalog.STORES                    -- { [the tag of who runs it (see Shop)] = its name }
		ShopCatalog.STOCK                     -- What they sell: a list of { id, amount?, price, store }.
		ShopCatalog.BuyPrice(offer, player) -> Virions   -- What one of those takes: some pay less.
		ShopCatalog.SellPrice(entry, player) -> Virions  -- What it pays for it, as it is in an inventory.

	TODO: decision pending. All these prices are a first proposal for the team to balance.
]]

local ItemCatalog = require(script.Parent:WaitForChild("ItemCatalog"))
local Perks = require(script.Parent:WaitForChild("Perks"))

local ShopCatalog = {}

local SELL_SHARE = 0.35 -- Of what things are worth.
local RARITY_FACTOR = 1.5 -- What they are worth goes up that many times with each rarity over the usual one.

-- What one of each thing is worth, for the things whose catalog does not say (see the item's value).
local VALUES = {
	Machete = 60, CombatKnife = 90,
	Flashlight = 45, Grenade = 40,
	CombatHelmet = 150, GasMask = 260, NightVision = 600, FieldShirt = 40, Hoodie = 90,
	TacticalVest = 420, BulletproofVest = 520, TacticalGloves = 35, Jeans = 40, CamoPants = 90, CargoPants = 220,
	KneePads = 35, LegPlates = 360, CombatBoots = 45, Backpack = 240,
	FirstAidKit = 90, Bandage = 12, Antidote = 60,
	CannedFood = 15, WaterBottle = 12, WorldMap = 60, CarKey = 90, Radio = 80,
	BranchSpin = 200,
}

ShopCatalog.STORES = {
	Shop = "General Store",
	Armory = "Armory",
	Clinic = "Clinic",
	Canteen = "Canteen",
}
-- Which one sells the things of each category (see ItemCatalog).
local STORE_OF = { Weapons = "Armory", Ammo = "Armory", Attachments = "Armory", Medical = "Clinic", Gear = "Shop" }
local FOOD = { Food = true, Drink = true } -- By how they are held.

ShopCatalog.STOCK = {
	{ id = "Ammo_9x19", amount = 30 },
	{ id = "Ammo_380ACP", amount = 30 },
	{ id = "Ammo_556x45", amount = 30 },
	{ id = "Ammo_762x39", amount = 30 },
	{ id = "Ammo_762x51", amount = 20 },
	{ id = "Ammo_12ga", amount = 10 },
	{ id = "Bandage", amount = 2 },
	{ id = "FirstAidKit", amount = 1 },
	{ id = "CannedFood", amount = 1 },
	{ id = "WaterBottle", amount = 1 },
	{ id = "Flashlight" },
	{ id = "Machete" },
	{ id = "CombatKnife" },
	{ id = "KitchenKnife" },
	{ id = "Dagger" },
	{ id = "ShortSword" },
	{ id = "Katana" },
	{ id = "CampHatchet" },
	{ id = "FireAxe" },
	{ id = "WoodenBat" },
	{ id = "PoliceBaton" },
	{ id = "ClawHammer" },
	{ id = "Sledgehammer" },
	{ id = "FoldingShovel" },
	{ id = "KnifeSpear" },
	{ id = "Glock17" },
	{ id = "WaltherPPK" },
	{ id = "Remington870" },
	{ id = "MP5SD6" },
	{ id = "AK47" },
	{ id = "M4A1" },
	{ id = "M14EBR" },
	{ id = "M24" },
	{ id = "RedDot" },
	{ id = "Holographic" },
	{ id = "Prism4x" },
	{ id = "VerticalGrip" },
	{ id = "Compensator" },
	{ id = "SuppressorPistol" },
	{ id = "ExtendedAR" },
	{ id = "DuctTape", amount = 2 },
	{ id = "ScrapMetal", amount = 5 },
	{ id = "Gunpowder", amount = 5 },
	{ id = "FieldShirt" },
	{ id = "Jeans" },
	{ id = "CombatBoots" },
	{ id = "TacticalGloves" },
	{ id = "KneePads" },
	{ id = "CombatHelmet" },
	{ id = "Backpack" },
	{ id = "TacticalVest" },
}
local function valueOf(id)
	return VALUES[id] or ItemCatalog.ITEMS[id].value or 1
end

for _, offer in ipairs(ShopCatalog.STOCK) do
	local item = ItemCatalog.ITEMS[offer.id]
	assert(item, "ShopCatalog: no item " .. offer.id)
	offer.price = math.ceil(valueOf(offer.id) * (offer.amount or 1))
	offer.store = FOOD[item.hold] and "Canteen" or STORE_OF[item.category] or "Shop"
end

function ShopCatalog.BuyPrice(offer, player)
	return math.ceil(offer.price * (1 - Perks.Share(player, "Bargain")))
end

function ShopCatalog.SellPrice(entry, player)
	local usual = ItemCatalog.ITEMS[entry.id].rarity
	local steps = ItemCatalog.RARITIES[entry.rarity or usual].order - ItemCatalog.RARITIES[usual].order
	local share = SELL_SHARE * (1 + Perks.Share(player, "Haggler"))
	return math.max(1, math.floor(valueOf(entry.id) * (entry.amount or 1) * share * RARITY_FACTOR ^ steps))
end

return ShopCatalog
