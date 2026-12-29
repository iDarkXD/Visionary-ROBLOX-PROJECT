local Guard = require(script.Parent.Guard)
--[[
	Traits (ModuleScript, server only)

	The traits of the players' characters (see TraitCatalog). They are saved with what the players carry,
	and they are in attributes of the player. Through the RemoteEvent Upgrade, from the client:
		{ [id of a trait] = points }, to put in each one. All of them, or none.
		"Reset"                       to get all of them back: it has a price.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Currencies = require(Shared:WaitForChild("Currencies"))
local TraitCatalog = require(Shared:WaitForChild("TraitCatalog"))
local Fights = require(script.Parent.Fights)
local PlayerInventory = require(script.Parent.PlayerInventory)

local Traits = {}

-- { [id] = points } of the player, or nil if it is not loaded yet.
local function dataOf(player)
	local record = PlayerInventory.GetRecord(player)
	if not record then
		return nil
	end
	local saved = type(record.traits) == "table" and record.traits or {}
	local data = {}
	for _, trait in ipairs(TraitCatalog.LIST) do
		data[trait.id] = math.clamp(math.floor(tonumber(saved[trait.id]) or 0), 0, TraitCatalog.MOST)
	end
	record.traits = data
	return data
end

local function publish(player, data)
	for id, points in pairs(data) do
		player:SetAttribute(TraitCatalog.ATTRIBUTE .. id, points)
	end
end

-- Whether a number that a client sent can be one of points.
local function arePoints(points)
	return type(points) == "number" and points % 1 == 0 and points >= 0 and points <= TraitCatalog.MOST
end

local function upgrade(player, wanted)
	local data = dataOf(player)
	if not data or type(wanted) ~= "table" then
		return
	end
	local total, news = 0, {}
	for _, trait in ipairs(TraitCatalog.LIST) do
		local points = wanted[trait.id] or 0
		if not arePoints(points) or data[trait.id] + points > TraitCatalog.MOST then
			return
		end
		total += points
		if points > 0 then
			table.insert(news, ("+%d %s"):format(points, trait.id))
		end
	end
	if total == 0 or total > TraitCatalog.PointsLeft(player) then
		return
	end
	for _, trait in ipairs(TraitCatalog.LIST) do
		data[trait.id] += wanted[trait.id] or 0
	end
	publish(player, data)
	PlayerInventory.Notify(player, table.concat(news, "   "), true)
end

local function reset(player)
	local data = dataOf(player)
	local spent = 0
	for _, points in pairs(data or {}) do
		spent += points
	end
	if spent == 0 then
		return
	elseif Fights.IsIn(player) then
		PlayerInventory.Notify(player, "You cannot reset your traits in the middle of a fight")
		return
	end
	local price = TraitCatalog.RESET_PRICE
	if not PlayerInventory.AddMoney(player, price.currency, -price.amount, "Reset your traits") then
		PlayerInventory.Notify(player, "Resetting your traits takes " .. Currencies.Name(price.amount, price.currency))
		return
	end
	for id in pairs(data) do
		data[id] = 0
	end
	publish(player, data)
	PlayerInventory.Notify(player, ("You have %d trait points back"):format(spent), true)
end

local function onPlayerAdded(player)
	PlayerInventory.WaitUntilLoaded(player)
	local data = dataOf(player)
	if data then
		publish(player, data)
	end
end

function Traits.Start()
	Guard.Connect(ReplicatedStorage:WaitForChild("Upgrade"), function(player, what)
		if what == "Reset" then
			reset(player)
		else
			upgrade(player, what)
		end
	end)
	Players.PlayerAdded:Connect(onPlayerAdded)
	for _, player in ipairs(Players:GetPlayers()) do
		task.spawn(onPlayerAdded, player)
	end
end

return Traits
