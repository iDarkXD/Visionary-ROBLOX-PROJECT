-- Run in the Studio server command bar during Play. Only synthetic records are used.
local server = game.ServerScriptService.Server
local codec = require(server.Inventory.SaveCodec)
local slots = require(server.Inventory.Slots)
local transfers = require(server.Inventory.Transfers)
local progress = require(server.Progression.MissionProgress)
local catalog = require(game.ReplicatedStorage.Shared.MissionCatalog)

local state = codec.fromSaved({
	cash = 73,
	wallet = { earned = 10 },
	Bag = { { id = "Hoodie" }, { id = "RemovedItem" } },
	Equipment = { false, false, false, { id = "Jeans" }, false, false, false, false, false },
})
assert(state.money.Virions == 73 and state.wallet.earned.Virions == 10)
assert(state.Stash[1].id == "Jeans" and not state.Bag[2])
assert(not slots.readSpot(state, "Stash", 1))
assert(not slots.readSpot(state, "Bag", 0) and not slots.readSpot(state, "Bag", 1.5))
local first, second = slots.readSpot(state, "Bag", 1), slots.readSpot(state, "Bag", 2)
assert(not transfers.move(state, first, first))
assert(transfers.move(state, first, second) and state.Bag[2].id == "Hoodie")
assert(transfers.sort(state))
local copy = codec.fromSaved(codec.toSave(state))
assert(copy.Bag[1].id == "Hoodie" and copy.Stash[1].id == "Jeans" and copy.money.Virions == 73)

local missions = progress.read({ missions = { obsolete = 2 } })
assert(next(missions) == nil)
local checked = 0
for id, mission in pairs(catalog.BY_ID) do
	if mission.event then
		missions[id] = mission.goal - 1
		local count = 0
		local function completed(done)
			assert(done == mission)
			count += 1
		end
		assert(progress.advance(missions, mission.event, completed))
		assert(not progress.advance(missions, mission.event, completed))
		assert(count == 1 and missions[id] == mission.goal)
		checked += 1
	end
end
assert(checked > 0)
return "Inventory OK, event missions checked " .. checked
