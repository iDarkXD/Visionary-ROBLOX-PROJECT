--[[
	MeleeCatalog (ModuleScript, shared)

	The melee weapons, for ItemCatalog, but the Machete and the CombatKnife, which are there. Their
	models are in ReplicatedStorage.ItemModels with the same id, and their sheaths in
	ReplicatedStorage.MeleeSheaths (see Sheaths, on the server).

		MeleeCatalog.ITEMS  -- { [id] = item, as ItemCatalog's }

	Where the hands go (grip, support) and the scale are those of the models: if one changes, so do they.

	TODO: decision pending (balance). Every number here is a first proposal for the team.
]]

local MeleeCatalog = {}

local function at(x, y)
	return Vector3.new(x, y, 0)
end

-- What it weighs is in grams, and `value` in Virions (see ShopCatalog). points: { grip, support?, scale? }.
-- blow: { damage, seconds from one to the next, reach in studs, automatic? }.
local function melee(name, rarity, description, grams, value, hold, points, blow)
	return {
		name = name,
		category = "Weapons",
		rarity = rarity,
		description = description,
		weight = grams,
		value = value,
		slot = "Melee",
		hold = hold,
		grip = points[1],
		support = points[2],
		scale = points.scale,
		attack = { damage = blow[1], seconds = blow[2], reach = blow[3], automatic = blow[4] },
	}
end

MeleeCatalog.ITEMS = {
	-- Small blades.
	SurvivalKnife = melee("Survival Knife", "Uncommon", "A sawback, and a compass in the pommel.", 420, 110,
		"Knife", { at(-0.403, 0) }, { 30, 0.42, 6.2 }),
	Karambit = melee("Karambit", "Rare", "A claw. Quick, and hard to let go of.", 260, 170,
		"Knife", { at(-0.312, 0.013) }, { 27, 0.32, 5.6 }),
	Dagger = melee("Double-Edged Dagger", "Uncommon", "Made for one thing only.", 280, 100,
		"Knife", { at(-0.3575, 0) }, { 29, 0.36, 6 }),
	Switchblade = melee("Switchblade", "Common", "Fits in a pocket, and opens with a click.", 140, 45,
		"Knife", { at(-0.377, 0) }, { 20, 0.32, 5.4 }),
	ButterflyKnife = melee("Butterfly Knife", "Rare", "Half weapon, half trick.", 180, 150,
		"Knife", { at(-0.403, 0) }, { 25, 0.3, 5.5 }),
	KitchenKnife = melee("Kitchen Knife", "Common", "It was in a drawer. It will do.", 220, 30,
		"Knife", { at(-0.377, 0.0195) }, { 22, 0.4, 6 }),
	Cleaver = melee("Meat Cleaver", "Uncommon", "Goes through bone. Any bone.", 700, 85,
		"Melee", { at(-0.403, 0.065) }, { 36, 0.55, 5.8 }),
	HandBayonet = melee("Bayonet", "Uncommon", "Army issue, with its scabbard.", 450, 105,
		"Knife", { at(-0.403, 0) }, { 30, 0.4, 6.3 }),
	TrenchKnife = melee("Trench Knife", "Rare", "Stabs, and breaks teeth.", 520, 180,
		"Knife", { at(-0.364, 0) }, { 33, 0.4, 5.8 }),
	GlassShiv = melee("Glass Shiv", "Common", "A shard and some rag. Sharper than it looks.", 150, 15,
		"Knife", { at(-0.325, 0) }, { 18, 0.34, 5.4 }),
	-- Swords and long blades.
	Katana = melee("Katana", "Epic", "A clean cut, if you know how to hold it.", 1200, 900,
		"Sword", { at(-0.403, 0), at(-1.3, 0) }, { 58, 0.7, 8.8 }),
	Wakizashi = melee("Wakizashi", "Rare", "The katana's little sister.", 700, 480,
		"Melee", { at(-0.403, 0) }, { 42, 0.55, 7.6 }),
	Kukri = melee("Kukri", "Rare", "All its weight is where it cuts.", 600, 280,
		"Melee", { at(-0.403, -0.026) }, { 40, 0.55, 7 }),
	Saber = melee("Cavalry Saber", "Rare", "It misses its horse.", 1000, 420,
		"Melee", { at(-0.429, 0), scale = 0.95 }, { 46, 0.65, 8.4 }),
	ShortSword = melee("Short Sword", "Uncommon", "Two thousand years old, and still a good idea.", 900, 220,
		"Melee", { at(-0.338, 0) }, { 41, 0.62, 7.6 }),
	SerratedMachete = melee("Serrated Machete", "Uncommon", "A machete that also saws.", 850, 140,
		"Melee", { at(-0.429, 0.013) }, { 43, 0.65, 7.6 }),
	SawSword = melee("Saw Blade Sword", "Rare", "A sawmill blade with a handle. Cuts badly, hurts a lot.", 2300, 260,
		"Sword", { at(-0.455, 0), at(-1.04, 0) }, { 54, 0.85, 8.6 }),
	-- Axes.
	FireAxe = melee("Fire Axe", "Rare", "In case of emergency.", 2900, 300,
		"Heavy", { at(2.34, 0), at(0.585, -0.013), scale = 0.92 }, { 72, 1.05, 8.8 }),
	FellingAxe = melee("Felling Axe", "Uncommon", "Trees do not move. This takes practice.", 2400, 180,
		"Heavy", { at(2.145, 0), at(0.52, -0.026), scale = 0.94 }, { 66, 1.05, 8.8 }),
	TacticalAxe = melee("Tactical Axe", "Rare", "Light, black and quick.", 750, 320,
		"Melee", { at(0.52, 0) }, { 44, 0.58, 7.2 }),
	CampHatchet = melee("Camp Hatchet", "Common", "For firewood, mostly.", 800, 70,
		"Melee", { at(0.455, 0) }, { 38, 0.62, 7 }),
	DoubleAxe = melee("Double Axe", "Epic", "Two edges. One of them is always ready.", 3600, 780,
		"Heavy", { at(2.405, 0), at(0.715, 0), scale = 0.94 }, { 86, 1.2, 8.8 }),
	SawbladeAxe = melee("Sawblade Axe", "Rare", "A pipe, a circular saw and a bad idea.", 3400, 240,
		"Heavy", { at(2.145, 0), at(0.52, 0), scale = 0.95 }, { 74, 1.15, 8.4 }),
	-- Blunt.
	WoodenBat = melee("Wooden Bat", "Common", "A classic.", 950, 50,
		"TwoHand", { at(0.78, 0), at(0.3575, 0) }, { 38, 0.7, 8 }),
	AluminumBat = melee("Aluminum Bat", "Common", "Lighter, and it rings.", 800, 75,
		"TwoHand", { at(0.78, 0), at(0.3575, 0) }, { 36, 0.6, 8 }),
	NailBat = melee("Nail Bat", "Uncommon", "A classic, improved.", 1150, 95,
		"TwoHand", { at(0.78, 0), at(0.3575, 0) }, { 47, 0.75, 8 }),
	BarbedBat = melee("Barbed Wire Bat", "Uncommon", "Do not lean it on your shoulder.", 1200, 120,
		"TwoHand", { at(0.78, 0), at(0.3575, 0) }, { 49, 0.75, 8 }),
	PoliceBaton = melee("Police Baton", "Common", "With a side handle.", 680, 70,
		"Melee", { at(0.403, 0) }, { 32, 0.5, 7.4 }),
	TelescopicBaton = melee("Telescopic Baton", "Uncommon", "Small on the belt, long in the hand.", 560, 120,
		"Melee", { at(0.455, 0) }, { 31, 0.44, 7.2 }),
	StunBaton = melee("Stun Baton", "Epic", "Hits twice: once with the steel, once with the volts.", 900, 620,
		"Melee", { at(0.52, 0) }, { 46, 0.55, 7.4 }),
	SteelPipe = melee("Steel Pipe", "Common", "Plumbing.", 1900, 25,
		"Melee", { at(0.78, 0) }, { 37, 0.75, 7.6 }),
	BigWrench = melee("Pipe Wrench", "Common", "Fixes most problems.", 1700, 60,
		"Melee", { at(0.585, 0) }, { 40, 0.75, 7 }),
	ClawHammer = melee("Claw Hammer", "Common", "Everything looks like a nail.", 650, 35,
		"Melee", { at(0.455, 0) }, { 32, 0.55, 6.4 }),
	Sledgehammer = melee("Sledgehammer", "Rare", "Slow. It only has to land once.", 5200, 260,
		"Heavy", { at(2.34, 0), at(0.585, 0), scale = 0.94 }, { 95, 1.4, 8.6 }),
	SpikedMace = melee("Spiked Mace", "Epic", "From a museum. The museum will not mind.", 2200, 650,
		"Melee", { at(0.52, 0) }, { 62, 0.85, 7.6 }),
	GolfClub = melee("Golf Club", "Common", "Fore!", 430, 45,
		"TwoHand", { at(0.975, 0), at(0.5525, 0), scale = 0.95 }, { 30, 0.6, 8.2 }),
	CricketBat = melee("Cricket Bat", "Common", "Flat, wide and heavy.", 1300, 55,
		"TwoHand", { at(0.845, 0), at(0.39, 0) }, { 39, 0.72, 7.8 }),
	FryingPan = melee("Frying Pan", "Common", "Also cooks.", 1500, 30,
		"Melee", { at(0.4875, 0) }, { 34, 0.65, 6.6 }),
	SteelKnuckles = melee("Steel Knuckles", "Uncommon", "For when they get too close.", 300, 90,
		"Fists", { at(0, 0), scale = 1.15 }, { 26, 0.3, 5 }),
	-- Tools.
	FoldingShovel = melee("Folding Shovel", "Uncommon", "Digs, chops and folds.", 1300, 110,
		"Melee", { at(0.78, 0) }, { 40, 0.65, 7.2 }),
	Pickaxe = melee("Pickaxe", "Uncommon", "Hard on rock. Harder on skulls.", 3300, 130,
		"Heavy", { at(2.275, 0), at(0.585, 0), scale = 0.92 }, { 78, 1.25, 8.6 }),
	Sickle = melee("Sickle", "Common", "Harvest time.", 450, 40,
		"Melee", { at(-0.403, 0) }, { 31, 0.48, 6.6 }),
	IceAxe = melee("Ice Axe", "Rare", "Climbs, and does not let go.", 550, 260,
		"Melee", { at(0.715, 0) }, { 45, 0.6, 7.4 }),
	HalliganTool = melee("Halligan Bar", "Rare", "Opens doors, among other things.", 4200, 280,
		"Heavy", { at(2.145, 0), at(0.845, 0), scale = 0.95 }, { 68, 1.05, 8.2 }),
	Chainsaw = melee("Chainsaw", "Legendary", "Everybody will know you are here.", 6800, 1800,
		"Chainsaw", { at(0.195, 0.403), at(1.378, 0.572) }, { 22, 0.22, 6.8, true }),
	-- Long.
	Scythe = melee("Scythe", "Epic", "He would like it back.", 2600, 700,
		"Heavy", { at(4.55, 0), at(1.95, 0), scale = 0.76 }, { 76, 1.15, 10 }),
	KnifeSpear = melee("Knife Spear", "Common", "A knife, a broomstick and tape. Keeps them away.", 1400, 60,
		"Spear", { at(2.795, 0), at(4.68, 0), scale = 0.82 }, { 42, 0.8, 10.5 }),
	Trident = melee("Trident", "Rare", "Three wounds for the price of one.", 2300, 340,
		"Spear", { at(2.795, 0), at(4.68, 0), scale = 0.8 }, { 58, 0.9, 10.2 }),
	Halberd = melee("Halberd", "Legendary", "An axe, a hook and a spike, two meters away.", 3200, 1500,
		"Heavy", { at(5.2, 0), at(2.795, 0), scale = 0.76 }, { 90, 1.2, 10.4 }),
}

return MeleeCatalog
