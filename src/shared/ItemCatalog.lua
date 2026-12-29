--[[
	ItemCatalog (ModuleScript, shared)

	Every item in the game. An item's id is also the name of its 3D model in
	ReplicatedStorage.ItemModels, which is what the stash icons show, unless it says otherwise.
	The firearms are in WeaponCatalog, their accessories and skins in AccessoryCatalog, ammo, food,
	medicine and materials in SupplyCatalog, and the clothes and armor of the kit in GearCatalog:
	they are all here too.

		ItemCatalog.ITEMS[id]
		ItemCatalog.RENAMED[oldId]       -- The id that an item of old saves has now.
		ItemCatalog.NameOf(entry)        -- With its colour, if it is not its own (see GearColors).
		ItemCatalog.GetWeight(entry)
		ItemCatalog.GetLoaded(entry)     -- Shots in a weapon (see WeaponBuild).
		ItemCatalog.GetAttack(entry)     -- Its attack with its accessories (see WeaponBuild).

	TODO: decision pending. The item list is a first proposal for the team to confirm.
]]

local GearColors = require(script.Parent:WaitForChild("GearColors"))

local ItemCatalog = {}

-- From worst to best. `chest` is the model (in ReplicatedStorage) of its loot chests. The
-- rarities with an `accent`, a second colour, also stand out more in the menus.
ItemCatalog.RARITIES = {
	Common = { order = 1, color = Color3.fromRGB(176, 184, 186), chest = "LootChest" },
	Uncommon = { order = 2, color = Color3.fromRGB(80, 235, 100), chest = "LootChest" },
	Rare = { order = 3, color = Color3.fromRGB(70, 170, 255), chest = "LootChest" },
	Epic = { order = 4, color = Color3.fromRGB(180, 80, 255), chest = "LootChest" },
	Legendary = { order = 5, color = Color3.fromRGB(255, 205, 70), chest = "LootChest" },
	Mythic = { order = 6, color = Color3.fromRGB(255, 48, 56), accent = Color3.fromRGB(255, 110, 30), chest = "MythicChest" },
	Outworldly = { order = 7, color = Color3.fromRGB(255, 70, 205), accent = Color3.fromRGB(60, 240, 255), chest = "OutworldlyChest" },
	Godly = { order = 8, color = Color3.fromRGB(255, 236, 190), accent = Color3.fromRGB(255, 150, 30), chest = "GodlyChest" },
}

-- The chests, the spins and the zones have rarities; the items are shown by tier instead, from
-- Tier 1 up: the order of a rarity (see LootTable). The rarity is still the `rarity` of the item,
-- and of the entries that say it.
-- Weapons, clothes and packs (HasTiers) come at Tier 1 and get better at the workshop (see
-- CraftCatalog.TierCost), up to the tier of their rarity (MostTier): an entry says its own in
-- `tier`, 1 if it does not. TierShare is how good it is at its tier: TIER_FLOOR at Tier 1, and all
-- that it can be at the last (see WeaponBuild). The rest of the items are always at their last.
-- TODO: decision pending (balance of the tiers).
ItemCatalog.TIER_FLOOR = 0.7

function ItemCatalog.HasTiers(id)
	local item = ItemCatalog.ITEMS[id]
	return item ~= nil and not item.stack
		and (item.category == "Weapons" and item.attack ~= nil or item.category == "Gear" and item.slot ~= nil)
end

function ItemCatalog.MostTier(id)
	local rarity = ItemCatalog.RARITIES[ItemCatalog.ITEMS[id].rarity]
	return rarity and rarity.order or 1
end

function ItemCatalog.TierOf(entry)
	if ItemCatalog.HasTiers(entry.id) then
		return math.clamp(entry.tier or 1, 1, ItemCatalog.MostTier(entry.id))
	end
	local rarity = ItemCatalog.RARITIES[entry.rarity or ItemCatalog.ITEMS[entry.id].rarity]
	return rarity and rarity.order or 1
end

function ItemCatalog.TierShare(entry)
	local most = ItemCatalog.HasTiers(entry.id) and ItemCatalog.MostTier(entry.id) or 1
	if most <= 1 then
		return 1
	end
	return ItemCatalog.TIER_FLOOR + (1 - ItemCatalog.TIER_FLOOR) * (ItemCatalog.TierOf(entry) - 1) / (most - 1)
end

-- "Tier 2/5" while it can get better.
function ItemCatalog.TierName(entry)
	local tier = ItemCatalog.TierOf(entry)
	local most = ItemCatalog.HasTiers(entry.id) and ItemCatalog.MostTier(entry.id) or tier
	return "Tier " .. tier .. (tier < most and "/" .. most or "")
end

-- The rarity whose colour its tier has.
function ItemCatalog.TierRarity(entry)
	local tier = ItemCatalog.TierOf(entry)
	for name, rarity in pairs(ItemCatalog.RARITIES) do
		if rarity.order == tier then
			return name, rarity
		end
	end
	return "Common", ItemCatalog.RARITIES.Common
end

-- In the order they are listed.
ItemCatalog.CATEGORIES = { "Weapons", "Gear", "Attachments", "Ammo", "Medical", "Supplies", "Materials", "Spins" }

-- `extra` may have:
--   slot     where it is worn or carried: a name of InventoryLayout.EQUIPMENT or HOTBAR
--   pockets  how many slots of its own it adds to the inventory while worn...
--   holds    ...and the most weight, in grams, that fits in them
--   stack    how many fit in one slot (items without it take a slot each)
--   use      { seconds, health?, stamina? }: how long it takes to use, and what it gives back
--   hold     how it is held: a name of HoldPoses, on the client
--   grip     where the right hand holds it, if it is held like a weapon (see below)
--   scale    times its model is made bigger or smaller in the hands, 1 if it does not say
--   light    it gives light, when the player attacks with it (see Flashlight, on the client)
--   armor    points of protection, of what is worn (see Harm)
--   value    Virions it is worth, if ShopCatalog does not say
--   found    { fewest, most } units of it that are found together (see LootTable)
--   model    { folder, name, skin? } if its model is not ItemModels[id]: in that folder of
--            ReplicatedStorage, with that name and, for skins, wearing it
--   accessory, upgrade, mounts, kit: see AccessoryCatalog, GearCatalog and WeaponCatalog
-- And weapons, what `weapon` takes below.
local function item(name, category, rarity, description, extra)
	local data = { name = name, category = category, rarity = rarity, description = description }
	for key, value in pairs(extra or {}) do
		data[key] = value
	end
	return data
end

-- `points` are of its model: where the right hand holds it (grip), where the left one does
-- (support), where the bullets come out (muzzle), where they are put in (feed) and what the player
-- aims with (sight). They may also have `scale` (see `item`), and then the points are those of
-- the model at its own size: they are scaled with it. `attack` has:
--   damage, seconds    of each hit, and from one attack to the next
--   reach              studs
-- And if it shoots:
--   ammo               item it spends
--   magazine, reload   shots it holds, and the seconds it takes to fill it...
--   oneByOne           ...or to put each one in, if they go in one by one
--   automatic          it keeps shooting while the button is down
--   pellets            bullets in each shot, if it is not just one
--   spread             degrees
--   sound, recoil      a name of Effects, on the client, and degrees
--   zoom, scope        how many times nearer things are seen while aiming, and whether through a scope
local function weapon(slot, hold, points, attack)
	return {
		slot = slot,
		hold = hold,
		grip = points.grip,
		support = points.support,
		muzzle = points.muzzle,
		feed = points.feed,
		sight = points.sight,
		scale = points.scale,
		attack = attack,
	}
end

local function at(x, y)
	return Vector3.new(x, y, 0)
end

ItemCatalog.ITEMS = {
	-- TODO: decision pending (balance of the weapons). The firearms are in WeaponCatalog.
	Machete = item("Machete", "Weapons", "Common", "Never needs ammo.",
		weapon("Melee", "Melee", { grip = at(-0.62, 0) }, { damage = 40, seconds = 0.65, reach = 7.5 })),
	CombatKnife = item("Combat Knife", "Weapons", "Uncommon", "Shorter than a machete, and twice as fast.",
		weapon("Melee", "Knife", { grip = at(-0.9, 0) }, { damage = 28, seconds = 0.38, reach = 6 })),
	Flashlight = item("Flashlight", "Gear", "Common", "Goes where your blade would. Attack with it to switch it on or off.",
		{ slot = "Melee", hold = "Flashlight", grip = at(-0.3, 0), muzzle = at(1, 0), light = true }),
	Grenade = item("Frag Grenade", "Weapons", "Rare", "Pull the pin, throw it, get to cover.", { stack = 5 }),

	CombatHelmet = item("Combat Helmet", "Gear", "Uncommon", "Can make the difference on a headshot.", { slot = "Helmet" }),
	GasMask = item("Gas Mask", "Gear", "Epic", "Filters toxic and radioactive air.", { slot = "Helmet" }),
	NightVision = item("Night Vision", "Gear", "Legendary", "Four-tube goggles. The dark is on your side.", { slot = "Helmet" }),
	FieldShirt = item("Field Shirt", "Gear", "Common", "Sturdy cloth. Better than nothing.", { slot = "Shirt", pockets = 2, holds = 2000 }),
	Hoodie = item("Hoodie", "Gear", "Uncommon", "Warm, with a big front pocket.", { slot = "Shirt", pockets = 3, holds = 3000 }),
	TacticalVest = item("Tactical Vest", "Gear", "Rare", "Armored plates and room for spare magazines.", { slot = "Vest", pockets = 6, holds = 9000 }),
	BulletproofVest = item("Bulletproof Vest", "Gear", "Epic", "Heavy plates over the shirt. Few pockets.", { slot = "Vest", pockets = 2, holds = 4000 }),
	TacticalGloves = item("Tactical Gloves", "Gear", "Common", "A firm grip, rain or shine.", { slot = "Gloves" }),
	Jeans = item("Worn Jeans", "Gear", "Common", "They have seen better days, like everyone.", { slot = "Pants", pockets = 2, holds = 2000 }),
	CamoPants = item("Camo Pants", "Gear", "Uncommon", "Hard to spot in the undergrowth.", { slot = "Pants", pockets = 3, holds = 3500 }),
	CargoPants = item("Cargo Pants", "Gear", "Rare", "Reinforced knees and plenty of pockets.", { slot = "Pants", pockets = 5, holds = 6000 }),
	KneePads = item("Knee Pads", "Gear", "Common", "Worn over the pants. Your knees will thank you.", { slot = "LegArmor" }),
	LegPlates = item("Leg Plates", "Gear", "Epic", "Steel over the pants, from thigh to shin.", { slot = "LegArmor" }),
	CombatBoots = item("Combat Boots", "Gear", "Common", "Made for long walks on broken ground.", { slot = "Boots" }),
	Backpack = item("Backpack", "Gear", "Uncommon", "Carry more loot on each trip.", { slot = "Backpack", pockets = 10, holds = 30000 }),

	FirstAidKit = item("First Aid Kit", "Medical", "Rare", "Treats serious wounds.", { stack = 5, hold = "Medical", use = { seconds = 4, health = 75 } }),
	Bandage = item("Bandage", "Medical", "Common", "Stops the bleeding.", { stack = 20, hold = "Medical", use = { seconds = 2, health = 20 } }),
	Antidote = item("Antidote", "Medical", "Epic", "Cures infection before it is too late.", { stack = 5, hold = "Medical", use = { seconds = 3 } }),

	CannedFood = item("Canned Food", "Supplies", "Common", "Best before: long ago. Still food.", { stack = 10, hold = "Food", use = { seconds = 2.5, stamina = 60 } }),
	WaterBottle = item("Water Bottle", "Supplies", "Common", "Clean water, hard to come by.", { stack = 10, hold = "Drink", use = { seconds = 1.5, stamina = 100 }, empties = "EmptyBottle" }),
	WorldMap = item("Found Map", "Supplies", "Uncommon", "Someone marked a spot on it."),
	CarKey = item("Car Key", "Supplies", "Rare", "It has to open something out there."),
	Radio = item("Radio", "Supplies", "Uncommon", "Mostly static. Mostly."),

	-- See SpinCatalog.
	BranchSpin = item("Branch Spin", "Spins", "Epic", "Spend it in the Spins menu, to raise the level of your branch.", { stack = 10 }),
	BoosterSpin = item("Booster Spin", "Spins", "Epic", "Spend it in the Spins menu, for more XP or Virions.", { stack = 10 }),
}

-- What one of each thing weighs, in grams.
-- TODO: decision pending (balance of the weights).
for id, grams in pairs({
	Machete = 800, CombatKnife = 300,
	Flashlight = 400, Grenade = 400,
	CombatHelmet = 1500, GasMask = 1000, NightVision = 800, FieldShirt = 400, Hoodie = 700,
	TacticalVest = 3000, BulletproofVest = 6000, TacticalGloves = 200, Jeans = 700, CamoPants = 600, CargoPants = 800,
	KneePads = 600, LegPlates = 4000, CombatBoots = 1400, Backpack = 1500,
	FirstAidKit = 800, Bandage = 50, Antidote = 100,
	CannedFood = 400, WaterBottle = 500, WorldMap = 100, CarKey = 100, Radio = 600,
	BranchSpin = 50, BoosterSpin = 50,
}) do
	ItemCatalog.ITEMS[id].weight = grams
end

-- The 2D pictures of what goes in the slots that are wider than tall, the ones of the weapons:
-- twice as wide as tall, with nothing behind. What has none shows its 3D model.
for id, image in pairs({
	-- AssaultRifle = "rbxassetid://0",
}) do
	ItemCatalog.ITEMS[id].picture = image
end

-- The items of the other catalogs.
for _, catalog in ipairs({ "WeaponCatalog", "AccessoryCatalog", "SupplyCatalog", "GearCatalog" }) do
	for id, data in pairs(require(script.Parent:WaitForChild(catalog)).ITEMS) do
		assert(ItemCatalog.ITEMS[id] == nil, "Two items with the id " .. id)
		ItemCatalog.ITEMS[id] = data
	end
end
for id, extra in pairs(require(script.Parent:WaitForChild("GearCatalog")).EXTRA) do
	for key, value in pairs(extra) do
		ItemCatalog.ITEMS[id][key] = value
	end
end

-- The weights and what is carried, over what all the catalogs say: the weapons weigh WEAPON_SHARE
-- of what is written and everything else WEIGHT_SHARE (so that many weapons cannot be carried),
-- the shirts and pants with pockets hold CLOTHES_EXTRA grams more, and the packs PACK_SHARE times
-- as much. TODO: decision pending (balance of the weights).
-- The attack of bare hands: punches, when there is nothing in them (see Weapons and Combat).
-- hit: seconds from starting the punch to landing it.
ItemCatalog.FISTS = table.freeze({ damage = 10, seconds = 0.5, reach = 4.5, hit = 0.18, fists = true })

ItemCatalog.WEIGHT_SHARE = 0.65
ItemCatalog.WEAPON_SHARE = 1.15
ItemCatalog.CLOTHES_EXTRA = 3000
ItemCatalog.PACK_SHARE = 1.5
for _, data in pairs(ItemCatalog.ITEMS) do
	if data.weight then
		local share = data.category == "Weapons" and ItemCatalog.WEAPON_SHARE or ItemCatalog.WEIGHT_SHARE
		data.weight = math.max(1, math.round(data.weight * share))
	end
	if data.holds and (data.slot == "Shirt" or data.slot == "Pants") then
		data.holds += ItemCatalog.CLOTHES_EXTRA
	elseif data.holds and data.slot == "Backpack" then
		data.holds = math.round(data.holds * ItemCatalog.PACK_SHARE)
	end
end

-- Each kind of ammo says what fires it.
do
	local users = {} -- [ammo id] = { weapon names }
	for _, data in pairs(ItemCatalog.ITEMS) do
		local ammo = data.attack and data.attack.ammo
		if ammo then
			users[ammo] = users[ammo] or {}
			table.insert(users[ammo], data.name)
		end
	end
	for ammo, names in pairs(users) do
		table.sort(names)
		ItemCatalog.ITEMS[ammo].description = "For the " .. table.concat(names, ", ") .. "."
	end
end

-- The provisional weapons and ammo of before, and what took their place.
ItemCatalog.RENAMED = {
	AssaultRifle = "M4A1",
	PumpShotgun = "Remington870",
	SniperRifle = "M24",
	MarksmanRifle = "M14EBR",
	Smg = "MP5SD6",
	Pistol = "Glock17",
	CompactPistol = "WaltherPPK",
	RifleAmmo = "Ammo_556x45",
	PistolAmmo = "Ammo_9x19",
	ShotgunShells = "Ammo_12ga",
	ChestPlate = "PlateSteel", -- From when there was a Chest slot: a plate for the vest now.
}

function ItemCatalog.NameOf(entry)
	local name = ItemCatalog.ITEMS[entry.id].name
	return entry.color and ("%s (%s)"):format(name, GearColors.Name(entry.color)) or name
end

-- What an entry of an inventory (see PlayerInventory) weighs, in grams.
function ItemCatalog.GetWeight(entry)
	return ItemCatalog.ITEMS[entry.id].weight * (entry.amount or 1)
end

-- The shots that a weapon of an inventory (an entry: see PlayerInventory) has in it, or nil if
-- it does not shoot. They are found full.
function ItemCatalog.GetLoaded(entry)
	return require(script.Parent:WaitForChild("WeaponBuild")).GetLoaded(entry)
end

-- The attack of a weapon of an inventory, with what it has on it; nil if it has none.
function ItemCatalog.GetAttack(entry)
	return require(script.Parent:WaitForChild("WeaponBuild")).GetAttack(entry)
end

return ItemCatalog
