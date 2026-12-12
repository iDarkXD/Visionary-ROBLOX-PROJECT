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
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local WeaponBuild = require(Shared:WaitForChild("WeaponBuild"))
local PlayerInventory = require(script.Parent.PlayerInventory)
local WornModels = require(script.Parent.WornModels)

local Wardrobe = {}

local MODEL_NAME = "Worn"
-- What is seen where nothing is worn: the body under it is bare. Only a look, not items.
local DEFAULTS = { Shirt = "MinimalTee", Pants = "MinimalTrousers", Boots = "Sneakers" }
-- Where the weapons of each slot of the hotbar go. With a backpack on, beside it.
local STOWED = { "Back1", "Back2", "Thigh", "Hip" }
local STOWED_WITH_PACK = { "Pack1", "Pack2", "Thigh", "Hip" }

-- What has to be seen: { [name] = { id, place?, build?, look } }.
local function listOf(player)
	local list = {}
	local equipment = PlayerInventory.GetEquipment(player)
	if not equipment then
		return list
	end
	for slot, kind in ipairs(InventoryLayout.EQUIPMENT) do
		if equipment[slot] then
			list[kind] = { id = equipment[slot].id }
		end
	end
	for kind, itemId in pairs(DEFAULTS) do
		list[kind] = list[kind] or { id = itemId, look = "Default" }
	end
	if list.Backpack and list.Vest then
		list.Backpack.look = "Vest" -- Its straps and how far back it goes change (see WornModels).
	end
	local places = list.Backpack and STOWED_WITH_PACK or STOWED
	for slot, place in ipairs(places) do
		local entry = PlayerInventory.GetHotbar(player, slot)
		if entry and slot ~= player:GetAttribute("HeldSlot") then
			list[place] = { id = entry.id, place = place, build = entry.build, look = WeaponBuild.LookKey(entry) }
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
	for name, thing in pairs(list) do
		if not worn:FindFirstChild(name) then
			local model = thing.place and WornModels.Stow(thing.id, thing.place, thing.build)
				or WornModels.Wear(thing.id, thing.look == "Vest")
			if model then
				model.Name = name
				model:SetAttribute("ItemId", thing.id)
				model:SetAttribute("Look", thing.look)
				WornModels.Attach(model, character)
				model.Parent = worn
			end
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
