--[[
	SupplyCatalog (ModuleScript, shared)

	Ammo, food, medicine, things to use and materials, for ItemCatalog. Their models are in
	ReplicatedStorage.ItemModels with the same id.

		SupplyCatalog.ITEMS  -- { [id] = item, as ItemCatalog's }

	Besides what ItemCatalog explains, an item may have:
		found    { fewest, most }: units of it that are found together (see LootTable)
		value    Virions it is worth (see ShopCatalog)
		empties  what is left once it is drunk (see Water)

	TODO: decision pending. Every number here is a first proposal for the team to balance. Food and
	drink give back stamina, and fill hunger or thirst by as much; medicine gives back health, and
	what else it cures is in SurvivalCatalog.
]]

local SupplyCatalog = {}

local function item(name, category, rarity, description, grams, value, extra)
	local data = { name = name, category = category, rarity = rarity, description = description, weight = grams, value = value }
	for key, field in pairs(extra or {}) do
		data[key] = field
	end
	return data
end

-- id (after Ammo_) = { name, rarity, grams of a round, Virions of a round, stack, found }
local AMMO = {
	["12ga"] = { "12 Gauge Shells", "Common", 40, 3.5, 100, { 4, 12 } },
	["338LM"] = { ".338 Lapua Rounds", "Rare", 50, 12, 60, { 3, 10 } },
	["357Mag"] = { ".357 Magnum Rounds", "Uncommon", 15, 2, 100, { 6, 18 } },
	["380ACP"] = { ".380 ACP Rounds", "Common", 7, 0.8, 200, { 10, 30 } },
	["408CT"] = { ".408 CheyTac Rounds", "Epic", 70, 16, 40, { 2, 7 } },
	["40mm"] = { "40mm Grenades", "Epic", 230, 60, 12, { 1, 3 } },
	["44Mag"] = { ".44 Magnum Rounds", "Uncommon", 18, 2.5, 100, { 6, 18 } },
	["45ACP"] = { ".45 ACP Rounds", "Common", 15, 1.1, 200, { 10, 30 } },
	["46x30"] = { "4.6×30mm Rounds", "Uncommon", 7, 1.2, 200, { 10, 30 } },
	["50AE"] = { ".50 AE Rounds", "Rare", 30, 4, 100, { 5, 14 } },
	["50BMG"] = { ".50 BMG Rounds", "Epic", 115, 15, 40, { 2, 8 } },
	["545x39"] = { "5.45×39mm Rounds", "Common", 10, 1.2, 300, { 15, 45 } },
	["556x45"] = { "5.56×45mm Rounds", "Common", 12, 1.4, 300, { 15, 45 } },
	["57x28"] = { "5.7×28mm Rounds", "Uncommon", 6, 1.3, 200, { 10, 30 } },
	["58x42"] = { "5.8×42mm Rounds", "Uncommon", 12, 1.4, 300, { 15, 45 } },
	["68x51"] = { "6.8×51mm Rounds", "Rare", 20, 3, 200, { 8, 24 } },
	["762x25"] = { "7.62×25mm Rounds", "Common", 10, 0.9, 200, { 10, 30 } },
	["762x39"] = { "7.62×39mm Rounds", "Common", 16, 1.5, 300, { 15, 45 } },
	["762x51"] = { "7.62×51mm Rounds", "Uncommon", 24, 2.2, 200, { 10, 30 } },
	["762x54R"] = { "7.62×54mmR Rounds", "Uncommon", 22, 2.2, 200, { 10, 30 } },
	["792x57"] = { "7.92×57mm Rounds", "Uncommon", 24, 2.5, 100, { 5, 15 } },
	["9x18"] = { "9×18mm Rounds", "Common", 9, 0.8, 200, { 10, 30 } },
	["9x19"] = { "9×19mm Rounds", "Common", 8, 0.9, 300, { 15, 45 } },
	["9x39"] = { "9×39mm Rounds", "Rare", 23, 2.5, 200, { 8, 24 } },
	PG7 = { "PG-7V Rockets", "Legendary", 2600, 150, 4, { 1, 2 } },
}

local function food(name, rarity, description, grams, value, stamina, seconds, extra)
	extra = extra or {}
	extra.stack = extra.stack or 10
	extra.hold = extra.hold or "Food"
	extra.use = { seconds = seconds, stamina = stamina }
	return item(name, "Supplies", rarity, description, grams, value, extra)
end

local function drink(name, rarity, description, grams, value, stamina, seconds, extra)
	extra = extra or {}
	extra.hold = "Drink"
	return food(name, rarity, description, grams, value, stamina, seconds, extra)
end

local function medicine(name, rarity, description, grams, value, health, seconds, stack)
	return item(name, "Medical", rarity, description, grams, value,
		{ stack = stack or 5, hold = "Medical", use = { seconds = seconds, health = health } })
end

local function thing(name, rarity, description, grams, value, stack)
	return item(name, "Supplies", rarity, description, grams, value, { stack = stack })
end

local function material(name, rarity, description, grams, value, stack, found)
	return item(name, "Materials", rarity, description, grams, value, { stack = stack or 20, found = found or { 1, 4 } })
end

SupplyCatalog.ITEMS = {
	-- Food and drink
	Apple = food("Apple", "Common", "Crisp, and only a little bruised.", 180, 6, 25, 2),
	Bread = food("Bread", "Common", "A whole loaf. Eat it before it goes stale.", 400, 10, 35, 2.5),
	CannedMeat = food("Canned Meat", "Uncommon", "Salty, greasy and filling.", 340, 18, 50, 3),
	Canteen = drink("Canteen", "Uncommon", "A full canteen of clean water.", 1100, 20, 100, 2, { stack = 1 }),
	Cereal = food("Cereal", "Common", "Corn flakes, without milk.", 500, 12, 40, 3),
	Chocolate = food("Chocolate Bar", "Common", "Sugar for the road.", 50, 8, 35, 1.5, { stack = 20 }),
	CookedMeat = food("Cooked Meat", "Uncommon", "Roasted over the fire. Safe to eat.", 300, 20, 60, 3),
	Crackers = food("Crackers", "Common", "Dry, but they keep forever.", 200, 6, 25, 2),
	DirtyWater = drink("Dirty Water", "Common", "Better boil it first. Or purify it.", 500, 2, 30, 1.5, { empties = "EmptyBottle" }),
	EnergyBar = food("Energy Bar", "Common", "Made for long marches.", 60, 10, 50, 1.5, { stack = 20 }),
	EnergyDrink = drink("Energy Drink", "Uncommon", "Wide awake in seconds.", 330, 15, 100, 1.5),
	InstantNoodles = food("Instant Noodles", "Common", "Just add water. Or don't.", 90, 8, 35, 3),
	JuiceBox = drink("Juice Box", "Common", "Sweet, and a little warm.", 220, 6, 45, 1.5),
	MRE = food("MRE", "Rare", "A full military meal in a bag.", 700, 40, 100, 5, { stack = 5 }),
	PotatoChips = food("Potato Chips", "Common", "Mostly air, but salty.", 150, 5, 20, 2),
	RawMeat = food("Raw Meat", "Common", "Cook it at a campfire before you eat it.", 400, 6, 10, 3),
	Rice = food("Bag of Rice", "Common", "Hard to eat as it is.", 1000, 10, 20, 3),
	SodaCan = drink("Soda Can", "Common", "Flat, but still sweet.", 350, 5, 60, 1.5),
	Thermos = drink("Thermos of Coffee", "Uncommon", "Still hot, somehow.", 900, 18, 100, 2, { stack = 1 }),
	TunaCan = food("Canned Tuna", "Common", "Protein in a tin.", 180, 10, 30, 2.5),
	WaterJug = drink("Water Jug", "Uncommon", "Five litres of clean water.", 5200, 30, 100, 2, { stack = 1 }),

	-- Medicine
	Adrenaline = medicine("Adrenaline Shot", "Epic", "Back on your feet, right now.", 50, 80, 30, 1, 3),
	Antibiotics = medicine("Antibiotics", "Uncommon", "A course of pills against infection.", 40, 40, 15, 2),
	Disinfectant = medicine("Disinfectant", "Common", "Cleans wounds before they get worse.", 250, 15, 10, 2),
	HemostaticGauze = medicine("Hemostatic Gauze", "Uncommon", "Stops heavy bleeding fast.", 60, 35, 35, 3),
	IodinePills = medicine("Iodine Pills", "Uncommon", "For places where the air is bad.", 20, 30, 5, 2),
	Painkillers = medicine("Painkillers", "Common", "Takes the edge off.", 40, 15, 15, 2, 10),
	Splint = medicine("Splint", "Uncommon", "Holds a broken bone in place.", 300, 25, 20, 5),
	SurgicalKit = medicine("Surgical Kit", "Epic", "For wounds that a bandage will not close.", 1500, 150, 60, 10, 2),
	Tourniquet = medicine("Tourniquet", "Common", "Tight, and it hurts. It works.", 90, 20, 15, 3),
	TraumaKit = medicine("Trauma Kit", "Legendary", "Everything for the worst wounds.", 2400, 200, 100, 8, 2),

	-- Things to use or to trade
	Batteries = thing("Batteries", "Common", "For anything that runs on them.", 100, 8, 10),
	EmptyBottle = item("Empty Bottle", "Supplies", "Common", "Fill it at a river or a lake.", 60, 1,
		{ stack = 10, use = { seconds = 2, fill = "DirtyWater" } }),
	CampfireKit = item("Campfire Kit", "Supplies", "Common", "Planks, kindling and matches. Use it to light a fire on the ground.",
		2500, 12, { stack = 3, use = { seconds = 3, campfire = true } }),
	Binoculars = thing("Binoculars", "Uncommon", "See them before they see you.", 700, 50),
	Cash = thing("Bundle of Cash", "Rare", "Worthless to most. The traders still take it.", 100, 300, 10),
	GasCan = thing("Gas Can", "Uncommon", "Twenty litres of fuel.", 15000, 60),
	GunCleaningKit = thing("Gun Cleaning Kit", "Uncommon", "Keeps a weapon in good shape.", 500, 40),
	Lighter = thing("Lighter", "Common", "Fire, whenever you want it.", 30, 12),
	Lockpicks = thing("Lockpicks", "Uncommon", "For doors that do not want to open.", 50, 35, 5),
	Matches = thing("Matches", "Common", "A box of matches.", 20, 5, 10),
	Note = thing("Note", "Common", "Someone wrote something on it.", 5, 1),
	RoadFlare = thing("Road Flare", "Common", "Burns bright red for two minutes.", 200, 10, 5),
	SewingKit = thing("Sewing Kit", "Common", "Mends torn clothes.", 150, 20),
	SmokeGrenade = thing("Smoke Grenade", "Uncommon", "A thick cloud to hide in.", 500, 40, 5),
	WalkieTalkie = thing("Walkie-Talkie", "Uncommon", "Mostly static. Mostly.", 300, 45),

	-- Materials, to make things (see CraftCatalog)
	Bolts = material("Bolts and Nuts", "Common", "Screws, nuts and washers.", 200, 6, 30, { 2, 6 }),
	BrassCasings = material("Brass Casings", "Common", "Empty casings, ready to be loaded again.", 70, 4, 50, { 4, 12 }),
	CeramicPlate = material("Unfinished Ceramic Plate", "Epic", "A body armor plate, waiting for its cover.", 2500, 120, 2, { 1, 1 }),
	DuctTape = material("Duct Tape", "Common", "Fixes almost anything.", 150, 8, 10),
	Electronics = material("Electronics", "Uncommon", "Circuit boards and chips.", 120, 20, 20, { 1, 3 }),
	Fabric = material("Cordura Fabric", "Common", "Tough fabric for gear.", 500, 10, 10),
	Glue = material("Glue", "Common", "Strong, and quick to dry.", 30, 5, 10),
	Gunpowder = material("Gunpowder", "Uncommon", "Handle with care.", 450, 25, 20, { 1, 3 }),
	Leather = material("Leather", "Common", "Thick hide, ready to be worked.", 800, 12, 10),
	Nails = material("Nails", "Common", "A box of nails.", 450, 6, 20),
	PlasticScrap = material("Plastic Scrap", "Common", "Bits of hard plastic.", 250, 4, 30, { 2, 5 }),
	Rags = material("Rags", "Common", "Old cloth, still useful.", 150, 3, 20, { 2, 5 }),
	Rope = material("Rope", "Common", "Ten metres of rope.", 600, 10, 10),
	ScrapMetal = material("Scrap Metal", "Common", "Bent and rusty, but metal.", 1500, 8, 20, { 1, 3 }),
	Springs = material("Springs", "Uncommon", "For triggers, magazines and more.", 80, 15, 30, { 1, 4 }),
	WeaponParts = material("Weapon Parts", "Rare", "Bolts, pins and pieces of guns.", 900, 60, 10, { 1, 2 }),
	Wire = material("Copper Wire", "Common", "A coil of copper wire.", 300, 8, 20),
	WoodPlanks = material("Wood Planks", "Common", "Rough planks of wood.", 3000, 5, 10, { 1, 2 }),
}

for id, row in pairs(AMMO) do
	local name, rarity, grams, value, stack, found = table.unpack(row)
	SupplyCatalog.ITEMS["Ammo_" .. id] = item(name, "Ammo", rarity, "Rounds for the weapons that fire them.", grams, value,
		{ stack = stack, found = found })
end

return SupplyCatalog
