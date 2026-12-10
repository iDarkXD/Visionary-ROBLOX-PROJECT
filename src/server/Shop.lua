--[[
	Shop (ModuleScript, server only)

	The store of the town: whoever talks to its trader can buy and sell (see ShopCatalog). Through
	the RemoteEvent Shop:
		to the client     "Open"                          -- Shows the store (see ShopMenu).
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

local TAG = "Shop"
local TRADER = {
	title = "Trader",
	action = "Buy and sell",
	wears = { "Hoodie", "CargoPants", "CombatBoots", "Backpack" },
	skin = Color3.fromRGB(176, 124, 92),
}

local function buy(player, number)
	local offer = ShopCatalog.STOCK[number]
	if not offer then
		return
	elseif PlayerInventory.GetMoney(player, "Virions") < offer.price then
		PlayerInventory.Notify(player, "You do not have enough Virions")
		return
	end
	local entry = { id = offer.id, amount = offer.amount }
	local fits = PlayerInventory.Give(player, entry)
	-- If only some of it did, only that is paid.
	local share = fits and 1 or entry.amount and 1 - entry.amount / offer.amount or 0
	PlayerInventory.AddMoney(player, "Virions", -math.ceil(offer.price * share), "Bought: " .. ItemCatalog.ITEMS[offer.id].name)
end

local function sell(player, container, slot, itemId)
	if type(container) ~= "string" or type(itemId) ~= "string" then
		return
	end
	local entry = PlayerInventory.TakeFrom(player, container, slot, itemId)
	if entry then
		local price = ShopCatalog.SellPrice(entry)
		local news = "Sold: " .. ItemCatalog.ITEMS[entry.id].name
		PlayerInventory.AddMoney(player, "Virions", price, news)
		PlayerInventory.Notify(player, ("%s   +%s"):format(news, Currencies.Name(price, "Virions")), true)
	end
end

function Shop.Start()
	local remote = ReplicatedStorage:WaitForChild("Shop")
	Townsfolk.Add(TAG, TRADER, function(player)
		remote:FireClient(player, "Open")
	end)
	remote.OnServerEvent:Connect(function(player, what, ...)
		if not Townsfolk.IsNear(player, TAG) then
			return
		elseif what == "Buy" then
			buy(player, ...)
		elseif what == "Sell" then
			sell(player, ...)
		end
	end)
end

return Shop
