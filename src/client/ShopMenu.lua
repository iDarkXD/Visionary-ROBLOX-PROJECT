--[[
	ShopMenu (ModuleScript, client only)

	The stores of the town: what one sells and, in another tab, what the player carries, to sell it.
	It only asks the server (see Shop).

		                Mouse            Gamepad   Touch
		See the price   click            A         tap
		Buy or sell     right click      X         the button

		ShopMenu.Init(mayOpen)  -- mayOpen() says whether the player is in the world.
]]

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Currencies = require(Shared:WaitForChild("Currencies"))
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local ShopCatalog = require(Shared:WaitForChild("ShopCatalog"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local ItemCard = require(script.Parent:WaitForChild("ItemCard"))
local ItemSlot = require(script.Parent:WaitForChild("ItemSlot"))
local Screen = require(script.Parent:WaitForChild("Screen"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local label = UiKit.label

local ShopMenu = {}

local SIZE = Vector2.new(960, 410) -- Low, so that it is big on phones.
local TOP = Screen.HEADER + 42 -- Of the slots, below the tabs.
local COLUMNS, SLOT, PITCH_X, PITCH_Y = 8, 64, 70, 88
local EDGE = 3 -- Room around the slots, or their borders would be cut.
local CARD_X = COLUMNS * PITCH_X + 30
local HELP = "Select something to see what it is."
local NOTHING = "You have nothing to sell. What you wear does not count."
-- What can be sold is what the player carries, but not what they wear.
local CARRIED = { "Hotbar", table.unpack(InventoryLayout.STORAGE) }

local PRICE = ('%%s <font color="#%s">%s</font>')
	:format(Currencies.BY_ID.Virions.color:ToHex(), Currencies.BY_ID.Virions.letter)

local player = Players.LocalPlayer
local remote
-- While it is open: { store, screen, window, mode ("Buy" or "Sell"), goods, slots, selected (the key of
-- one of the goods), card, hint, lightTabs }.
local view

------------------------------------------------------------------------------- What there is

-- A list of { key, entry, price, ask (what to tell the server to buy it or sell it) }.
local function listGoods()
	local goods = {}
	if view.mode == "Buy" then
		for number, offer in ipairs(ShopCatalog.STOCK) do
			if offer.store == view.store then
				table.insert(goods, {
					key = number,
					entry = { id = offer.id, amount = offer.amount },
					price = ShopCatalog.BuyPrice(offer, player),
					ask = { "Buy", number },
				})
			end
		end
		return goods
	end
	local state = InventoryClient.Get()
	for _, container in ipairs(CARRIED) do
		for slot, entry in ipairs(state and state[container] or {}) do
			if entry then
				table.insert(goods, {
					key = container .. slot .. entry.id,
					entry = entry,
					price = ShopCatalog.SellPrice(entry, player),
					ask = { "Sell", container, slot, entry.id },
				})
			end
		end
	end
	return goods
end

local function canAfford(price)
	return (player:GetAttribute("Virions") or 0) >= price
end

local function trade(good)
	remote:FireServer(table.unpack(good.ask))
end

------------------------------------------------------------------------------- What is shown

local function select(good)
	view.selected = good and good.key
	for index, slot in ipairs(view.slots) do
		slot:SetSelected(good ~= nil and view.goods[index] == good)
	end
	view.card.frame.Visible = good ~= nil
	view.hint.Visible = good == nil
	view.hint.Text = #view.goods > 0 and HELP or NOTHING
	if good then
		view.card:Show(good.entry, ("%s  ·  %s"):format(view.mode, Currencies.Name(good.price, "Virions")))
	end
end

local function newSlot(index)
	local slot = ItemSlot.New(view.window)
	slot.frame.Position = UDim2.fromOffset(EDGE + (index - 1) % COLUMNS * PITCH_X, EDGE + (index - 1) // COLUMNS * PITCH_Y)
	slot.frame.Size = UDim2.fromOffset(SLOT, SLOT)
	slot.price = label(slot.frame, "", 12, Enum.Font.GothamBold)
	slot.price.Position = UDim2.new(0, 0, 1, 2)
	slot.price.Size = UDim2.new(1, 0, 0, 16)
	slot.price.TextXAlignment = Enum.TextXAlignment.Center
	slot.price.RichText = true
	local function choose()
		select(view.goods[index])
	end
	slot.frame.Activated:Connect(choose)
	slot.frame.SelectionGained:Connect(choose)
	slot.frame.MouseButton2Click:Connect(function()
		if view.goods[index] then
			trade(view.goods[index])
		end
	end)
	return slot
end

local function refresh()
	view.goods = listGoods()
	local chosen
	for index = 1, math.max(#view.goods, #view.slots) do
		view.slots[index] = view.slots[index] or newSlot(index)
		local slot, good = view.slots[index], view.goods[index]
		slot.frame.Visible = good ~= nil
		slot:SetEntry(good and good.entry or nil)
		if good then
			slot.price.Text = PRICE:format(Currencies.Write(good.price))
			slot.price.TextColor3 = view.mode == "Buy" and not canAfford(good.price) and UiKit.WARNING or UiKit.TEXT
			if good.key == view.selected then
				chosen = good
			end
		end
	end
	view.window.CanvasSize = UDim2.fromOffset(0, math.ceil(#view.goods / COLUMNS) * PITCH_Y + EDGE)
	select(chosen)
	view.screen:SelectForGamepad(#view.goods > 0 and view.slots[1].frame or view.tab)
end

local function setMode(mode)
	view.mode, view.selected = mode, nil
	view.window.CanvasPosition = Vector2.zero
	for name, light in pairs(view.lightTabs) do
		light(name == mode)
	end
	refresh()
end

local function addTabs(canvas)
	for index, mode in ipairs({ "Buy", "Sell" }) do
		local tab, light = Screen.Tab(canvas, mode)
		tab.Position = UDim2.fromOffset((index - 1) * 96, Screen.HEADER)
		tab.Size = UDim2.fromOffset(90, 30)
		tab.Activated:Connect(function()
			setMode(mode)
		end)
		view.lightTabs[mode] = light
		view.tab = view.tab or tab
	end
end

local function addCard(canvas)
	view.card = ItemCard.New(canvas, function()
		for _, good in ipairs(view.goods) do
			if good.key == view.selected then
				trade(good)
				return
			end
		end
	end)
	view.card.frame.Position = UDim2.fromOffset(CARD_X, TOP)
	view.card.frame.Size = UDim2.fromOffset(SIZE.X - CARD_X, ItemCard.FULL_HEIGHT)
	view.hint = label(canvas, "", 13, Enum.Font.Gotham)
	view.hint.Position = UDim2.fromOffset(CARD_X, TOP)
	view.hint.Size = UDim2.fromOffset(SIZE.X - CARD_X, 60)
	view.hint.TextWrapped = true
	view.hint.TextYAlignment = Enum.TextYAlignment.Top
	view.hint.TextColor3 = UiKit.TEXT_DIM
end

local function open(store)
	local screen = Screen.Open({
		name = "Shop",
		icon = "Coin",
		title = ShopCatalog.STORES[store],
		size = SIZE,
		onClose = function()
			view = nil
		end,
	})
	view = { store = store, screen = screen, slots = {}, goods = {}, lightTabs = {} }
	addTabs(screen.canvas)
	view.window = UiKit.scroller(screen.canvas, "Goods")
	view.window.Position = UDim2.fromOffset(-EDGE, TOP - EDGE)
	view.window.Size = UDim2.fromOffset(COLUMNS * PITCH_X + 2 * EDGE + 4, SIZE.Y - TOP + EDGE)
	addCard(screen.canvas)
	setMode("Buy")
end

function ShopMenu.Init(mayOpen)
	remote = ReplicatedStorage:WaitForChild("Shop")
	remote.OnClientEvent:Connect(function(what, store)
		if what == "Open" and not view and mayOpen() then
			open(store)
		end
	end)
	InventoryClient.Listen(function(_, message, _, isGood)
		if view then
			refresh()
			if message then
				view.screen:SetMessage(message, isGood)
			end
		end
	end)
	player:GetAttributeChangedSignal("Virions"):Connect(function()
		if view then
			refresh()
		end
	end)
	Inputs.OnPressed("QuickMove", function()
		for index, slot in ipairs(view and view.slots or {}) do
			if slot.frame == GuiService.SelectedObject and view.goods[index] then
				trade(view.goods[index])
				return
			end
		end
	end)
end

return ShopMenu
