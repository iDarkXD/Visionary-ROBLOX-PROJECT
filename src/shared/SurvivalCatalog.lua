--[[
	SurvivalCatalog (ModuleScript, shared)

	What keeps a player alive out of the safe zone, besides their health (Survival, on the server,
	keeps it up to date):
		Hunger, Thirst   100 when full; they go down out of the safe zone. At 0, they hurt.
		BodyTemp         degrees: 37 is fine. The cold of the land and of the night lower it, and
		                 clothes keep it up (see WARMTH); the heat of the desert raises it.
	And what can go wrong (CONDITIONS):
		Bleeding         1 light, 2 heavy. Zombies' blows open wounds; light ones close in time.
		Infection        0 to 100. Zombies' blows, dirty water and raw meat; it grows by itself.
		Radiation        0 to 100. Exposure near the reactor, reduced by a working gas mask.
		Blindness        for a few seconds: dust in the eyes, from a Juggernaut's slam.
		Fatigue          0 to 100. Time out of the safe zone, more if starving or cold; it goes
		                 away resting in the safe zone.
		Fracture         1 with a broken leg, from a hard fall (see Falls): they limp and cannot
		                 run until a Splint sets it.
	Each is an attribute of the player, by those names ("BlindUntil" is the server time when the
	blindness ends). Food and drink (`hold` Food or Drink in ItemCatalog) fill hunger and thirst by
	their `stamina`; what medicine cures is in CURES.

		SurvivalCatalog.Get(player, name)       -> its value, or what it is when nothing is wrong
		SurvivalCatalog.StaminaFactor(player)   -> share of the usual stamina recovery (see Movement)
		SurvivalCatalog.SwayFactor(player)      -> times the usual aim sway (see Aiming)
		SurvivalCatalog.Helps(player, itemId)   -> whether using it would do them any good
		SurvivalCatalog.Describe(itemId)        -> what it does, in a short line, or nil
		SurvivalCatalog.FoodOf(itemId)          -> hunger, thirst that it fills
		SurvivalCatalog.IsLimping(player)       -> whether a broken leg slows them (see Movement)

	TODO: decision pending. Every number here is a first proposal for the team to balance.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ItemCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ItemCatalog"))

local Tree = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Mutations"))
local SurvivalCatalog = {}

SurvivalCatalog.FULL = 100
SurvivalCatalog.BODY_TEMP = 37
SurvivalCatalog.LOW = 25 -- Hunger or thirst under this tires.
SurvivalCatalog.COLD, SurvivalCatalog.FREEZING = 35.5, 34 -- Degrees: tired, and hurt.
SurvivalCatalog.HOT, SurvivalCatalog.BURNING = 38.5, 39.5

SurvivalCatalog.DEFAULTS = {
	Hunger = 100,
	Thirst = 100,
	BodyTemp = 37,
	Wetness = 0,
	Bleeding = 0,
	Infection = 0,
	Radiation = 0,
	Fatigue = 0,
	Fracture = 0,
	BlindUntil = 0,
}

-- What is shown of each, when it is wrong.
SurvivalCatalog.CONDITIONS = {
	Wetness = { name = "Wet", color = Color3.fromRGB(90, 180, 240), from = 1 },
	Bleeding = { name = "Bleeding", heavy = "Heavy bleeding", color = Color3.fromRGB(212, 60, 50) },
	Infection = { name = "Infected", color = Color3.fromRGB(150, 205, 70), from = 1 },
	Radiation = { name = "Radiation", color = Color3.fromRGB(240, 220, 60), from = 1 },
	Blindness = { name = "Blinded", color = Color3.fromRGB(235, 235, 235) },
	Fatigue = { name = "Tired", color = Color3.fromRGB(170, 140, 230), from = 30 },
	Fracture = { name = "Broken leg", color = Color3.fromRGB(235, 150, 70) },
}
SurvivalCatalog.ORDER = { "Bleeding", "Fracture", "Infection", "Radiation", "Blindness", "Fatigue", "Wetness" }
SurvivalCatalog.LIMP = 0.6 -- Share of their speed, with a broken leg.

-- How warm a piece of clothing keeps them, by its slot; some say their own.
SurvivalCatalog.SLOT_WARMTH = { Shirt = 1, Pants = 1, Gloves = 0.8, Boots = 0.8, Helmet = 0.4, Vest = 0.8, LegArmor = 0.3, Backpack = 0.3 }
SurvivalCatalog.WARMTH = { Hoodie = 3, CargoPants = 1.5, FieldShirt = 1 }

-- How hot or cold each land feels, by day and by night: degrees of the air, from mild.
SurvivalCatalog.LANDS = {
	Snow = { day = -8, night = -14 },
	Desert = { day = 9, night = -6 },
	Canyon = { day = 6, night = -3 },
	Savanna = { day = 5, night = 0 },
	Jungle = { day = 4, night = 2 },
	Burnt = { day = 4, night = -2 },
	Swamp = { day = 1, night = -3 },
	Toxic = { day = 2, night = -3 },
}
SurvivalCatalog.MILD = { day = 0, night = -5 } -- Any other land.

-- What medicine does. bleeding: 1 stops light bleeding (heavy becomes light), 2 any. infection,
-- radiation, fatigue: how much lower. blind: rinses the eyes. warmth: degrees warmer. fracture:
-- sets a broken leg.
SurvivalCatalog.CURES = {
	Bandage = { bleeding = 1 },
	Tourniquet = { bleeding = 2 },
	HemostaticGauze = { bleeding = 2 },
	FirstAidKit = { bleeding = 2, infection = 15 },
	SurgicalKit = { bleeding = 2, infection = 40 },
	TraumaKit = { bleeding = 2, infection = 100, radiation = 30 },
	Disinfectant = { infection = 20, blind = true },
	Antibiotics = { infection = 60 },
	Antidote = { infection = 100, radiation = 20 },
	IodinePills = { radiation = 40 },
	Painkillers = { fatigue = 15 },
	Adrenaline = { fatigue = 100 },
	EnergyDrink = { fatigue = 40 },
	Thermos = { fatigue = 50, warmth = 1.5 },
	Splint = { fracture = true },
}

-- Food that can make them sick: the chance of it, and how much infection.
SurvivalCatalog.SICKENING = { DirtyWater = 0.5, RawMeat = 0.6 }
SurvivalCatalog.SICKNESS = 20

function SurvivalCatalog.Get(player, name)
	return player:GetAttribute(name) or SurvivalCatalog.DEFAULTS[name]
end

function SurvivalCatalog.IsBlind(player)
	return SurvivalCatalog.Get(player, "BlindUntil") > workspace:GetServerTimeNow()
end

local get = SurvivalCatalog.Get

function SurvivalCatalog.StaminaFactor(player)
	local factor = 1
	if get(player, "Hunger") < SurvivalCatalog.LOW then
		factor *= 0.75
	end
	if get(player, "Thirst") < SurvivalCatalog.LOW then
		factor *= 0.75
	end
	local temp = get(player, "BodyTemp")
	if temp < SurvivalCatalog.COLD or temp > SurvivalCatalog.HOT then
		factor *= 0.8
	end
	if get(player, "Infection") >= 30 then
		factor *= 0.8
	end
	if (player:GetAttribute("ReactorDose") or 0) > 0 and get(player, "Radiation") >= 40 then
		factor *= 0.8
	end
	local fatigue = get(player, "Fatigue")
	factor *= fatigue >= 80 and 0.55 or fatigue >= 50 and 0.75 or 1
	return math.max(factor, 0.3)
end

function SurvivalCatalog.SwayFactor(player)
	local fatigue = get(player, "Fatigue")
	local factor = fatigue >= 80 and 1.5 or fatigue >= 50 and 1.25 or 1
	if get(player, "BodyTemp") < SurvivalCatalog.COLD then
		factor *= 1.2 -- Shivering.
	end
	return factor * (Tree.Has(player, 1, 2) and 0.85 or 1)
end

function SurvivalCatalog.FoodOf(itemId)
	local item = ItemCatalog.ITEMS[itemId]
	local amount = item and item.use and item.use.stamina or 0
	if item and item.hold == "Food" then
		return amount, 0
	elseif item and item.hold == "Drink" then
		return 0, amount
	end
	return 0, 0
end

function SurvivalCatalog.Helps(player, itemId)
	if itemId == "Antidote" and (player:GetAttribute("MutationStage") or 0) > 0 then return true end
	local hunger, thirst = SurvivalCatalog.FoodOf(itemId)
	if hunger > 0 or thirst > 0 then
		return true
	end
	local cure = SurvivalCatalog.CURES[itemId]
	if not cure then
		return false
	end
	return cure.bleeding and get(player, "Bleeding") > 0
		or cure.infection and get(player, "Infection") > 0
		or cure.radiation and get(player, "Radiation") > 0
		or cure.fatigue and get(player, "Fatigue") > 0
		or cure.blind and SurvivalCatalog.IsBlind(player)
		or cure.warmth and get(player, "BodyTemp") < SurvivalCatalog.BODY_TEMP - 0.5
		or cure.fracture and get(player, "Fracture") > 0
		or false
end

function SurvivalCatalog.Describe(itemId)
	local lines = {}
	local hunger, thirst = SurvivalCatalog.FoodOf(itemId)
	if hunger > 0 then
		table.insert(lines, ("Food +%d"):format(hunger))
	end
	if thirst > 0 then
		table.insert(lines, ("Water +%d"):format(thirst))
	end
	local cure = SurvivalCatalog.CURES[itemId] or {}
	if cure.bleeding then
		table.insert(lines, cure.bleeding >= 2 and "Stops any bleeding" or "Stops light bleeding")
	end
	if cure.infection then
		table.insert(lines, cure.infection >= 100 and "Cures infection" or ("Infection -%d%%"):format(cure.infection))
	end
	if cure.radiation then
		table.insert(lines, ("Radiation -%d%%"):format(cure.radiation))
	end
	if cure.fatigue then
		table.insert(lines, cure.fatigue >= 100 and "Ends fatigue" or ("Fatigue -%d%%"):format(cure.fatigue))
	end
	if cure.blind then
		table.insert(lines, "Rinses the eyes")
	end
	if cure.warmth then
		table.insert(lines, "Warms you up")
	end
	if cure.fracture then
		table.insert(lines, "Sets a broken leg")
	end
	if SurvivalCatalog.SICKENING[itemId] then
		table.insert(lines, "May make you sick")
	end
	return #lines > 0 and table.concat(lines, "  ·  ") or nil
end

function SurvivalCatalog.IsLimping(player)
	return get(player, "Fracture") > 0
end

-- Shares of exposed skin by region. Overlapping layers protect only what the first lets through.
local areas = { head = 0.1, torso = 0.32, arms = 0.14, hands = 0.06, legs = 0.28, feet = 0.1 }
local coverage = {
	Helmet = { head = 1 }, Shirt = { torso = 1, arms = 1 }, Vest = { torso = 1 },
	Gloves = { hands = 1 }, Pants = { legs = 1 }, Boots = { feet = 1 },
	LegArmor = { legs = 0.6 }, Backpack = { torso = 0.35 },
}
-- Optional per-item fields for incoming equipment: coverage, waterproof, windproof, warmth.
local pack = require(script.Parent.ContentPack)
SurvivalCatalog.THERMAL = pack.enabled and pack.thermal or {}

function SurvivalCatalog.ProtectionOf(equipment)
	local warmth, waterproof, windproof = 0, 0, 0
	local water, wind = {}, {}
	for _, entry in pairs(equipment or {}) do
		local item = entry and ItemCatalog.ITEMS[entry.id]
		if not item or not coverage[item.slot] then continue end
		local spec = SurvivalCatalog.THERMAL[entry.id] or {}
		warmth += spec.warmth or SurvivalCatalog.WARMTH[entry.id] or SurvivalCatalog.SLOT_WARMTH[item.slot] or 0
		for region, fraction in pairs(spec.coverage or coverage[item.slot]) do
			local share = math.clamp(fraction, 0, 1)
			water[region] = (water[region] or 1) * (1 - share * (spec.waterproof or 0.35))
			wind[region] = (wind[region] or 1) * (1 - share * (spec.windproof or 0.55))
		end
	end
	for region, area in pairs(areas) do
		waterproof += area * (1 - (water[region] or 1))
		windproof += area * (1 - (wind[region] or 1))
	end
	return { warmth = warmth, waterproof = math.clamp(waterproof, 0, 1), windproof = math.clamp(windproof, 0, 1) }
end

function SurvivalCatalog.WarmthOf(equipment)
	return SurvivalCatalog.ProtectionOf(equipment).warmth
end

return SurvivalCatalog
