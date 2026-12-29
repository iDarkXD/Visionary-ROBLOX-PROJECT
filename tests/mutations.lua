-- Studio Play server, synthetic state only.
local tree = require(game.ReplicatedStorage.Shared.Mutations)
local catalog = require(game.ReplicatedStorage.Shared.SurvivalCatalog)
local codec = require(game.ServerScriptService.Server.Inventory.SaveCodec)
local n = 0
for i = 0, 9999 do
	if tree.Bitten(true, true, i / 10000) then n += 1 end
end
assert(n == 100 and not tree.Bitten(false, true, 0) and not tree.Bitten(true, false, 0))
local state = {stage = 1, path = "", seconds = 0}
assert(not tree.Choose(state, 1, 0) and not tree.Choose(state, 1, 4))
for stage, branch in ipairs({ 2, 3, 1, 3, 2 }) do
	assert(not tree.Advance(state, 900))
	assert(not tree.Choose(state, stage-1, 1) and not tree.Choose(state, stage+1, 1))
	assert(tree.Choose(state, stage, branch))
	assert(not tree.Choose(state, stage, 1))
	assert(not tree.Advance(state, tree.Interval - 1))
	assert(tree.Advance(state, 1) == (stage < 5))
end
assert(state.path == "23132" and state.stage == 5)
local saved = codec.toSave(codec.fromSaved({ record = {mutation = state} }))
assert(tree.Valid(saved.record.mutation) and saved.record.mutation.path == "23132")
local body = Instance.new("Folder")
body:SetAttribute("MutationStage", 5)
body:SetAttribute("MutationPath", state.path)
assert(tree.Has(body, 3, 1) and not tree.Has(body, 3, 2))
assert(catalog.Helps(body, "Antidote"))
body:Destroy()
return "100/10000 rolls, all five stages, branch locks, save codec and cure eligibility OK"
