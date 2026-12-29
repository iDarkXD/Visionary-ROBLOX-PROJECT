-- Studio Play, server. Isolate cooldowns from the live population.
local server = game.ServerScriptService.Server
local module = server.NPC.Population:Clone()
local pop = require(module)
local kinds = require(server.ZombieKinds)
local abilities = require(server.NPC.Abilities)
local places = workspace.Map.Places
pop.Index(workspace.Map)
for _, name in { "City", "PowerPlant", "Airfield", "Bunker", "Junkyard", "Ruins", "RadioTower", "Quarry" } do
	local center = places[name]:GetBoundingBox()
	local profile = pop.At(center.Position)
	local target = ({ City = {20,32}, Airfield = {16,26}, Bunker = {2,4}, PowerPlant = {8,14} })[name] or {6,12}
	assert(profile.day == target[1] and profile.night == target[2], name)
end
local center = places.City:GetBoundingBox()
local urban = pop.At(center.Position)
assert(urban.day == 20 and urban.night == 32)
assert(pop.At(Vector3.new(30000, 0, 30000)).day == 6)
local origin, death = Vector3.zero, Vector3.xAxis * 400
pop.Killed(origin, death, 10)
assert(pop.Blocked(origin, 11) and pop.Blocked(death + Vector3.zAxis * 149, 129.99))
assert(not pop.Blocked(death + Vector3.zAxis * 151, 129))
assert(not pop.Blocked(origin, 130) and not pop.Blocked(death, 131))
local seen, rng = {}, Random.new(815)
for _ = 1, 500 do seen[pop.Kind(center.Position, rng)] = true end
for _, name in { "Runner", "Spitter", "Exploder", "Screamer", "HalfTurned", "Zombie" } do
	assert(seen[name] and kinds[name].health > 0, name)
end
local model = Instance.new("Model")
local body = Instance.new("Humanoid", model)
body.MaxHealth, body.Health = 100, 41
local data = { humanoid = body, kind = kinds.Juggernaut }
assert(not abilities.Rage(data))
body.Health = 40
assert(abilities.Rage(data) and not abilities.Rage(data))
assert(data.kind.damage == 55 and kinds.Juggernaut.damage == 45 and model:GetAttribute("Enraged"))
model:Destroy()
module:Destroy()
return "Population tiers, 120s exclusion, variant selection and isolated rage OK"
