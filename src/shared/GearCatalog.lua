--[[
	GearCatalog (ModuleScript, shared)

	The clothes, armor and packs of the kit, and the upgrades that go on helmets and vests, for
	ItemCatalog. How they look worn is in ReplicatedStorage.WornModels, and the upgrades in
	ReplicatedStorage.GearUpgrades, with the same id. Upgrades are put on at the gear bench (see
	WeaponBuild and Workshop).

		GearCatalog.ITEMS  -- { [id] = item, as ItemCatalog's }

	Besides what ItemCatalog explains, gear may have:
		armor     points of protection (see Harm)
		mounts    where upgrades go on it
	And upgrades have `upgrade`: { slot (of the gear that takes it), mounts (where on it), armor?,
	pockets? }.

	TODO: decision pending. Every number here is a first proposal for the team to balance.
]]

local GearCatalog = {}

-- What gear is worth, by its rarity.
local VALUES = { Common = 40, Uncommon = 90, Rare = 220, Epic = 450, Legendary = 800 }
local GRAMS_PER_POCKET = 1000
GearCatalog.GRAMS_PER_POCKET = GRAMS_PER_POCKET -- What each pocket that an upgrade adds holds.

-- id = { name, slot, rarity, grams, description, extra? }. extra: armor, pockets, holds (grams;
-- GRAMS_PER_POCKET a pocket if it does not say), mounts.
-- Where upgrades go on pants with a belt, and on those made for work.
local BELT_LOOPS = { "Belt", "Holster", "LeftLeg", "PouchRight" }
local DUTY_BELT = { "Belt", "BeltBack", "Holster", "LeftLeg", "PouchLeft", "PouchRight" }

local GEAR = {
	-- Shirts
	BohoShirt = { "Boho Blouse", "Shirt", "Common", 250, "Light, loose and colourful." },
	CombatShirt = { "Combat Shirt", "Shirt", "Uncommon", 350, "Made to be worn under armor.", { pockets = 2 } },
	DenimJacket = { "Denim Jacket", "Shirt", "Common", 900, "A classic that never wears out.", { pockets = 2 } },
	DressShirt = { "Dress Shirt", "Shirt", "Common", 250, "For an apocalypse with style." },
	FlannelShirt = { "Flannel Shirt", "Shirt", "Common", 400, "Warm, and good for the woods.", { pockets = 2 } },
	MinimalTee = { "Plain Black Tee", "Shirt", "Common", 180, "Nothing to it." },
	PoloShirt = { "Polo Shirt", "Shirt", "Common", 220, "Smart enough for anywhere." },
	Poncho = { "Wool Poncho", "Shirt", "Uncommon", 800, "Keeps out the rain and the cold." },
	RippedShirt1 = { "Worn Shirt", "Shirt", "Common", 180, "A little torn." },
	RippedShirt2 = { "Ripped Shirt", "Shirt", "Common", 170, "It has seen some fights." },
	RippedShirt3 = { "Shredded Shirt", "Shirt", "Common", 150, "More holes than shirt." },
	SoftshellJacket = { "Softshell Jacket", "Shirt", "Rare", 600, "Windproof, waterproof, and warm.", { pockets = 2 } },
	SportsJersey = { "Sports Jersey", "Shirt", "Common", 200, "Number ten, whoever that was." },
	SuitJacket = { "Suit and Tie", "Shirt", "Uncommon", 900, "Dressed for a funeral.", { pockets = 1 } },
	TShirt = { "T-Shirt", "Shirt", "Common", 180, "Plain and comfortable." },
	TShirtRipped = { "Torn T-Shirt", "Shirt", "Common", 170, "Barely holding together." },
	TrackJacket = { "Track Jacket", "Shirt", "Common", 450, "Zipped up to the chin.", { pockets = 2 } },
	Turtleneck = { "Turtleneck", "Shirt", "Common", 400, "Warm around the neck." },
	BomberJacket = { "Bomber Jacket", "Shirt", "Uncommon", 900, "Ribbed cuffs and a warm lining.", { pockets = 3 } },
	BretonTee = { "Breton Tee", "Shirt", "Common", 200, "Striped, like a sailor's." },
	CableSweater = { "Cable Sweater", "Shirt", "Common", 700, "Knitted by someone patient." },
	FirefighterJacket = { "Firefighter Jacket", "Shirt", "Epic", 2600, "Thick, and made for fire.", { armor = 2, pockets = 3 } },
	FleeceJacket = { "Fleece Jacket", "Shirt", "Common", 500, "Soft and warm.", { pockets = 2 } },
	GraphicTee = { "Graphic Tee", "Shirt", "Common", 180, "Its print is still in one piece." },
	HawaiianShirt = { "Hawaiian Shirt", "Shirt", "Common", 200, "Dressed for a holiday that never came." },
	HazmatJacket = { "Hazmat Jacket", "Shirt", "Rare", 1200, "Sealed at the wrists and the neck." },
	LeatherJacket = { "Leather Jacket", "Shirt", "Uncommon", 1600, "Heavy, tough and full of zippers.", { pockets = 3 } },
	M65Jacket = { "M65 Field Jacket", "Shirt", "Rare", 1500, "Four big pockets and a hidden hood.", { pockets = 4 } },
	Parka = { "Parka", "Shirt", "Rare", 1700, "Made for the worst of winter.", { pockets = 4 } },
	PufferJacket = { "Puffer Jacket", "Shirt", "Uncommon", 700, "Light, puffy and very warm.", { pockets = 2 } },
	PufferVest = { "Puffer Vest", "Shirt", "Common", 450, "Warm, with the arms free.", { pockets = 2 } },
	Raincoat = { "Raincoat", "Shirt", "Common", 500, "Not a drop gets in.", { pockets = 2 } },
	SherpaTrucker = { "Sherpa Trucker Jacket", "Shirt", "Uncommon", 1200, "Corduroy outside, wool inside.", { pockets = 2 } },
	TankTop = { "Tank Top", "Shirt", "Common", 130, "For the hottest days." },
	TrenchCoat = { "Trench Coat", "Shirt", "Uncommon", 1400, "Long, belted and mysterious.", { pockets = 2 } },
	VarsityJacket = { "Varsity Jacket", "Shirt", "Common", 900, "From a team that no longer plays.", { pockets = 2 } },
	WorkShirt = { "Work Shirt", "Shirt", "Common", 350, "Sleeves up, ready to work.", { pockets = 2 } },
	BlackOpsJacket = { "Black Ops Jacket", "Shirt", "Legendary", 1700, "Ripstop laced with carbon threads, padded where it counts.", { armor = 8,
		pockets = 3 } },
	-- Pants
	AthleticShorts = { "Athletic Shorts", "Pants", "Common", 150, "Light, and nothing else." },
	BohoPants = { "Boho Pants", "Pants", "Common", 300, "Loose, with a sash.", { pockets = 1 } },
	CargoShorts = { "Cargo Shorts", "Pants", "Common", 400, "All the pockets, half the leg.", { pockets = 4, mounts = DUTY_BELT } },
	Chinos = { "Chinos", "Pants", "Common", 450, "Neat and practical.", { pockets = 2, mounts = BELT_LOOPS } },
	CombatPants = { "Combat Pants", "Pants", "Rare", 700, "Reinforced and full of pockets.", { pockets = 4, holds = 5000, mounts = DUTY_BELT } },
	DressPants = { "Dress Pants", "Pants", "Common", 400, "Pressed, once.", { pockets = 2, mounts = BELT_LOOPS } },
	JeansRipped = { "Ripped Jeans", "Pants", "Common", 600, "Fashion, or the end of the world.", { pockets = 2, mounts = BELT_LOOPS } },
	Joggers = { "Joggers", "Pants", "Common", 400, "Easy to run in.", { pockets = 2 } },
	MinimalTrousers = { "Cropped Trousers", "Pants", "Common", 400, "Straight cut, above the ankle.", { pockets = 2, mounts = BELT_LOOPS } },
	RippedPants1 = { "Worn Jeans", "Pants", "Common", 600, "A little faded.", { pockets = 2, mounts = BELT_LOOPS } },
	RippedPants2 = { "Torn Jeans", "Pants", "Common", 580, "Torn at the knees.", { pockets = 2, mounts = BELT_LOOPS } },
	RippedPants3 = { "Shredded Jeans", "Pants", "Common", 550, "Hanging by threads.", { pockets = 1, mounts = BELT_LOOPS } },
	Sweatpants = { "Sweatpants", "Pants", "Common", 450, "Soft and warm." },
	TrackPants = { "Track Pants", "Pants", "Common", 400, "With stripes down the side.", { pockets = 2 } },
	CorduroyPants = { "Corduroy Pants", "Pants", "Common", 600, "Soft, ribbed and a bit old.", { pockets = 2, mounts = BELT_LOOPS } },
	DenimShorts = { "Denim Shorts", "Pants", "Common", 350, "They used to be jeans.", { pockets = 2, mounts = BELT_LOOPS } },
	FirefighterPants = { "Firefighter Pants", "Pants", "Epic", 1900, "Heavy, padded at the knees.", { armor = 2, pockets = 2, mounts = DUTY_BELT } },
	HazmatPants = { "Hazmat Pants", "Pants", "Rare", 900, "Nothing gets through them." },
	LeatherPants = { "Leather Pants", "Pants", "Uncommon", 1100, "Tough, tight and noisy.", { pockets = 2, mounts = BELT_LOOPS } },
	Overalls = { "Denim Overalls", "Pants", "Common", 900, "Made for the farm, with room for tools.", { pockets = 5 } },
	PlaidTrousers = { "Plaid Trousers", "Pants", "Common", 450, "Bold, in any light.", { pockets = 2, mounts = BELT_LOOPS } },
	SkinnyJeans = { "Skinny Jeans", "Pants", "Common", 550, "Not made for climbing.", { pockets = 2, mounts = BELT_LOOPS } },
	SnowPants = { "Snow Pants", "Pants", "Uncommon", 900, "Padded and waterproof.", { pockets = 2, mounts = DUTY_BELT } },
	WorkPants = { "Work Pants", "Pants", "Uncommon", 800, "Double knees and a loop for the hammer.", { pockets = 5, mounts = DUTY_BELT } },
	BlackOpsPants = { "Black Ops Pants", "Pants", "Legendary", 1300, "Carbon threads from the waist to the ankle.", { armor = 6,
		pockets = 6, mounts = DUTY_BELT } },
	-- Boots and gloves
	DesertBoots = { "Desert Boots", "Boots", "Uncommon", 1300, "Light and breathable." },
	Sneakers = { "Sneakers", "Boots", "Common", 700, "Quiet on any floor." },
	WorkBoots = { "Work Boots", "Boots", "Common", 1600, "Steel toes and thick soles." },
	DressShoes = { "Dress Shoes", "Boots", "Common", 900, "Polished, once." },
	HighTops = { "High Tops", "Boots", "Common", 800, "Canvas, laced over the ankle." },
	HikingBoots = { "Hiking Boots", "Boots", "Uncommon", 1300, "A good grip on any trail." },
	RubberBoots = { "Rubber Boots", "Boots", "Common", 1500, "Dry feet, whatever you step in." },
	SnowBoots = { "Snow Boots", "Boots", "Uncommon", 1700, "Lined with wool." },
	FingerlessGloves = { "Fingerless Gloves", "Gloves", "Common", 100, "A good grip on the trigger." },
	LeatherGloves = { "Leather Gloves", "Gloves", "Common", 150, "Tough and simple." },
	WinterGloves = { "Winter Gloves", "Gloves", "Uncommon", 200, "Thick and warm." },
	RubberGloves = { "Rubber Gloves", "Gloves", "Common", 120, "Up to the elbow. Keep it clean." },
	WorkGloves = { "Work Gloves", "Gloves", "Common", 180, "Leather palms for rough jobs." },
	BlackOpsBoots = { "Black Ops Boots", "Boots", "Legendary", 1500, "Tall, quiet, and armored at the ankle.", { armor = 3 } },
	JungleBoots = { "Jungle Boots", "Boots", "Rare", 1300, "Canvas shafts and drains for the swamp." },
	PatrolBoots = { "Patrol Boots", "Boots", "Uncommon", 1400, "Laced in front, zipped on the side." },
	ChelseaBoots = { "Chelsea Boots", "Boots", "Common", 900, "Suede, with no laces to tie." },
	CowboyBoots = { "Cowboy Boots", "Boots", "Uncommon", 1400, "Stitched by hand. Spurs not included." },
	KnitGloves = { "Knit Gloves", "Gloves", "Common", 80, "Wool, and a little warmth." },
	MechanicGloves = { "Mechanic Gloves", "Gloves", "Uncommon", 160, "Rubber where the tools slip." },
	MilitaryGloves = { "Military Gloves", "Gloves", "Rare", 220, "Hard knuckles and a grippy palm.", { armor = 1 } },
	BlackOpsGloves = { "Black Ops Gloves", "Gloves", "Legendary", 240, "Carbon over every knuckle.", { armor = 2 } },
	-- Hats and masks. They go where the helmet does.
	Balaclava = { "Balaclava", "Helmet", "Uncommon", 120, "Only the eyes show." },
	Bandana = { "Bandana", "Helmet", "Common", 50, "Over the nose, against the dust." },
	BaseballCap = { "Baseball Cap", "Helmet", "Common", 100, "Keeps the sun out." },
	Beanie = { "Beanie", "Helmet", "Common", 90, "Warm ears." },
	Beret = { "Beret", "Helmet", "Uncommon", 110, "Worn with pride, and a badge." },
	BoonieHat = { "Boonie Hat", "Helmet", "Common", 130, "Shade all around." },
	Respirator = { "Respirator", "Helmet", "Rare", 400, "Two filters over nose and mouth." },
	Scarf = { "Wool Scarf", "Helmet", "Common", 200, "Long enough to go around twice." },
	Shemagh = { "Shemagh", "Helmet", "Uncommon", 180, "Against sand, sun and cold." },
	Sunglasses = { "Sunglasses", "Helmet", "Common", 40, "The future is still bright." },
	TacticalGoggles = { "Tactical Goggles", "Helmet", "Uncommon", 180, "Stops dust and splinters." },
	Ushanka = { "Ushanka", "Helmet", "Uncommon", 300, "Fur flaps for the coldest nights." },
	-- Helmets
	HelmetBump = { "Bump Helmet", "Helmet", "Uncommon", 700, "Light, with rails for upgrades.", { armor = 5,
		mounts = { "Back", "Ears", "Eyes", "Face", "NVG", "RailLeft", "RailRight" } } },
	HelmetFAST = { "FAST Ballistic Helmet", "Helmet", "Epic", 1400, "Stops rounds, and takes every upgrade.", { armor = 20,
		mounts = { "Back", "Ears", "Eyes", "Face", "NVG", "RailLeft", "RailRight", "Top" } } },
	HelmetHeavy = { "Heavy Helmet", "Helmet", "Legendary", 4500, "A steel helmet with an armored visor.", { armor = 40 } },
	HelmetM1 = { "M1 Steel Helmet", "Helmet", "Common", 1300, "An old steel pot. Still works.", { armor = 12 } },
	HelmetMICH = { "MICH Helmet", "Helmet", "Rare", 1500, "Ballistic, with rails for upgrades.", { armor = 22,
		mounts = { "Back", "Ears", "Eyes", "Face", "NVG", "RailLeft", "RailRight", "Top" } } },
	HelmetPASGT = { "PASGT Helmet", "Helmet", "Uncommon", 1600, "The classic ballistic helmet.", { armor = 18 } },
	HelmetSkate = { "Skate Helmet", "Helmet", "Common", 450, "For falls, not for bullets.", { armor = 4,
		mounts = { "Ears", "Eyes", "RailRight" } } },
	HelmetWork = { "Hard Hat", "Helmet", "Uncommon", 420, "Safety first, even now.", { armor = 8,
		mounts = { "Ears", "Eyes", "RailRight" } } },
	BlackOpsHelmet = { "Black Ops Helmet", "Helmet", "Legendary", 1300, "A carbon shell that takes every upgrade.", { armor = 34,
		mounts = { "Back", "Ears", "Eyes", "Face", "NVG", "RailLeft", "RailRight", "Top" } } },
	-- Vests
	ChestRig = { "Chest Rig", "Vest", "Uncommon", 900, "All pockets, no armor.", { pockets = 6, holds = 8000,
		mounts = { "Chest", "SideLeft", "SideRight" } } },
	HeavyArmorVest = { "Heavy Armor Vest", "Vest", "Legendary", 8000, "Covers everything. Weighs a ton.", { armor = 35,
		pockets = 2, mounts = { "Back", "Chest", "Collar", "Front", "Groin", "PlateBack", "PlateFront", "ShoulderLeft",
			"ShoulderRight", "SideLeft", "SideRight", "StrapLeft", "StrapRight" } } },
	PlateCarrier = { "Plate Carrier", "Vest", "Rare", 1800, "Takes plates and pouches of every kind.", { armor = 15,
		pockets = 2, mounts = { "Back", "Chest", "Collar", "Front", "Groin", "PlateBack", "PlateFront", "ShoulderLeft",
			"ShoulderRight", "SideLeft", "SideRight", "StrapLeft", "StrapRight" } } },
	BlackOpsVest = { "Black Ops Plate Carrier", "Vest", "Legendary", 1900, "Laser-cut, laced with carbon, and made to be filled.", {
		armor = 25, pockets = 4, holds = 5000, mounts = { "Back", "Chest", "Collar", "Front", "Groin", "PlateBack", "PlateFront",
			"ShoulderLeft", "ShoulderRight", "SideLeft", "SideRight", "StrapLeft", "StrapRight" } } },
	-- Leg armor
	ShinGuards = { "Shin Guards", "LegArmor", "Uncommon", 700, "Hard plastic over the shins.", { armor = 8 } },
	ThighArmor = { "Ballistic Thigh Armor", "LegArmor", "Rare", 1500, "Soft armor for the legs.", { armor = 12 } },
	BlackOpsLegArmor = { "Black Ops Leg Armor", "LegArmor", "Legendary", 1400, "Carbon shells over the knees, pouches on the calves.", { armor = 22 } },
	-- Packs
	AssaultPack = { "Assault Pack", "Backpack", "Rare", 1600, "Made to carry ammo into a fight.", { pockets = 12, holds = 25000 } },
	Daypack = { "Daypack", "Backpack", "Common", 600, "Small, for a day out.", { pockets = 6, holds = 12000 } },
	DuffelBag = { "Duffel Bag", "Backpack", "Uncommon", 1200, "Big, but awkward to carry.", { pockets = 10, holds = 20000 } },
	MulePack = { "Mule Pack", "Backpack", "Legendary", 3500, "Carries more than you can.", { pockets = 18, holds = 50000 } },
	Rucksack = { "Expedition Rucksack", "Backpack", "Epic", 2200, "For long trips into the wild.", { pockets = 14, holds = 35000 } },
	SleepingBag = { "Sleeping Bag", "Backpack", "Common", 1500, "Warm nights, and a little room.", { pockets = 2, holds = 3000 } },
}

-- Of the existing gear, what the kit adds: points of armor, and where upgrades go.
GearCatalog.EXTRA = {
	BulletproofVest = { armor = 25, mounts = { "Chest", "PlateFront", "StrapLeft", "StrapRight" } },
	TacticalVest = { armor = 8, mounts = { "Back", "Front", "PlateBack", "PlateFront", "SideLeft", "SideRight",
		"StrapLeft", "StrapRight" } },
	Jeans = { mounts = BELT_LOOPS },
	CamoPants = { mounts = DUTY_BELT },
	CargoPants = { mounts = DUTY_BELT },
	KneePads = { armor = 5 },
	LegPlates = { armor = 20 },
	CombatHelmet = { armor = 20 },
}

-- id = { name, rarity, grams, slot of the gear, mounts of it, extra? }. extra: armor, pockets.
local HELMET, VEST, PANTS = "Helmet", "Vest", "Pants"
local SIDES = { "SideLeft", "SideRight" }
local STRAPS = { "StrapLeft", "StrapRight" }
local RAILS = { "RailLeft", "RailRight" }
local POUCHES = { "PouchLeft", "PouchRight" }
local UPGRADES = {
	FaceShield = { "Ballistic Face Shield", "Epic", 900, HELMET, { "Face" }, { armor = 10 } },
	Headset = { "Comms Headset", "Uncommon", 350, HELMET, { "Ears" } },
	HelmetLight = { "Helmet Light", "Common", 120, HELMET, { "RailLeft", "RailRight" } },
	IRStrobe = { "Helmet IR Strobe", "Uncommon", 50, HELMET, { "Top" } },
	Mandible = { "Mandible Guard", "Rare", 400, HELMET, { "Face" }, { armor = 6 } },
	NVGBattery = { "NVG Battery Pack", "Uncommon", 250, HELMET, { "Back" } },
	NVGBinocular = { "Binocular Night Vision", "Legendary", 900, HELMET, { "NVG" } },
	NVGMonocular = { "Monocular Night Vision", "Epic", 400, HELMET, { "NVG" } },
	AdminPouch = { "Admin Pouch", "Common", 150, VEST, { "Chest" }, { pockets = 1 } },
	CollarGuard = { "Collar Guard", "Uncommon", 400, VEST, { "Collar" }, { armor = 5 } },
	GrenadePouch = { "Grenade Pouch", "Common", 80, VEST, SIDES, { pockets = 1 } },
	GroinGuard = { "Groin Guard", "Uncommon", 400, VEST, { "Groin" }, { armor = 5 } },
	HydrationPack = { "Hydration Pack", "Uncommon", 300, VEST, { "Back" }, { pockets = 1 } },
	MagPouchDouble = { "Double Magazine Pouch", "Common", 150, VEST, { "Front" }, { pockets = 2 } },
	MagPouchQuad = { "Quad Magazine Pouch", "Rare", 300, VEST, { "Front" }, { pockets = 4 } },
	MagPouchTriple = { "Triple Magazine Pouch", "Uncommon", 220, VEST, { "Front" }, { pockets = 3 } },
	MedPouch = { "Medical Pouch", "Uncommon", 200, VEST, SIDES, { pockets = 2 } },
	PlateCeramic = { "Ceramic Plate (Level IV)", "Legendary", 2900, VEST, { "PlateFront", "PlateBack" }, { armor = 45 } },
	PlatePE = { "Polyethylene Plate (Level III)", "Epic", 1500, VEST, { "PlateFront", "PlateBack" }, { armor = 28 } },
	PlateSteel = { "Steel Plate (Level III)", "Rare", 3600, VEST, { "PlateFront", "PlateBack" }, { armor = 30 } },
	RadioPouch = { "Radio Pouch", "Common", 120, VEST, SIDES, { pockets = 1 } },
	ShoulderPad = { "Shoulder Pad", "Common", 300, VEST, { "ShoulderLeft", "ShoulderRight" }, { armor = 4 } },
	SidePlate = { "Side Plate", "Rare", 1000, VEST, SIDES, { armor = 8 } },
	UtilityPouch = { "Utility Pouch", "Common", 180, VEST, { "Front" }, { pockets = 3 } },
	-- Eyes, ears and light, from the hardware store to the Black Ops
	SafetyGoggles = { "Safety Goggles", "Common", 90, HELMET, { "Eyes" } },
	HelmetGoggles = { "Ballistic Goggles", "Rare", 180, HELMET, { "Eyes" }, { armor = 2 } },
	BlackOpsGoggles = { "Black Ops Goggles", "Legendary", 210, HELMET, { "Eyes" }, { armor = 4 } },
	MeshMask = { "Mesh Mask", "Uncommon", 220, HELMET, { "Face" }, { armor = 3 } },
	BlackOpsMask = { "Black Ops Half Mask", "Legendary", 480, HELMET, { "Face" }, { armor = 10 } },
	EarMuffs = { "Ear Muffs", "Common", 240, HELMET, { "Ears" } },
	BlackOpsHeadset = { "Black Ops Headset", "Legendary", 330, HELMET, { "Ears" } },
	HeadLamp = { "Head Lamp", "Common", 90, HELMET, RAILS },
	BlackOpsLight = { "Black Ops Light and Camera", "Legendary", 160, HELMET, RAILS },
	NVGDigital = { "Digital Night Vision", "Rare", 320, HELMET, { "NVG" } },
	NVGQuad = { "Panoramic Night Vision", "Legendary", 780, HELMET, { "NVG" } },
	-- On the straps and the front of a vest
	StrapPouch = { "Strap Pouch", "Common", 90, VEST, STRAPS, { pockets = 1 } },
	StrapRadio = { "Shoulder Radio", "Rare", 320, VEST, STRAPS },
	BlackOpsMagPouch = { "Black Ops Magazine Pouch", "Legendary", 340, VEST, { "Front" }, { pockets = 5 } },
	-- On the belt and the thighs. What is in the Secondary slot goes in the holster, and a knife in the sheath.
	BattleBelt = { "Battle Belt", "Uncommon", 500, PANTS, { "Belt" }, { pockets = 1 } },
	BlackOpsBelt = { "Black Ops Belt", "Legendary", 450, PANTS, { "Belt" }, { armor = 2, pockets = 2 } },
	HolsterLeather = { "Leather Holster", "Common", 220, PANTS, { "Holster" } },
	HolsterBelt = { "Hard Belt Holster", "Uncommon", 180, PANTS, { "Holster" } },
	HolsterThigh = { "Thigh Holster", "Rare", 320, PANTS, { "Holster" } },
	BlackOpsHolster = { "Black Ops Holster", "Legendary", 280, PANTS, { "Holster" } },
	KnifeSheath = { "Knife Sheath", "Common", 140, PANTS, { "LeftLeg" } },
	ThighRig = { "Thigh Rig", "Uncommon", 380, PANTS, { "LeftLeg" }, { pockets = 3 } },
	BlackOpsThighRig = { "Black Ops Thigh Rig", "Legendary", 360, PANTS, { "LeftLeg" }, { pockets = 4 } },
	BeltPouch = { "Belt Pouch", "Common", 110, PANTS, POUCHES, { pockets = 1 } },
	BeltMagPouch = { "Pistol Magazine Pouch", "Uncommon", 120, PANTS, POUCHES, { pockets = 2 } },
	BeltMedPouch = { "Belt First Aid Pouch", "Uncommon", 160, PANTS, POUCHES, { pockets = 1 } },
	Handcuffs = { "Handcuffs", "Uncommon", 280, PANTS, POUCHES },
	DumpPouch = { "Dump Pouch", "Common", 150, PANTS, { "BeltBack" }, { pockets = 2 } },
}

-- The most pockets that upgrades can add to one piece of gear of each slot.
GearCatalog.MOST_UPGRADE_POCKETS = { Vest = 13, Pants = 12 }

local function describeUpgrade(slot, extra)
	local effects = { slot == PANTS and "Goes on pants with a belt." or ("Goes on a %s with room for it."):format(slot:lower()) }
	if extra.armor then
		table.insert(effects, ("+%d armor."):format(extra.armor))
	end
	if extra.pockets then
		table.insert(effects, ("+%d pocket%s."):format(extra.pockets, extra.pockets > 1 and "s" or ""))
	end
	return table.concat(effects, " ")
end

GearCatalog.ITEMS = {}
for id, row in pairs(GEAR) do
	local name, slot, rarity, grams, description, extra = table.unpack(row, 1, 6)
	extra = extra or {}
	GearCatalog.ITEMS[id] = {
		name = name,
		category = "Gear",
		rarity = rarity,
		description = description,
		slot = slot,
		armor = extra.armor,
		pockets = extra.pockets,
		holds = extra.pockets and (extra.holds or extra.pockets * GRAMS_PER_POCKET),
		mounts = extra.mounts,
		model = { folder = "WornModels", name = id },
		weight = grams,
		value = VALUES[rarity],
	}
end
for id, row in pairs(UPGRADES) do
	local name, rarity, grams, slot, mounts, extra = table.unpack(row, 1, 6)
	extra = extra or {}
	GearCatalog.ITEMS[id] = {
		name = name,
		category = "Gear",
		rarity = rarity,
		description = describeUpgrade(slot, extra),
		upgrade = { slot = slot, mounts = mounts, armor = extra.armor, pockets = extra.pockets },
		model = { folder = "GearUpgrades", name = id },
		weight = grams,
		value = VALUES[rarity],
	}
end

return GearCatalog
