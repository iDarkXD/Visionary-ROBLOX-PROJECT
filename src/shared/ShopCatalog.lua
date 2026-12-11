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

-- What one of each thing is worth.
local VALUES = {
	AssaultRifle = 700, PumpShotgun = 380, SniperRifle = 1200, Smg = 420, Pistol = 120, Machete = 60,
	MarksmanRifle = 850, CompactPistol = 190, CombatKnife = 90,
	Flashlight = 45, Grenade = 40,
	CombatHelmet = 150, GasMask = 260, NightVision = 600, FieldShirt = 40, Hoodie = 90, ChestPlate = 320,
	TacticalVest = 420, BulletproofVest = 520, TacticalGloves = 35, Jeans = 40, CamoPants = 90, CargoPants = 220,
	KneePads = 35, LegPlates = 360, CombatBoots = 45, Backpack = 240,
	RifleAmmo = 1.4, PistolAmmo = 0.9, ShotgunShells = 3.5,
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
local STORE_OF = { Weapons = "Armory", Ammo = "Armory", Medical = "Clinic", Gear = "Shop" }
local FOOD = { Food = true, Drink = true } -- By how they are held.

ShopCatalog.STOCK = {
	{ id = "PistolAmmo", amount = 30 },
	{ id = "RifleAmmo", amount = 30 },
	{ id = "ShotgunShells", amount = 10 },
	{ id = "Bandage", amount = 2 },
	{ id = "FirstAidKit", amount = 1 },
	{ id = "CannedFood", amount = 1 },
	{ id = "WaterBottle", amount = 1 },
	{ id = "Flashlight" },
	{ id = "Machete" },
	{ id = "CombatKnife" },
	{ id = "Pistol" },
	{ id = "CompactPistol" },
	{ id = "PumpShotgun" },
	{ id = "Smg" },
	{ id = "AssaultRifle" },
	{ id = "MarksmanRifle" },
	{ id = "SniperRifle" },
	{ id = "FieldShirt" },
	{ id = "Jeans" },
	{ id = "CombatBoots" },
	{ id = "TacticalGloves" },
	{ id = "KneePads" },
	{ id = "CombatHelmet" },
	{ id = "Backpack" },
	{ id = "ChestPlate" },
	{ id = "TacticalVest" },
}
for _, offer in ipairs(ShopCatalog.STOCK) do
	local item = ItemCatalog.ITEMS[offer.id]
	offer.price = math.ceil(VALUES[offer.id] * (offer.amount or 1))
	offer.store = FOOD[item.hold] and "Canteen" or STORE_OF[item.category] or "Shop"
end

function ShopCatalog.BuyPrice(offer, player)
	return math.ceil(offer.price * (1 - Perks.Share(player, "Bargain")))
end

function ShopCatalog.SellPrice(entry, player)
	local usual = ItemCatalog.ITEMS[entry.id].rarity
	local steps = ItemCatalog.RARITIES[entry.rarity or usual].order - ItemCatalog.RARITIES[usual].order
	local share = SELL_SHARE * (1 + Perks.Share(player, "Haggler"))
	return math.max(1, math.floor(VALUES[entry.id] * (entry.amount or 1) * share * RARITY_FACTOR ^ steps))
end

return ShopCatalog
