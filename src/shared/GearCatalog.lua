--[[
	GearCatalog (ModuleScript, shared)

	The clothes, armor and packs of the kit, and the upgrades that go on them, for
	ItemCatalog. How they look worn is in ReplicatedStorage.WornModels, and the upgrades in
	ReplicatedStorage.GearUpgrades, with the same id. Upgrades are put on at the gear bench (see
	WeaponBuild and Workshop).

		GearCatalog.ITEMS         -- { [id] = item, as ItemCatalog's }
		GearCatalog.GoesOn(slot)  -- What the upgrades of that slot go on, to be read: "a helmet".

	Besides what ItemCatalog explains, gear may have:
		armor     points of protection (see Harm)
		mounts    where upgrades go on it
	And upgrades have `upgrade`: { slot (of the gear that takes it), mounts (where on it), armor?,
	pockets?, event? (it is not found: only an event gives it) }.

	TODO: decision pending. Every number here is a first proposal for the team to balance.
]]

local GearCatalog = {}

-- What gear is worth, by its rarity.
local VALUES = { Common = 40, Uncommon = 90, Rare = 220, Epic = 450, Legendary = 800 }
local GRAMS_PER_POCKET = 1000
GearCatalog.GRAMS_PER_POCKET = GRAMS_PER_POCKET -- What each pocket that an upgrade adds holds.

-- Where upgrades go on pants with a belt, and on those made for work.
local BELT_LOOPS = { "Belt", "Holster", "LeftLeg", "PouchRight" }
local DUTY_BELT = { "Belt", "BeltBack", "Holster", "LeftLeg", "PouchLeft", "PouchRight" }
-- On a shirt. Elbow pads need long sleeves, and a hood or a thick coat leaves no room for the rest.
local LONG_SLEEVES = { "BandLeft", "BandRight", "Elbows", "Harness", "Neck", "Wrist" }
local SHORT_SLEEVES = { "BandLeft", "BandRight", "Harness", "Neck", "Wrist" }
local HOODED = { "BandLeft", "BandRight", "Elbows", "Neck", "Wrist" }
local COAT = { "BandLeft", "BandRight", "Elbows", "Wrist" }
local CUFFS = { "Wrist" }
-- On boots with laces, and on the gloves that have nothing hard on the knuckles.
local LACED_BOOTS = { "Ankle", "Shaft", "Sole" }
local KNUCKLES = { "Knuckles" }
-- On a helmet: just the shell, with rails, with ears of its own shape, and for work or sport.
local BARE_HELMET = { "Cover", "StickerLeft", "StickerRight", "Top" }
local RAILED_HELMET = { "Back", "Cover", "Ears", "Eyes", "Face", "NVG", "RailLeft", "RailRight", "StickerLeft",
	"StickerRight", "Top" }
local CLOSED_HELMET = { "Back", "Ears", "Eyes", "Face", "NVG", "RailLeft", "RailRight", "StickerLeft", "StickerRight",
	"Top" }
local CIVIL_HELMET = { "Ears", "Eyes", "RailRight", "StickerLeft", "StickerRight", "Top" }
-- On a vest that takes everything.
local FULL_VEST = { "Back", "Chest", "Collar", "Front", "Groin", "Patch", "PlateBack", "PlateFront", "ShoulderLeft",
	"ShoulderRight", "SideLeft", "SideRight", "StrapLeft", "StrapRight" }

-- The same without the patch, and with a belt of rounds.
local JUGGERNAUT_VEST = { "Ammo", "Back", "Chest", "Collar", "Front", "Groin", "PlateBack", "PlateFront", "ShoulderLeft",
	"ShoulderRight", "SideLeft", "SideRight", "StrapLeft", "StrapRight" }

-- id = { name, slot, rarity, grams, description, extra? }. extra: armor, pockets, holds (grams;
-- GRAMS_PER_POCKET a pocket if it does not say), mounts.
local GEAR = {
	-- Shirts
	BohoShirt = { "Boho Blouse", "Shirt", "Common", 250, "Light, loose and colourful.", { mounts = LONG_SLEEVES } },
	CombatShirt = { "Combat Shirt", "Shirt", "Uncommon", 350, "Made to be worn under armor.", { pockets = 2, mounts = LONG_SLEEVES } },
	DenimJacket = { "Denim Jacket", "Shirt", "Common", 900, "A classic that never wears out.", { pockets = 2, mounts = LONG_SLEEVES } },
	DressShirt = { "Dress Shirt", "Shirt", "Common", 250, "For an apocalypse with style.", { mounts = LONG_SLEEVES } },
	FlannelShirt = { "Flannel Shirt", "Shirt", "Common", 400, "Warm, and good for the woods.", { pockets = 2, mounts = LONG_SLEEVES } },
	MinimalTee = { "Plain Black Tee", "Shirt", "Common", 180, "Nothing to it.", { mounts = SHORT_SLEEVES } },
	PoloShirt = { "Polo Shirt", "Shirt", "Common", 220, "Smart enough for anywhere.", { mounts = SHORT_SLEEVES } },
	Poncho = { "Wool Poncho", "Shirt", "Uncommon", 800, "Keeps out the rain and the cold.", { mounts = CUFFS } },
	RippedShirt1 = { "Worn Shirt", "Shirt", "Common", 180, "A little torn.", { mounts = SHORT_SLEEVES } },
	RippedShirt2 = { "Ripped Shirt", "Shirt", "Common", 170, "It has seen some fights.", { mounts = SHORT_SLEEVES } },
	RippedShirt3 = { "Shredded Shirt", "Shirt", "Common", 150, "More holes than shirt.", { mounts = SHORT_SLEEVES } },
	SoftshellJacket = { "Softshell Jacket", "Shirt", "Rare", 600, "Windproof, waterproof, and warm.", { pockets = 2, mounts = LONG_SLEEVES } },
	SportsJersey = { "Sports Jersey", "Shirt", "Common", 200, "Number ten, whoever that was.", { mounts = SHORT_SLEEVES } },
	SuitJacket = { "Suit and Tie", "Shirt", "Uncommon", 900, "Dressed for a funeral.", { pockets = 1, mounts = COAT } },
	TShirt = { "T-Shirt", "Shirt", "Common", 180, "Plain and comfortable.", { mounts = SHORT_SLEEVES } },
	TShirtRipped = { "Torn T-Shirt", "Shirt", "Common", 170, "Barely holding together.", { mounts = SHORT_SLEEVES } },
	TrackJacket = { "Track Jacket", "Shirt", "Common", 450, "Zipped up to the chin.", { pockets = 2, mounts = LONG_SLEEVES } },
	Turtleneck = { "Turtleneck", "Shirt", "Common", 400, "Warm around the neck.", { mounts = LONG_SLEEVES } },
	BomberJacket = { "Bomber Jacket", "Shirt", "Uncommon", 900, "Ribbed cuffs and a warm lining.", { pockets = 3, mounts = LONG_SLEEVES } },
	BretonTee = { "Breton Tee", "Shirt", "Common", 200, "Striped, like a sailor's.", { mounts = LONG_SLEEVES } },
	CableSweater = { "Cable Sweater", "Shirt", "Common", 700, "Knitted by someone patient.", { mounts = LONG_SLEEVES } },
	FirefighterJacket = { "Firefighter Jacket", "Shirt", "Epic", 2600, "Thick, and made for fire.", { armor = 2, pockets = 3, mounts = COAT } },
	FleeceJacket = { "Fleece Jacket", "Shirt", "Common", 500, "Soft and warm.", { pockets = 2, mounts = LONG_SLEEVES } },
	GraphicTee = { "Graphic Tee", "Shirt", "Common", 180, "Its print is still in one piece.", { mounts = SHORT_SLEEVES } },
	HawaiianShirt = { "Hawaiian Shirt", "Shirt", "Common", 200, "Dressed for a holiday that never came.", { mounts = SHORT_SLEEVES } },
	HazmatJacket = { "Hazmat Jacket", "Shirt", "Rare", 1200, "Sealed at the wrists and the neck.", { mounts = COAT } },
	LeatherJacket = { "Leather Jacket", "Shirt", "Uncommon", 1600, "Heavy, tough and full of zippers.", { pockets = 3, mounts = LONG_SLEEVES } },
	M65Jacket = { "M65 Field Jacket", "Shirt", "Rare", 1500, "Four big pockets and a hidden hood.", { pockets = 4, mounts = LONG_SLEEVES } },
	Parka = { "Parka", "Shirt", "Rare", 1700, "Made for the worst of winter.", { pockets = 4, mounts = COAT } },
	PufferJacket = { "Puffer Jacket", "Shirt", "Uncommon", 700, "Light, puffy and very warm.", { pockets = 2, mounts = COAT } },
	PufferVest = { "Puffer Vest", "Shirt", "Common", 450, "Warm, with the arms free.", { pockets = 2, mounts = COAT } },
	Raincoat = { "Raincoat", "Shirt", "Common", 500, "Not a drop gets in.", { pockets = 2, mounts = COAT } },
	SherpaTrucker = { "Sherpa Trucker Jacket", "Shirt", "Uncommon", 1200, "Corduroy outside, wool inside.", { pockets = 2,
		mounts = { "BandLeft", "BandRight", "Elbows", "Harness", "Wrist" } } },
	TankTop = { "Tank Top", "Shirt", "Common", 130, "For the hottest days.", { mounts = SHORT_SLEEVES } },
	TrenchCoat = { "Trench Coat", "Shirt", "Uncommon", 1400, "Long, belted and mysterious.", { pockets = 2, mounts = COAT } },
	VarsityJacket = { "Varsity Jacket", "Shirt", "Common", 900, "From a team that no longer plays.", { pockets = 2, mounts = LONG_SLEEVES } },
	WorkShirt = { "Work Shirt", "Shirt", "Common", 350, "Sleeves up, ready to work.", { pockets = 2, mounts = SHORT_SLEEVES } },
	BlackOpsJacket = { "Black Ops Jacket", "Shirt", "Legendary", 1700, "Ripstop laced with carbon threads, padded where it counts.", { armor = 8,
		pockets = 3, mounts = CUFFS } },
	-- For the shift at the hospital, for the woods, and for the army of each place
	JuggernautJacket = { "Juggernaut Jacket", "Shirt", "Legendary", 4200, "Padded to the wrists. Takes arm guards and a shield.", { armor = 10,
		pockets = 1, mounts = { "ArmLeft", "ArmRight", "Shield" } } },
	JuggernautBlackOpsJacket = { "Juggernaut Black Ops Jacket", "Shirt", "Legendary", 4900, "Carbon rings to the wrists, plates over the arms.", {
		armor = 14, pockets = 1, mounts = { "ArmLeft", "ArmRight", "Shield" } } },
	DesertTunic = { "Desert Tunic", "Shirt", "Uncommon", 420, "Rolled sleeves, for the sun and the sand.", { pockets = 3, mounts = SHORT_SLEEVES } },
	ArcticParka = { "Arctic Parka", "Shirt", "Epic", 2100, "Fur around the hood. Made for a white hell.", { armor = 2, pockets = 5, mounts = COAT } },
	ForestSmock = { "Forest Smock", "Shirt", "Rare", 900, "Loops everywhere, to fill with leaves.", { pockets = 4, mounts = HOODED } },
	NavalBlouse = { "Naval Blouse", "Shirt", "Uncommon", 450, "Fresh from the last ship to leave.", { pockets = 3, mounts = LONG_SLEEVES } },
	GhillieJacket = { "Ghillie Jacket", "Shirt", "Epic", 1900, "A soldier from the front, a bush from behind.", { pockets = 2 } },
	ScrubTop = { "Scrub Top", "Shirt", "Common", 200, "Clean, for now.", { pockets = 2, mounts = SHORT_SLEEVES } },
	LabCoat = { "Lab Coat", "Shirt", "Uncommon", 500, "Trust them, they are a doctor.", { pockets = 3, mounts = HOODED } },
	SurgicalGown = { "Surgical Gown", "Shirt", "Common", 250, "Tied at the back, for the operating room.", { mounts = HOODED } },
	ParamedicJacket = { "Paramedic Jacket", "Shirt", "Rare", 1300, "Seen from far away, day and night.", { pockets = 4, mounts = HOODED } },
	HunterJacket = { "Hunting Jacket", "Shirt", "Rare", 1300, "Quiet cloth, and a leather shoulder for the rifle.", { pockets = 5, mounts = HOODED } },
	-- What everyone wore
	PrintTee = { "Printed Tee", "Shirt", "Common", 180, "Printed from the collar to the hem.", { mounts = SHORT_SLEEVES } },
	StripedTee = { "Striped Tee", "Shirt", "Common", 180, "Wide stripes and a pocket.", { pockets = 1, mounts = SHORT_SLEEVES } },
	VNeckTee = { "V-Neck Tee", "Shirt", "Common", 170, "Plain, and a little open.", { mounts = SHORT_SLEEVES } },
	LongSleeveTee = { "Long Sleeve Tee", "Shirt", "Common", 230, "For the evenings.", { mounts = LONG_SLEEVES } },
	RaglanTee = { "Raglan Tee", "Shirt", "Common", 210, "Three quarters of a sleeve, all of the game.", { mounts = SHORT_SLEEVES } },
	OversizedTee = { "Oversized Tee", "Shirt", "Common", 260, "Two sizes up, with a print on the back.", { mounts = SHORT_SLEEVES } },
	HenleyShirt = { "Henley Shirt", "Shirt", "Common", 280, "Three buttons and no collar.", { mounts = LONG_SLEEVES } },
	RugbyShirt = { "Rugby Shirt", "Shirt", "Common", 380, "Thick cotton that stands a tackle.", { mounts = LONG_SLEEVES } },
	PlaidShortShirt = { "Short Sleeve Plaid Shirt", "Shirt", "Common", 260, "Open over a tee.", { pockets = 1, mounts = SHORT_SLEEVES } },
	ZipHoodie = { "Zip Hoodie", "Shirt", "Common", 600, "Open, with the hood down.", { pockets = 2, mounts = HOODED } },
	Cardigan = { "Cardigan", "Shirt", "Common", 550, "Knitted, with wooden buttons.", { pockets = 2, mounts = LONG_SLEEVES } },
	SweaterVest = { "Sweater Vest", "Shirt", "Common", 450, "Over a shirt, like a teacher.", { mounts = LONG_SLEEVES } },
	Overshirt = { "Corduroy Overshirt", "Shirt", "Uncommon", 750, "Half shirt, half jacket.", { pockets = 4, mounts = LONG_SLEEVES } },
	QuiltedJacket = { "Quilted Jacket", "Shirt", "Uncommon", 700, "Stitched in diamonds, light and warm.", { pockets = 2, mounts = LONG_SLEEVES } },
	Windbreaker = { "Windbreaker", "Shirt", "Common", 350, "Three colours, and no wind.", { pockets = 2, mounts = HOODED } },
	DenimVest = { "Denim Vest", "Shirt", "Uncommon", 900, "Cut off at the sleeves, over a hoodie.", { pockets = 2, mounts = HOODED } },
	Waistcoat = { "Waistcoat", "Shirt", "Uncommon", 500, "Buttoned over a white shirt.", { pockets = 2, mounts = LONG_SLEEVES } },
	BasketballJersey = { "Basketball Jersey", "Shirt", "Common", 160, "No sleeves to slow you down.", { mounts = SHORT_SLEEVES } },
	-- The people of the city, at work and out of it
	CoverallTop = { "Mechanic Coveralls Top", "Shirt", "Common", 650, "Zipped up, with grease older than the outbreak.", { pockets = 3, mounts = SHORT_SLEEVES } },
	HiVisJacket = { "High Visibility Jacket", "Shirt", "Uncommon", 1100, "Nobody will say they did not see you.", { pockets = 4, mounts = LONG_SLEEVES } },
	CourierJacket = { "Courier Jacket", "Shirt", "Uncommon", 700, "The last parcels never arrived.", { pockets = 3, mounts = LONG_SLEEVES } },
	GuardShirt = { "Security Guard Shirt", "Shirt", "Common", 300, "Tucked in, with a tie and a badge.", { pockets = 2, mounts = SHORT_SLEEVES } },
	ChefJacket = { "Chef Jacket", "Shirt", "Common", 450, "Two rows of buttons and a red kerchief.", { pockets = 1, mounts = {
		"BandLeft", "BandRight", "Harness", "Wrist" } } },
	ApronShirt = { "Shopkeeper Apron", "Shirt", "Common", 480, "Canvas over a rolled up shirt. Closed until further notice.", { pockets = 3, mounts = SHORT_SLEEVES } },
	ReporterVest = { "Press Vest", "Shirt", "Uncommon", 650, "A pocket for every lens, and one for the truth.", { pockets = 7, mounts = SHORT_SLEEVES } },
	BlazerTee = { "Casual Blazer", "Shirt", "Common", 750, "Over a tee, for the last meeting.", { pockets = 3, mounts = LONG_SLEEVES } },
	WoolOvercoat = { "Wool Overcoat", "Shirt", "Rare", 1900, "Down to the knee, with a scarf inside.", { pockets = 3, mounts = COAT } },
	SuspenderShirt = { "Shirt and Suspenders", "Shirt", "Common", 320, "Linen, sleeves up, and leather straps.", { pockets = 1, mounts = SHORT_SLEEVES } },
	PatchedJacket = { "Patched Jacket", "Shirt", "Common", 950, "It is made of at least five others.", { pockets = 3, mounts = HOODED } },
	-- The mercenaries of the raven, and the one who gives them orders
	MercShirt = { "Mercenary Combat Shirt", "Shirt", "Rare", 480, "Leather on the shoulders and the colour of the company at the neck.", {
		armor = 1, pockets = 2, mounts = { "BandLeft", "BandRight", "Harness", "Wrist" } } },
	MercJacket = { "Mercenary Jacket", "Shirt", "Epic", 1700, "Waxed canvas, wool inside, and a raven on the back.", { armor = 2, pockets = 4,
		mounts = { "BandLeft", "BandRight", "Elbows", "Harness", "Wrist" } } },
	MercCloak = { "Mercenary Scout Cloak", "Shirt", "Epic", 1300, "Wrapped arms, and a torn cape to disappear under.", { pockets = 2, mounts = COAT } },
	MercBossCoat = { "Raven Lord Coat", "Shirt", "Legendary", 2900, "Leather down to the shins. They all step aside when they see it.", {
		armor = 8, pockets = 4, mounts = { "ArmLeft", "ArmRight", "BandLeft", "BandRight", "Elbows", "Wrist" } } },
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
	JuggernautPants = { "Juggernaut Pants", "Pants", "Legendary", 3200, "Padded legs that do not hurry.", { armor = 8, pockets = 4, mounts = DUTY_BELT } },
	JuggernautBlackOpsPants = { "Juggernaut Black Ops Pants", "Pants", "Legendary", 3500, "Carbon cordura, padded from the hip to the ankle.", {
		armor = 11, pockets = 4, mounts = DUTY_BELT } },
	ArcticPants = { "Arctic Pants", "Pants", "Rare", 1300, "Quilted, for deep snow.", { armor = 1, pockets = 4, mounts = DUTY_BELT } },
	NavalPants = { "Naval Pants", "Pants", "Uncommon", 700, "Two pockets on each thigh.", { pockets = 5, mounts = DUTY_BELT } },
	GhilliePants = { "Ghillie Pants", "Pants", "Epic", 1500, "Grass down the back, knee pads in front.", { pockets = 2, mounts = DUTY_BELT } },
	ScrubPants = { "Scrub Pants", "Pants", "Common", 250, "Tied at the waist.", { pockets = 3 } },
	ParamedicPants = { "Paramedic Pants", "Pants", "Uncommon", 800, "Everything at hand, and reflective below the knee.", { pockets = 6, mounts = DUTY_BELT } },
	HunterPants = { "Hunting Pants", "Pants", "Rare", 900, "Leather where the thorns are.", { pockets = 6, mounts = DUTY_BELT } },
	ChinoShorts = { "Chino Shorts", "Pants", "Common", 280, "Neat, down to the knee.", { pockets = 2, mounts = BELT_LOOPS } },
	BoardShorts = { "Board Shorts", "Pants", "Common", 220, "The beach is still there.", { pockets = 1 } },
	BasketballShorts = { "Basketball Shorts", "Pants", "Common", 180, "Long, loose and light." },
	RunningShorts = { "Running Shorts", "Pants", "Common", 120, "Someone is always behind you." },
	SweatShorts = { "Sweat Shorts", "Pants", "Common", 260, "Soft, and good for nothing else.", { pockets = 2 } },
	PajamaPants = { "Pajama Pants", "Pants", "Common", 250, "It started while they slept." },
	Leggings = { "Leggings", "Pants", "Common", 180, "They stretch as far as you do." },
	BaggyPants = { "Parachute Pants", "Pants", "Common", 650, "Wide, with a pocket on every side.", { pockets = 6, mounts = DUTY_BELT } },
	CoverallPants = { "Mechanic Coveralls Pants", "Pants", "Common", 750, "A rag in one pocket, a wrench in the other.", { pockets = 5 } },
	HiVisPants = { "High Visibility Pants", "Pants", "Uncommon", 850, "Reflective below the knee.", { pockets = 5, mounts = DUTY_BELT } },
	UniformTrousers = { "Uniform Trousers", "Pants", "Common", 450, "A stripe down each side.", { pockets = 2, mounts = DUTY_BELT } },
	ChefPants = { "Chef Pants", "Pants", "Common", 380, "Checked, so that nothing shows.", { pockets = 3 } },
	PatchedPants = { "Patched Pants", "Pants", "Common", 650, "More thread than cloth.", { pockets = 3, mounts = BELT_LOOPS } },
	MercPants = { "Mercenary Pants", "Pants", "Rare", 1300, "Steel on the knees and bandages on the shins.", { armor = 2, pockets = 5, mounts = DUTY_BELT } },
	MercBossPants = { "Raven Lord Pants", "Pants", "Legendary", 1500, "Riding leather, with spare rounds on the thigh.", { armor = 4, pockets = 3,
		mounts = DUTY_BELT } },
	-- Boots and gloves
	DesertBoots = { "Desert Boots", "Boots", "Uncommon", 1300, "Light and breathable.", { mounts = LACED_BOOTS } },
	Sneakers = { "Sneakers", "Boots", "Common", 700, "Quiet on any floor." },
	WorkBoots = { "Work Boots", "Boots", "Common", 1600, "Steel toes and thick soles.", { mounts = LACED_BOOTS } },
	DressShoes = { "Dress Shoes", "Boots", "Common", 900, "Polished, once." },
	HighTops = { "High Tops", "Boots", "Common", 800, "Canvas, laced over the ankle." },
	HikingBoots = { "Hiking Boots", "Boots", "Uncommon", 1300, "A good grip on any trail.", { mounts = LACED_BOOTS } },
	RubberBoots = { "Rubber Boots", "Boots", "Common", 1500, "Dry feet, whatever you step in.", { mounts = { "Ankle", "Sole" } } },
	FireBoots = { "Firefighter Boots", "Boots", "Rare", 1700, "Steel under the yellow toe.", { armor = 2, mounts = { "Sole" } } },
	SnowBoots = { "Snow Boots", "Boots", "Uncommon", 1700, "Lined with wool.", { mounts = { "Sole" } } },
	FingerlessGloves = { "Fingerless Gloves", "Gloves", "Common", 100, "A good grip on the trigger.", { mounts = KNUCKLES } },
	LeatherGloves = { "Leather Gloves", "Gloves", "Common", 150, "Tough and simple.", { mounts = KNUCKLES } },
	WinterGloves = { "Winter Gloves", "Gloves", "Uncommon", 200, "Thick and warm.", { mounts = KNUCKLES } },
	RubberGloves = { "Rubber Gloves", "Gloves", "Common", 120, "Up to the elbow. Keep it clean.", { mounts = KNUCKLES } },
	WorkGloves = { "Work Gloves", "Gloves", "Common", 180, "Leather palms for rough jobs.", { mounts = KNUCKLES } },
	FireGloves = { "Firefighter Gloves", "Gloves", "Rare", 260, "Thick leather, with room for the heat outside.", { armor = 1 } },
	BlackOpsBoots = { "Black Ops Boots", "Boots", "Legendary", 1500, "Tall, quiet, and armored at the ankle.", { armor = 3,
		mounts = { "Shaft", "Sole" } } },
	JungleBoots = { "Jungle Boots", "Boots", "Rare", 1300, "Canvas shafts and drains for the swamp.", { mounts = LACED_BOOTS } },
	PatrolBoots = { "Patrol Boots", "Boots", "Uncommon", 1400, "Laced in front, zipped on the side.", { mounts = LACED_BOOTS } },
	ChelseaBoots = { "Chelsea Boots", "Boots", "Common", 900, "Suede, with no laces to tie." },
	CowboyBoots = { "Cowboy Boots", "Boots", "Uncommon", 1400, "Stitched by hand. Spurs not included.", { mounts = { "Ankle" } } },
	KnitGloves = { "Knit Gloves", "Gloves", "Common", 80, "Wool, and a little warmth.", { mounts = KNUCKLES } },
	MechanicGloves = { "Mechanic Gloves", "Gloves", "Uncommon", 160, "Rubber where the tools slip.", { mounts = KNUCKLES } },
	MilitaryGloves = { "Military Gloves", "Gloves", "Rare", 220, "Hard knuckles and a grippy palm.", { armor = 1 } },
	BlackOpsGloves = { "Black Ops Gloves", "Gloves", "Legendary", 240, "Carbon over every knuckle.", { armor = 2 } },
	JuggernautBoots = { "Juggernaut Boots", "Boots", "Legendary", 2600, "Each step is heard.", { armor = 5, mounts = { "Sole" } } },
	JuggernautBlackOpsBoots = { "Juggernaut Black Ops Boots", "Boots", "Legendary", 3000, "Steel toes, and plates up to the shin.", { armor = 7,
		mounts = { "Sole" } } },
	ArcticBoots = { "Arctic Boots", "Boots", "Rare", 1900, "Dry and warm up to the knee.", { mounts = { "Sole" } } },
	GhillieBoots = { "Ghillie Boot Covers", "Boots", "Rare", 900, "They leave no shape in the grass." },
	HunterBoots = { "Hunting Boots", "Boots", "Uncommon", 1600, "Tall, waxed and laced.", { mounts = { "Ankle", "Sole" } } },
	Clogs = { "Medical Clogs", "Boots", "Common", 350, "For very long shifts." },
	RunningShoes = { "Running Shoes", "Boots", "Common", 500, "Made for this, in a way." },
	SlipOns = { "Slip-Ons", "Boots", "Common", 550, "On in a second." },
	SkateShoes = { "Skate Shoes", "Boots", "Common", 800, "Wide laces, flat soles." },
	BasketballShoes = { "Basketball Shoes", "Boots", "Uncommon", 950, "They hold the ankle when you jump." },
	Loafers = { "Loafers", "Boots", "Common", 750, "Leather, with a penny in them." },
	BoatShoes = { "Boat Shoes", "Boots", "Common", 650, "They have never seen a boat." },
	Slides = { "Slides", "Boots", "Common", 300, "Not for running." },
	Sandals = { "Hiking Sandals", "Boots", "Common", 450, "Three straps and fresh air." },
	SafetyShoes = { "Safety Shoes", "Boots", "Common", 1100, "Composite toes, for falling bricks.", { armor = 1 } },
	WornBoots = { "Taped Boots", "Boots", "Common", 1200, "Held together by silver tape.", { mounts = LACED_BOOTS } },
	LaceBoots = { "Brogue Boots", "Boots", "Uncommon", 1200, "Polished leather that can take a long walk.", { mounts = LACED_BOOTS } },
	MercBoots = { "Mercenary Boots", "Boots", "Rare", 1900, "Steel toes and two straps each.", { armor = 2, mounts = LACED_BOOTS } },
	MercBossBoots = { "Raven Lord Boots", "Boots", "Legendary", 2400, "A steel feather up each shin.", { armor = 5, mounts = { "Sole" } } },
	JuggernautGloves = { "Juggernaut Gloves", "Gloves", "Legendary", 420, "Padded, and heavy enough to be a weapon.", { armor = 3 } },
	JuggernautBlackOpsGloves = { "Juggernaut Black Ops Gauntlets", "Gloves", "Legendary", 560, "Carbon knuckles and armored wrists.", { armor = 5 } },
	ArcticMittens = { "Arctic Mittens", "Gloves", "Rare", 260, "One finger free, for the trigger." },
	GhillieGloves = { "Ghillie Gloves", "Gloves", "Rare", 180, "Grass over the knuckles, a clean trigger finger." },
	NitrileGloves = { "Nitrile Gloves", "Gloves", "Common", 20, "Thin, clean, and gone in an hour." },
	HunterGloves = { "Hunting Gloves", "Gloves", "Uncommon", 150, "Warm, with a grip on the palm.", { mounts = KNUCKLES } },
	WoolMitts = { "Wool Mitts", "Gloves", "Common", 90, "Warm hands, free fingers.", { mounts = KNUCKLES } },
	MercGloves = { "Mercenary Gloves", "Gloves", "Rare", 260, "Riveted knuckles over old leather.", { armor = 2 } },
	MercBossGloves = { "Raven Lord Gauntlets", "Gloves", "Legendary", 480, "Four steel points, one for each finger.", { armor = 5 } },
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
	PatrolCap = { "Patrol Cap", "Helmet", "Uncommon", 110, "Flat on top, in the colours of the unit." },
	NavalCap = { "Naval Cap", "Helmet", "Uncommon", 110, "Eight points, and no ship." },
	GhillieHood = { "Ghillie Hood", "Helmet", "Epic", 600, "Grass from the brow to the back. The face stays clear." },
	SurgicalCap = { "Surgical Cap", "Helmet", "Common", 40, "Tied behind the head." },
	SurgicalMask = { "Surgical Mask", "Helmet", "Common", 10, "Three layers, two loops." },
	MedicalVisor = { "Medical Face Shield", "Helmet", "Common", 90, "For what splashes." },
	HunterCap = { "Hunting Cap", "Helmet", "Uncommon", 200, "Flaps for the ears." },
	HunterHat = { "Feathered Hunting Hat", "Helmet", "Uncommon", 180, "Felt, with a trophy in the band." },
	TruckerCap = { "Trucker Cap", "Helmet", "Common", 90, "Foam in front, mesh behind." },
	SnapbackCap = { "Snapback Cap", "Helmet", "Common", 110, "A flat brim, and the sticker long gone." },
	BucketHat = { "Bucket Hat", "Helmet", "Common", 100, "For fishing, or for looking like it." },
	FlatCap = { "Flat Cap", "Helmet", "Common", 130, "Wool, like the ones of old." },
	SunVisor = { "Sun Visor", "Helmet", "Common", 60, "A brim, and nothing else." },
	PomBeanie = { "Pom-Pom Beanie", "Helmet", "Common", 120, "The ball on top is the best part." },
	Fedora = { "Fedora", "Helmet", "Uncommon", 140, "For whoever has a mystery to solve." },
	CowboyHat = { "Cowboy Hat", "Helmet", "Uncommon", 200, "This town is big enough." },
	StrawHat = { "Straw Hat", "Helmet", "Common", 90, "Shade for a day in the fields." },
	BandanaHead = { "Head Bandana", "Helmet", "Common", 50, "Knotted at the back." },
	Headband = { "Headband", "Helmet", "Common", 30, "Keeps the sweat out of your eyes." },
	OverEarHeadphones = { "Headphones", "Helmet", "Uncommon", 260, "There is no music left, but they are warm." },
	StripedScarf = { "Striped Scarf", "Helmet", "Common", 200, "For a team, or for the cold." },
	InfinityScarf = { "Infinity Scarf", "Helmet", "Common", 180, "It has no end." },
	PlaidScarf = { "Plaid Scarf", "Helmet", "Common", 220, "Long, with fringes." },
	SilkScarf = { "Silk Scarf", "Helmet", "Uncommon", 60, "Soft, printed, and out of place." },
	NeckGaiter = { "Neck Gaiter", "Helmet", "Common", 60, "Pulled up over the nose." },
	AviatorGlasses = { "Aviator Glasses", "Helmet", "Common", 35, "Dark lenses and a thin frame." },
	RoundGlasses = { "Round Glasses", "Helmet", "Common", 30, "For a poet." },
	ReadingGlasses = { "Reading Glasses", "Helmet", "Common", 30, "At last, time enough to read." },
	SportGlasses = { "Sport Glasses", "Helmet", "Common", 35, "They wrap around, and stay on." },
	SkiGoggles = { "Ski Goggles", "Helmet", "Uncommon", 160, "A mirror for the snow." },
	GuardCap = { "Security Guard Cap", "Helmet", "Uncommon", 160, "Nobody gets in without a pass." },
	ChefHat = { "Chef Hat", "Helmet", "Common", 80, "As tall as the ego under it." },
	HeadScarf = { "Head Scarf", "Helmet", "Common", 70, "Tied under the chin." },
	DustMask = { "Dust Mask", "Helmet", "Common", 15, "One valve, two elastic bands." },
	MercBalaclava = { "Raven Balaclava", "Helmet", "Rare", 130, "A beak and feathers, where a face should be." },
	MercHood = { "Mercenary Scout Hood", "Helmet", "Rare", 350, "A deep hood, and the colour of the company up to the eyes." },
	-- Helmets
	HelmetBump = { "Bump Helmet", "Helmet", "Uncommon", 700, "Light, with rails for upgrades.", { armor = 5,
		mounts = RAILED_HELMET } },
	HelmetFAST = { "FAST Ballistic Helmet", "Helmet", "Epic", 1400, "Stops rounds, and takes every upgrade.", { armor = 20,
		mounts = RAILED_HELMET } },
	HelmetHeavy = { "Heavy Helmet", "Helmet", "Legendary", 4500, "A steel helmet with an armored visor.", { armor = 40, mounts = BARE_HELMET } },
	HelmetM1 = { "M1 Steel Helmet", "Helmet", "Common", 1300, "An old steel pot. Still works.", { armor = 12, mounts = BARE_HELMET } },
	HelmetMICH = { "MICH Helmet", "Helmet", "Rare", 1500, "Ballistic, with rails for upgrades.", { armor = 22,
		mounts = RAILED_HELMET } },
	HelmetPASGT = { "PASGT Helmet", "Helmet", "Uncommon", 1600, "The classic ballistic helmet.", { armor = 18, mounts = BARE_HELMET } },
	HelmetSkate = { "Skate Helmet", "Helmet", "Common", 450, "For falls, not for bullets.", { armor = 4,
		mounts = CIVIL_HELMET } },
	HelmetWork = { "Hard Hat", "Helmet", "Uncommon", 420, "Safety first, even now.", { armor = 8,
		mounts = CIVIL_HELMET } },
	FireHelmet = { "Firefighter Helmet", "Helmet", "Epic", 1500, "Engine 7. A long brim behind, for what falls from above.", { armor = 12,
		mounts = { "Eyes", "Face", "RailRight" } } },
	BikeHelmet = { "Bike Helmet", "Helmet", "Common", 280, "Look both ways.", { armor = 4, mounts = { "Ears", "Eyes" } } },
	MercHelmet = { "Mercenary Assault Helmet", "Helmet", "Epic", 1900, "A steel brow riveted over a steel pot.", { armor = 26,
		mounts = CLOSED_HELMET } },
	MercBossHelmet = { "Raven Lord Helm", "Helmet", "Legendary", 3400, "A crest of blades, swept back like feathers.", { armor = 42,
		mounts = { "Ears", "Face" } } },
	BlackOpsHelmet = { "Black Ops Helmet", "Helmet", "Legendary", 1300, "A carbon shell that takes every upgrade.", { armor = 34,
		mounts = CLOSED_HELMET } },
	JuggernautHelmet = { "Juggernaut Helmet", "Helmet", "Legendary", 4200, "Steel all around. Add the mask and nothing gets in.", { armor = 42,
		mounts = CLOSED_HELMET } },
	JuggernautBlackOpsHelmet = { "Juggernaut Black Ops Helmet", "Helmet", "Legendary", 4600, "Two shells of carbon, one bolted over the other.", {
		armor = 50, mounts = CLOSED_HELMET } },
	-- Vests
	ChestRig = { "Chest Rig", "Vest", "Uncommon", 900, "All pockets, no armor.", { pockets = 6, holds = 8000,
		mounts = { "Chest", "SideLeft", "SideRight" } } },
	HeavyArmorVest = { "Heavy Armor Vest", "Vest", "Legendary", 8000, "Covers everything. Weighs a ton.", { armor = 35,
		pockets = 2, mounts = FULL_VEST } },
	PlateCarrier = { "Plate Carrier", "Vest", "Rare", 1800, "Takes plates and pouches of every kind.", { armor = 15,
		pockets = 2, mounts = FULL_VEST } },
	BlackOpsVest = { "Black Ops Plate Carrier", "Vest", "Legendary", 1900, "Laser-cut, laced with carbon, and made to be filled.", {
		armor = 25, pockets = 4, holds = 5000, mounts = FULL_VEST } },
	JuggernautVest = { "Juggernaut Vest", "Vest", "Legendary", 9500, "A wall with straps. Takes every plate, pouch and guard.", {
		armor = 42, pockets = 3, holds = 5000, mounts = { "Ammo", "Back", "Chest", "Collar", "Front", "Groin", "Patch",
			"PlateBack", "PlateFront", "ShoulderLeft", "ShoulderRight", "SideLeft", "SideRight", "StrapLeft", "StrapRight" } } },
	JuggernautBlackOpsVest = { "Juggernaut Black Ops Cuirass", "Vest", "Legendary", 11500, "The most armor that a person can carry.", {
		armor = 52, pockets = 3, holds = 5000, mounts = JUGGERNAUT_VEST } },
	MedicVest = { "Medic Vest", "Vest", "Rare", 1300, "Everything to keep someone alive.", { armor = 8, pockets = 6, holds = 7000,
		mounts = { "Back", "Collar", "Patch", "PlateBack", "PlateFront", "ShoulderLeft", "ShoulderRight", "SideLeft", "SideRight" } } },
	AirTankHarness = { "Firefighter Air Tank", "Vest", "Epic", 8500, "Its own air on the back. With the mask on, no other is needed.", { armor = 2,
		mounts = { "StrapRight" } } },
	HunterVest = { "Hunting Vest", "Vest", "Uncommon", 700, "Bright enough for the other hunters. Shells in front, game behind.", {
		pockets = 6, holds = 7000, mounts = { "Patch" } } },
	GhillieVest = { "Ghillie Marksman Vest", "Vest", "Epic", 1700, "Three magazines, a range card and a lot of patience.", { armor = 8,
		pockets = 6, holds = 6000, mounts = { "Collar", "Patch", "PlateBack", "PlateFront", "ShoulderLeft", "ShoulderRight", "SideLeft", "SideRight" } } },
	LifeVest = { "Naval Life Vest", "Vest", "Uncommon", 900, "It floats. So far, so do you.", { armor = 3, pockets = 2,
		mounts = { "SideLeft", "SideRight" } } },
	MercVest = { "Mercenary Plate Carrier", "Vest", "Rare", 1700, "Three magazines and the raven in front.", { armor = 18, pockets = 4,
		holds = 5000, mounts = { "Back", "Chest", "Collar", "Front", "Groin", "PlateBack", "PlateFront", "ShoulderLeft",
			"ShoulderRight", "SideLeft", "SideRight", "StrapRight" } } },
	MercHeavyVest = { "Riveted Assault Cuirass", "Vest", "Epic", 7200, "Steel cut, bent and riveted by hand.", { armor = 34, pockets = 2,
		mounts = JUGGERNAUT_VEST } },
	MercBossVest = { "Raven Lord Cuirass", "Vest", "Legendary", 9000, "Steel feathers, a brass raven, and rounds across the chest.", {
		armor = 46, pockets = 3, holds = 5000, mounts = JUGGERNAUT_VEST } },
	-- Leg armor
	ShinGuards = { "Shin Guards", "LegArmor", "Uncommon", 700, "Hard plastic over the shins.", { armor = 8 } },
	ThighArmor = { "Ballistic Thigh Armor", "LegArmor", "Rare", 1500, "Soft armor for the legs.", { armor = 12 } },
	BlackOpsLegArmor = { "Black Ops Leg Armor", "LegArmor", "Legendary", 1400, "Carbon shells over the knees, pouches on the calves.", { armor = 22 } },
	JuggernautLegArmor = { "Juggernaut Leg Armor", "LegArmor", "Legendary", 4800, "Plates from the hip to the ankle.", { armor = 28 } },
	JuggernautBlackOpsLegArmor = { "Juggernaut Black Ops Leg Armor", "LegArmor", "Legendary", 5600, "Cuisses, knees and greaves of carbon and steel.", {
		armor = 36 } },
	MercLegArmor = { "Riveted Greaves", "LegArmor", "Epic", 2600, "Steel over leather, from the knee down.", { armor = 16 } },
	MercBossLegArmor = { "Raven Lord Greaves", "LegArmor", "Legendary", 4300, "Feathers on the thigh, a spike on each knee.", { armor = 30 } },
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
	FieldShirt = { mounts = LONG_SLEEVES },
	Hoodie = { mounts = HOODED },
	TacticalGloves = { mounts = KNUCKLES },
	CombatBoots = { mounts = LACED_BOOTS },
	BulletproofVest = { armor = 25, mounts = { "Chest", "Patch", "PlateFront", "StrapLeft", "StrapRight" } },
	TacticalVest = { armor = 8, mounts = { "Back", "Front", "Patch", "PlateBack", "PlateFront", "SideLeft", "SideRight",
		"StrapLeft", "StrapRight" } },
	Jeans = { mounts = BELT_LOOPS },
	CamoPants = { mounts = DUTY_BELT },
	CargoPants = { mounts = DUTY_BELT },
	KneePads = { armor = 5 },
	LegPlates = { armor = 20 },
	CombatHelmet = { armor = 20 },
}

-- id = { name, rarity, grams, slot of the gear, mounts of it, extra? }. extra: armor, pockets, note (more
-- to read about it), event (it is not found: only an event gives it).
local HELMET, VEST, PANTS, SHIRT, BOOTS, GLOVES = "Helmet", "Vest", "Pants", "Shirt", "Boots", "Gloves"
local SIDES = { "SideLeft", "SideRight" }
local STRAPS = { "StrapLeft", "StrapRight" }
local RAILS = { "RailLeft", "RailRight" }
local POUCHES = { "PouchLeft", "PouchRight" }
local BANDS = { "BandLeft", "BandRight" }
local STICKERS = { "StickerLeft", "StickerRight" }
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
	-- On the belt, on the right hip and on the left thigh. What is in the Secondary slot goes in the holster, and
	-- a knife in the sheath, which hangs from the left hip.
	BattleBelt = { "Battle Belt", "Uncommon", 500, PANTS, { "Belt" }, { pockets = 1 } },
	BlackOpsBelt = { "Black Ops Belt", "Legendary", 450, PANTS, { "Belt" }, { armor = 2, pockets = 2 } },
	HolsterLeather = { "Leather Holster", "Common", 220, PANTS, { "Holster" } },
	HolsterBelt = { "Hard Belt Holster", "Uncommon", 180, PANTS, { "Holster" } },
	HolsterThigh = { "Tactical Holster", "Rare", 320, PANTS, { "Holster" } },
	BlackOpsHolster = { "Black Ops Holster", "Legendary", 280, PANTS, { "Holster" } },
	KnifeSheath = { "Knife Sheath", "Common", 140, PANTS, { "LeftLeg" } },
	ThighRig = { "Thigh Rig", "Uncommon", 380, PANTS, { "LeftLeg" }, { pockets = 3 } },
	BlackOpsThighRig = { "Black Ops Thigh Rig", "Legendary", 360, PANTS, { "LeftLeg" }, { pockets = 4 } },
	BeltPouch = { "Belt Pouch", "Common", 110, PANTS, POUCHES, { pockets = 1 } },
	BeltMagPouch = { "Pistol Magazine Pouch", "Uncommon", 120, PANTS, POUCHES, { pockets = 2 } },
	BeltMedPouch = { "Belt First Aid Pouch", "Uncommon", 160, PANTS, POUCHES, { pockets = 1 } },
	Handcuffs = { "Handcuffs", "Uncommon", 280, PANTS, POUCHES },
	DumpPouch = { "Dump Pouch", "Common", 150, PANTS, { "BeltBack" }, { pockets = 2 } },
	-- For the Juggernaut
	JuggernautMask = { "Juggernaut Mask", "Legendary", 1300, HELMET, { "Face" }, { armor = 16 } },
	JuggernautCollar = { "Juggernaut Collar", "Epic", 900, VEST, { "Collar" }, { armor = 9 } },
	JuggernautShoulder = { "Juggernaut Shoulder Guard", "Epic", 900, VEST, { "ShoulderLeft", "ShoulderRight" }, { armor = 7 } },
	JuggernautApron = { "Ballistic Apron", "Epic", 1400, VEST, { "Groin" }, { armor = 9 } },
	JuggernautChestPanel = { "Chest Admin Panel", "Rare", 260, VEST, { "Chest" }, { pockets = 1 } },
	JuggernautMagPouch = { "Heavy Magazine Pouch", "Epic", 380, VEST, { "Front" }, { pockets = 4 } },
	AmmoBelt762 = { "Belt of 7.62 Rounds", "Epic", 2400, VEST, { "Ammo" }, { armor = 3 } },
	AmmoBox762 = { "Soft Ammo Box", "Rare", 300, VEST, SIDES, { pockets = 2 } },
	GrenadeRow40 = { "40 mm Grenade Row", "Rare", 260, PANTS, POUCHES, { pockets = 2 } },
	JuggernautArmGuard = { "Hard Arm Guard", "Epic", 700, SHIRT, { "ArmLeft", "ArmRight" }, { armor = 5 } },
	BallisticShield = { "Ballistic Shield", "Legendary", 7000, SHIRT, { "Shield" }, { armor = 25 } },
	-- For the Juggernaut Black Ops
	JuggernautBlackOpsMask = { "Juggernaut Black Ops Mask", "Legendary", 1700, HELMET, { "Face" }, { armor = 22 } },
	JuggernautBlackOpsCollar = { "Juggernaut Black Ops Gorget", "Legendary", 1300, VEST, { "Collar" }, { armor = 12 } },
	JuggernautBlackOpsShoulder = { "Juggernaut Black Ops Pauldron", "Legendary", 1300, VEST, { "ShoulderLeft", "ShoulderRight" }, { armor = 10 } },
	JuggernautBlackOpsApron = { "Juggernaut Black Ops Fauld", "Legendary", 1800, VEST, { "Groin" }, { armor = 12 } },
	JuggernautBlackOpsSpine = { "Cooled Spine Armor", "Legendary", 2600, VEST, { "Back" }, { armor = 8 } },
	JuggernautBlackOpsArmGuard = { "Juggernaut Black Ops Arm Guard", "Legendary", 1000, SHIRT, { "ArmLeft", "ArmRight" }, { armor = 8 } },
	-- For the mercenaries, and for the one who gives them orders
	MercMask = { "Riveted Half Mask", "Rare", 620, HELMET, { "Face" }, { armor = 8 } },
	FireMask = { "Firefighter Mask", "Epic", 700, HELMET, { "Face" }, { armor = 3 } },
	MercPauldron = { "Riveted Pauldron", "Rare", 900, VEST, { "ShoulderLeft", "ShoulderRight" }, { armor = 6 } },
	MercScarf = { "Company Scarf", "Uncommon", 140, SHIRT, { "Neck" } },
	PatchRaven = { "Raven Patch", "Uncommon", 10, VEST, { "Patch" } },
	MercBossMask = { "Raven Mask", "Legendary", 1500, HELMET, { "Face" }, { armor = 18 } },
	MercBossPauldron = { "Feathered Pauldron", "Legendary", 1400, VEST, { "ShoulderLeft", "ShoulderRight" }, { armor = 11 } },
	MercBossCape = { "Torn Banner Cape", "Epic", 900, VEST, { "Back" } },
	MercBossCollar = { "Fur Collar and Gorget", "Legendary", 1000, VEST, { "Collar" }, { armor = 7 } },
	MercBossArmGuard = { "Feathered Arm Guard", "Legendary", 850, SHIRT, { "ArmLeft", "ArmRight" }, { armor = 7 } },
	MercBossApron = { "War Tabard", "Legendary", 1100, VEST, { "Groin" }, { armor = 8 } },
	-- For a doctor and for a hunter
	Stethoscope = { "Stethoscope", "Uncommon", 170, SHIRT, { "Neck" } },
	ShellBelt = { "Shell Belt", "Uncommon", 450, PANTS, { "Belt" }, { pockets = 1 } },
	GameBag = { "Game Bag", "Uncommon", 420, PANTS, POUCHES, { pockets = 2 } },
	-- On the back of a vest
	BackPanelPack = { "Vest Assault Pack", "Rare", 700, VEST, { "Back" }, { pockets = 8 } },
	BackScabbard = { "Back Scabbard", "Uncommon", 260, VEST, { "Back" }, { note = "The machete goes in it." } },
	AxeCarrier = { "Tomahawk Carrier", "Rare", 900, VEST, { "Back" }, { note = "The tomahawk comes with it, only to be seen." } },
	ManpackRadio = { "Manpack Radio", "Epic", 3200, VEST, { "Back" }, { pockets = 1 } },
	-- On its straps
	StrapLight = { "Strap Light", "Common", 110, VEST, STRAPS },
	StrapKnife = { "Strap Knife", "Uncommon", 210, VEST, STRAPS },
	StrapTourniquet = { "Strap Tourniquet", "Common", 100, VEST, STRAPS },
	StrapChemlights = { "Chemical Lights", "Common", 90, VEST, STRAPS },
	StrapCamera = { "Body Camera", "Rare", 140, VEST, STRAPS },
	-- On its front and its sides
	ShellPanel = { "Shotgun Shell Panel", "Uncommon", 320, VEST, { "Front" }, { pockets = 2 } },
	MagPouchSMG = { "SMG Magazine Pouch", "Rare", 300, VEST, { "Front" }, { pockets = 5 } },
	FlarePouch = { "Flare Pouch", "Uncommon", 260, VEST, SIDES, { pockets = 1 } },
	SmokePouch = { "Smoke Grenade Pouch", "Uncommon", 380, VEST, SIDES, { pockets = 1 } },
	ChestTablet = { "Chest Tablet", "Epic", 620, VEST, { "Chest" } },
	PatchName = { "Name Patch", "Common", 10, VEST, { "Patch" } },
	PatchSkull = { "Skull Patch", "Common", 10, VEST, { "Patch" } },
	PatchRank = { "Rank Patch", "Common", 10, VEST, { "Patch" } },
	PatchFlag = { "Flag Patch", "Common", 10, VEST, { "Patch" } },
	PatchMedic = { "Medic Patch", "Common", 10, VEST, { "Patch" } },
	PatchUnit = { "Unit Patch", "Common", 10, VEST, { "Patch" } },
	-- On a shirt
	ElbowPads = { "Elbow Pads", "Uncommon", 320, SHIRT, { "Elbows" }, { armor = 4 } },
	TeamArmband = { "Team Armband", "Common", 40, SHIRT, BANDS },
	WristWatch = { "Field Watch", "Uncommon", 70, SHIRT, { "Wrist" } },
	ShoulderHolster = { "Shoulder Holster", "Rare", 420, SHIRT, { "Harness" }, { pockets = 1,
		note = "The pistol goes in it. Not seen under a vest." } },
	ShellBandolier = { "Shell Bandolier", "Uncommon", 650, SHIRT, { "Harness" }, { pockets = 2, note = "Not seen under a vest." } },
	DogTags = { "Dog Tags", "Common", 30, SHIRT, { "Neck" }, { note = "Not seen under a vest." } },
	MessengerBag = { "Messenger Bag", "Uncommon", 600, SHIRT, { "Harness" }, { pockets = 2, note = "Not seen under a vest." } },
	IDBadge = { "ID Badge", "Common", 30, SHIRT, { "Neck" }, { note = "Not seen under a vest." } },
	PhotoCamera = { "Photo Camera", "Uncommon", 620, SHIRT, { "Neck" }, { note = "Not seen under a vest." } },
	-- On the belt
	BeltCanteen = { "Belt Canteen", "Common", 420, PANTS, POUCHES, { pockets = 1 } },
	ToolPouch = { "Tool Pouch", "Uncommon", 900, PANTS, POUCHES, { pockets = 1 } },
	BeltLantern = { "Belt Lantern", "Uncommon", 700, PANTS, POUCHES },
	KeyRing = { "Key Ring", "Common", 90, PANTS, POUCHES },
	WaistPack = { "Waist Pack", "Common", 260, PANTS, { "Belt" }, { pockets = 4 } },
	-- On boots and gloves
	Gaiters = { "Gaiters", "Uncommon", 280, BOOTS, { "Shaft" } },
	Crampons = { "Crampons", "Rare", 850, BOOTS, { "Sole" } },
	BootKnife = { "Boot Knife", "Uncommon", 190, BOOTS, { "Ankle" } },
	KnuckleGuards = { "Knuckle Guards", "Uncommon", 120, GLOVES, { "Knuckles" }, { armor = 2 } },
	-- On a helmet
	HelmetCover = { "Camouflage Helmet Cover", "Uncommon", 120, HELMET, { "Cover" } },
	HelmetCamera = { "Helmet Camera", "Rare", 130, HELMET, { "Top" } },
	StickerSkull = { "Skull Sticker", "Common", 5, HELMET, STICKERS },
	StickerTeeth = { "Shark Teeth Sticker", "Common", 5, HELMET, STICKERS },
	StickerFlames = { "Flames Sticker", "Common", 5, HELMET, STICKERS },
	StickerHazard = { "Hazard Sticker", "Common", 5, HELMET, STICKERS },
	StickerVision = { "Visionary Sticker", "Common", 5, HELMET, STICKERS },
	HelmetHorns = { "Helmet Horns", "Epic", 420, HELMET, { "Top" }, { event = true } },
	HelmetCatEars = { "Helmet Cat Ears", "Epic", 60, HELMET, { "Top" }, { event = true } },
	HelmetBunnyEars = { "Helmet Bunny Ears", "Epic", 70, HELMET, { "Top" }, { event = true } },
	HelmetAntlers = { "Helmet Antlers", "Epic", 260, HELMET, { "Top" }, { event = true } },
}

-- The most pockets that upgrades can add to one piece of gear of each slot.
GearCatalog.MOST_UPGRADE_POCKETS = { Vest = 20, Pants = 14, Shirt = 2 }

-- What the upgrades of that slot go on, to be read: "a helmet", "boots".
function GearCatalog.GoesOn(slot)
	return (slot == PANTS or slot == BOOTS or slot == GLOVES) and slot:lower() or "a " .. slot:lower()
end

local function describeUpgrade(slot, extra)
	local effects = { ("Goes on %s with %s."):format(GearCatalog.GoesOn(slot), slot == PANTS and "a belt" or "room for it") }
	if extra.note then
		table.insert(effects, extra.note)
	end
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
		upgrade = { slot = slot, mounts = mounts, armor = extra.armor, pockets = extra.pockets, event = extra.event },
		model = { folder = "GearUpgrades", name = id },
		weight = grams,
		value = VALUES[rarity],
	}
end

return GearCatalog
