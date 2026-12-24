--[[
	Sheaths (ModuleScript, server only)

	The melee weapons that have a sheath of their own (see SheathData) are carried in it: knives,
	swords and tools on the left hip, folded things on the belt, and what is big on the back.
	With a heavy pack on, what is big goes strapped to its side; swords too, if the player prefers it
	(the attribute SwordOnPack of the player: see Settings). While the weapon is in the hands, its
	sheath stays there, empty. A knife goes in the sheath of the clothes instead, if they have one.

		Sheaths.Take(player, list)                             -- For Wardrobe: takes the weapon out of its
			-- list of what has to be seen, and puts there "Sheath" instead, if it has one.
		Sheaths.Mount(worn, character, player, list, rear) -> rear   -- Puts it on the body, if it is not
			-- there yet. rear: how far back what is worn goes, before and after it.

	The models are in ReplicatedStorage.MeleeSheaths. Their parts with the attribute Filled are only seen
	with the weapon in: what covers its edge, or the weapon itself, folded.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local WeaponBuild = require(Shared:WaitForChild("WeaponBuild"))
local EquipmentLayout = require(script.Parent.EquipmentLayout)
local PackMounts = require(script.Parent.PackMounts)
local SheathData = require(script.Parent.SheathData)
local PlayerInventory = require(script.Parent.Parent.PlayerInventory)
local WornModels = require(script.Parent.Parent.WornModels)

local Sheaths = {}

local NAME = "Sheath"
local FOLDER_NAME = "MeleeSheaths"
local MELEE_SLOT = table.find(InventoryLayout.HOTBAR, "Melee")
local GUN_SLOTS = { 1, 2 } -- Where a heavy gun goes on that side of the pack, left and right: see PackMounts.
local WEAPON_SCALE = 0.62 -- As HeldItem and WornModels.
local BACK, GAP = 0.55, 0.025 -- Where the back ends, and what is left behind it.

-- The packs with as many pockets can have something strapped to the side.
local HEAVY_POCKETS = 12

-- Where the anchor of the sheaths goes on the resting body, which looks to -Z, with the limb that they
-- follow. inward: to the body; along it, they are flush with that place. The arms hang down to -1.15 at
-- both sides: what is on the hip is at belt height, with the handle in front of the arm, at hand.
local SITES = {
	Hip = { limb = "LowerTorso", inward = Vector3.xAxis, at = Vector3.new(-1.04, -0.97, -0.54) },
	Belt = { limb = "LowerTorso", inward = Vector3.zAxis, at = Vector3.new(-0.62, -0.97, -0.62) },
	Back = { limb = "UpperTorso", inward = -Vector3.zAxis, at = Vector3.new(0, 0.15, BACK) },
}
local PACK_HEIGHT = 0.1
-- How much further out a belt on the pants goes than the places at the sides (X) and in front (Z).
local BELT_ROOM = Vector3.new(0.14, 0, 0.07)
local SHEATH_ROOM = 0.2 -- And the sheath for a knife that the clothes may have on the left hip.
local CLOTHES = { "Pants", "Vest", "Shirt" } -- What can have a sheath of its own.

local function frameOf(inward, up)
	return CFrame.fromMatrix(Vector3.zero, inward, up, inward:Cross(up))
end

local function templateOf(name)
	local folder = ReplicatedStorage:FindFirstChild(FOLDER_NAME)
	return folder and folder:FindFirstChild(name)
end

-- Whether it goes on the pack, if the player has one on that can take it.
local function goesOnPack(player, data, list)
	local pack = list.Backpack and ItemCatalog.ITEMS[list.Backpack.id]
	if not data.pack or not pack or (pack.pockets or 0) < HEAVY_POCKETS then
		return false
	end
	return data.body.mount == "Back" or player:GetAttribute("SwordOnPack") == true
end

-- What the sheath that the clothes have on the left hip is for: a `hold` of the weapons. nil without one.
-- It is an upgrade with the attributes Stows and Fits.
local function clothesFit(list)
	local folder = ReplicatedStorage:FindFirstChild("GearUpgrades")
	for _, kind in ipairs(folder and CLOTHES or {}) do
		local build = list[kind] and list[kind].build
		for _, name in pairs(build and build.parts or {}) do
			local upgrade = folder:FindFirstChild(name)
			if upgrade and upgrade:GetAttribute("Stows") == "Hip" then
				return upgrade:GetAttribute("Fits")
			end
		end
	end
	return nil
end

-- How much further out it goes over the hem of the shirt, if its model says so.
local function hemOf(list)
	local folder = ReplicatedStorage:FindFirstChild("WornModels")
	local shirt = folder and list.Shirt and folder:FindFirstChild(list.Shirt.id)
	return shirt and math.max(shirt:GetAttribute("Belt") or 0, shirt:GetAttribute("Hip") or 0) or 0
end

-- The place on the hip or the belt, clear of the shirt and of what the pants have there: over their
-- belt and their sheath, and on the hip if the left of the belt is taken by a pouch, maybe one of the
-- belt itself.
local function waistSite(mount, list)
	local folder = ReplicatedStorage:FindFirstChild("GearUpgrades")
	local build = list.Pants and list.Pants.build
	local parts = build and build.parts or {}
	local belt = folder and parts.Belt and folder:FindFirstChild(parts.Belt)
	local isTaken = folder and parts.PouchLeft ~= nil
	for _, part in ipairs(belt and belt:GetDescendants() or {}) do
		isTaken = isTaken or part:GetAttribute("HideWith") == "PouchLeft"
	end
	mount = mount == "Belt" and isTaken and "Hip" or mount
	local site = table.clone(SITES[mount])
	local room = hemOf(list) + (belt and site.inward:Dot(BELT_ROOM) or 0)
	if mount == "Hip" and clothesFit(list) then
		room += SHEATH_ROOM
	end
	site.at -= site.inward * room
	return site
end

function Sheaths.Take(player, list)
	local entry = PlayerInventory.GetHotbar(player, MELEE_SLOT)
	local data = entry and SheathData[entry.id]
	if not data then
		return
	end
	local isKnife = data.body.mount == "Hip" and not data.body.curved
	if isKnife and clothesFit(list) == ItemCatalog.ITEMS[entry.id].hold then
		return -- The clothes hold it.
	end
	local onPack = goesOnPack(player, data, list)
	local sheath = onPack and data.pack or data.body
	if not templateOf(sheath.model) then
		return -- Its models are not in the game yet: as the weapons without a sheath.
	end
	for name, thing in pairs(list) do
		if thing.place and thing.id == entry.id then
			list[name] = nil
		end
	end
	local isDrawn = player:GetAttribute("HeldSlot") == MELEE_SLOT
	list[NAME] = {
		id = entry.id,
		build = entry.build,
		sheath = sheath,
		onPack = onPack,
		isDrawn = isDrawn,
		look = ("%s|%s|%s"):format(sheath.model, isDrawn and "Empty" or "Full", WeaponBuild.LookKey(entry)),
	}
end

-- The side of the pack without a heavy gun, even if it is in the hands now: -1, the left one, or 1; or nil.
local function freeSide(player, anchor)
	for index, slot in ipairs(GUN_SLOTS) do
		local entry = anchor and PlayerInventory.GetHotbar(player, slot)
		if not (entry and PackMounts.IsHeavy(ItemCatalog.ITEMS[entry.id].class)) then
			return index == 1 and -1 or 1
		end
	end
	return nil
end

-- Beside the pack, halfway between the back and its end.
local function besidePack(pack, side)
	local edges, rear = pack:GetAttribute("Edges"), pack:GetAttribute("Rear")
	if not edges or not rear then
		return nil
	end
	return {
		limb = "UpperTorso",
		inward = Vector3.xAxis * -side,
		at = Vector3.new((side > 0 and edges.Y or edges.X) + side * GAP, PACK_HEIGHT, (BACK + rear) / 2),
	}
end

local function newModel(name, scale, limb)
	local model = templateOf(name):Clone()
	model:ScaleTo(model:GetScale() * scale)
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			part:SetAttribute("Limb", limb)
		end
	end
	return model
end

-- The sheath, with the weapon in it if it is not drawn, in its place on the resting body.
local function build(thing, sheath, site)
	local scale = WEAPON_SCALE * (ItemCatalog.ITEMS[thing.id].scale or 1)
	local model = Instance.new("Model")
	local own = newModel(sheath.model, scale, site.limb)
	for _, part in ipairs(own:GetDescendants()) do
		if thing.isDrawn and part:GetAttribute("Filled") then
			part:Destroy()
		end
	end
	local pieces = { own }
	if not thing.isDrawn and not sheath.folded then
		local weapon = WornModels.Stow(thing.id, "Hip", thing.build)
		if weapon then
			for _, part in ipairs(weapon:GetDescendants()) do
				if part:IsA("BasePart") then
					part:SetAttribute("Limb", site.limb)
				end
			end
			table.insert(pieces, weapon)
		end
	end

	local turn = frameOf(site.inward, Vector3.yAxis) * frameOf(sheath.inward, sheath.up):Inverse()
	local frame = CFrame.new(site.at - turn * (sheath.anchor * scale)) * turn
	for _, piece in ipairs(pieces) do
		piece:PivotTo(frame)
		piece.Parent = model
	end
	-- Flush with the body, whatever is nearest to it.
	local low, high = EquipmentLayout.VisibleBounds(model)
	local nearest = math.max(low:Dot(site.inward), high:Dot(site.inward))
	local shift = site.inward * (site.at:Dot(site.inward) - nearest)
	for _, piece in ipairs(pieces) do
		piece:PivotTo(piece:GetPivot() + shift)
	end
	return model
end

function Sheaths.Mount(worn, character, player, list, rear)
	local thing = list[NAME]
	if not thing then
		return rear
	end
	local pack = worn:FindFirstChild("Backpack")
	local side = thing.onPack and pack and freeSide(player, pack:GetAttribute("SideAnchor"))
	local site = side and besidePack(pack, side)
	local sheath = site and thing.sheath or SheathData[thing.id].body
	if not templateOf(sheath.model) then
		return rear
	end
	if not site then
		if sheath.mount == "Back" then
			site = table.clone(SITES.Back)
			site.at = Vector3.new(site.at.X, site.at.Y, rear + GAP)
		else
			site = waistSite(sheath.mount, list)
		end
	end

	local model = worn:FindFirstChild(NAME)
	if model and model:GetAttribute("MountedAt") ~= site.at then
		model:Destroy()
		model = nil
	end
	if not model then
		model = build(thing, sheath, site)
		model.Name = NAME
		model:SetAttribute("ItemId", thing.id)
		model:SetAttribute("Look", thing.look)
		model:SetAttribute("MountedAt", site.at)
		if sheath.mount == "Back" then
			model:SetAttribute("Rear", EquipmentLayout.Rear(model))
		end
		WornModels.Attach(model, character)
		model.Parent = worn
	end
	return math.max(rear, model:GetAttribute("Rear") or rear)
end

return Sheaths
