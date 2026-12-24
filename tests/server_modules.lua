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

-- A vest goes over the sides of the shirt as well. What it has on the arms stays around them.
local wide, sides, sleeve = Instance.new("Model"), Instance.new("Part"), Instance.new("Part")
sides.Size, sleeve.Size = Vector3.new(2.16, 1, 1.2), Vector3.one
sleeve.CFrame = CFrame.new(1.5, 0, 0)
sides:SetAttribute("Limb", "UpperTorso")
sleeve:SetAttribute("Limb", "RightUpperArm")
sides.Parent, sleeve.Parent = wide, wide
wide:SetAttribute("Slot", "Vest")
dress.Fit(wide, { bulk = 0.1, side = 1.134, tuck = 1, over = 0, bib = true, belt = 0, hip = 0 })
assert((sides.Size - Vector3.new(2.268, 1, 1.32)).Magnitude < 1e-4)
assert((sleeve.Size - Vector3.new(1, 1, 1.1)).Magnitude < 1e-4 and sleeve.CFrame.X == 1.5)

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

-- A pistol goes in the holster of the pants, which moves out with a loose shirt; nothing else does. A knife,
-- in a sheath that hangs from the hips though its mount is on the thigh.
local pants = Instance.new("Model")
local function newHolder(attributes, at, limb)
	local holder, shell = Instance.new("Model"), Instance.new("Part")
	shell.CFrame = CFrame.new(at.Position)
	shell:SetAttribute("Limb", limb)
	shell.Parent = holder
	for key, value in pairs(attributes) do
		holder:SetAttribute(key, value)
	end
	holder:SetAttribute("MountFrame", at)
	holder.Parent = pants
	return shell
end
local shell = newHolder({ Mount = "Holster", Stows = "RightHip", Fits = "Pistol", Carry = Vector3.new(0, 0, -0.14), Turn = 15, MountLimb = "LowerTorso" },
	CFrame.fromMatrix(Vector3.new(1.13, -0.84, 0.28), Vector3.zAxis, Vector3.yAxis))
local sheath = newHolder({ Mount = "LeftLeg", Stows = "Hip", Fits = "Knife", Carry = Vector3.new(0.54, 0.25, -0.09), Turn = -45, MountLimb = "LeftUpperLeg" },
	CFrame.fromMatrix(Vector3.new(-1.13, -1.22, 0), -Vector3.zAxis, Vector3.yAxis), "LowerTorso")
pants:SetAttribute("Slot", "Pants")
dress.Fit(pants, { bulk = 0, tuck = 0.9, over = 0, bib = true, belt = 0.05, hip = 0.03 })
assert((shell.Position - Vector3.new(1.16, -0.84, 0.28)).Magnitude < 1e-4)
assert((sheath.Position - Vector3.new(-1.16, -1.22, 0)).Magnitude < 1e-4)
local stow = dress.StowIn({ Instance.new("Model"), pants }, "RightHip", "Pistol")
assert(stow.limb == "LowerTorso" and (stow.at.Position - Vector3.new(1.3, -0.84, 0.28)).Magnitude < 1e-4)
-- Muzzle down and somewhat back, sights to the front: the grip is up and behind, at hand.
assert((stow.at.XVector - Vector3.new(0, -0.9659, 0.2588)).Magnitude < 1e-3 and (stow.at.YVector - Vector3.new(0, -0.2588, -0.9659)).Magnitude < 1e-3)
local knife = dress.StowIn({ pants }, "Hip", "Knife")
assert(knife.limb == "LowerTorso" and (knife.at.Position - Vector3.new(-1.25, -0.97, -0.54)).Magnitude < 1e-4)
assert((knife.at.XVector - Vector3.new(0, -0.7071, 0.7071)).Magnitude < 1e-3) -- With its handle to the front.
assert(not dress.StowIn({ pants }, "RightHip", "Rifle") and not dress.StowIn({ pants }, "Hip", "Machete"))

-- Without a holster or a sheath, they hang at the same height and lean the same way.
local layout = require(server.Appearance.EquipmentLayout)
for place, held in pairs({ RightHip = stow, Hip = knife }) do
	local bare = layout.Places[place]
	assert(bare.limb == held.limb and bare.at.XVector:Dot(held.at.XVector) > 0.999 and bare.at.YVector:Dot(held.at.YVector) > 0.999)
	assert(math.abs(bare.at.Position.Y - held.at.Position.Y) < 0.05 and math.abs(bare.at.Position.Z - held.at.Position.Z) < 0.05)
	assert(bare.out:Dot(held.at.Position) > 1)
end

-- Upgrades around an arm grow from the middle of it, and a harness from that of the body. A harness is
-- not seen under a vest. What is over several things moves with each.
local templates = game.ReplicatedStorage:FindFirstChild("GearUpgrades")
local hadTemplates = templates ~= nil
if not hadTemplates then
	templates = Instance.new("Folder")
	templates.Name = "GearUpgrades"
	templates.Parent = game.ReplicatedStorage
end
local function newUpgrade(name, attributes, x, limb)
	local upgrade, part = Instance.new("Model"), Instance.new("Part")
	upgrade.Name = name
	part.CFrame, part.Size = CFrame.new(x, 0, -0.1), Vector3.one
	part:SetAttribute("Limb", limb)
	part:SetAttribute("Color_Blue", Color3.new(0, 0, 1))
	part.Parent = upgrade
	for key, value in pairs(attributes) do
		upgrade:SetAttribute(key, value)
	end
	upgrade.WorldPivot = CFrame.identity
	upgrade.Parent = templates
	return upgrade
end
local made = {
	newUpgrade("TestPads", {}, 2, "RightUpperArm"),
	newUpgrade("TestHarness", { UnderVest = true, Stows = "RightHip", Fits = "Pistol", Carry = Vector3.new(-0.5, 0, 0), Turn = 90 }, 0.5),
	newUpgrade("TestHarness_TestShirt", { UnderVest = true, Stows = "RightHip", Fits = "Pistol", Carry = Vector3.new(-0.5, 0, 0), Turn = 90 }, 0.6),
}
local function newShirt(name, vest)
	local shirt, anchor = Instance.new("Model"), Instance.new("Part")
	shirt.Name, anchor.CFrame, anchor.Parent = name, CFrame.identity, shirt
	for mount, attributes in pairs({
		Elbows = { Type = "Elbows", Limb = "RightUpperArm", Room = Vector3.new(1.2, 1, 1.1) },
		Harness = { Type = "Harness", Limb = "UpperTorso", Room = Vector3.new(1.1, 1, 1.2), ShiftWith = "Elbows,Neck",
			Shift = Vector3.new(0, 0, -0.2), Shift_Neck = Vector3.new(0, 0.3, 0) },
	}) do
		local attachment = Instance.new("Attachment")
		attachment.Name = mount
		for key, value in pairs(attributes) do
			attachment:SetAttribute(key, value)
		end
		attachment.Parent = anchor
	end
	shirt:SetAttribute("Slot", "Shirt")
	dress.Upgrades(shirt, { parts = { Elbows = "TestPads", Harness = "TestHarness", Neck = "DogTags" } })
	dress.Fit(shirt, { bulk = 0, tuck = 1, over = 0, bib = true, belt = 0, hip = 0, back = 0, vest = vest })
	return shirt
end
local shirt = newShirt("Other", false)
local pad, harness = shirt.Elbows:FindFirstChildOfClass("Part"), shirt.Harness:FindFirstChildOfClass("Part")
assert((pad.Position - Vector3.new(2.1, 0, -0.11)).Magnitude < 1e-4 and (pad.Size - Vector3.new(1.2, 1, 1.1)).Magnitude < 1e-4)
assert(pad:GetAttribute("Limb") == "RightUpperArm" and harness:GetAttribute("Limb") == "UpperTorso")
assert((harness.Position - Vector3.new(0.55, 0.3, -0.32)).Magnitude < 1e-4)
assert(math.abs(newShirt("TestShirt", false).Harness:FindFirstChildOfClass("Part").Position.X - 0.66) < 1e-4) -- Its own shape.
stow = dress.StowIn({ shirt }, "RightHip", "Pistol")
assert(stow.limb == "UpperTorso" and (stow.at.Position - Vector3.new(-0.55, 0.3, -0.2)).Magnitude < 1e-4)
assert(stow.at.XVector.X > 0.99) -- Muzzle down, and leaning a quarter turn.
local covered = newShirt("Other", true)
assert(covered:FindFirstChild("Elbows") and not covered:FindFirstChild("Harness"))

-- A long weapon hangs from its sling: muzzle up behind that shoulder, and the strap across the chest, all around
-- what is worn and never through it. A pistol does not, nor any if there is no model of the sling.
local slings = require(server.Appearance.Slings)
local function newModel(sizes)
	local model = Instance.new("Model")
	for name, size in pairs(sizes) do
		local part = Instance.new("Part")
		part.Name, part.Size, part.CFrame, part.Parent = name, size, CFrame.identity, model
	end
	return model
end
local STRAP = { Strap = Vector3.new(1, 0.02, 0.18), Pad = Vector3.new(1, 0.06, 0.3), Hook = Vector3.new(0.1, 0.1, 0.1) }
if not templates:FindFirstChild("WeaponSling") then
	assert(not slings.Hang(newModel({ Body = Vector3.new(3, 0.5, 0.2) }), "M4A1", "Back1", 0.7, {}))
	local strap = newModel(STRAP)
	strap.Name, strap.Parent = "WeaponSling", templates
	table.insert(made, strap)
end
local bulky = newModel({ Chest = Vector3.new(2.1, 1.6, 1.4) })
bulky.Chest:SetAttribute("Limb", "UpperTorso")
for place, side in pairs({ Back1 = -1, Back2 = 1 }) do
	local rifle = newModel({ Body = Vector3.new(3, 0.5, 0.2) })
	assert(slings.Hang(rifle, "M4A1", place, 0.55, { bulky }))
	local muzzle = rifle.Body.CFrame.XVector
	assert(muzzle.X * side > 0.5 and muzzle.Y > 0.5)
	assert(rifle.Body.CFrame.Z > 0.8 and rifle:GetAttribute("Rear") > 0.9) -- Behind it, though it was told less.
	local front = 0
	for _, piece in ipairs(rifle.Sling:GetChildren()) do
		local at = piece.CFrame.Position
		front = math.min(front, at.Z)
		assert(math.abs(at.X) > 1.05 or math.abs(at.Y) > 0.8 or math.abs(at.Z) > 0.7)
	end
	assert(front < -0.7 and front > -0.8)
end
assert(not slings.Hang(newModel({ Body = Vector3.one }), "Glock17", "Back1", 0.55, {}))
for _, upgrade in ipairs(made) do
	upgrade:Destroy()
end
if not hadTemplates then
	templates:Destroy()
end

-- An upgrade in a colour of its own keeps it on what it is put, in the same mount, and when it comes off.
local build = require(game.ReplicatedStorage.Shared.WeaponBuild)
local banded = build.Attach("TShirt", nil, "TeamArmband", "Blue")
banded = build.Attach("TShirt", banded, "TeamArmband", "Pink") -- It does not come in it.
assert(banded.parts.BandLeft == "TeamArmband" and banded.colors.BandLeft == "Blue")
assert(banded.parts.BandRight == "TeamArmband" and not banded.colors.BandRight)
local onlyRight, removed = build.Detach("TShirt", banded, "BandLeft")
assert(#removed == 1 and removed[1].id == "TeamArmband" and removed[1].color == "Blue" and not onlyRight.colors.BandLeft)
onlyRight.colors.BandRight = "Green"
assert(build.LookKey({ id = "TShirt", build = onlyRight }) ~= build.LookKey({ id = "TShirt", build = { parts = onlyRight.parts } }))
local worn = codec.fromSaved({ Bag = { { id = "TShirt", build = onlyRight } } })
worn = codec.fromSaved(codec.toSave(worn)).Bag[1].build
assert(worn.parts.BandRight == "TeamArmband" and worn.colors.BandRight == "Green" and not worn.parts.BandLeft)
return "Inventory OK, gear OK, event missions checked " .. checked
