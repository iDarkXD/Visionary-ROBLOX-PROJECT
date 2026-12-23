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

-- Gear keeps its colour, if it comes in it.
local colored = codec.fromSaved({ Bag = { { id = "CombatShirt", color = "Desert" }, { id = "CombatShirt", color = "None" }, { id = "M4A1", color = "Desert" } } })
colored = codec.fromSaved(codec.toSave(colored))
assert(colored.Bag[1].color == "Desert" and not colored.Bag[2].color and not colored.Bag[3].color)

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
dress.Fit(plated, { bulk = 0.5, tuck = 1, over = 0, bib = true, belt = 0, hip = 0 })
assert(plated.Pouch.Position.Z == -2.25 and plated.Pouch.Size == Vector3.new(1, 1, 1.5))

-- The cape of a ghillie suit goes behind the vest, and stays where it is without one.
local coat, cape = Instance.new("Model"), Instance.new("Part")
cape.CFrame = CFrame.new(0, 0, 0.65)
cape:SetAttribute("OverVest", 0.6)
cape.Parent = coat
coat:SetAttribute("Slot", "Shirt")
dress.Fit(coat, { bulk = 0.1, tuck = 1, over = 0, bib = true, belt = 0, hip = 0, back = 0 })
assert(math.abs(cape.Position.Z - 0.65) < 1e-4)
dress.Fit(coat, { bulk = 0.1, tuck = 1, over = 0, bib = true, belt = 0, hip = 0, back = 0.7 })
assert(math.abs(cape.Position.Z - 0.82) < 1e-4)

-- A pistol goes in the holster of the pants, which moves out with a loose shirt; nothing else does.
local pants, holster, shell = Instance.new("Model"), Instance.new("Model"), Instance.new("Part")
shell.CFrame = CFrame.new(1.13, -1.22, 0)
shell.Parent = holster
for key, value in pairs({ Mount = "Holster", Stows = "Thigh", Fits = "Pistol", Carry = Vector3.new(0, 0, -0.14),
	MountFrame = CFrame.fromMatrix(Vector3.new(1.13, -1.22, 0), Vector3.zAxis, Vector3.yAxis), MountLimb = "RightUpperLeg" }) do
	holster:SetAttribute(key, value)
end
holster.Parent = pants
pants:SetAttribute("Slot", "Pants")
dress.Fit(pants, { bulk = 0, tuck = 0.9, over = 0, bib = true, belt = 0.05, hip = 0.03 })
assert((shell.Position - Vector3.new(1.16, -1.22, 0)).Magnitude < 1e-4)
local stow = dress.StowIn(pants, "Thigh", "Pistol")
assert(stow.limb == "RightUpperLeg" and (stow.at.Position - Vector3.new(1.3, -1.22, 0)).Magnitude < 1e-4)
assert(stow.at.XVector.Y < -0.99 and stow.at.YVector.Z < -0.99) -- Muzzle down, sights to the front.
assert(not dress.StowIn(pants, "Thigh", "Rifle") and not dress.StowIn(pants, "Hip", "Knife"))
return "Inventory OK, gear OK, event missions checked " .. checked
