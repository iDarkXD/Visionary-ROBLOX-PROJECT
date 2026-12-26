--[[
	WeaponCatalog (ModuleScript, shared)

	The firearms of the game, for ItemCatalog. Their models are in ReplicatedStorage.ItemModels with
	the same id, and where they are held and where their accessories go comes from Kit.WeaponData.

		WeaponCatalog.ITEMS  -- { [id] = item, as ItemCatalog's }

	Each one has a class (see CLASSES), which gives what is not written for the weapon itself.
	Besides what ItemCatalog explains, a weapon may have:
		kit       accessories that it comes with (see WeaponBuild): the scopes of the rifles that
		          are made to be used with one
		scale     see ItemCatalog
		value     Virions it is worth (see ShopCatalog)
	And its `attack` may have:
		emptyReload   times as long as `reload` when it was empty, because the bolt or the slide is
		              pulled too (as long as the animations of the pack that do it, see BodyChoices)
		blast     studs around where it hits that are hurt too (launchers)
		quiet     the zombies do not hear it (see Combat)
	And these, which come from its round (CALIBERS), its class (BARREL) and what it weighs, unless
	the weapon says otherwise:
		penetration  how much it goes through, in studs of wood; what each thing takes is in
		             Ballistics. What is left of it is the share of the damage that the bullet keeps
		velocity     studs per second that the bullet flies at...
		drop         ...and times the gravity of Ballistics that pulls it down
		aimTime      seconds that it takes to aim with it (see Aiming)
		mobility     times the normal speed of whoever holds it (see Movement)
	And `spread`, from the hip; aiming, less (see Weapons). The `recoil` of the class, or its own, is
	then made bigger for heavy weapons and powerful rounds (recoilOf).

	TODO: decision pending. Every number here is a first proposal for the team to balance.
]]

local WeaponData = require(script.Parent:WaitForChild("Kit"):WaitForChild("WeaponData"))

local WeaponCatalog = {}

-- What each kind of weapon is like. `seconds` is from one shot to the next.
local CLASSES = {
	Pistol = {
		slot = "Secondary", hold = "Pistol", description = "A sidearm for when everything else runs dry.",
		attack = { seconds = 0.2, reach = 250, reload = 1.5, emptyReload = 1.17, spread = 1.2, recoil = 1, zoom = 1.2, sound = "Pistol" },
	},
	MachinePistol = {
		slot = "Secondary", hold = "Pistol", description = "A pistol that fires as long as you hold the trigger.",
		attack = { reach = 200, reload = 1.6, emptyReload = 1.17, spread = 2.4, recoil = 0.6, zoom = 1.2, sound = "Pistol", automatic = true },
	},
	Revolver = {
		slot = "Secondary", hold = "Pistol", description = "Six heavy rounds. Make them count.",
		attack = { seconds = 0.35, reach = 300, reload = 2.8, spread = 1, recoil = 2.4, zoom = 1.25, sound = "Magnum" },
	},
	Smg = {
		slot = "Primary", hold = "Long", description = "Light and fast. Made for tight spaces.",
		attack = { reach = 250, reload = 1.9, emptyReload = 1.18, spread = 2, recoil = 0.4, zoom = 1.3, sound = "Pistol", automatic = true },
	},
	Rifle = {
		slot = "Primary", hold = "Long", description = "Reliable automatic rifle for fights at any range.",
		attack = { reach = 400, reload = 2.2, emptyReload = 1.18, spread = 1.1, recoil = 0.55, zoom = 1.4, sound = "Rifle", automatic = true },
	},
	BattleRifle = {
		slot = "Primary", hold = "Long", description = "Full-power rounds. Hits hard, kicks hard.",
		attack = { seconds = 0.1, reach = 500, reload = 2.4, emptyReload = 1.18, spread = 1.2, recoil = 0.9, zoom = 1.4, sound = "Rifle", automatic = true },
	},
	Marksman = {
		slot = "Primary", hold = "Long", description = "One careful shot at a time, and each one counts.",
		attack = { reach = 650, reload = 2.4, emptyReload = 1.18, spread = 0.7, recoil = 1.2, zoom = 2, sound = "Rifle" },
	},
	Lmg = {
		slot = "Primary", hold = "Long", description = "A wall of lead. Heavy, and slow to reload.",
		attack = { reach = 450, reload = 4.5, spread = 1.8, recoil = 0.7, zoom = 1.3, sound = "Rifle", automatic = true },
	},
	Shotgun = {
		slot = "Primary", hold = "Long", description = "Devastating up close. Reloaded shell by shell.",
		attack = { reach = 120, reload = 0.55, oneByOne = true, pellets = 8, spread = 4, recoil = 2.4, zoom = 1.2, sound = "Shotgun" },
	},
	AutoShotgun = {
		slot = "Primary", hold = "Long", description = "A shotgun fed from a magazine.",
		attack = { reach = 110, reload = 2.4, emptyReload = 1.18, pellets = 8, spread = 4.5, recoil = 2, zoom = 1.2, sound = "Shotgun" },
	},
	Sniper = {
		slot = "Primary", hold = "Long", description = "Bolt-action rifle for very long shots.",
		attack = { seconds = 1.35, reach = 900, reload = 2.8, spread = 1.5, recoil = 3, zoom = 1.6, sound = "Sniper" },
	},
	AntiMateriel = {
		slot = "Primary", hold = "Long", description = "Made to stop vehicles. Zombies do not stand a chance.",
		attack = { seconds = 1.7, reach = 1100, reload = 3.6, spread = 2, recoil = 4.5, zoom = 1.6, sound = "Heavy" },
	},
	Launcher = {
		slot = "Primary", hold = "Long", description = "Explosive rounds. Keep your distance.",
		attack = { seconds = 1, reach = 350, reload = 3, spread = 1.5, recoil = 3, zoom = 1.3, sound = "Launcher", blast = 12 },
	},
}

-- What the bullets of each round do: { penetration, velocity, drop? }. Studs per second, and of a
-- long barrel: shorter ones are slower (BARREL).
local CALIBERS = {
	["380ACP"] = { 0.6, 900 }, ["9x18"] = { 0.7, 950 }, ["9x19"] = { 1, 1100 }, ["45ACP"] = { 0.9, 900 },
	["762x25"] = { 1.3, 1300 }, ["57x28"] = { 1.8, 1500 }, ["46x30"] = { 1.8, 1500 },
	["357Mag"] = { 1.6, 1250 }, ["44Mag"] = { 1.9, 1250 }, ["50AE"] = { 2, 1150 }, ["9x39"] = { 2, 850 },
	["545x39"] = { 2.6, 2400 }, ["556x45"] = { 2.6, 2500 }, ["58x42"] = { 2.8, 2500 }, ["762x39"] = { 2.8, 2000 },
	["68x51"] = { 3.6, 2600 }, ["762x51"] = { 3.8, 2500 }, ["762x54R"] = { 3.8, 2500 }, ["792x57"] = { 3.8, 2400 },
	["338LM"] = { 5, 2700 }, ["408CT"] = { 5.5, 2800 }, ["50BMG"] = { 8, 2600 }, ["145x114"] = { 10, 2700 },
	["12ga"] = { 0.5, 1100 }, -- Each pellet.
	["40mm"] = { 0, 220, 1 }, PG7 = { 0, 300, 0.2 }, -- They explode where they hit.
}
-- [class] = times the velocity and the penetration of the round, for its barrel.
local BARREL = {
	Pistol = 0.85, MachinePistol = 0.85, Revolver = 0.9, Marksman = 1.08, Sniper = 1.12, AntiMateriel = 1.1,
}
-- From what it weighs, in kilos: the heavier, the slower to aim with and to move with.
local function aimTimeOf(kilos)
	return math.clamp(0.12 + kilos * 0.035, 0.15, 0.7)
end
local function mobilityOf(kilos)
	return math.clamp(1 - kilos * 0.018, 0.7, 1)
end
-- Times its recoil: for each kilo over LIGHT, and for each point of penetration over the one of
-- rifle rounds.
local LIGHT, RIFLE = 3, 2.6
local function recoilOf(kilos, penetration)
	return 1 + 0.06 * math.max(0, kilos - LIGHT) + 0.08 * math.max(0, penetration - RIFLE)
end

-- id = { name, class, ammo (Ammo_<this>, see SupplyCatalog), damage, seconds between shots (nil: the
-- class's), magazine, rarity, kilos, extra? }. extra: what the weapon has of its own, over the class.
local WEAPONS = {
	-- Pistols
	BerettaM9 = { "Beretta M9", "Pistol", "9x19", 24, nil, 15, "Common", 0.95 },
	CZ75SP01 = { "CZ 75 SP-01", "Pistol", "9x19", 24, nil, 18, "Uncommon", 1.12 },
	DesertEagle = { "Desert Eagle", "Pistol", "50AE", 62, 0.4, 7, "Epic", 2, { recoil = 2.6, sound = "Magnum" } },
	FiveseveN = { "FN Five-seveN", "Pistol", "57x28", 22, 0.17, 20, "Rare", 0.61 },
	Glock17 = { "Glock 17", "Pistol", "9x19", 24, nil, 17, "Common", 0.71 },
	Glock18C = { "Glock 18C", "MachinePistol", "9x19", 20, 0.055, 19, "Rare", 0.74 },
	Glock19 = { "Glock 19", "Pistol", "9x19", 23, 0.18, 15, "Common", 0.67 },
	HKMK23 = { "HK Mk 23", "Pistol", "45ACP", 30, 0.22, 12, "Rare", 1.21 },
	HKUSP = { "HK USP", "Pistol", "45ACP", 29, 0.21, 12, "Uncommon", 0.8 },
	M1911A1 = { "M1911A1", "Pistol", "45ACP", 30, 0.22, 7, "Common", 1.1 },
	MakarovPM = { "Makarov PM", "Pistol", "9x18", 20, nil, 8, "Common", 0.73 },
	SIGM17 = { "SIG M17", "Pistol", "9x19", 24, nil, 17, "Uncommon", 0.83 },
	SIGP226 = { "SIG P226", "Pistol", "9x19", 24, nil, 15, "Uncommon", 0.96 },
	TT33 = { "Tokarev TT-33", "Pistol", "762x25", 24, nil, 8, "Common", 0.85 },
	WaltherPDP = { "Walther PDP", "Pistol", "9x19", 25, 0.18, 18, "Rare", 0.75 },
	WaltherPPK = { "Walther PPK", "Pistol", "380ACP", 19, 0.16, 7, "Common", 0.59 },
	-- Revolvers
	ChiappaRhino = { "Chiappa Rhino", "Revolver", "357Mag", 47, 0.32, 6, "Rare", 0.9, { recoil = 1.8 } },
	ColtPython = { "Colt Python", "Revolver", "357Mag", 48, nil, 6, "Uncommon", 1.1 },
	MatebaUnica = { "Mateba Unica", "Revolver", "357Mag", 46, 0.3, 6, "Rare", 1.2, { recoil = 1.9 } },
	SW44Magnum = { "S&W Model 29", "Revolver", "44Mag", 58, 0.4, 6, "Rare", 1.4, { recoil = 2.8 } },
	-- Submachine guns
	APC9 = { "B&T APC9", "Smg", "9x19", 17, 0.07, 30, "Rare", 2.6 },
	Bizon = { "PP-19 Bizon", "Smg", "9x18", 15, 0.09, 64, "Uncommon", 2.7 },
	KrissVector = { "KRISS Vector", "Smg", "45ACP", 20, 0.05, 25, "Epic", 2.7, { recoil = 0.3 } },
	MP5 = { "HK MP5", "Smg", "9x19", 17, 0.075, 30, "Uncommon", 2.5 },
	MP5A3 = { "HK MP5A3", "Smg", "9x19", 17, 0.075, 30, "Uncommon", 2.9 },
	MP5SD6 = { "HK MP5SD6", "Smg", "9x19", 16, 0.085, 30, "Rare", 3.4, { sound = "Silenced", quiet = true } },
	MP7A1 = { "HK MP7A1", "Smg", "46x30", 18, 0.063, 40, "Rare", 1.9 },
	P90 = { "FN P90", "Smg", "57x28", 18, 0.067, 50, "Epic", 2.6 },
	PPSh41 = { "PPSh-41", "Smg", "762x25", 16, 0.06, 71, "Uncommon", 3.6, { spread = 2.6 } },
	SIGMPX = { "SIG MPX", "Smg", "9x19", 17, 0.067, 30, "Rare", 2.7 },
	ScorpionEVO3 = { "CZ Scorpion EVO 3", "Smg", "9x19", 17, 0.07, 30, "Uncommon", 2.8 },
	ThompsonM1A1 = { "Thompson M1A1", "Smg", "45ACP", 21, 0.085, 30, "Uncommon", 4.8 },
	UMP45 = { "HK UMP45", "Smg", "45ACP", 21, 0.1, 25, "Uncommon", 2.3 },
	Uzi = { "IMI Uzi", "Smg", "9x19", 16, 0.1, 32, "Common", 3.5 },
	Vityaz = { "PP-19 Vityaz", "Smg", "9x19", 17, 0.075, 30, "Uncommon", 2.9 },
	X95SMG = { "IWI X95 SMG", "Smg", "9x19", 17, 0.07, 32, "Rare", 3 },
	-- Assault rifles
	ACR = { "Bushmaster ACR", "Rifle", "556x45", 25, 0.09, 30, "Rare", 3.6 },
	AK12 = { "AK-12", "Rifle", "545x39", 25, 0.09, 30, "Rare", 3.5 },
	AK47 = { "AK-47", "Rifle", "762x39", 30, 0.1, 30, "Uncommon", 4.3, { recoil = 0.8, spread = 1.4 } },
	AK74M = { "AK-74M", "Rifle", "545x39", 24, 0.092, 30, "Uncommon", 3.4 },
	AKM = { "AKM", "Rifle", "762x39", 30, 0.1, 30, "Uncommon", 3.3, { recoil = 0.75, spread = 1.3 } },
	AKS74U = { "AKS-74U", "Rifle", "545x39", 22, 0.085, 30, "Uncommon", 2.7, { reach = 300, spread = 1.6 } },
	ARX160 = { "Beretta ARX160", "Rifle", "556x45", 25, 0.083, 30, "Rare", 3 },
	ASVal = { "AS Val", "Rifle", "9x39", 30, 0.067, 20, "Epic", 2.5, { reach = 300, sound = "Silenced", quiet = true } },
	AUGA3 = { "Steyr AUG A3", "Rifle", "556x45", 25, 0.088, 30, "Rare", 3.6 },
	Bren2 = { "CZ Bren 2", "Rifle", "556x45", 25, 0.08, 30, "Rare", 2.9 },
	DDM4V7 = { "Daniel Defense DDM4 V7", "Rifle", "556x45", 25, 0.085, 30, "Rare", 2.9 },
	FAMAS = { "FAMAS F1", "Rifle", "556x45", 24, 0.065, 25, "Uncommon", 3.6 },
	G36C = { "HK G36C", "Rifle", "556x45", 24, 0.08, 30, "Uncommon", 2.8, { reach = 350 } },
	G36K = { "HK G36K", "Rifle", "556x45", 25, 0.08, 30, "Rare", 3.3 },
	GalilACE22 = { "Galil ACE 22", "Rifle", "556x45", 25, 0.088, 35, "Rare", 3.4 },
	HK416 = { "HK416", "Rifle", "556x45", 26, 0.08, 30, "Epic", 3.5 },
	M16A4 = { "M16A4", "Rifle", "556x45", 28, 0.12, 30, "Uncommon", 3.3, { automatic = false, spread = 0.9 } },
	M4A1 = { "M4A1", "Rifle", "556x45", 25, 0.08, 30, "Uncommon", 3.1 },
	MCXSpear = { "SIG MCX Spear", "Rifle", "68x51", 36, 0.1, 20, "Legendary", 3.8, { recoil = 0.85 } },
	QBZ95 = { "QBZ-95", "Rifle", "58x42", 25, 0.09, 30, "Uncommon", 3.3 },
	SCAR_L = { "FN SCAR-L", "Rifle", "556x45", 26, 0.096, 30, "Rare", 3.3 },
	SteyrAUG = { "Steyr AUG", "Rifle", "556x45", 25, 0.088, 30, "Rare", 3.6 },
	TAR21 = { "IWI Tavor TAR-21", "Rifle", "556x45", 25, 0.083, 30, "Rare", 3.3 },
	-- Battle rifles
	FAL = { "FN FAL", "BattleRifle", "762x51", 40, nil, 20, "Rare", 4.3 },
	G3A3 = { "HK G3A3", "BattleRifle", "762x51", 40, nil, 20, "Rare", 4.4 },
	SCAR_H = { "FN SCAR-H", "BattleRifle", "762x51", 41, nil, 20, "Epic", 3.6 },
	-- Marksman rifles
	DragunovSVD = { "Dragunov SVD", "Marksman", "762x54R", 58, 0.3, 10, "Epic", 4.3, { kit = { "ScopeLPVO" } } },
	G28 = { "HK G28", "Marksman", "762x51", 55, 0.25, 20, "Epic", 5.8, { kit = { "ScopeLPVO" } } },
	M110 = { "Knight's M110", "Marksman", "762x51", 55, 0.25, 20, "Epic", 6.9, { kit = { "ScopeLPVO" } } },
	M14EBR = { "M14 EBR", "Marksman", "762x51", 50, 0.22, 20, "Rare", 5.1 },
	PSG1 = { "HK PSG1", "Marksman", "762x51", 62, 0.3, 20, "Legendary", 7.2, { kit = { "ScopeLPVO" } } },
	VSS = { "VSS Vintorez", "Marksman", "9x39", 40, 0.15, 20, "Epic", 2.6, { reach = 400, sound = "Silenced", quiet = true } },
	-- Machine guns
	FNMAG = { "FN MAG", "Lmg", "762x51", 40, 0.08, 100, "Legendary", 11.8 },
	M249 = { "FN M249", "Lmg", "556x45", 25, 0.07, 100, "Epic", 7.5 },
	M60E4 = { "M60E4", "Lmg", "762x51", 40, 0.1, 100, "Legendary", 10.2 },
	MG4 = { "HK MG4", "Lmg", "556x45", 25, 0.069, 100, "Epic", 8.2 },
	NegevNG7 = { "IWI Negev NG7", "Lmg", "762x51", 40, 0.086, 125, "Legendary", 7.9 },
	PKM = { "PKM", "Lmg", "762x54R", 42, 0.092, 100, "Epic", 7.5 },
	PKP = { "PKP Pecheneg", "Lmg", "762x54R", 42, 0.09, 100, "Legendary", 8.2 },
	RPD = { "RPD", "Lmg", "762x39", 30, 0.08, 100, "Rare", 7.4 },
	RPK = { "RPK", "Lmg", "762x39", 30, 0.1, 40, "Rare", 4.8, { reload = 2.6 } },
	-- Shotguns
	BenelliM4 = { "Benelli M4", "Shotgun", "12ga", 13, 0.35, 7, "Rare", 3.8 },
	Mossberg500 = { "Mossberg 500", "Shotgun", "12ga", 13, 0.9, 6, "Common", 3.4 },
	Remington870 = { "Remington 870", "Shotgun", "12ga", 13, 0.85, 6, "Common", 3.6 },
	Remington870MCS = { "Remington 870 MCS", "Shotgun", "12ga", 13, 0.8, 5, "Uncommon", 3, { reach = 100 } },
	SPAS12 = { "Franchi SPAS-12", "Shotgun", "12ga", 13, 0.6, 8, "Rare", 4.4 },
	Win1897 = { "Winchester 1897", "Shotgun", "12ga", 12, 0.75, 5, "Uncommon", 3.6 },
	AA12 = { "AA-12", "AutoShotgun", "12ga", 11, 0.2, 20, "Legendary", 5.2, { automatic = true } },
	Saiga12 = { "Saiga-12", "AutoShotgun", "12ga", 12, 0.3, 8, "Rare", 3.6 },
	Vepr12 = { "Vepr-12", "AutoShotgun", "12ga", 12, 0.3, 8, "Rare", 4.5 },
	-- Sniper rifles
	AWM = { "AI AWM", "Sniper", "338LM", 135, 1.4, 5, "Legendary", 6.5, { kit = { "ScopeSniper" } } },
	AXMC = { "AI AXMC", "Sniper", "338LM", 140, 1.4, 10, "Legendary", 6.9, { kit = { "ScopeSunshade" } } },
	Kar98k = { "Karabiner 98k", "Sniper", "792x57", 95, 1.3, 5, "Rare", 3.9, { reload = 0.6, oneByOne = true } },
	M24 = { "M24", "Sniper", "762x51", 110, nil, 5, "Epic", 5.4, { kit = { "ScopeSniper" } } },
	M98B = { "Barrett M98B", "Sniper", "338LM", 135, 1.4, 10, "Legendary", 6.1, { kit = { "ScopeSniper" } } },
	TRG42 = { "Sako TRG-42", "Sniper", "338LM", 135, 1.4, 5, "Legendary", 5.1, { kit = { "ScopeSniper" } } },
	Win70 = { "Winchester Model 70", "Sniper", "762x51", 100, 1.3, 5, "Rare", 3.6, { kit = { "Prism4x" } } },
	-- Anti-materiel rifles. The three biggest share a round, for there to be only one to look for; the
	-- Anzio and the NTW-20 are made for it too.
	Anzio20mm = { "Anzio 20mm", "AntiMateriel", "145x114", 380, 2, 3, "Mythic", 44, { scale = 0.65, kit = { "ScopeSunshade" } } },
	BarrettM82 = { "Barrett M82A1", "AntiMateriel", "50BMG", 150, 0.6, 10, "Legendary", 14, { scale = 0.8, kit = { "ScopeSunshade" } } },
	M200 = { "CheyTac M200", "AntiMateriel", "408CT", 160, 1.6, 7, "Legendary", 14, { kit = { "ScopeSunshade" } } },
	NTW20 = { "Denel NTW-20", "AntiMateriel", "145x114", 340, 1.9, 3, "Mythic", 31, { scale = 0.7, kit = { "ScopeSunshade" } } },
	PTRD41 = { "PTRD-41", "AntiMateriel", "145x114", 300, 2.2, 1, "Epic", 17, { scale = 0.6, reload = 2.4, zoom = 2,
		support = Vector3.new(1.6, -0.35, 0) } },
	TAC50 = { "McMillan TAC-50", "AntiMateriel", "50BMG", 170, nil, 5, "Legendary", 11.8, { kit = { "ScopeSniper" } } },
	-- Launchers
	AT4 = { "AT4", "Launcher", "PG7", 300, nil, 1, "Legendary", 6.7, { hold = "Shoulder", blast = 16, reload = 3.2 } },
	M79 = { "M79", "Launcher", "40mm", 150, nil, 1, "Epic", 2.9, { reload = 2.2 } },
	MGLM32 = { "Milkor MGL M32", "Launcher", "40mm", 150, 0.6, 6, "Legendary", 5.3, { reload = 0.7, oneByOne = true } },
	RPG7V2 = { "RPG-7V2", "Launcher", "PG7", 300, nil, 1, "Legendary", 7, { hold = "Shoulder", blast = 16, reload = 3.5 } },
}

-- What a weapon is worth, by its rarity.
local VALUES = { Common = 150, Uncommon = 350, Rare = 700, Epic = 1200, Legendary = 2000, Mythic = 3500 }

-- Of the item itself, not of its attack.
local ITEM_FIELDS = { kit = true, scale = true, hold = true, support = true, description = true }

local function newWeapon(id, row)
	local name, className, ammo, damage, seconds, magazine, rarity, kilos, extra =
		table.unpack(row, 1, 9)
	local class = CLASSES[className]
	local data = WeaponData[id]
	extra = extra or {}
	local attack = table.clone(class.attack)
	attack.damage, attack.magazine, attack.ammo = damage, magazine, "Ammo_" .. ammo
	attack.seconds = seconds or attack.seconds
	local round, barrel = assert(CALIBERS[ammo], "No round " .. ammo), BARREL[className] or 1
	attack.penetration = round[1] * barrel
	attack.velocity = math.round(round[2] * barrel)
	attack.drop = round[3] or 1
	attack.aimTime = attack.aimTime or aimTimeOf(kilos)
	attack.mobility = attack.mobility or mobilityOf(kilos)
	for key, value in pairs(extra) do
		if not ITEM_FIELDS[key] then
			attack[key] = value
		end
	end
	attack.recoil = attack.recoil and attack.recoil * recoilOf(kilos, attack.penetration)
	local points = data.points
	return {
		name = name,
		category = "Weapons",
		rarity = rarity,
		description = extra.description or class.description,
		class = className,
		slot = class.slot,
		hold = extra.hold or class.hold,
		grip = points.grip,
		support = extra.support or points.support,
		muzzle = points.muzzle,
		feed = points.feed,
		sight = points.sight,
		scale = extra.scale,
		kit = extra.kit,
		attack = attack,
		weight = math.round(kilos * 1000),
		value = VALUES[rarity],
	}
end

WeaponCatalog.ITEMS = {}
for id, row in pairs(WEAPONS) do
	WeaponCatalog.ITEMS[id] = newWeapon(id, row)
end

return WeaponCatalog
