-- Studio Play, server. Uses synthetic gear and independent samples.
local server = game.ServerScriptService.Server
local Catalog = require(game.ReplicatedStorage.Shared.SurvivalCatalog)
local Thermal = require(server.Thermal)
local codec = require(server.Inventory.SaveCodec)
local bare = Catalog.ProtectionOf({})
local shirt = Catalog.ProtectionOf({ { id = "Hoodie" } })
local layers = Catalog.ProtectionOf({ false, { id = "Hoodie" }, { id = "TacticalVest" }, { id = "Jeans" } })
assert(shirt.warmth == 3 and layers.warmth > shirt.warmth)
assert(layers.waterproof > shirt.waterproof and layers.waterproof < 1)
local function run(options, gear, wet)
	local env = { air = 0, rain = 0, wind = 0, activity = 0, fire = 0 }
	for key, value in pairs(options) do env[key] = value end
	local temp = 37
	wet = wet or 0
	for _ = 1, 180 do temp, wet = Thermal.Step(temp, wet, gear or bare, env, 1) end
	return temp, wet
end
local cold = run({ air = -14 })
assert(cold < Catalog.FREEZING and run({ air = -14 }, layers) > cold)
assert(run({ air = -8, wind = 45 }) < run({ air = -8 }))
assert(run({ air = -8, wind = 45, roof = true }) > run({ air = -8 }))
local heat = run({ air = 9, activity = 1 })
assert(heat > Catalog.BURNING and run({ air = 9, roof = true }) < Catalog.HOT)
local _, soaked = run({ swimming = true }, layers)
assert(soaked == 100)
local _, dry = run({ rain = 1, roof = true }, layers)
assert(dry == 0)
local _, damp = run({ rain = 0.2 }, layers)
local _, uncovered = run({ rain = 0.2 })
assert(damp > 0 and damp < uncovered)
local fire, dried = run({ air = -8, fire = 12 }, layers, 100)
assert(fire == 37 and dried == 0)
local safe, rested = Thermal.Step(33, 50, nil, { safe = true }, 1)
assert(safe > 33 and rested < 50)
local state = codec.fromSaved({ record = { survival = { Wetness = 74 } } })
assert(codec.toSave(state).record.survival.Wetness == 74)
return { cold = cold, heat = heat, rain = uncovered, protected = damp, fire = fire }
