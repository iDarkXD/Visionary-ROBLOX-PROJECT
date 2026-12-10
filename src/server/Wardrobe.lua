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
local PlayerInventory = require(script.Parent.PlayerInventory)
local WornModels = require(script.Parent.WornModels)

local Wardrobe = {}

local MODEL_NAME = "Worn"
-- Where the weapons of each slot of the hotbar go. With a backpack on, beside it.
local STOWED = { "Back1", "Back2", "Thigh", "Hip" }
local STOWED_WITH_PACK = { "Pack1", "Pack2", "Thigh", "Hip" }

-- What has to be seen: { [name] = { id, place? } }.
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
	local places = list.Backpack and STOWED_WITH_PACK or STOWED
	for slot, place in ipairs(places) do
		local entry = PlayerInventory.GetHotbar(player, slot)
		if entry and slot ~= player:GetAttribute("HeldSlot") then
			list[place] = { id = entry.id, place = place }
		end
	end
	return list
end

-- Hides the accessories of the avatar that would come out through a helmet.
local function coverAccessories(character, helmet)
	local covered = helmet and WornModels.COVERS[helmet.id] or {}
	for _, accessory in ipairs(character:GetChildren()) do
		local handle = accessory:IsA("Accessory") and accessory:FindFirstChild("Handle")
		if handle then
			local hide = covered[accessory.AccessoryType.Name] == true
			if hide ~= (handle:GetAttribute("Covered") == true) then
				handle:SetAttribute("Covered", hide)
				handle.Transparency = hide and 1 or 0
			end
		end
	end
end

local function refresh(player)
	local character = player.Character
	if not character or not character:FindFirstChild("Torso") then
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
		if not thing or thing.id ~= model:GetAttribute("ItemId") then
			model:Destroy()
		end
	end
	for name, thing in pairs(list) do
		if not worn:FindFirstChild(name) then
			local model = thing.place and WornModels.Stow(thing.id, thing.place) or WornModels.Wear(thing.id)
			if model then
				model.Name = name
				model:SetAttribute("ItemId", thing.id)
				WornModels.Attach(model, character)
				model.Parent = worn
			end
		end
	end
	coverAccessories(character, list.Helmet)
end

local function watchPlayer(player)
	local function onCharacter(character)
		refresh(player)
		character.ChildAdded:Connect(function(child)
			if child:IsA("Accessory") then
				child:WaitForChild("Handle", 5)
				refresh(player)
			end
		end)
	end
	player.CharacterAdded:Connect(onCharacter)
	if player.Character then
		onCharacter(player.Character)
	end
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
