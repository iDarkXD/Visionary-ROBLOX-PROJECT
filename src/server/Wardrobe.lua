--[[
	Wardrobe (ModuleScript, server only)

	Shows on the body of each player what they wear and the weapons they carry without having them
	in the hands (those are HeldItems). What each thing looks like is in WornModels.

	It all goes in a model of the character, "Worn", with a model for each thing. The parts have
	the attribute "Limb": the one they go with.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GearDress = require(Shared:WaitForChild("GearDress"))
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local WeaponBuild = require(Shared:WaitForChild("WeaponBuild"))
local PlayerInventory = require(script.Parent.PlayerInventory)
local WornModels = require(script.Parent.WornModels)

local Wardrobe = {}

local MODEL_NAME = "Worn"
-- What is seen where nothing is worn: the body under it is bare. Only a look, not items.
local DEFAULTS = { Shirt = "MinimalTee", Pants = "MinimalTrousers", Boots = "Sneakers" }
-- Where the weapons of each slot of the hotbar go. With a backpack on, across its back.
local STOWED = { "Back1", "Back2", "RightHip", "Hip" }
local STOWED_WITH_PACK = { "Pack1", "Pack2", "RightHip", "Hip" }
-- What may have a holster or a sheath on it for those of the last two. The first that has one, holds it.
local HOLDERS = { "Pants", "Vest", "Shirt" }
-- What the sling of a long weapon goes over, and the weapon that is under it.
local UNDER_SLINGS = { "Pants", "Vest", "Shirt", "Backpack" }

-- What that place needs to know of: the names of what is worn there, and for the second weapon, the first.
local function underOf(place, places)
	if place ~= places[1] and place ~= places[2] then
		return HOLDERS
	end
	local under = table.clone(UNDER_SLINGS)
	if place == places[2] then
		table.insert(under, places[1])
	end
	return under
end

-- What has to be seen: { [name] = { id, place?, build?, color?, fit?, withVest?, look } }.
local function listOf(player)
	local list = {}
	local equipment = PlayerInventory.GetEquipment(player)
	if not equipment then
		return list
	end
	for slot, kind in ipairs(InventoryLayout.EQUIPMENT) do
		local entry = equipment[slot]
		if entry then
			list[kind] = { id = entry.id, build = entry.build, color = entry.color, look = WeaponBuild.LookKey(entry) }
		end
	end
	for kind, itemId in pairs(DEFAULTS) do
		list[kind] = list[kind] or { id = itemId, look = "Default" }
	end
	-- The vest goes over the shirt, and the pants under it or over it: they change with each other
	-- (see GearDress).
	local fit = GearDress.FitOf({ list.Shirt.id, list.Pants.id, list.Vest and list.Vest.id })
	local room = ("|%g|%g|%g|%s|%g|%g|%g|%s"):format(fit.bulk, fit.tuck, fit.over, tostring(fit.bib), fit.belt,
		fit.hip, fit.back, tostring(fit.vest))
	for _, kind in ipairs({ "Shirt", "Vest", "Pants" }) do
		local thing = list[kind]
		if thing then
			thing.fit = fit
			thing.look = (thing.look or "") .. room
		end
	end
	if list.Backpack and list.Vest then
		list.Backpack.withVest = true -- Its straps and how far back it goes change (see WornModels).
		list.Backpack.look ..= "|Vest"
	end
	local places = list.Backpack and STOWED_WITH_PACK or STOWED
	for slot, place in ipairs(places) do
		local entry = PlayerInventory.GetHotbar(player, slot)
		if entry and slot ~= player:GetAttribute("HeldSlot") then
			list[place] = { id = entry.id, place = place, build = entry.build, look = WeaponBuild.LookKey(entry) }
			for _, kind in ipairs(underOf(place, places)) do
				local thing = list[kind]
				list[place].look ..= "|" .. (thing and thing.id .. thing.look or "")
			end
		end
	end
	return list
end

local function refresh(player)
	local character = player.Character
	if not character or not character:FindFirstChild("UpperTorso") then
		return
	end
	local list = listOf(player)
	local worn = character:FindFirstChild(MODEL_NAME)
	if not worn then
		worn = Instance.new("Model")
		worn.Name = MODEL_NAME
		worn.Parent = character
	end

	for _, model in ipairs(worn:GetChildren()) do
		local thing = list[model.Name]
		if not thing or thing.id ~= model:GetAttribute("ItemId") or (thing.look or "") ~= (model:GetAttribute("Look") or "") then
			model:Destroy()
		end
	end
	local slots = list.Backpack and STOWED_WITH_PACK or STOWED
	local function under(place)
		local models = {}
		for _, kind in ipairs(underOf(place, slots)) do
			local model = worn:FindFirstChild(kind)
			if model then
				table.insert(models, model)
			end
		end
		return models
	end
	local function mount(name, rear, anchor)
		local thing = list[name]
		if not thing then return rear end
		local model = worn:FindFirstChild(name)
		local changedAnchor = model and thing.place and model:GetAttribute("MountAnchor") ~= anchor
		if model and rear and (model:GetAttribute("MountedAt") ~= rear or changedAnchor) then
			model:Destroy()
			model = nil
		end
		if not model then
			if thing.place then
				model = WornModels.Stow(thing.id, thing.place, thing.build, rear, anchor, under(thing.place))
				if model then model:SetAttribute("MountAnchor", anchor) end
			else
				model = WornModels.Wear(thing.id, thing.withVest, thing.build, thing.fit, rear, thing.color)
			end
			if not model then return rear end
			model.Name = name
			model:SetAttribute("ItemId", thing.id)
			model:SetAttribute("Look", thing.look)
			if rear then
				model:SetAttribute("MountedAt", rear)
				if not thing.place then
					model:SetAttribute("Rear", WornModels.Rear(model))
				end
			end
			WornModels.Attach(model, character)
			model.Parent = worn
		end
		if rear then return math.max(rear, model:GetAttribute("Rear") or rear) end
	end

	-- Cache depths in rest space before welding. Removing the inner layer
	-- moves the remaining model back against the torso, even in mid-animation.
	local rear = math.max(mount("Vest", 0.55), list.Shirt.fit.cape) -- The straw of a ghillie suit goes over the vest.
	rear = mount("Backpack", rear)
	local pack = worn:FindFirstChild("Backpack")
	local anchor = pack and pack:GetAttribute("SideAnchor")
	mount("Pants") -- These, before what goes in their holsters or hangs over them.
	mount("Shirt")
	rear = mount(slots[1], rear, anchor)
	mount(slots[2], rear, anchor)
	for name, thing in pairs(list) do
		if name ~= "Vest" and name ~= "Backpack" and name ~= slots[1] and name ~= slots[2] then
			mount(name)
		end
	end
end

local function watchPlayer(player)
	player.CharacterAdded:Connect(function()
		refresh(player)
	end)
	refresh(player)
	player:GetAttributeChangedSignal("HeldSlot"):Connect(function()
		refresh(player)
	end)
end

function Wardrobe.Start()
	PlayerInventory.OnChanged(refresh)
	Players.PlayerAdded:Connect(watchPlayer)
	for _, player in ipairs(Players:GetPlayers()) do
		watchPlayer(player)
	end
end

return Wardrobe
