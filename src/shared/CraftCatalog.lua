--[[
	CraftCatalog (ModuleScript, shared)

	The stations of the town (their models are in ServerStorage.Stations, see Workshop) and what
	is done at each one: putting things on weapons and gear, making the parts of a weapon better,
	and making things out of materials.

		CraftCatalog.STATIONS               -- { [station id] = { name, action, tabs } }
		                                    -- tabs: of "Assemble", "Upgrade" and "Craft", the ones it has.
		CraftCatalog.RECIPES                -- A list of { id, amount?, station, needs, virions? }
		                                    -- needs: a list of { id, amount }.
		CraftCatalog.UpgradeCost(itemId, level) -> { needs, virions }, or nil  -- To get a part to that level.
		CraftCatalog.TierCost(itemId, tier) -> { needs, virions }, or nil  -- To get it to that tier.
		CraftCatalog.TierStation(itemId)    -> where it gets to a higher tier, or nil (see ItemCatalog.TierOf)
		CraftCatalog.ForStation(stationId)  -> the numbers in RECIPES of the ones made there
		CraftCatalog.Assembles(stationId, itemId) -> whether things can be put on it there

	TODO: decision pending. Every recipe and cost is a first proposal for the team to balance.
]]

local ItemCatalog = require(script.Parent:WaitForChild("ItemCatalog"))
local WeaponBuild = require(script.Parent:WaitForChild("WeaponBuild"))

local CraftCatalog = {}

CraftCatalog.STATIONS = {
	WeaponBench = { name = "Weapon Bench", action = "Work on weapons", tabs = { "Assemble", "Upgrade", "Craft" } },
	GearBench = { name = "Gear Bench", action = "Work on gear", tabs = { "Assemble", "Upgrade", "Craft" } },
	Workbench = { name = "Workbench", action = "Make things", tabs = { "Craft" } },
	AmmoBench = { name = "Ammo Bench", action = "Make ammo", tabs = { "Craft" } },
	MedicalStation = { name = "Medical Station", action = "Make medicine", tabs = { "Craft" } },
	Campfire = { name = "Campfire", action = "Cook", tabs = { "Craft" } },
	WaterPurifier = { name = "Water Purifier", action = "Purify water", tabs = { "Craft" } },
}

-- station, id, amount (or nil for one), needs ({ id, amount }...), Virions (or nil).
local RECIPE_ROWS = {
	-- Weapon bench: accessories, and a few plain weapons out of parts.
	{ "WeaponBench", "SuppressorPistol", nil, { { "ScrapMetal", 4 }, { "Springs", 1 }, { "DuctTape", 1 } }, 60 },
	{ "WeaponBench", "SuppressorRifle", nil, { { "ScrapMetal", 6 }, { "Springs", 2 }, { "DuctTape", 2 } }, 120 },
	{ "WeaponBench", "Compensator", nil, { { "ScrapMetal", 3 }, { "Bolts", 2 } }, 30 },
	{ "WeaponBench", "MuzzleBrake", nil, { { "ScrapMetal", 4 }, { "Bolts", 2 } }, 40 },
	{ "WeaponBench", "FlashHider3Prong", nil, { { "ScrapMetal", 2 }, { "Bolts", 1 } }, 20 },
	{ "WeaponBench", "RedDot", nil, { { "Electronics", 1 }, { "PlasticScrap", 2 }, { "Batteries", 1 } }, 40 },
	{ "WeaponBench", "Holographic", nil, { { "Electronics", 2 }, { "PlasticScrap", 3 }, { "Batteries", 1 } }, 100 },
	{ "WeaponBench", "Prism4x", nil, { { "Electronics", 1 }, { "ScrapMetal", 3 }, { "Glue", 1 } }, 150 },
	{ "WeaponBench", "VerticalGrip", nil, { { "PlasticScrap", 3 }, { "Bolts", 1 } }, 20 },
	{ "WeaponBench", "AngledGrip", nil, { { "PlasticScrap", 3 }, { "Bolts", 1 } }, 30 },
	{ "WeaponBench", "LaserPointer", nil, { { "Electronics", 1 }, { "Batteries", 1 } }, 20 },
	{ "WeaponBench", "WeaponLight", nil, { { "Electronics", 1 }, { "Batteries", 1 }, { "PlasticScrap", 1 } }, 30 },
	{ "WeaponBench", "ExtendedAR", nil, { { "ScrapMetal", 2 }, { "Springs", 2 }, { "PlasticScrap", 1 } }, 60 },
	{ "WeaponBench", "ExtendedAK", nil, { { "ScrapMetal", 3 }, { "Springs", 2 } }, 80 },
	{ "WeaponBench", "ExtendedGlock", nil, { { "PlasticScrap", 2 }, { "Springs", 1 } }, 30 },
	{ "WeaponBench", "Sling2Point", nil, { { "Fabric", 2 }, { "Rope", 1 } }, 10 },
	{ "WeaponBench", "ParacordWrap", nil, { { "Rope", 1 } }, 5 },
	{ "WeaponBench", "Glock17", nil, { { "WeaponParts", 3 }, { "Springs", 2 }, { "PlasticScrap", 2 } }, 80 },
	{ "WeaponBench", "Remington870", nil, { { "WeaponParts", 4 }, { "ScrapMetal", 4 }, { "WoodPlanks", 2 } }, 150 },
	{ "WeaponBench", "AK47", nil, { { "WeaponParts", 6 }, { "ScrapMetal", 6 }, { "WoodPlanks", 2 }, { "Springs", 2 } }, 300 },
	{ "WeaponBench", "M4A1", nil, { { "WeaponParts", 6 }, { "ScrapMetal", 5 }, { "PlasticScrap", 3 }, { "Springs", 2 } }, 300 },
	-- Gear bench: what goes on helmets and vests.
	{ "GearBench", "PlateSteel", nil, { { "ScrapMetal", 8 }, { "Fabric", 2 } }, 80 },
	{ "GearBench", "PlateCeramic", nil, { { "CeramicPlate", 2 }, { "Fabric", 2 }, { "Glue", 1 } }, 200 },
	{ "GearBench", "SidePlate", nil, { { "ScrapMetal", 4 }, { "Fabric", 1 } }, 60 },
	{ "GearBench", "MagPouchDouble", nil, { { "Fabric", 3 }, { "Leather", 1 } }, 30 },
	{ "GearBench", "UtilityPouch", nil, { { "Fabric", 3 }, { "Rope", 1 } }, 30 },
	{ "GearBench", "MedPouch", nil, { { "Fabric", 3 }, { "Leather", 1 } }, 40 },
	{ "GearBench", "ShoulderPad", nil, { { "Leather", 2 }, { "Fabric", 2 } }, 40 },
	{ "GearBench", "HelmetLight", nil, { { "Electronics", 1 }, { "Batteries", 1 }, { "PlasticScrap", 1 } }, 40 },
	-- Workbench: things, and materials out of other ones.
	{ "Workbench", "DuctTape", 2, { { "Fabric", 1 }, { "Glue", 1 } } },
	{ "Workbench", "Rope", nil, { { "Fabric", 3 } } },
	{ "Workbench", "Fabric", 2, { { "Rags", 3 } } },
	{ "Workbench", "Nails", 10, { { "ScrapMetal", 1 } } },
	{ "Workbench", "Bolts", 5, { { "ScrapMetal", 2 } } },
	{ "Workbench", "Lockpicks", nil, { { "ScrapMetal", 1 }, { "Wire", 1 } }, 10 },
	{ "Workbench", "RoadFlare", nil, { { "Gunpowder", 2 }, { "PlasticScrap", 1 } }, 5 },
	{ "Workbench", "SmokeGrenade", nil, { { "Gunpowder", 3 }, { "ScrapMetal", 1 } }, 20 },
	{ "Workbench", "Grenade", nil, { { "Gunpowder", 5 }, { "ScrapMetal", 2 }, { "Springs", 1 } }, 40 },
	{ "Workbench", "Matches", nil, { { "WoodPlanks", 1 } } },
	{ "Workbench", "GunCleaningKit", nil, { { "Rags", 2 }, { "PlasticScrap", 1 } }, 10 },
	{ "Workbench", "SewingKit", nil, { { "Fabric", 1 }, { "Nails", 2 } }, 5 },
	-- Ammo bench.
	{ "AmmoBench", "Ammo_9x19", 30, { { "BrassCasings", 3 }, { "Gunpowder", 1 } } },
	{ "AmmoBench", "Ammo_45ACP", 30, { { "BrassCasings", 4 }, { "Gunpowder", 1 } } },
	{ "AmmoBench", "Ammo_556x45", 30, { { "BrassCasings", 4 }, { "Gunpowder", 2 } } },
	{ "AmmoBench", "Ammo_762x39", 30, { { "BrassCasings", 4 }, { "Gunpowder", 2 } } },
	{ "AmmoBench", "Ammo_545x39", 30, { { "BrassCasings", 4 }, { "Gunpowder", 2 } } },
	{ "AmmoBench", "Ammo_762x51", 20, { { "BrassCasings", 5 }, { "Gunpowder", 3 } } },
	{ "AmmoBench", "Ammo_762x54R", 20, { { "BrassCasings", 5 }, { "Gunpowder", 3 } } },
	{ "AmmoBench", "Ammo_12ga", 10, { { "PlasticScrap", 2 }, { "BrassCasings", 1 }, { "Gunpowder", 2 } } },
	{ "AmmoBench", "Ammo_338LM", 10, { { "BrassCasings", 5 }, { "Gunpowder", 4 } }, 40 },
	{ "AmmoBench", "Ammo_50BMG", 5, { { "BrassCasings", 6 }, { "Gunpowder", 5 } }, 60 },
	{ "AmmoBench", "Ammo_145x114", 3, { { "BrassCasings", 6 }, { "Gunpowder", 6 } }, 90 },
	-- Medical station.
	{ "MedicalStation", "Bandage", 2, { { "Rags", 2 } } },
	{ "MedicalStation", "Tourniquet", nil, { { "Fabric", 1 }, { "Rope", 1 } } },
	{ "MedicalStation", "Splint", nil, { { "WoodPlanks", 1 }, { "DuctTape", 1 } } },
	{ "MedicalStation", "HemostaticGauze", nil, { { "Fabric", 2 }, { "Disinfectant", 1 } }, 15 },
	{ "MedicalStation", "FirstAidKit", nil, { { "Bandage", 2 }, { "Disinfectant", 1 }, { "PlasticScrap", 1 } }, 30 },
	{ "MedicalStation", "TraumaKit", nil, { { "FirstAidKit", 1 }, { "HemostaticGauze", 1 }, { "Tourniquet", 1 } }, 60 },
	-- Campfire and water purifier.
	{ "Campfire", "CookedMeat", nil, { { "RawMeat", 1 } } },
	{ "Campfire", "WaterBottle", nil, { { "DirtyWater", 1 } } },
	{ "WaterPurifier", "WaterBottle", nil, { { "DirtyWater", 1 } } },
	{ "WaterPurifier", "WaterJug", nil, { { "DirtyWater", 4 }, { "IodinePills", 1 } } },
}

CraftCatalog.RECIPES = {}
for _, row in ipairs(RECIPE_ROWS) do
	local station, id, amount, needs, virions = row[1], row[2], row[3], row[4], row[5]
	assert(CraftCatalog.STATIONS[station], "CraftCatalog: no station " .. station)
	assert(ItemCatalog.ITEMS[id], "CraftCatalog: no item " .. id)
	local list = {}
	for _, need in ipairs(needs) do
		assert(ItemCatalog.ITEMS[need[1]], "CraftCatalog: no item " .. need[1])
		table.insert(list, { id = need[1], amount = need[2] })
	end
	table.insert(CraftCatalog.RECIPES, { id = id, amount = amount, station = station, needs = list, virions = virions })
end

function CraftCatalog.ForStation(stationId)
	local numbers = {}
	for number, recipe in ipairs(CraftCatalog.RECIPES) do
		if recipe.station == stationId then
			table.insert(numbers, number)
		end
	end
	return numbers
end

-- What it takes to get a part of a weapon to each level. The Virions go up with its rarity.
local UPGRADE_COSTS = {
	{ needs = { { id = "ScrapMetal", amount = 3 }, { id = "WeaponParts", amount = 1 } }, virions = 60 },
	{ needs = { { id = "ScrapMetal", amount = 5 }, { id = "WeaponParts", amount = 2 }, { id = "Springs", amount = 2 } }, virions = 150 },
	{ needs = { { id = "WeaponParts", amount = 4 }, { id = "Springs", amount = 3 }, { id = "Electronics", amount = 1 } }, virions = 400 },
}
local RARITY_FACTOR = 1.35 -- Each rarity over the usual one.

function CraftCatalog.UpgradeCost(itemId, level)
	local cost, item = UPGRADE_COSTS[level], ItemCatalog.ITEMS[itemId]
	if not cost or not item then
		return nil
	end
	local steps = ItemCatalog.RARITIES[item.rarity].order - 1
	return { needs = cost.needs, virions = math.ceil(cost.virions * RARITY_FACTOR ^ steps / 5) * 5 }
end

-- What it takes to get a weapon or a piece of gear to each tier, from the second: { id, amount at
-- the second tier, more at each one after it, from which tier }, and the Virions at the second
-- tier, that are TIER_FACTOR times more at each one after it.
local TIER_NEEDS = {
	WeaponBench = {
		{ "ScrapMetal", 3, 1 }, { "WeaponParts", 1, 1 }, { "Springs", 1, 1, 3 }, { "Electronics", 1, 1, 5 },
	},
	GearBench = {
		{ "Fabric", 3, 1 }, { "Leather", 1, 1 }, { "Rope", 1, 1, 3 }, { "Glue", 1, 1, 5 },
	},
}
local TIER_VIRIONS, TIER_FACTOR = 100, 1.8

function CraftCatalog.TierStation(itemId)
	if not ItemCatalog.HasTiers(itemId) then
		return nil
	end
	return ItemCatalog.ITEMS[itemId].category == "Weapons" and "WeaponBench" or "GearBench"
end

function CraftCatalog.TierCost(itemId, tier)
	local station = CraftCatalog.TierStation(itemId)
	if not station or tier < 2 or tier > ItemCatalog.MostTier(itemId) then
		return nil
	end
	local needs = {}
	for _, row in ipairs(TIER_NEEDS[station]) do
		local id, amount, more, from = row[1], row[2], row[3], row[4] or 2
		if tier >= from then
			table.insert(needs, { id = id, amount = amount + more * (tier - from) })
		end
	end
	return { needs = needs, virions = math.ceil(TIER_VIRIONS * TIER_FACTOR ^ (tier - 2) / 5) * 5 }
end

function CraftCatalog.Assembles(stationId, itemId)
	local item = ItemCatalog.ITEMS[itemId]
	if not item or not WeaponBuild.IsBuildable(itemId) then
		return false
	end
	return stationId == (item.mounts and "GearBench" or "WeaponBench")
end

return CraftCatalog
