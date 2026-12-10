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
ItemCatalog.CATEGORIES = { "Weapons", "Gear", "Ammo", "Medical", "Supplies" }

-- `extra` may have:
--   slot     where it is worn or carried: a name of InventoryLayout.EQUIPMENT or HOTBAR
--   pockets  how many slots of its own it adds to the inventory while worn
--   stack    how many fit in one slot (items without it take a slot each)
--   grip     the point of its model (studs) that the hand holds: it can be held
--   use      { seconds, health?, stamina? }: how long it takes to use, and what it gives back
local function item(name, category, rarity, description, extra)
	local data = { name = name, category = category, rarity = rarity, description = description }
	for key, value in pairs(extra or {}) do
		data[key] = value
	end
	return data
end

local function weapon(slot, gripX, gripY)
	return { slot = slot, grip = Vector3.new(gripX, gripY, 0) }
end

ItemCatalog.ITEMS = {
	AssaultRifle = item("Assault Rifle", "Weapons", "Rare", "Reliable automatic rifle for fights at any range.", weapon("Primary", -0.56, -0.5)),
	PumpShotgun = item("Pump Shotgun", "Weapons", "Uncommon", "Devastating up close. Slow to reload, shell by shell.", weapon("Primary", -1.02, -0.1)),
	SniperRifle = item("Sniper Rifle", "Weapons", "Epic", "Bolt-action rifle with a long-range scope.", weapon("Primary", -0.95, -0.4)),
	Smg = item("Silenced SMG", "Weapons", "Uncommon", "Light, fast and quiet. Made for tight spaces.", weapon("Primary", -0.5, -0.46)),
	Pistol = item("Pistol", "Weapons", "Common", "A sidearm for when everything else runs dry.", weapon("Secondary", -0.34, -0.44)),
	Machete = item("Machete", "Weapons", "Common", "Never needs ammo.", weapon("Melee", -0.62, 0)),
	Grenade = item("Frag Grenade", "Weapons", "Rare", "Pull the pin, throw it, get to cover.", { stack = 5 }),

	CombatHelmet = item("Combat Helmet", "Gear", "Uncommon", "Can make the difference on a headshot.", { slot = "Helmet" }),
	GasMask = item("Gas Mask", "Gear", "Epic", "Filters toxic and radioactive air.", { slot = "Helmet" }),
	NightVision = item("Night Vision", "Gear", "Legendary", "Four-tube goggles. The dark is on your side.", { slot = "Helmet" }),
	FieldShirt = item("Field Shirt", "Gear", "Common", "Sturdy cloth. Better than nothing.", { slot = "Shirt", pockets = 2 }),
	Hoodie = item("Hoodie", "Gear", "Uncommon", "Warm, with a big front pocket.", { slot = "Shirt", pockets = 3 }),
	ChestPlate = item("Chest Plate", "Gear", "Rare", "Hard plates that stop what cloth cannot.", { slot = "Chest" }),
	TacticalVest = item("Tactical Vest", "Gear", "Rare", "Armored plates and room for spare magazines.", { slot = "Vest", pockets = 6 }),
	BulletproofVest = item("Bulletproof Vest", "Gear", "Epic", "Heavy plates over the shirt. Few pockets.", { slot = "Vest", pockets = 2 }),
	TacticalGloves = item("Tactical Gloves", "Gear", "Common", "A firm grip, rain or shine.", { slot = "Gloves" }),
	Jeans = item("Worn Jeans", "Gear", "Common", "They have seen better days, like everyone.", { slot = "Pants", pockets = 2 }),
	CamoPants = item("Camo Pants", "Gear", "Uncommon", "Hard to spot in the undergrowth.", { slot = "Pants", pockets = 3 }),
	CargoPants = item("Cargo Pants", "Gear", "Rare", "Reinforced knees and plenty of pockets.", { slot = "Pants", pockets = 5 }),
	KneePads = item("Knee Pads", "Gear", "Common", "Worn over the pants. Your knees will thank you.", { slot = "LegArmor" }),
	LegPlates = item("Leg Plates", "Gear", "Epic", "Steel over the pants, from thigh to shin.", { slot = "LegArmor" }),
	CombatBoots = item("Combat Boots", "Gear", "Common", "Made for long walks on broken ground.", { slot = "Boots" }),
	Backpack = item("Backpack", "Gear", "Uncommon", "Carry more loot on each trip.", { slot = "Backpack", pockets = 10 }),

	RifleAmmo = item("Rifle Ammo", "Ammo", "Common", "Rounds for rifles.", { stack = 300 }),
	PistolAmmo = item("Pistol Ammo", "Ammo", "Common", "Rounds for pistols and SMGs.", { stack = 300 }),
	ShotgunShells = item("Shotgun Shells", "Ammo", "Common", "Buckshot for shotguns.", { stack = 100 }),

	FirstAidKit = item("First Aid Kit", "Medical", "Rare", "Treats serious wounds.", { stack = 5, use = { seconds = 4, health = 75 } }),
	Bandage = item("Bandage", "Medical", "Common", "Stops the bleeding.", { stack = 20, use = { seconds = 2, health = 20 } }),
	Antidote = item("Antidote", "Medical", "Epic", "Cures infection before it is too late.", { stack = 5 }),

	CannedFood = item("Canned Food", "Supplies", "Common", "Best before: long ago. Still food.", { stack = 10, use = { seconds = 2.5, stamina = 60 } }),
	WaterBottle = item("Water Bottle", "Supplies", "Common", "Clean water, hard to come by.", { stack = 10, use = { seconds = 1.5, stamina = 100 } }),
	WorldMap = item("Found Map", "Supplies", "Uncommon", "Someone marked a spot on it."),
	CarKey = item("Car Key", "Supplies", "Rare", "It has to open something out there."),
	Radio = item("Radio", "Supplies", "Uncommon", "Mostly static. Mostly."),
	DeathToken = item("Death Token", "Supplies", "Legendary", "Taken from a fallen survivor.", { stack = 99 }),
}

return ItemCatalog
