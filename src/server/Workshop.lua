local Guard = require(script.Parent.Guard)
--[[
	Workshop (ModuleScript, server only)

	The stations of the town (see CraftCatalog): models in the workspace with the tag "Station",
	named as their station (or, if not, with its id in the attribute StationId), with an Attachment
	"Interact" where players use them. Through the RemoteEvent Workshop:
		to the client     "Open", station id                           -- Shows it (see WorkshopMenu).
		from the client   "Attach", container, slot, itemId, fromContainer, fromSlot, accessoryId
		                  "Detach", container, slot, itemId, buildSlot
		                  "Upgrade", container, slot, itemId, part
		                  "Tier", container, slot, itemId          -- To the next tier (see CraftCatalog.TierCost).
		                  "Craft", number in CraftCatalog.RECIPES
		Workshop.OnCrafted(listener)  -- listener(player, recipe), once something is made
	A weapon or a piece of gear is what the player carries or wears in that slot (see
	PlayerInventory.GetCarried); an accessory, what they carry. What comes off goes where they carry
	things or, if there is no room, to a bag at their feet.
]]

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CraftCatalog = require(Shared:WaitForChild("CraftCatalog"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local WeaponBuild = require(Shared:WaitForChild("WeaponBuild"))
local WeaponData = require(Shared:WaitForChild("Kit"):WaitForChild("WeaponData"))
local Drops = require(script.Parent.Drops)
local PlayerInventory = require(script.Parent.PlayerInventory)

local Workshop = {}

local TAG = "Station"
local REACH = 8 -- Studs, to use one.
local STAY = 18 -- Studs: farther than this, what they do there does not count.
local FEET = 3
local PROMPT_HEIGHT = 2.5 -- Over the Interact point, which is on the floor: or it is not seen, and cannot be used.

local using = {} -- [player] = { station = id, at = Vector3, model }
local craftedListeners = {}

local function stationOf(model)
	-- The kit's models have an attribute Station of their own, that is not this.
	local id = CraftCatalog.STATIONS[model.Name] and model.Name or model:GetAttribute("StationId")
	return CraftCatalog.STATIONS[id] and id or nil
end

local function interactPoint(model)
	local attachment = model:FindFirstChild("Interact", true)
	if attachment and attachment:IsA("Attachment") then
		return attachment
	end
	return nil
end

-- The station where the player is, if they are still next to it.
local function stationNear(player)
	local current = using[player]
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	if not current or not root or (root.Position - current.at).Magnitude > STAY
		or (current.model and not current.model.Parent) then -- A campfire that went out.
		return nil
	end
	return current.station
end

local function giveOrDrop(player, entries)
	if #entries == 0 or PlayerInventory.GiveAll(player, entries) then
		return
	end
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	if root then
		Drops.Place(entries, root.Position - Vector3.yAxis * FEET, { isOpen = true })
		PlayerInventory.Notify(player, "No room: what did not fit is in a bag at your feet")
	end
end

local function entriesOf(ids)
	local entries = {}
	for _, id in ipairs(ids) do
		table.insert(entries, { id = id })
	end
	return entries
end

-- What the player has in that slot, if it can be worked on at the station where they are.
local function workpiece(player, container, slot, itemId)
	if type(container) ~= "string" or type(itemId) ~= "string" then
		return nil
	end
	local station = stationNear(player)
	if not station or not CraftCatalog.Assembles(station, itemId) then
		return nil
	end
	return PlayerInventory.GetCarried(player, container, slot, itemId)
end

local function attach(player, container, slot, itemId, fromContainer, fromSlot, accessoryId)
	local entry = workpiece(player, container, slot, itemId)
	if not entry or type(fromContainer) ~= "string" or type(accessoryId) ~= "string" or fromContainer == "Equipment" then
		return
	end
	if not PlayerInventory.GetCarried(player, fromContainer, fromSlot, accessoryId) then
		return
	end
	local build, removed = WeaponBuild.Attach(itemId, WeaponBuild.Of(entry), accessoryId)
	if not build then
		PlayerInventory.Notify(player, removed)
		return
	end
	local taken = PlayerInventory.TakeFrom(player, fromContainer, fromSlot, accessoryId)
	if not taken then
		return
	end
	local amount = taken.amount or 1
	if amount > 1 then -- Only one of them goes on it.
		taken.amount = amount - 1
		giveOrDrop(player, { taken })
	end
	if not PlayerInventory.SetBuild(player, container, slot, itemId, build) then
		giveOrDrop(player, { { id = accessoryId, rarity = taken.rarity } })
		PlayerInventory.Notify(player, "It would not leave room for what you carry in it")
		return
	end
	giveOrDrop(player, entriesOf(removed))
end

local function detach(player, container, slot, itemId, buildSlot)
	local entry = workpiece(player, container, slot, itemId)
	if not entry or type(buildSlot) ~= "string" or not WeaponBuild.Of(entry).parts[buildSlot] then
		return
	end
	local build, removed = WeaponBuild.Detach(itemId, WeaponBuild.Of(entry), buildSlot)
	if not PlayerInventory.SetBuild(player, container, slot, itemId, build) then
		PlayerInventory.Notify(player, "Take out what you carry in it first")
		return
	end
	giveOrDrop(player, entriesOf(removed))
end

local function canPay(player, needs, virions)
	for _, need in ipairs(needs) do
		if PlayerInventory.Count(player, need.id) < need.amount then
			return false, "You need " .. need.amount .. " " .. ItemCatalog.ITEMS[need.id].name
		end
	end
	if (virions or 0) > PlayerInventory.GetMoney(player, "Virions") then
		return false, "You do not have enough Virions"
	end
	return true
end

local function pay(player, needs, virions, what)
	for _, need in ipairs(needs) do
		PlayerInventory.Take(player, need.id, need.amount)
	end
	if (virions or 0) > 0 then
		PlayerInventory.AddMoney(player, "Virions", -virions, what)
	end
end

local function upgrade(player, container, slot, itemId, part)
	local entry = workpiece(player, container, slot, itemId)
	local data = WeaponData[itemId]
	if not entry or not data or type(part) ~= "string" or not data.parts[part] or not WeaponBuild.PART_EFFECTS[part] then
		return
	end
	local build = WeaponBuild.Copy(WeaponBuild.Of(entry))
	local level = (build.levels[part] or 0) + 1
	local cost = CraftCatalog.UpgradeCost(itemId, level)
	if not cost then
		return
	end
	local ok, why = canPay(player, cost.needs, cost.virions)
	if not ok then
		PlayerInventory.Notify(player, why)
		return
	end
	build.levels[part] = level
	local name = ItemCatalog.ITEMS[itemId].name
	-- Paid first: what it takes may be in the same pockets. If it cannot be changed, it is given back.
	pay(player, cost.needs, cost.virions, ("Upgrade: %s %s"):format(name, part))
	if not PlayerInventory.SetBuild(player, container, slot, itemId, build) then
		local back = {}
		for _, need in ipairs(cost.needs) do
			table.insert(back, { id = need.id, amount = need.amount })
		end
		giveOrDrop(player, back)
		PlayerInventory.AddMoney(player, "Virions", cost.virions, "Refund: " .. name)
		return
	end
	PlayerInventory.Notify(player, ("%s: %s level %d"):format(name, part, level), true)
end

local function raiseTier(player, container, slot, itemId)
	if type(container) ~= "string" or type(itemId) ~= "string" or stationNear(player) ~= CraftCatalog.TierStation(itemId) then
		return
	end
	local entry = PlayerInventory.GetCarried(player, container, slot, itemId)
	local tier = entry and ItemCatalog.TierOf(entry) + 1
	local cost = tier and CraftCatalog.TierCost(itemId, tier)
	if not cost then
		return
	end
	local ok, why = canPay(player, cost.needs, cost.virions)
	if not ok then
		PlayerInventory.Notify(player, why)
		return
	end
	local name = ItemCatalog.ITEMS[itemId].name
	pay(player, cost.needs, cost.virions, ("Tier %d: %s"):format(tier, name))
	-- Paid first, as in `upgrade`; the slot may have changed with what was paid.
	if not PlayerInventory.SetTier(player, container, slot, itemId, tier) then
		local back = {}
		for _, need in ipairs(cost.needs) do
			table.insert(back, { id = need.id, amount = need.amount })
		end
		giveOrDrop(player, back)
		PlayerInventory.AddMoney(player, "Virions", cost.virions, "Refund: " .. name)
		return
	end
	PlayerInventory.Notify(player, ("%s: Tier %d"):format(name, tier), true)
end

local function craft(player, number)
	local recipe = type(number) == "number" and CraftCatalog.RECIPES[number]
	if not recipe or stationNear(player) ~= recipe.station then
		return
	end
	local ok, why = canPay(player, recipe.needs, recipe.virions)
	if not ok then
		PlayerInventory.Notify(player, why)
		return
	end
	pay(player, recipe.needs, recipe.virions, "Made: " .. ItemCatalog.ITEMS[recipe.id].name)
	giveOrDrop(player, { { id = recipe.id, amount = recipe.amount } })
	for _, listener in ipairs(craftedListeners) do
		task.spawn(listener, player, recipe)
	end
end

function Workshop.OnCrafted(listener)
	table.insert(craftedListeners, listener)
end

local ACTIONS = { Attach = attach, Detach = detach, Upgrade = upgrade, Tier = raiseTier, Craft = craft }

local function addPrompt(model, remote)
	local station = stationOf(model)
	local point = interactPoint(model)
	if not station or not point or point.Parent:FindFirstChild("Prompt") then
		return
	end
	local holder = Instance.new("Attachment")
	holder.Name = "Prompt"
	holder.Parent = point.Parent
	holder.WorldPosition = point.WorldPosition + Vector3.yAxis * PROMPT_HEIGHT
	local info = CraftCatalog.STATIONS[station]
	local prompt = Instance.new("ProximityPrompt")
	prompt.Style = Enum.ProximityPromptStyle.Custom -- Shown by HoldPrompt.
	prompt.ObjectText = info.name
	prompt.ActionText = info.action
	prompt.KeyboardKeyCode = Enum.KeyCode.F
	prompt.MaxActivationDistance = REACH
	prompt.RequiresLineOfSight = false
	prompt.Triggered:Connect(function(player)
		using[player] = { station = station, at = point.WorldPosition, model = model }
		remote:FireClient(player, "Open", station)
	end)
	prompt.Parent = holder
end

function Workshop.Start()
	local remote = ReplicatedStorage:WaitForChild("Workshop")
	for _, model in ipairs(CollectionService:GetTagged(TAG)) do
		addPrompt(model, remote)
	end
	CollectionService:GetInstanceAddedSignal(TAG):Connect(function(model)
		addPrompt(model, remote)
	end)
	Guard.Connect(remote, function(player, what, ...)
		local action = ACTIONS[what]
		if action then
			action(player, ...)
		end
	end)
	game:GetService("Players").PlayerRemoving:Connect(function(player)
		using[player] = nil
	end)
end

return Workshop
