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
		mods      { [field of the attack] = times }: what it changes
		sets      { [field of the attack] = value }: what it gives (zoom, sound, quiet, scope)
		addZoom   zoom that it gives if the weapon has less (magnifiers)
		capacity  shots of the magazine, for magazines; capacityBonus, shots more
		skin      for skins (slot "Skin"): the name of its look in ReplicatedStorage.WeaponSkins and
		          ReplicatedStorage.Skins (see WeaponLook)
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

-- id = { name, kind, rarity, grams, extra? }. extra: slot, fits, mods, sets, addZoom, unused,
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
	-- closed: its body hides what is seen through it, so it fades while aiming (see ViewModel).
	MRO = { "MRO Red Dot", "Optic", "Uncommon", 130, { sets = { zoom = 1.6 }, closed = true } },
	MiniReflex = { "Mini Reflex Sight", "Optic", "Uncommon", 60, { sets = { zoom = 1.5 } } },
	RedDot = { "Red Dot Sight", "Optic", "Common", 150, { sets = { zoom = 1.6 } } },
	-- Magnified ones are looked through as scopes; `eyepiece`: how big it is, a share of the screen's height.
	Prism4x = { "4x Prism Scope", "Optic", "Rare", 450, { sets = { zoom = 3, scope = true, eyepiece = 1.1 } } },
	ScopeLPVO = { "LPVO Scope", "Optic", "Epic", 650, { sets = { zoom = 3.5, scope = true, eyepiece = 1.2 } } },
	ScopeSniper = { "Sniper Scope", "Optic", "Epic", 900, { sets = { zoom = 6, scope = true } } },
	ScopeSunshade = { "Long-Range Scope", "Optic", "Legendary", 1100, { sets = { zoom = 5, scope = true } } },
	ThermalScope = { "Thermal Scope", "Optic", "Legendary", 800, { sets = { zoom = 3, scope = true } } },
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
local PLATFORMS = { AR15 = "AR-15 rifles", AK = "AK rifles", Glock = "Glock pistols", M249 = "the M249", R870 = "the Remington 870" }
local CHANGES = { -- In the order they are told.
	{ "damage", "Damage" }, { "reach", "Range" }, { "seconds", "Time between shots" }, { "recoil", "Recoil" },
	{ "spread", "Hip-fire spread" }, { "reload", "Reload time" }, { "velocity", "Bullet speed" },
	{ "penetration", "Penetration" }, { "aimTime", "Time to aim" }, { "mobility", "Speed while held" },
}

local function describe(id, data, accessory)
	local lines = {}
	if accessory.slot then
		table.insert(lines, PLACES[accessory.slot] .. (data.platform and " of " .. PLATFORMS[data.platform] or "") .. ".")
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
		mods = extra.mods or kind.mods,
		sets = extra.sets or kind.sets,
		addZoom = extra.addZoom,
		closed = extra.closed,
		capacity = data.capacity,
		capacityBonus = data.capacityBonus,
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

-- Skins: the looks of WeaponLook, for any weapon. Their icon is a weapon wearing them.
local SKIN_ICON = "AK47"
local SKINS = { -- folder = { name, rarity }
	Artico = { "Arctic Camo", "Rare" },
	Cuarentena = { "Quarantine", "Rare" },
	Damasco = { "Damascus Steel", "Legendary" },
	DesiertoDigital = { "Digital Desert Camo", "Uncommon" },
	Dragon = { "Dragon", "Epic" },
	Fabrica = { "Factory Finish", "Common" },
	FabricaNueva = { "Factory New", "Uncommon" },
	FibraCarbono = { "Carbon Fiber", "Epic" },
	Multiterreno = { "Multi-Terrain Camo", "Uncommon" },
	Original = { "Original Finish", "Common" },
	Oro = { "Gold", "Legendary" },
	Oxidada = { "Rusted", "Common" },
	Sigilo = { "Stealth Hex", "Rare" },
	Templado = { "Case Hardened", "Epic" },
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
