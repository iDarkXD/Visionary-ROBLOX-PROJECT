--[[
	AccessoryCatalog (ModuleScript, shared)

	The accessories of the weapons, for ItemCatalog: their models are in
	ReplicatedStorage.WeaponAccessories, and how they go on a weapon is in Kit.AccessoryData. They are
	put on and taken off at the weapon bench (see WeaponBuild and Workshop).

		AccessoryCatalog.ITEMS              -- { [id] = item, as ItemCatalog's }
		AccessoryCatalog.OF_MODEL[modelId]  -- The id of the item of that model.

	The id of an accessory is the name of its model, except for those whose name another item has
	(see RENAMED). Besides what ItemCatalog explains, each one has `accessory`:
		id        the name of its model, and of its data in Kit.AccessoryData
		slot      where it goes on the weapon (see WeaponBuild.SLOTS); nil if it has a slot of its own
		fits      "Pistol" or "Long": the only weapons it goes on, by how they are held. Any if nil
		class     the only class of weapons it goes on (see WeaponCatalog). Any if nil
		mods      { [field of the attack] = times }: what it changes
		sets      { [field of the attack] = value }: what it gives (zoom, sound, quiet, scope)
		addZoom   zoom that it gives if the weapon has less (magnifiers)
		capacity  shots of the magazine, for magazines; capacityBonus, shots more
		reticle   what is seen in it while aiming, for sights (see Reticle)
		skin      for skins (slot "Skin"): the folder of ReplicatedStorage.Skins with its look
		unused    what it does is not in the game yet: it is not found nor made

	TODO: decision pending. Every number here is a first proposal for the team to balance.
]]

local AccessoryData = require(script.Parent:WaitForChild("Kit"):WaitForChild("AccessoryData"))

local AccessoryCatalog = {}

-- Of each kind: its slot, the weapons it fits and what it does if the accessory does not say.
local KINDS = {
	Suppressor = { slot = "Muzzle", fits = "Long", sets = { sound = "Silenced", quiet = true },
		mods = { damage = 0.95, reach = 0.9, recoil = 0.9 } },
	PistolSuppressor = { slot = "Muzzle", fits = "Pistol", sets = { sound = "Silenced", quiet = true },
		mods = { damage = 0.95, reach = 0.9, recoil = 0.9 } },
	Brake = { slot = "Muzzle", fits = "Long", mods = { recoil = 0.75 } },
	Compensator = { slot = "Muzzle", fits = "Long", mods = { recoil = 0.82, spread = 0.92 } },
	PistolComp = { slot = "Muzzle", fits = "Pistol", mods = { recoil = 0.8 } },
	FlashHider = { slot = "Muzzle", fits = "Long", mods = { spread = 0.95 } },
	MuzzleLook = { slot = "Muzzle", fits = "Long" },
	Optic = { slot = "Optic" },
	TopRail = { slot = "TopRail" },
	Grip = { slot = "Underbarrel", fits = "Long", mods = { recoil = 0.88 } },
	Bipod = { slot = "Underbarrel", fits = "Long", mods = { recoil = 0.8, mobility = 0.97, aimTime = 1.08 } },
	Laser = { slot = "Side", mods = { spread = 0.85 } },
	Light = { slot = "Side", mods = { spread = 0.95 } },
	SideLook = { slot = "Side" },
	Magazine = { slot = "Magazine" },
	Part = {}, -- Takes the place of a piece of the weapon, or goes on it: a slot of its own.
	Charm = { slot = "Charm" },
}

-- id = { name, kind, rarity, grams, extra? }. extra: slot, fits, class, mods, sets, addZoom, unused,
-- description; what it has of its own over the kind.
local ACCESSORIES = {
	-- At the muzzle
	Bayonet = { "Bayonet", "MuzzleLook", "Uncommon", 400 },
	BirdcageA2 = { "A2 Birdcage", "FlashHider", "Common", 60 },
	BlankAdapter = { "Blank-Firing Adapter", "MuzzleLook", "Common", 80 },
	Compensator = { "Compensator", "Compensator", "Uncommon", 110 },
	FlashHider3Prong = { "Three-Prong Flash Hider", "FlashHider", "Common", 70 },
	LinearComp = { "Linear Compensator", "Compensator", "Uncommon", 140, { mods = { recoil = 0.85, spread = 0.9 } } },
	MuzzleBrake = { "Muzzle Brake", "Brake", "Uncommon", 120 },
	MuzzleBrakeDouble = { "Double Muzzle Brake", "Brake", "Rare", 180, { mods = { recoil = 0.7 } } },
	PistolComp = { "Pistol Compensator", "PistolComp", "Uncommon", 60 },
	SuppressorFluted = { "Fluted Suppressor", "Suppressor", "Epic", 480, { mods = { damage = 0.97, reach = 0.92, recoil = 0.88 } } },
	SuppressorK = { "Short Suppressor", "Suppressor", "Rare", 300, { mods = { damage = 0.95, reach = 0.88, recoil = 0.95 } } },
	SuppressorPistol = { "Pistol Suppressor", "PistolSuppressor", "Rare", 200 },
	SuppressorRifle = { "Rifle Suppressor", "Suppressor", "Rare", 450 },
	SuppressorSniper = { "Sniper Suppressor", "Suppressor", "Epic", 600, { mods = { damage = 0.97, reach = 0.95, recoil = 0.85 } } },
	SuppressorSquare = { "Square Suppressor", "Suppressor", "Epic", 420, { mods = { damage = 0.96, reach = 0.9, recoil = 0.88 } } },
	ThreadProtector = { "Thread Protector", "MuzzleLook", "Common", 20 },
	TracerUnit = { "Tracer Unit", "MuzzleLook", "Uncommon", 150 },
	-- Sights
	Holographic = { "Holographic Sight", "Optic", "Rare", 320, { sets = { zoom = 1.6 } } },
	MRO = { "MRO Red Dot", "Optic", "Uncommon", 130, { sets = { zoom = 1.6 } } },
	MiniReflex = { "Mini Reflex Sight", "Optic", "Uncommon", 60, { sets = { zoom = 1.5 } } },
	RedDot = { "Red Dot Sight", "Optic", "Common", 150, { sets = { zoom = 1.6 } } },
	Prism4x = { "4x Prism Scope", "Optic", "Rare", 450, { sets = { zoom = 3, scope = true } } },
	ScopeLPVO = { "LPVO Scope", "Optic", "Epic", 650, { sets = { zoom = 3.5, scope = true } } },
	ScopeSniper = { "Sniper Scope", "Optic", "Epic", 900, { sets = { zoom = 6, scope = true } } },
	ScopeSunshade = { "Long-Range Scope", "Optic", "Legendary", 1100, { sets = { zoom = 5, scope = true } } },
	ThermalScope = { "Thermal Scope", "Optic", "Legendary", 800, { sets = { zoom = 3, scope = true } } },
	OpenReflex = { "Open Reflex Sight", "Optic", "Uncommon", 110, { sets = { zoom = 1.5 } } },
	CompactHolo = { "Compact Holographic Sight", "Optic", "Rare", 210, { sets = { zoom = 1.6 } } },
	LongTubeDot = { "Long-Tube Red Dot", "Optic", "Uncommon", 230, { sets = { zoom = 1.7 } } },
	PistolEnclosedDot = { "Enclosed Micro Dot", "Optic", "Rare", 70, { sets = { zoom = 1.5 } } },
	Prism1x = { "1x Prism Sight", "Optic", "Uncommon", 260, { sets = { zoom = 1.6 } } },
	Prism5x = { "5x Prism Scope", "Optic", "Epic", 560, { sets = { zoom = 4, scope = true } } },
	Patrol1to4x = { "1-4x Patrol Scope", "Optic", "Rare", 520, { sets = { zoom = 3, scope = true } } },
	Hunter3to9x = { "3-9x Hunting Scope", "Optic", "Rare", 480, { sets = { zoom = 4.5, scope = true } } },
	LongRange5to25x = { "5-25x Long-Range Scope", "Optic", "Legendary", 1150, { sets = { zoom = 7, scope = true } } },
	Fixed10x = { "Fixed 10x Scope", "Optic", "Epic", 700, { sets = { zoom = 6, scope = true } } },
	SovietSideScope = { "Soviet Side-Mount Scope", "Optic", "Rare", 620, { sets = { zoom = 3, scope = true } } },
	RetroCarryScope = { "Retro Carry-Handle Scope", "Optic", "Uncommon", 340, { sets = { zoom = 2.5, scope = true } } },
	NightClipOn = { "Night Vision Sight", "Optic", "Legendary", 720, { sets = { zoom = 2, scope = true } } },
	ThermalClipMini = { "Compact Thermal Sight", "Optic", "Legendary", 420, { sets = { zoom = 2, scope = true } } },
	DigitalScope = { "Digital Scope", "Optic", "Epic", 640, { sets = { zoom = 4, scope = true } } },
	SmartScope = { "Smart Scope", "Optic", "Legendary", 900, { sets = { zoom = 5, scope = true } } },
	ScopeWithReflex = { "Scope with Reflex", "Optic", "Epic", 820, { sets = { zoom = 5, scope = true } } },
	DiopterSight = { "Diopter Sight", "Optic", "Uncommon", 160, { sets = { zoom = 1.8, scope = true } } },
	GrenadeLeafSight = { "Grenade Leaf Sight", "TopRail", "Common", 50 },
	Magnifier6x = { "6x Magnifier", "TopRail", "Epic", 380, { addZoom = 4 } },
	-- On the top rail, besides the sight
	AmmoCounter = { "Ammo Counter", "TopRail", "Uncommon", 60 },
	BallisticSensor = { "Ballistic Sensor", "TopRail", "Rare", 90 },
	BatteryBox = { "Battery Box", "TopRail", "Common", 120 },
	CableClips = { "Cable Clips", "TopRail", "Common", 30 },
	CantedIronsFront = { "Canted Front Sight", "TopRail", "Common", 40 },
	CantedIronsRear = { "Canted Rear Sight", "TopRail", "Common", 40 },
	GunCam = { "Gun Camera", "TopRail", "Rare", 110 },
	IRStrobe = { "IR Strobe", "TopRail", "Uncommon", 40 },
	KillCounter = { "Kill Counter", "TopRail", "Rare", 60 },
	LadderRailCovers = { "Ladder Rail Covers", "TopRail", "Common", 50 },
	LightRing45 = { "Canted Light", "TopRail", "Uncommon", 120, { mods = { spread = 0.95 } } },
	Magnifier3x = { "3x Magnifier", "TopRail", "Rare", 330, { addZoom = 2.5 } },
	MBUSFront = { "Folding Front Sight", "TopRail", "Common", 50 },
	MBUSRear = { "Folding Rear Sight", "TopRail", "Common", 50 },
	OffsetMount45 = { "45° Offset Mount", "TopRail", "Common", 60 },
	PEQ15 = { "PEQ-15 Aiming Laser", "TopRail", "Rare", 220, { mods = { spread = 0.88 } } },
	PERST4 = { "PERST-4 Aiming Laser", "TopRail", "Rare", 260, { mods = { spread = 0.88 } } },
	Rangefinder = { "Rangefinder", "TopRail", "Rare", 240, { mods = { spread = 0.97 } } },
	RiserMount = { "Riser Mount", "TopRail", "Common", 90 },
	ScopeRings = { "Scope Rings", "TopRail", "Common", 140 },
	-- Under the barrel
	AngledGrip = { "Angled Grip", "Grip", "Uncommon", 70, { mods = { recoil = 0.9, spread = 0.92 } } },
	BipodAtlas = { "Atlas Bipod", "Bipod", "Rare", 330, { mods = { recoil = 0.78, mobility = 0.97, aimTime = 1.08 } } },
	BipodHarris = { "Harris Bipod", "Bipod", "Uncommon", 380 },
	BipodRail = { "Rail Bipod", "Bipod", "Uncommon", 300, { mods = { recoil = 0.82, mobility = 0.97, aimTime = 1.08 } } },
	GripPod = { "Grip Pod", "Grip", "Rare", 250, { mods = { recoil = 0.85, spread = 0.95 } } },
	HandStop = { "Hand Stop", "Grip", "Common", 40, { mods = { recoil = 0.93 } } },
	M203 = { "M203 Grenade Launcher", "Grip", "Legendary", 1360, { mods = {}, unused = true } },
	Masterkey = { "Masterkey Shotgun", "Grip", "Legendary", 1200, { mods = {}, unused = true } },
	PistolLight = { "Pistol Light", "Light", "Uncommon", 100, { slot = "Underbarrel", fits = "Pistol" } },
	StubbyGrip = { "Stubby Grip", "Grip", "Common", 50, { mods = { recoil = 0.9 } } },
	Tripod = { "Tripod", "Bipod", "Epic", 900, { mods = { recoil = 0.75, mobility = 0.94, aimTime = 1.15 } } },
	VerticalGrip = { "Vertical Grip", "Grip", "Common", 90, { mods = { recoil = 0.85 } } },
	-- On the side
	BipodMLOK = { "Side Bipod", "Bipod", "Uncommon", 300, { slot = "Side", mods = { recoil = 0.82, mobility = 0.97, aimTime = 1.08 } } },
	DBALA2 = { "DBAL-A2 Laser", "Laser", "Epic", 220, { mods = { spread = 0.82 } } },
	Flashlight = { "Weapon Light", "Light", "Common", 140 },
	LaserBlue = { "Blue Laser", "Laser", "Uncommon", 90 },
	LaserGreen = { "Green Laser", "Laser", "Uncommon", 90 },
	LaserModule = { "Laser Module", "Laser", "Rare", 120, { mods = { spread = 0.83 } } },
	LaserPointer = { "Laser Pointer", "Laser", "Common", 60, { mods = { spread = 0.9 } } },
	LaserViolet = { "Violet Laser", "Laser", "Uncommon", 90 },
	LightLaser = { "Light and Laser", "Laser", "Rare", 200, { mods = { spread = 0.82 } } },
	PressurePad = { "Pressure Pad", "SideLook", "Common", 30 },
	QDSwivel = { "QD Sling Swivel", "SideLook", "Common", 20 },
	-- Magazines
	AmmoBelt = { "100-Round Belt", "Magazine", "Rare", 900, { mods = { reload = 1.2 } } },
	AmmoPouch = { "200-Round Pouch", "Magazine", "Epic", 1600, { mods = { reload = 1.4 } } },
	DrumAK = { "AK Drum", "Magazine", "Epic", 1100, { mods = { reload = 1.3 } } },
	DrumARSingle = { "50-Round AR Drum", "Magazine", "Rare", 800, { mods = { reload = 1.2 } } },
	DrumAR = { "100-Round AR Drum", "Magazine", "Epic", 1300, { mods = { reload = 1.35 } } },
	DualMagAR = { "Dual AR Magazine", "Magazine", "Rare", 500, { mods = { reload = 1.05 } } },
	ExtendedAK = { "Extended AK Magazine", "Magazine", "Uncommon", 450, { mods = { reload = 1.1 } } },
	ExtendedAR = { "Extended AR Magazine", "Magazine", "Uncommon", 300, { mods = { reload = 1.1 } } },
	ExtendedGlock = { "Extended Glock Magazine", "Magazine", "Uncommon", 120, { mods = { reload = 1.1 } } },
	PMAGWindow = { "Windowed PMAG", "Magazine", "Common", 140, { mods = { reload = 0.95 } } },
	QuadStack60 = { "60-Round Quad Stack", "Magazine", "Rare", 600, { mods = { reload = 1.15 } } },
	STANAG = { "STANAG Magazine", "Magazine", "Common", 120 },
	BaseExtension5 = { "+5 Base Plate", "Part", "Uncommon", 40 },
	MagLoop = { "Magazine Pull Loop", "Part", "Common", 10, { mods = { reload = 0.92 } } },
	-- Pieces that take the place of the weapon's own
	BarrelRifle = { "Rifle-Length Barrel", "Part", "Rare", 900, { mods = { damage = 1.08, reach = 1.2, recoil = 0.95, velocity = 1.08, penetration = 1.1, aimTime = 1.1, mobility = 0.98 } } },
	BarrelSBR = { "Short Barrel", "Part", "Uncommon", 500, { mods = { damage = 0.92, reach = 0.8, spread = 1.1, recoil = 1.1, velocity = 0.88, penetration = 0.9, aimTime = 0.85, mobility = 1.03 } } },
	BufferTubeAR = { "AR Buffer Tube", "Part", "Common", 150 },
	ChargingHandleAmbi = { "Ambidextrous Charging Handle", "Part", "Uncommon", 50, { mods = { reload = 0.96 } } },
	DustCoverCustom = { "Custom Dust Cover", "Part", "Common", 30 },
	FlatTrigger = { "Flat Trigger", "Part", "Rare", 60, { mods = { seconds = 0.93 } } },
	GripAKPolymer = { "AK Polymer Grip", "Part", "Common", 90, { mods = { recoil = 0.95 } } },
	GripErgoAR = { "Ergonomic AR Grip", "Part", "Common", 80, { mods = { recoil = 0.95 } } },
	GripVerticalAR = { "Vertical AR Grip", "Part", "Uncommon", 90, { mods = { recoil = 0.93 } } },
	HandguardAKRail = { "AK Rail Handguard", "Part", "Rare", 400, { mods = { spread = 0.97 } } },
	HandguardMLOK = { "M-LOK Handguard", "Part", "Rare", 350, { mods = { spread = 0.97 } } },
	HandguardQuadShort = { "Short Quad-Rail Handguard", "Part", "Uncommon", 380 },
	HeavyBarrelAR = { "Heavy AR Barrel", "Part", "Epic", 1100, { mods = { spread = 0.85, recoil = 0.9, velocity = 1.04, aimTime = 1.08, mobility = 0.98 } } },
	LowGasBlock = { "Low-Profile Gas Block", "Part", "Common", 60 },
	SelectorAmbi45 = { "45° Ambidextrous Selector", "Part", "Uncommon", 20 },
	SideSaddle = { "Shell Side Saddle", "Part", "Uncommon", 200, { mods = { reload = 0.8 } } },
	StockA2 = { "A2 Fixed Stock", "Part", "Common", 400, { mods = { recoil = 0.9 } } },
	StockAKPolymer = { "AK Polymer Stock", "Part", "Common", 450, { mods = { recoil = 0.9 } } },
	StockAKUnderfolder = { "AK Underfolder Stock", "Part", "Uncommon", 350, { mods = { recoil = 0.97 } } },
	StockCTR = { "CTR Stock", "Part", "Uncommon", 300, { mods = { recoil = 0.88 } } },
	StockMinimal = { "Minimal Stock", "Part", "Common", 200 },
	StockPRS = { "PRS Precision Stock", "Part", "Epic", 900, { mods = { recoil = 0.8 } } },
	StockSkeletonFolder = { "Skeleton Folding Stock", "Part", "Uncommon", 250, { mods = { recoil = 0.95 } } },
	-- On the weapon, for the most part to look
	AntiWalkPins = { "Anti-Walk Pins", "Part", "Common", 10 },
	BADLever = { "B.A.D. Lever", "Part", "Uncommon", 15, { mods = { reload = 0.95 } } },
	BrassDeflector = { "Brass Deflector", "Part", "Common", 20 },
	CheekRiser = { "Cheek Riser", "Part", "Common", 60, { mods = { spread = 0.95 } } },
	EndPlateQD = { "QD End Plate", "Part", "Common", 20 },
	FlaredMagwell = { "Flared Magwell", "Part", "Uncommon", 60, { mods = { reload = 0.93 } } },
	ForwardAssistCustom = { "Custom Forward Assist", "Part", "Common", 15 },
	LawFolder = { "Stock Folding Adapter", "Part", "Uncommon", 80 },
	MLOKPanels = { "M-LOK Panels", "Part", "Common", 40 },
	MonopodAR = { "Stock Monopod", "Part", "Rare", 150, { mods = { recoil = 0.9 } } },
	ParacordWrap = { "Paracord Wrap", "Part", "Common", 30 },
	RecoilPadAR = { "Recoil Pad", "Part", "Uncommon", 80, { mods = { recoil = 0.9 } } },
	Sling2Point = { "Two-Point Sling", "Part", "Common", 150 },
	WinterTriggerGuard = { "Winter Trigger Guard", "Part", "Common", 20 },
	-- On other accessories
	FlipCaps = { "Flip-Up Scope Caps", "Part", "Common", 40 },
	IRFilter = { "IR Light Filter", "Part", "Uncommon", 20 },
	LightDiffuser = { "Light Diffuser", "Part", "Common", 20 },
	SuppressorCover = { "Suppressor Cover", "Part", "Uncommon", 80 },
	-- More for the muzzle
	AKBayonet = { "AK Bayonet", "MuzzleLook", "Uncommon", 450 },
	BottleSuppressor = { "Bottle Suppressor", "Suppressor", "Common", 90, { mods = { damage = 0.88, reach = 0.8, spread = 1.1 } } },
	BrakeAK74 = { "AK-74 Brake", "Brake", "Uncommon", 130 },
	BreacherBrake = { "Breacher Brake", "Brake", "Uncommon", 160, { mods = { recoil = 0.8 } } },
	ConicalFlashHider = { "Conical Flash Hider", "FlashHider", "Common", 90 },
	DuckbillChoke = { "Duckbill Choke", "MuzzleLook", "Rare", 180, { class = "Shotgun", mods = { spread = 1.15, damage = 1.06 } } },
	FlashHider4Prong = { "Four-Prong Flash Hider", "FlashHider", "Common", 80 },
	OilFilterSuppressor = { "Oil Filter Suppressor", "Suppressor", "Common", 380, { mods = { damage = 0.92, reach = 0.85, spread = 1.05 } } },
	PortedCompensator = { "Ported Compensator", "Compensator", "Rare", 120, { mods = { recoil = 0.78, spread = 0.93 } } },
	ShotgunChoke = { "Shotgun Choke", "MuzzleLook", "Uncommon", 70, { class = "Shotgun", mods = { spread = 0.8 } } },
	SlantBrakeAKM = { "AKM Slant Brake", "Brake", "Common", 50, { mods = { recoil = 0.85 } } },
	Suppressor50 = { ".50 Caliber Suppressor", "Suppressor", "Legendary", 1900, { mods = { damage = 0.97, reach = 0.96, recoil = 0.78, aimTime = 1.1 } } },
	SuppressorIntegral = { "Integral Suppressor", "Suppressor", "Epic", 700, { mods = { damage = 0.96, reach = 0.92, recoil = 0.82 } } },
	SuppressorSMG = { "SMG Suppressor", "Suppressor", "Uncommon", 340, { mods = { damage = 0.95, reach = 0.9, recoil = 0.88 } } },
	SuppressorShotgun = { "Shotgun Suppressor", "Suppressor", "Epic", 950, { class = "Shotgun", mods = { damage = 0.96, reach = 0.92, recoil = 0.82, aimTime = 1.06 } } },
	TBrakeSniper = { "Sniper T-Brake", "Brake", "Rare", 260, { mods = { recoil = 0.68 } } },
	TankBrake50 = { ".50 Caliber Tank Brake", "Brake", "Epic", 900, { mods = { recoil = 0.6, aimTime = 1.05 } } },
	-- Iron sights
	AKTangentSight = { "AK Tangent Sight", "Part", "Common", 90, { mods = { spread = 0.98 } } },
	FiberSights = { "Fiber-Optic Pistol Sights", "Part", "Uncommon", 20, { mods = { aimTime = 0.92 } } },
	GhostRingSights = { "Ghost Ring Sights", "Part", "Uncommon", 90, { mods = { aimTime = 0.94 } } },
	SuppressorSights = { "Suppressor-Height Sights", "Part", "Uncommon", 30, { mods = { aimTime = 0.96 } } },
	TritiumSights = { "Tritium Pistol Sights", "Part", "Rare", 25, { mods = { aimTime = 0.9 } } },
	-- Barrels
	CarbonBarrel = { "Carbon-Wrapped Barrel", "Part", "Epic", 620, { mods = { spread = 0.92, aimTime = 0.94, mobility = 1.02 } } },
	FlutedBarrel = { "Fluted Barrel", "Part", "Rare", 780, { mods = { spread = 0.92, recoil = 0.96 } } },
	HeavyBarrelMG = { "Heavy Machine Gun Barrel", "Part", "Epic", 2600, { mods = { spread = 0.85, recoil = 0.88, mobility = 0.97 } } },
	LongBarrel = { "Marksman Barrel", "Part", "Epic", 1300, { mods = { damage = 1.1, reach = 1.3, velocity = 1.12, penetration = 1.12, aimTime = 1.15, mobility = 0.97 } } },
	SawedOffBarrel = { "Sawed-Off Barrel", "Part", "Common", 700, { mods = { damage = 1.05, reach = 0.65, spread = 1.35, recoil = 1.2, aimTime = 0.8, mobility = 1.04 } } },
	ShroudedBarrel = { "Heat-Shield Barrel", "Part", "Uncommon", 1050, { mods = { recoil = 0.95 } } },
	ThreadedPistolBarrel = { "Threaded Pistol Barrel", "Part", "Uncommon", 110, { mods = { spread = 0.95, reach = 1.05 } } },
	-- Handguards and chassis
	HandguardA2 = { "A2 Round Handguard", "Part", "Common", 260 },
	HandguardAKWood = { "AK Wooden Handguard", "Part", "Common", 320 },
	HandguardCarbon = { "Carbon Handguard", "Part", "Epic", 210, { mods = { spread = 0.97, aimTime = 0.95 } } },
	HandguardCompetition = { "Competition Handguard", "Part", "Epic", 390, { mods = { spread = 0.95, recoil = 0.96 } } },
	HandguardM16A1 = { "M16 Triangular Handguard", "Part", "Common", 250 },
	HandguardMP5Light = { "MP5 Handguard with Light", "Part", "Rare", 300, { mods = { spread = 0.95 } } },
	HandguardShotgunRail = { "Shotgun Rail Forend", "Part", "Rare", 380, { mods = { spread = 0.97 } } },
	PrecisionChassis = { "Precision Chassis", "Part", "Legendary", 2400, { mods = { recoil = 0.75, spread = 0.9, aimTime = 1.05 } } },
	-- Grips
	AngledGripStop = { "Angled Grip with Stop", "Grip", "Uncommon", 90, { mods = { recoil = 0.89, spread = 0.93 } } },
	BatteryGrip = { "Battery Grip", "Grip", "Rare", 210, { mods = { recoil = 0.89 } } },
	FoldingGrip = { "Folding Grip", "Grip", "Uncommon", 130, { mods = { recoil = 0.9, aimTime = 0.97 } } },
	ForegripAKWood = { "AK Wooden Foregrip", "Grip", "Common", 180, { mods = { recoil = 0.9 } } },
	GripPrecisionAR = { "Precision AR Grip", "Part", "Rare", 150, { mods = { recoil = 0.91, spread = 0.97 } } },
	GripRubberAR = { "Rubber AR Grip", "Part", "Common", 95, { mods = { recoil = 0.94 } } },
	GripSkeletonAR = { "Skeleton AR Grip", "Part", "Rare", 60, { mods = { aimTime = 0.95 } } },
	GripSleeve = { "Rubber Grip Sleeve", "Part", "Common", 25, { mods = { recoil = 0.95 } } },
	GripWoodAR = { "Wooden AR Grip", "Part", "Uncommon", 110, { mods = { recoil = 0.96 } } },
	PearlPistolGrips = { "Pearl Pistol Grips", "Part", "Epic", 60 },
	WoodPistolGrips = { "Wooden Pistol Grips", "Part", "Uncommon", 55, { mods = { recoil = 0.97 } } },
	-- Stocks
	PistolBrace = { "Stabilizing Brace", "Part", "Uncommon", 210, { mods = { recoil = 0.93, aimTime = 0.94 } } },
	StockAKSTriangle = { "AKS Triangle Folding Stock", "Part", "Uncommon", 380, { mods = { recoil = 0.95 } } },
	StockAKWood = { "AK Wooden Stock", "Part", "Common", 520, { mods = { recoil = 0.89 } } },
	StockMP5Retract = { "MP5 Retractable Stock", "Part", "Uncommon", 420, { mods = { recoil = 0.95, aimTime = 0.95 } } },
	StockPistol = { "Pistol Stock", "Part", "Rare", 260, { mods = { recoil = 0.75, spread = 0.9, aimTime = 1.08 } } },
	StockShotgunShells = { "Shotgun Stock with Shells", "Part", "Uncommon", 800, { mods = { recoil = 0.92, reload = 0.85 } } },
	StockStorage = { "Storage Stock", "Part", "Uncommon", 360, { mods = { recoil = 0.89 } } },
	StockThumbhole = { "Thumbhole Hunting Stock", "Part", "Rare", 1300, { mods = { recoil = 0.84, spread = 0.95 } } },
	StockWire = { "Wire Retractable Stock", "Part", "Common", 220, { mods = { recoil = 0.97, aimTime = 0.93 } } },
	StockWithMonopod = { "Stock with Monopod", "Part", "Epic", 780, { mods = { recoil = 0.8 } } },
	-- More magazines
	BakeliteMagAK = { "Bakelite AK Magazine", "Magazine", "Common", 230 },
	BeltBox100 = { "100-Round Belt Box", "Magazine", "Uncommon", 420, { mods = { reload = 0.85 } } },
	BoxShotgunMag = { "Shotgun Box Magazine", "Magazine", "Uncommon", 300 },
	ClearMagAR = { "Clear AR Magazine", "Magazine", "Uncommon", 130, { mods = { reload = 0.95 } } },
	DrumGlock = { "Pistol Drum", "Magazine", "Epic", 420, { mods = { reload = 1.25, mobility = 0.98 } } },
	DrumShotgun = { "Shotgun Drum", "Magazine", "Epic", 900, { mods = { reload = 1.35, mobility = 0.97 } } },
	HelicalMag = { "Helical Magazine", "Magazine", "Rare", 540, { mods = { reload = 1.15 } } },
	Mag10AR = { "10-Round AR Magazine", "Magazine", "Common", 80, { mods = { reload = 0.85, aimTime = 0.96 } } },
	Mag40AR = { "40-Round AR Magazine", "Magazine", "Uncommon", 170, { mods = { reload = 1.05 } } },
	SoftBelt200 = { "200-Round Soft Pouch", "Magazine", "Rare", 380, { mods = { mobility = 0.98 } } },
	Speedloader = { "Speedloader", "Charm", "Uncommon", 40, { mods = { reload = 0.65 } } },
	TapedMagsAR = { "Taped AR Magazines", "Magazine", "Common", 260, { mods = { reload = 0.85, mobility = 0.99 } } },
	-- Lights and lasers
	DualFlashlight = { "Dual Flashlight", "Light", "Rare", 220, { mods = { spread = 0.93 } } },
	GripLaserPistol = { "Pistol Grip Laser", "Part", "Rare", 40, { mods = { spread = 0.86 } } },
	MiniIRLaser = { "Compact IR Laser", "Laser", "Rare", 70 },
	TapedFlashlight = { "Taped Flashlight", "Light", "Common", 240, { mods = { spread = 0.97 } } },
	UVFlashlight = { "UV Flashlight", "Light", "Rare", 180 },
	-- The rest
	BarrelShield = { "Ballistic Barrel Shield", "TopRail", "Epic", 3200, { mods = { recoil = 0.85, mobility = 0.88, aimTime = 1.25 } } },
	CamoWrap = { "Camouflage Weapon Wrap", "Part", "Uncommon", 160 },
	ChainsawBayonet = { "Chainsaw Bayonet", "Grip", "Legendary", 3800, { mods = {}, unused = true } },
	GP25 = { "GP-25 Grenade Launcher", "Grip", "Legendary", 1500, { mods = {}, unused = true } },
	Sling1Point = { "One-Point Sling", "Part", "Common", 120, { mods = { aimTime = 0.97 } } },
	-- Anywhere
	WeaponCharm = { "Weapon Charm", "Charm", "Rare", 20 },
}

-- Models whose name is the id of another item, and the ids of their items.
local RENAMED = { Flashlight = "WeaponLight", IRStrobe = "RailIRStrobe" }

-- What an accessory is worth, by its rarity.
local VALUES = { Common = 40, Uncommon = 90, Rare = 180, Epic = 320, Legendary = 550 }

-- Where it goes, for its description.
local PLACES = {
	Muzzle = "Goes on the muzzle",
	Optic = "Goes on the top rail, as the sight",
	TopRail = "Goes on the top rail, next to the sight",
	Underbarrel = "Goes under the barrel",
	Side = "Goes on a side rail",
	Magazine = "A magazine",
	Charm = "Hangs from any weapon",
}
local PLATFORMS = { AR15 = "AR-15 rifles", AK = "AK rifles", Glock = "Glock pistols", M249 = "the M249", R870 = "the Remington 870",
	MP5 = "MP5 submachine guns", M24 = "the M24", Saiga12 = "the Saiga-12", M1911 = "the M1911A1", Bizon = "the PP-19 Bizon",
	Revolver = "the Colt Python" }
local CHANGES = { -- In the order they are told.
	{ "damage", "Damage" }, { "reach", "Range" }, { "seconds", "Time between shots" }, { "recoil", "Recoil" },
	{ "spread", "Hip-fire spread" }, { "reload", "Reload time" }, { "velocity", "Bullet speed" },
	{ "penetration", "Penetration" }, { "aimTime", "Time to aim" }, { "mobility", "Speed while held" },
}

local function describe(id, data, accessory)
	local lines = {}
	if accessory.slot then
		table.insert(lines, PLACES[accessory.slot] .. (data.platform and " of " .. PLATFORMS[data.platform] or accessory.class and " of a " .. accessory.class:lower() or "") .. ".")
	elseif data.mount == "Accessory" then
		table.insert(lines, "Goes on a " .. (ACCESSORIES[data.attachTo] and ACCESSORIES[data.attachTo][1] or data.attachTo) .. ".")
	else
		table.insert(lines, "Fits " .. (data.platform and PLATFORMS[data.platform] or "any weapon") .. ".")
	end
	local effects = {}
	if accessory.capacity then
		table.insert(effects, ("%d rounds"):format(accessory.capacity))
	elseif accessory.capacityBonus then
		table.insert(effects, ("+%d rounds"):format(accessory.capacityBonus))
	end
	local sets = accessory.sets or {}
	if sets.zoom or accessory.addZoom then
		table.insert(effects, ("%gx zoom"):format(sets.zoom or accessory.addZoom))
	end
	if sets.quiet then
		table.insert(effects, "Zombies do not hear the shots")
	end
	for _, change in ipairs(CHANGES) do
		local times = accessory.mods and accessory.mods[change[1]]
		if times and times ~= 1 then
			table.insert(effects, ("%s %+d%%"):format(change[2], math.round((times - 1) * 100)))
		end
	end
	if accessory.unused then
		table.insert(effects, "Cannot be fired yet")
	elseif #effects == 0 then
		table.insert(effects, "For looks")
	end
	return table.concat(lines, " ") .. " " .. table.concat(effects, ". ") .. "."
end

local function newAccessory(id, row)
	local name, kindName, rarity, grams, extra = table.unpack(row, 1, 5)
	local kind, data = KINDS[kindName], AccessoryData[id]
	extra = extra or {}
	local accessory = {
		id = id,
		kind = kindName,
		slot = extra.slot or kind.slot,
		fits = extra.fits or kind.fits,
		class = extra.class,
		mods = extra.mods or kind.mods,
		sets = extra.sets or kind.sets,
		addZoom = extra.addZoom,
		capacity = data.capacity,
		capacityBonus = data.capacityBonus,
		reticle = data.scopeReticle or data.reticle,
		unused = extra.unused,
	}
	if id == "AmmoBelt" then
		accessory.slot = "Magazine" -- It takes the place of the magazine, from the weapon itself.
	end
	return {
		name = name,
		category = "Attachments",
		rarity = rarity,
		description = extra.description or describe(id, data, accessory),
		accessory = accessory,
		model = { folder = "WeaponAccessories", name = id },
		weight = grams,
		value = VALUES[rarity],
	}
end

AccessoryCatalog.ITEMS, AccessoryCatalog.OF_MODEL = {}, {}
for id, row in pairs(ACCESSORIES) do
	assert(AccessoryData[id], "No data for the accessory " .. id)
	local itemId = RENAMED[id] or id
	AccessoryCatalog.ITEMS[itemId] = newAccessory(id, row)
	AccessoryCatalog.OF_MODEL[id] = itemId
end
for id in pairs(AccessoryData) do
	assert(ACCESSORIES[id], "The accessory " .. id .. " is not in AccessoryCatalog")
end

-- Skins: the looks of ReplicatedStorage.Skins, for any weapon. Their icon is a weapon wearing them.
local SKIN_ICON = "AK47"
local SKINS = { -- folder = { name, rarity }
	Artico = { "Arctic Camo", "Rare" },
	DesiertoDigital = { "Digital Desert Camo", "Uncommon" },
	Dragon = { "Dragon", "Epic" },
	Fabrica = { "Factory Finish", "Common" },
	FabricaNueva = { "Factory New", "Uncommon" },
	FibraCarbono = { "Carbon Fiber", "Epic" },
	Original = { "Original Finish", "Common" },
	Oro = { "Gold", "Legendary" },
	Tigre = { "Tiger Stripe", "Rare" },
	Urbano = { "Urban Camo", "Uncommon" },
	Woodland = { "Woodland Camo", "Uncommon" },
}
for folder, row in pairs(SKINS) do
	AccessoryCatalog.ITEMS["Skin_" .. folder] = {
		name = row[1] .. " Skin",
		category = "Attachments",
		rarity = row[2],
		description = "A new look for any weapon. Put it on at a weapon bench, and take it off whenever you like.",
		accessory = { kind = "Skin", slot = "Skin", skin = folder },
		model = { folder = "ItemModels", name = SKIN_ICON, skin = folder },
		weight = 10,
		value = VALUES[row[2]] * 2,
	}
end

return AccessoryCatalog
