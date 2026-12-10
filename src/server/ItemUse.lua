--[[
	ItemUse (ModuleScript, server only)

	What happens when a player uses a slot of their hotbar, through the RemoteEvent UseItem:
	weapons are taken in the hand or put away, and the items with `use` in ItemCatalog are spent
	after some seconds. The server fires UseItem back, with the item's id, once it is spent.

	Attributes of the player, for the HUD:
		HeldSlot               slot of what is in the hand
		UsingSlot, UseSeconds  slot being used, and how long it takes

	Weapons do not shoot yet. What is in the hand is a Tool: a weapon system can listen to its
	Activated event and read its attribute ItemId.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local PlayerInventory = require(script.Parent.PlayerInventory)

local ItemUse = {}

local HELD_SCALE = 0.62 -- Of the models in ItemModels.
local AIM = CFrame.Angles(0, math.pi / 2, 0) -- The models point to +X, and hands to -Z.
local COOLDOWN = 0.15

local held = {} -- [player] = { slot, entry, tool }
local using = {} -- [player] = { slot }
local lastUse = {}
local useRemote

local function livingHumanoid(player)
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	return humanoid and humanoid.Health > 0 and humanoid or nil
end

local function makeTool(itemId, grip)
	local models = ReplicatedStorage:FindFirstChild("ItemModels")
	local template = models and models:FindFirstChild(itemId)
	if not template then
		return nil
	end
	local tool = Instance.new("Tool")
	tool.Name = itemId
	tool.CanBeDropped = false
	tool:SetAttribute("ItemId", itemId)
	local handle = Instance.new("Part")
	handle.Name = "Handle"
	handle.Size = Vector3.one * 0.2
	handle.Transparency = 1
	handle.CanCollide = false
	handle.CanQuery = false
	handle.Massless = true
	handle.Parent = tool

	local model = template:Clone()
	model:ScaleTo(HELD_SCALE)
	model:PivotTo(handle.CFrame * AIM * CFrame.new(-grip * HELD_SCALE))
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			part.Anchored = false
			part.CanCollide = false
			part.Massless = true
			local weld = Instance.new("WeldConstraint")
			weld.Part0, weld.Part1 = handle, part
			weld.Parent = part
		end
	end
	model.Parent = tool
	return tool
end

local function putAway(player)
	local current = held[player]
	if current then
		held[player] = nil
		current.tool:Destroy()
		player:SetAttribute("HeldSlot", nil)
	end
end

local function hold(player, slot, entry, grip)
	local tool = makeTool(entry.id, grip)
	if tool then
		held[player] = { slot = slot, entry = entry, tool = tool }
		tool.Parent = player.Character
		player:SetAttribute("HeldSlot", slot)
	end
end

local function stopUsing(player)
	using[player] = nil
	player:SetAttribute("UsingSlot", nil)
end

local function startUsing(player, slot, entry, use)
	local humanoid = livingHumanoid(player)
	if use.health and humanoid.Health >= humanoid.MaxHealth then
		PlayerInventory.Notify(player, "You are not hurt")
		return
	end
	local turn = { slot = slot }
	using[player] = turn
	player:SetAttribute("UseSeconds", use.seconds)
	player:SetAttribute("UsingSlot", slot)
	task.delay(use.seconds, function()
		if using[player] ~= turn then
			return
		end
		stopUsing(player)
		if livingHumanoid(player) == humanoid and PlayerInventory.GetHotbar(player, slot) == entry then
			humanoid.Health = math.min(humanoid.MaxHealth, humanoid.Health + (use.health or 0))
			PlayerInventory.ConsumeHotbar(player, slot)
			useRemote:FireClient(player, entry.id)
		end
	end)
end

local function onUse(player, slot)
	if type(slot) ~= "number" or InventoryLayout.HOTBAR[slot] == nil or not livingHumanoid(player)
		or os.clock() - (lastUse[player] or 0) < COOLDOWN then
		return
	end
	lastUse[player] = os.clock()

	local wasUsing, wasHeld = using[player], held[player]
	stopUsing(player)
	local entry = PlayerInventory.GetHotbar(player, slot)
	local item = entry and ItemCatalog.ITEMS[entry.id]
	if not item then
		putAway(player)
	elseif item.grip then
		putAway(player)
		if not (wasHeld and wasHeld.slot == slot) then
			hold(player, slot, entry, item.grip)
		end
	elseif item.use then
		-- Pressing it again stops.
		if not (wasUsing and wasUsing.slot == slot) then
			startUsing(player, slot, entry, item.use)
		end
	else
		PlayerInventory.Notify(player, item.name .. " cannot be used yet")
	end
end

local function watchPlayer(player)
	player.CharacterRemoving:Connect(function()
		stopUsing(player)
		putAway(player)
	end)
end

function ItemUse.Start()
	useRemote = ReplicatedStorage:WaitForChild("UseItem")
	useRemote.OnServerEvent:Connect(onUse)
	PlayerInventory.OnChanged(function(player)
		local current = held[player]
		if current and PlayerInventory.GetHotbar(player, current.slot) ~= current.entry then
			putAway(player)
		end
	end)
	Players.PlayerAdded:Connect(watchPlayer)
	for _, player in ipairs(Players:GetPlayers()) do
		watchPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		putAway(player)
		using[player], lastUse[player] = nil, nil
	end)
end

return ItemUse
