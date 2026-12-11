--[[
	EconomyPage (ModuleScript, client only)

	The page of the InventoryMenu about the money of the player: how much they have of each of the
	Currencies, and the latest they have earned and spent. Each one is a button that opens a menu
	of its own, with what there is to know about it (see MENUS).
]]

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Currencies = require(Shared:WaitForChild("Currencies"))
local SkillCatalog = require(Shared:WaitForChild("SkillCatalog"))
local TraitCatalog = require(Shared:WaitForChild("TraitCatalog"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local EconomyPage = {}
EconomyPage.__index = EconomyPage

EconomyPage.HELP = {}

local GREEN, RED = Color3.fromRGB(150, 226, 60), Color3.fromRGB(255, 118, 98)
local TITLE_HEIGHT = 42 -- There is none on small screens.
local CARD_HEIGHT, CARD_GAP, COIN, COIN_X = 100, 12, 46, 18
local TEXT_X = COIN_X + COIN + 18 -- In the cards.
local LEFT_WIDTH, GAP = 320, 24 -- Below them.
local HEADING = 28 -- From a heading to what goes under it.
local ROW_HEIGHT, ROW_GAP = 44, 3
local COUNT_SECONDS = 0.5 -- What an amount takes to go to another one.
local MENU_HEADER, BACK = 46, Vector2.new(64, 28)
local LINE_HEIGHT, LIST_GAP = 24, 18 -- Of the lists of each menu.
-- What is in the menu of each currency: lists of things and what is said of them.
local MENUS = {
	Virions = {
		earn = {
			{ "Kill zombies", "for the bounty and their bags" },
			{ "Do missions", "for the captain, in town" },
			{ "Sell your loot", "to the trader, in town" },
		},
		spend = { { "General Store", "weapons, gear and supplies, in town" } },
	},
	HonorCoins = {
		earn = { { "Win duels", "against other players (coming soon)" } },
		spend = {
			{ "Your first class", "is free" },
			{ "Change your class", ("%d each time"):format(SkillCatalog.LEAVE_PRICE.amount) },
		},
	},
	DeathTokens = {
		earn = { { "Defeat players", "outside the safe zone (coming soon)" } },
		spend = { { "Reset your traits", ("%d each time"):format(TraitCatalog.RESET_PRICE.amount) } },
	},
}

local player = Players.LocalPlayer

local function ago(at)
	local seconds = math.max(0, workspace:GetServerTimeNow() - at)
	if seconds < 60 then
		return "Just now"
	elseif seconds < 3600 then
		return ("%d min ago"):format(seconds // 60)
	elseif seconds < 86400 then
		return ("%d h ago"):format(seconds // 3600)
	end
	return ("%d d ago"):format(seconds // 86400)
end

------------------------------------------------------------------------------- Building it

local function newText(parent, size, font, x, y, height, color)
	local line = label(parent, "", size, font)
	line.Position = UDim2.fromOffset(x, y)
	line.Size = UDim2.new(1, -x - 10, 0, height)
	line.TextColor3 = color
	line.TextTruncate = Enum.TextTruncate.AtEnd
	return line
end

-- An amount of money that runs up, or down, to what the player has now. Returns what stops it.
local function showAmount(text, id)
	local shown, counting
	local function update()
		local goal = player:GetAttribute(id) or 0
		local from, started, mine = shown or goal, os.clock(), {}
		counting = mine
		task.spawn(function()
			while counting == mine do
				local progress = math.min(1, (os.clock() - started) / COUNT_SECONDS)
				shown = math.round(from + (goal - from) * (1 - (1 - progress) ^ 3))
				text.Text = Currencies.Write(shown)
				if progress == 1 then
					break
				end
				task.wait()
			end
		end)
	end
	local connection = player:GetAttributeChangedSignal(id):Connect(update)
	update()
	return function()
		connection:Disconnect()
		counting = nil
	end
end

-- The button with how much there is of one of the currencies.
function EconomyPage:_newCard(currency, x, y, width)
	local frame = create("TextButton", self.home, {
		Name = currency.id,
		Text = "",
		AutoButtonColor = false,
		Position = UDim2.fromOffset(x, y),
		Size = UDim2.fromOffset(width, CARD_HEIGHT),
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.5,
		BorderSizePixel = 0,
	})
	create("Frame", frame, {
		Name = "Color",
		Size = UDim2.new(0, 2, 1, 0),
		BackgroundColor3 = currency.color,
		BorderSizePixel = 0,
	})
	local coin = UiKit.coin(frame, currency, COIN)
	coin.Position = UDim2.fromOffset(COIN_X, (CARD_HEIGHT - COIN) / 2)
	newText(frame, 13, Enum.Font.GothamBold, TEXT_X, 12, 18, UiKit.TEXT_DIM).Text = currency.name
	local arrow = newText(frame, 24, Enum.Font.GothamBold, 0, 0, CARD_HEIGHT, UiKit.TEXT_DIM)
	arrow.Text = "›"
	arrow.Size = UDim2.new(1, -18, 1, -4)
	arrow.TextXAlignment = Enum.TextXAlignment.Right
	local function light(isLit)
		frame.BackgroundTransparency = isLit and 0.2 or 0.5
		arrow.TextColor3 = isLit and currency.color or UiKit.TEXT_DIM
	end
	frame.MouseEnter:Connect(function()
		light(true)
	end)
	frame.MouseLeave:Connect(function()
		light(false)
	end)
	frame.Activated:Connect(function()
		light(false)
		self:_openMenu(currency)
	end)
	local amount = newText(frame, 32, Enum.Font.GothamBold, TEXT_X, 31, 36, currency.color)
	table.insert(self.stops, showAmount(amount, currency.id))
	return {
		id = currency.id,
		button = frame,
		facts = newText(frame, 11, Enum.Font.Gotham, TEXT_X, 70, 16, UiKit.TEXT_DIM),
	}
end

local function headingAt(parent, text, x, y)
	local heading = UiKit.heading(parent, text)
	heading.Position = UDim2.fromOffset(x, y)
	heading.Size = UDim2.fromOffset(LEFT_WIDTH, 20)
end

-- A list of things and what is said of each one. Returns where it ends.
local function addList(parent, title, list, y)
	headingAt(parent, title, 0, y)
	y += HEADING
	for _, thing in ipairs(list) do
		local line = newText(parent, 13, Enum.Font.Gotham, 0, y, 20, UiKit.TEXT_DIM)
		line.Size = UDim2.fromOffset(LEFT_WIDTH, 20)
		line.RichText = true
		line.Text = ('<font color="#F4F4EF"><b>%s</b></font>  %s'):format(thing[1], thing[2])
		y += LINE_HEIGHT
	end
	return y + LIST_GAP
end

-- Returns the window of a log.
local function newLog(parent, x, y, height)
	headingAt(parent, "Recent activity", x, y)
	local window = UiKit.scroller(parent, "Log")
	window.Position = UDim2.fromOffset(x, y + HEADING)
	window.Size = UDim2.new(1, -x, 0, height - y - HEADING)
	return window
end

local function newPage(parent, name)
	return create("Frame", parent, { Name = name, Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
end

-- The buttons of the currencies and, below, the latest of all of them.
function EconomyPage:_buildHome(shell)
	self.home = newPage(self.frame, "Home")
	local top = 0
	if not shell.isSmall then
		UiKit.title(self.home, "Economy")
		top = TITLE_HEIGHT
	end
	local cardWidth = (shell.size.X + CARD_GAP) / #Currencies.LIST - CARD_GAP
	for index, currency in ipairs(Currencies.LIST) do
		self.cards[index] = self:_newCard(currency, (index - 1) * (cardWidth + CARD_GAP), top, cardWidth)
	end
	self.log = newLog(self.home, 0, top + CARD_HEIGHT + 20, shell.size.Y)
end

------------------------------------------------------------------------------- The menu of each currency

function EconomyPage:_openMenu(currency)
	self:_closeMenu()
	self.home.Visible = false
	local frame = newPage(self.frame, currency.id)
	local back = UiKit.pill(frame, "‹  Back", BACK.X, BACK.Y)
	back.Position = UDim2.fromOffset(1, 3)
	back.Activated:Connect(function()
		self:_closeMenu()
	end)
	local title = UiKit.title(frame, currency.name)
	title.Position = UDim2.fromOffset(BACK.X + 18, 0)

	local amount = label(frame, "", 26, Enum.Font.GothamBold)
	amount.AnchorPoint = Vector2.new(1, 0)
	amount.Position = UDim2.fromScale(1, 0)
	amount.Size = UDim2.fromOffset(0, 32)
	amount.AutomaticSize = Enum.AutomaticSize.X
	amount.TextColor3 = currency.color
	local coin = UiKit.coin(amount, currency, 28)
	coin.Position = UDim2.fromOffset(-38, 2)

	local info = MENUS[currency.id]
	local y = addList(frame, "How to earn them", info.earn, MENU_HEADER)
	addList(frame, "What they are for", info.spend, y)
	self.menu = {
		frame = frame,
		currency = currency,
		back = back,
		log = newLog(frame, LEFT_WIDTH + GAP, MENU_HEADER, self.height),
		stop = showAmount(amount, currency.id),
	}
	self:_showLogs()
	if Inputs.IsGamepad() then
		GuiService.SelectedObject = back
	end
end

function EconomyPage:_closeMenu()
	local menu = self.menu
	if not menu then
		return
	end
	self.menu = nil
	menu.stop()
	menu.frame:Destroy()
	self.home.Visible = true
	if Inputs.IsGamepad() then
		for _, card in ipairs(self.cards) do
			if card.id == menu.currency.id then
				GuiService.SelectedObject = card.button
			end
		end
	end
end

------------------------------------------------------------------------------- Keeping it up to date

local function showLog(window, log)
	window:ClearAllChildren()
	for index, line in ipairs(log) do
		local isGain = line.amount > 0
		local row = create("Frame", window, {
			Position = UDim2.fromOffset(0, (index - 1) * (ROW_HEIGHT + ROW_GAP)),
			Size = UDim2.new(1, -8, 0, ROW_HEIGHT),
			BackgroundColor3 = UiKit.DARK,
			BackgroundTransparency = 0.5,
			BorderSizePixel = 0,
		})
		newText(row, 13, Enum.Font.GothamBold, 14, 7, 16, UiKit.TEXT).Text = line.what
		newText(row, 10, Enum.Font.Gotham, 14, 24, 13, UiKit.TEXT_DIM).Text = ago(line.at)
		local amount = newText(row, 14, Enum.Font.GothamBold, 0, 0, ROW_HEIGHT, isGain and GREEN or RED)
		amount.Size = UDim2.new(1, -14, 1, 0)
		amount.TextXAlignment = Enum.TextXAlignment.Right
		amount.Text = (isGain and "+" or "−") .. Currencies.Name(math.abs(line.amount), line.currency)
	end
	window.CanvasSize = UDim2.fromOffset(0, #log * (ROW_HEIGHT + ROW_GAP))
	if #log == 0 then
		local none = label(window, "Nothing yet", 12, Enum.Font.Gotham)
		none.Size = UDim2.new(1, 0, 0, 20)
		none.TextColor3 = UiKit.TEXT_DIM
		none.TextTransparency = 0.4
	end
end

-- The one of what is in sight: all of it, or that of the menu that is open.
function EconomyPage:_showLogs()
	local log, menu = self.wallet and self.wallet.log or {}, self.menu
	showLog(self.log, log)
	if menu then
		local own = {}
		for _, line in ipairs(log) do
			if line.currency == menu.currency.id then
				table.insert(own, line)
			end
		end
		showLog(menu.log, own)
	end
end

-------------------------------------------------------------------------------

function EconomyPage.New(shell)
	local self = setmetatable({
		frame = newPage(shell.canvas, "Economy"),
		height = shell.size.Y,
		cards = {},
		stops = {}, -- What stops their amounts.
	}, EconomyPage)
	self:_buildHome(shell)
	return self
end

function EconomyPage:Destroy()
	self:_closeMenu()
	for _, stop in ipairs(self.stops) do
		stop()
	end
	self.frame:Destroy()
end

-- Only when it comes into sight, for the times to be right, or if there is something new.
function EconomyPage:Refresh(state)
	local wallet, isVisible = state.wallet, self.frame.Visible
	if not wallet or (wallet == self.wallet and isVisible == self.wasVisible) then
		return
	end
	self.wallet, self.wasVisible = wallet, isVisible
	for _, card in ipairs(self.cards) do
		card.facts.Text = ("Earned %s  ·  Spent %s")
			:format(Currencies.Write(wallet.earned[card.id]), Currencies.Write(wallet.spent[card.id]))
	end
	self:_showLogs()
end

function EconomyPage:GetFirst()
	return self.menu and self.menu.back or self.cards[1].button
end

return EconomyPage
