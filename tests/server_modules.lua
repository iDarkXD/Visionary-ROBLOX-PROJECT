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

-- What gear shows with and without something in its mounts (no models of the place are needed).
local dress = require(game.ReplicatedStorage.Shared.GearDress)
local function newVest()
	local vest = Instance.new("Model")
	for name, attributes in pairs({
		Flat = { HideWith = "PlateFront" },
		Plated = { ShowWith = "PlateFront" },
		Pouch = { ShiftWith = "PlateFront", Shift = Vector3.new(0, 0, -0.5) },
	}) do
		local part = Instance.new("Part")
		part.Name = name
		part.CFrame = CFrame.new(0, 0, -1)
		part.Size = Vector3.one
		for key, value in pairs(attributes) do
			part:SetAttribute(key, value)
		end
		part.Parent = vest
	end
	vest:SetAttribute("Slot", "Vest")
	return vest
end
local empty, plated = newVest(), newVest()
dress.Upgrades(empty)
dress.Upgrades(plated, { parts = { PlateFront = "PlateSteel" } })
assert(empty:FindFirstChild("Flat") and not empty:FindFirstChild("Plated") and empty.Pouch.Position.Z == -1)
assert(plated:FindFirstChild("Plated") and not plated:FindFirstChild("Flat") and plated.Pouch.Position.Z == -1.5)
dress.Fit(plated, { bulk = 0.5, tuck = 1, over = 0, bib = true })
assert(plated.Pouch.Position.Z == -2.25 and plated.Pouch.Size == Vector3.new(1, 1, 1.5))
return "Inventory OK, gear OK, event missions checked " .. checked
