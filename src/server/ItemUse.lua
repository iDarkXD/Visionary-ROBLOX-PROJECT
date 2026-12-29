local Guard = require(script.Parent.Guard)
--[[
	ItemUse (ModuleScript, server only)

	What happens when a player uses a slot of their hotbar, through the RemoteEvent UseItem:
	weapons are taken in the hand (Combat is what they do there) or put away, and the items with
	`use` in ItemCatalog are spent after some seconds. The server fires UseItem back, with the
	item's id, once it is spent.

		ItemUse.GetHeld(player)  -> what they have in the hand, as it is in their inventory, or nil
		ItemUse.GetReady(player) -> the same, but nil if right now they cannot do anything with it
		ItemUse.OnUsed(listener)  -- listener(player, itemId, use, healed), once an item is spent
		ItemUse.AddCheck(check)   -- check(player, itemId, use) -> ok, why: before it starts being used

	Attributes of the player, for the HUD:
		HeldSlot               slot of what is in the hand
		UsingSlot, UseSeconds  slot being used, and how long it takes
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Perks = require(Shared:WaitForChild("Perks"))
local SurvivalCatalog = require(Shared:WaitForChild("SurvivalCatalog"))
local HeldItems = require(script.Parent.HeldItems)
local PlayerInventory = require(script.Parent.PlayerInventory)

local ItemUse = {}

local COOLDOWN = 0.15
local NEAR = 18 -- Studs, to those that are healed besides.

local held = {} -- [player] = { slot, entry }
local using = {} -- [player] = { slot }
local lastUse = {}
local useRemote
local listeners = {}
local checks = {}

local function livingHumanoid(player)
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	return humanoid and humanoid.Health > 0 and humanoid or nil
end

local function putAway(player)
	held[player] = nil
	HeldItems.Set(player, nil)
	player:SetAttribute("HeldSlot", nil)
end

local function hold(player, slot, entry)
	held[player] = { slot = slot, entry = entry }
	HeldItems.Set(player, entry.id, entry.build)
	player:SetAttribute("HeldSlot", slot)
end

local function stopUsing(player)
	if using[player] then
		using[player] = nil
		HeldItems.Override(player, nil)
		player:SetAttribute("UsingSlot", nil)
	end
end

local function giveHealth(humanoid, health)
	humanoid.Health = math.min(humanoid.MaxHealth, humanoid.Health + health)
end

-- What it does, once it is spent.
-- Returns how much health it gave back, to them and to others.
local function apply(player, humanoid, use)
	if not use.health then
		if use.stamina then -- Food and drink.
			giveHealth(humanoid, Perks.Of(player, "Iron Gut"))
		end
		return 0
	end
	local health = use.health * (1 + Perks.Share(player, "First Aid"))
	local healed = math.min(health, humanoid.MaxHealth - humanoid.Health)
	giveHealth(humanoid, health)
	local shared = health * Perks.Share(player, "Field Medic")
	if shared > 0 then
		local position = player.Character:GetPivot().Position
		for _, other in ipairs(Players:GetPlayers()) do
			local friend = other ~= player and livingHumanoid(other)
			if friend and (other.Character:GetPivot().Position - position).Magnitude < NEAR and friend.Health < friend.MaxHealth then
				healed += math.min(shared, friend.MaxHealth - friend.Health)
				giveHealth(friend, shared)
				PlayerInventory.Notify(other, player.DisplayName .. " has healed you", true)
			end
		end
	end
	return healed
end

local function startUsing(player, slot, entry, use)
	local humanoid = livingHumanoid(player)
	local helps = SurvivalCatalog.Helps(player, entry.id)
	if use.health and humanoid.Health >= humanoid.MaxHealth and not helps then
		PlayerInventory.Notify(player, "You are not hurt")
		return
	elseif not use.health and SurvivalCatalog.CURES[entry.id] and not helps and not use.stamina then
		PlayerInventory.Notify(player, "You do not need it")
		return
	end
	for _, check in ipairs(checks) do
		local ok, why = check(player, entry.id, use)
		if not ok then
			PlayerInventory.Notify(player, why)
			return
		end
	end
	local turn = { slot = slot }
	local seconds = use.seconds * (1 - (use.health and Perks.Share(player, "Calm Hands") or 0))
	using[player] = turn
	HeldItems.Override(player, entry.id)
	player:SetAttribute("UseSeconds", seconds)
	player:SetAttribute("UsingSlot", slot)
	task.delay(seconds, function()
		if using[player] ~= turn then
			return
		end
		stopUsing(player)
		if livingHumanoid(player) == humanoid and PlayerInventory.GetHotbar(player, slot) == entry then
			local healed = apply(player, humanoid, use)
			if not (use.health and Perks.Roll(player, "Miracle")) then
				PlayerInventory.ConsumeHotbar(player, slot)
			end
			useRemote:FireClient(player, entry.id)
			for _, listener in ipairs(listeners) do
				task.spawn(listener, player, entry.id, use, healed)
			end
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
			hold(player, slot, entry)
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

function ItemUse.OnUsed(listener)
	table.insert(listeners, listener)
end

function ItemUse.AddCheck(check)
	table.insert(checks, check)
end

function ItemUse.GetHeld(player)
	return held[player] and held[player].entry
end

-- Whether they can punch: free, alive, and with nothing in their hands.
function ItemUse.CanPunch(player)
	return livingHumanoid(player) ~= nil and not using[player] and not player.Character:GetAttribute("Prying")
		and ItemUse.GetHeld(player) == nil
end

function ItemUse.GetReady(player)
	local isFree = livingHumanoid(player) and not using[player] and not player.Character:GetAttribute("Prying")
	return isFree and ItemUse.GetHeld(player) or nil
end

function ItemUse.Start()
	useRemote = ReplicatedStorage:WaitForChild("UseItem")
	Guard.Connect(useRemote, onUse)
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
		held[player], using[player], lastUse[player] = nil, nil, nil
	end)
end

return ItemUse
