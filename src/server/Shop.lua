local Guard = require(script.Parent.Guard)
--[[
	Shop (ModuleScript, server only)

	The stores of the town: whoever talks to those who run them can buy what they have, and sell
	anything (see ShopCatalog). The doctor heals them, too. Through the RemoteEvent Shop:
		to the client     "Open", store                   -- Shows it (see ShopMenu).
		from the client   "Buy", number in the stock
		                  "Sell", container, slot, itemId  -- What they carry there, all of it.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Currencies = require(Shared:WaitForChild("Currencies"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local ShopCatalog = require(Shared:WaitForChild("ShopCatalog"))
local PlayerInventory = require(script.Parent.PlayerInventory)
local Townsfolk = require(script.Parent.Townsfolk)

local Shop = {}

-- Who runs each store: a tag of Townsfolk, and a name of ShopCatalog.STORES.
local PEOPLE = {
	Shop = {
		title = "Trader",
		action = "Buy and sell",
		wears = { "Hoodie", "CargoPants", "CombatBoots", "Backpack" },
		skin = Color3.fromRGB(176, 124, 92),
	},
	Armory = {
		title = "Gunsmith",
		action = "See the weapons",
		wears = { "FieldShirt", "TacticalVest", "CamoPants", "CombatBoots", "TacticalGloves" },
		skin = Color3.fromRGB(112, 78, 58),
	},
	Clinic = {
		title = "Doctor",
		action = "Get treated",
		wears = { "FieldShirt", "Jeans", "TacticalGloves" },
		skin = Color3.fromRGB(226, 178, 144),
	},
	Canteen = {
		title = "Cook",
		action = "Buy food",
		wears = { "Hoodie", "Jeans", "CombatBoots" },
		skin = Color3.fromRGB(196, 146, 110),
	},
}

local function isNearAny(player)
	for tag in pairs(PEOPLE) do
		if Townsfolk.IsNear(player, tag) then
			return true
		end
	end
	return false
end

-- TODO: decision pending (whether it costs something). For now it is free.
local function heal(player)
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	if humanoid and humanoid.Health > 0 and humanoid.Health < humanoid.MaxHealth then
		humanoid.Health = humanoid.MaxHealth
		PlayerInventory.Notify(player, "The doctor has patched you up", true)
	end
end

local function buy(player, number)
	local offer = ShopCatalog.STOCK[number]
	if not offer or not Townsfolk.IsNear(player, offer.store) then
		return
	end
	local price = ShopCatalog.BuyPrice(offer, player)
	if PlayerInventory.GetMoney(player, "Virions") < price then
		PlayerInventory.Notify(player, "You do not have enough Virions")
		return
	end
	local entry = { id = offer.id, amount = offer.amount }
	local fits = PlayerInventory.Give(player, entry)
	-- If only some of it did, only that is paid.
	local share = fits and 1 or entry.amount and 1 - entry.amount / offer.amount or 0
	PlayerInventory.AddMoney(player, "Virions", -math.ceil(price * share), "Bought: " .. ItemCatalog.ITEMS[offer.id].name)
end

local function sell(player, container, slot, itemId)
	if type(container) ~= "string" or type(itemId) ~= "string" then
		return
	end
	local entry = PlayerInventory.TakeFrom(player, container, slot, itemId)
	if entry then
		local price = ShopCatalog.SellPrice(entry, player)
		local news = "Sold: " .. ItemCatalog.ITEMS[entry.id].name
		PlayerInventory.AddMoney(player, "Virions", price, news)
		PlayerInventory.Notify(player, ("%s   +%s"):format(news, Currencies.Name(price, "Virions")), true)
	end
end

function Shop.Start()
	local remote = ReplicatedStorage:WaitForChild("Shop")
	for tag, person in pairs(PEOPLE) do
		Townsfolk.Add(tag, person, function(player)
			if tag == "Clinic" then
				heal(player)
			end
			remote:FireClient(player, "Open", tag)
		end)
	end
	Guard.Connect(remote, function(player, what, ...)
		if not isNearAny(player) then
			return
		elseif what == "Buy" then
			buy(player, ...)
		elseif what == "Sell" then
			sell(player, ...)
		end
	end)
end

return Shop
