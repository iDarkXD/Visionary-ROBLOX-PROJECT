--[[
	ItemCatalog (ModuleScript, shared)

	Every item in the game. An item's id is also the name of its 3D model in
	ReplicatedStorage.ItemModels, which is what the stash icons show.

	TODO: decision pending. The item list is a first proposal for the team to confirm.
]]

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

-- In the order they are listed.
ItemCatalog.CATEGORIES = { "Weapons", "Gear", "Ammo", "Medical", "Supplies", "Spins" }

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
	-- TODO: decision pending (balance of the weapons).
	AssaultRifle = item("Assault Rifle", "Weapons", "Rare", "Reliable automatic rifle for fights at any range.",
		weapon("Primary", "Long",
			{ grip = at(-0.56, -0.5), support = at(0.95, -0.08), muzzle = at(2.75, 0.12), feed = at(0.29, -0.63), sight = at(0, 0.56) },
			{ damage = 24, seconds = 0.11, reach = 400, ammo = "RifleAmmo", magazine = 30, reload = 2.2, automatic = true,
				spread = 1.1, sound = "Rifle", recoil = 0.55, zoom = 1.4 })),
	PumpShotgun = item("Pump Shotgun", "Weapons", "Uncommon", "Devastating up close. Slow to reload, shell by shell.",
		weapon("Primary", "Long",
			{ grip = at(-1.02, -0.1), support = at(0.6, -0.2), muzzle = at(2.7, 0.1), feed = at(-0.1, -0.2), sight = at(-0.3, 0.27) },
			{ damage = 13, seconds = 0.9, reach = 120, ammo = "ShotgunShells", magazine = 6, reload = 0.55, oneByOne = true,
				pellets = 8, spread = 4, sound = "Shotgun", recoil = 2.4, zoom = 1.2 })),
	SniperRifle = item("Sniper Rifle", "Weapons", "Epic", "Bolt-action rifle with a long-range scope.",
		weapon("Primary", "Long",
			{ grip = at(-0.95, -0.4), support = at(0.55, -0.15), muzzle = at(3.38, 0.16), feed = at(0.1, -0.32), sight = at(-0.7, 0.54) },
			{ damage = 120, seconds = 1.3, reach = 900, ammo = "RifleAmmo", magazine = 5, reload = 2.8,
				spread = 1.5, sound = "Sniper", recoil = 3, zoom = 4, scope = true })),
	MarksmanRifle = item("Marksman Rifle", "Weapons", "Rare", "One careful shot at a time, and each one counts.",
		weapon("Primary", "Long",
			{ grip = at(-1, -0.34), support = at(0.84, -0.06), muzzle = at(2.18, 0.35), feed = at(-0.26, -0.35), sight = at(-0.65, 0.66) },
			{ damage = 48, seconds = 0.28, reach = 600, ammo = "RifleAmmo", magazine = 20, reload = 2.4,
				spread = 0.7, sound = "Rifle", recoil = 1.2, zoom = 2 })),
	Smg = item("Silenced SMG", "Weapons", "Uncommon", "Light, fast and quiet. Made for tight spaces.",
		weapon("Primary", "Long",
			{ grip = at(-0.5, -0.46), support = at(0.85, -0.1), muzzle = at(2.2, 0.08), feed = at(0.32, -0.86), sight = at(0, 0.46) },
			{ damage = 16, seconds = 0.08, reach = 250, ammo = "PistolAmmo", magazine = 30, reload = 1.9, automatic = true,
				spread = 2, sound = "Silenced", recoil = 0.4, zoom = 1.3 })),
	Pistol = item("Pistol", "Weapons", "Common", "A sidearm for when everything else runs dry.",
		weapon("Secondary", "Pistol",
			{ grip = at(-0.34, -0.44), support = at(-0.34, -0.55), muzzle = at(0.85, 0.24), feed = at(-0.45, -0.86), sight = at(-0.5, 0.46) },
			{ damage = 26, seconds = 0.2, reach = 250, ammo = "PistolAmmo", magazine = 12, reload = 1.5,
				spread = 1.2, sound = "Pistol", recoil = 1, zoom = 1.2 })),
	CompactPistol = item("Compact Pistol", "Weapons", "Uncommon", "Small, and as fast as your finger.",
		weapon("Secondary", "Pistol",
			{ grip = at(-0.45, -0.15), support = at(-0.45, -0.26), muzzle = at(0.73, 0.35), feed = at(-0.48, -0.44), sight = at(-0.55, 0.46) },
			{ damage = 20, seconds = 0.13, reach = 200, ammo = "PistolAmmo", magazine = 10, reload = 1.3,
				spread = 1.5, sound = "Pistol", recoil = 0.8, zoom = 1.2 })),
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
	ChestPlate = item("Chest Plate", "Gear", "Rare", "Hard plates that stop what cloth cannot.", { slot = "Chest" }),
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

	RifleAmmo = item("Rifle Ammo", "Ammo", "Common", "Rounds for rifles.", { stack = 300 }),
	PistolAmmo = item("Pistol Ammo", "Ammo", "Common", "Rounds for pistols and SMGs.", { stack = 300 }),
	ShotgunShells = item("Shotgun Shells", "Ammo", "Common", "Buckshot for shotguns.", { stack = 100 }),

	FirstAidKit = item("First Aid Kit", "Medical", "Rare", "Treats serious wounds.", { stack = 5, hold = "Medical", use = { seconds = 4, health = 75 } }),
	Bandage = item("Bandage", "Medical", "Common", "Stops the bleeding.", { stack = 20, hold = "Medical", use = { seconds = 2, health = 20 } }),
	Antidote = item("Antidote", "Medical", "Epic", "Cures infection before it is too late.", { stack = 5 }),

	CannedFood = item("Canned Food", "Supplies", "Common", "Best before: long ago. Still food.", { stack = 10, hold = "Food", use = { seconds = 2.5, stamina = 60 } }),
	WaterBottle = item("Water Bottle", "Supplies", "Common", "Clean water, hard to come by.", { stack = 10, hold = "Drink", use = { seconds = 1.5, stamina = 100 } }),
	WorldMap = item("Found Map", "Supplies", "Uncommon", "Someone marked a spot on it."),
	CarKey = item("Car Key", "Supplies", "Rare", "It has to open something out there."),
	Radio = item("Radio", "Supplies", "Uncommon", "Mostly static. Mostly."),

	-- See SpinCatalog.
	BranchSpin = item("Branch Spin", "Spins", "Epic", "Spend it in the Spins menu, to raise the level of your branch.", { stack = 10 }),
}

-- What one of each thing weighs, in grams.
-- TODO: decision pending (balance of the weights).
for id, grams in pairs({
	AssaultRifle = 3600, PumpShotgun = 3400, SniperRifle = 6500, Smg = 2800, Pistol = 1000, Machete = 800,
	MarksmanRifle = 3800, CompactPistol = 700, CombatKnife = 300,
	Flashlight = 400, Grenade = 400,
	CombatHelmet = 1500, GasMask = 1000, NightVision = 800, FieldShirt = 400, Hoodie = 700, ChestPlate = 5000,
	TacticalVest = 3000, BulletproofVest = 6000, TacticalGloves = 200, Jeans = 700, CamoPants = 600, CargoPants = 800,
	KneePads = 600, LegPlates = 4000, CombatBoots = 1400, Backpack = 1500,
	RifleAmmo = 12, PistolAmmo = 8, ShotgunShells = 40,
	FirstAidKit = 800, Bandage = 50, Antidote = 100,
	CannedFood = 400, WaterBottle = 500, WorldMap = 100, CarKey = 100, Radio = 600,
	BranchSpin = 50,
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

-- What an entry of an inventory (see PlayerInventory) weighs, in grams.
function ItemCatalog.GetWeight(entry)
	return ItemCatalog.ITEMS[entry.id].weight * (entry.amount or 1)
end

-- The shots that a weapon of an inventory (an entry: see PlayerInventory) has in it, or nil if
-- it does not shoot. They are found full.
function ItemCatalog.GetLoaded(entry)
	local attack = ItemCatalog.ITEMS[entry.id].attack
	return attack and attack.magazine and (entry.loaded or attack.magazine) or nil
end

return ItemCatalog
