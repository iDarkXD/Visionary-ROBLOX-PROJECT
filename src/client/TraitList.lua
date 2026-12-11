--[[
	TraitList (ModuleScript, client only)

	The traits of the player's character (see TraitCatalog), and the buttons to make them better. The points
	are put here and there first, and they are only spent when the player confirms it. They can get them
	all back too, for a price.

		local list = TraitList.New(parent, size)  -- size: Vector2. Its header, HEADER pixels high, is empty
			-- on the left.
		list.frame
		list:Update()
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Currencies = require(Shared:WaitForChild("Currencies"))
local TraitCatalog = require(Shared:WaitForChild("TraitCatalog"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local TraitList = {}
TraitList.__index = TraitList

TraitList.HEADER = 44

local COLUMNS, GAP = 2, 8
local MOST_HEIGHT = 92 -- Of each one.
local BUTTON, PILL = Vector2.new(30, 30), Vector2.new(84, 30)
local EDGE = 12
local COIN, PRICE_WIDTH = 20, 48 -- Of the price of getting the points back.
local RESET, SURE = "Reset", "Press again"
local SURE_SECONDS = 3

local player = Players.LocalPlayer

local function writePoints(points)
	return points == 1 and "1 point left" or ("%d points left"):format(points)
end

------------------------------------------------------------------------------- Building it

function TraitList:_newText(parent, size, font, color, isRight)
	local text = label(parent, "", size, font)
	text.TextColor3 = color
	text.TextXAlignment = isRight and Enum.TextXAlignment.Right or Enum.TextXAlignment.Left
	return text
end

function TraitList:_buildHeader()
	local confirm = UiKit.pill(self.frame, "Confirm", PILL.X, PILL.Y)
	confirm.Position = UDim2.new(1, -PILL.X - 1, 0, 0)
	confirm.BackgroundColor3, confirm.BackgroundTransparency = UiKit.TEXT, 0.05
	confirm.TextColor3 = UiKit.DARK
	confirm.Activated:Connect(function()
		self.remote:FireServer(self.added)
		self.added = {}
		self:Update()
	end)
	local undo = UiKit.pill(self.frame, "Undo", PILL.X, PILL.Y)
	undo.Position = UDim2.new(1, -2 * PILL.X - 9, 0, 0)
	undo.Activated:Connect(function()
		self.added = {}
		self:Update()
	end)
	local points = self:_newText(self.frame, 14, Enum.Font.GothamBold, UiKit.GOLD, true)
	self:_buildReset()
	self.confirm, self.undo, self.points = confirm, undo, points
end

-- It has to be pressed twice, not to do it by mistake.
function TraitList:_buildReset()
	local price = TraitCatalog.RESET_PRICE
	local currency = Currencies.BY_ID[price.currency]
	local reset = UiKit.pill(self.frame, RESET, PILL.X, PILL.Y)
	local amount = self:_newText(self.frame, 14, Enum.Font.GothamBold, currency.color, true)
	amount.Text = Currencies.Write(price.amount)
	amount.AutomaticSize = Enum.AutomaticSize.X
	amount.AnchorPoint = Vector2.new(1, 0)
	amount.Position = UDim2.new(1, -2, 0, 0)
	amount.Size = UDim2.fromOffset(0, PILL.Y)
	local coin = UiKit.coin(amount, currency, COIN)
	coin.AnchorPoint = Vector2.new(1, 0.5)
	coin.Position = UDim2.new(0, -6, 0.5, 0)
	reset.Activated:Connect(function()
		if self.isSure then
			self.isSure = false
			self.remote:FireServer("Reset")
		else
			local mark = {}
			self.isSure = mark
			task.delay(SURE_SECONDS, function()
				if self.isSure == mark and self.frame.Parent then
					self.isSure = false
					self:Update()
				end
			end)
		end
		self:Update()
	end)
	reset.Position = UDim2.new(1, -PILL.X - PRICE_WIDTH, 0, 0)
	self.reset, self.resetPrice = reset, amount
end

function TraitList:_newRow(trait, x, y, width, height)
	local row = create("Frame", self.frame, {
		Name = trait.id,
		Position = UDim2.fromOffset(x, y),
		Size = UDim2.fromOffset(width, height),
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.5,
		BorderSizePixel = 0,
	})
	create("Frame", row, { Size = UDim2.new(0, 3, 1, 0), BackgroundColor3 = trait.color, BorderSizePixel = 0 })
	local middle = (height - 4) / 2
	local icon = self:_newText(row, 26, Enum.Font.GothamBold, UiKit.TEXT)
	icon.Text = trait.icon
	icon.Position = UDim2.fromOffset(EDGE + 4, 0)
	icon.Size = UDim2.fromOffset(34, middle * 2)
	local function line(text, size, font, color, top, textHeight)
		local part = self:_newText(row, size, font, color)
		part.Text = text
		part.Position = UDim2.fromOffset(EDGE + 46, middle + top)
		part.Size = UDim2.fromOffset(150, textHeight)
	end
	line(trait.id, 15, Enum.Font.GothamBold, UiKit.TEXT, -20, 20)
	line(trait.what, 12, Enum.Font.Gotham, UiKit.TEXT_DIM, 2, 16)

	local buttonsX = width - EDGE - 2 * BUTTON.X - 6
	local function button(text, position, step)
		local pill = UiKit.pill(row, text, BUTTON.X, BUTTON.Y)
		pill.TextSize = 17
		pill.Position = UDim2.fromOffset(position, middle - BUTTON.Y / 2)
		pill.Activated:Connect(function()
			self:_add(trait, step)
		end)
		return pill
	end
	local less = button("−", buttonsX, -1)
	local more = button("+", buttonsX + BUTTON.X + 6, 1)
	local function number(size, font, top, textHeight)
		local part = self:_newText(row, size, font, UiKit.TEXT, true)
		part.Position = UDim2.fromOffset(buttonsX - EDGE - 90, middle + top)
		part.Size = UDim2.fromOffset(90, textHeight)
		return part
	end
	local value = number(16, Enum.Font.GothamBold, -20, 20)
	local level = number(12, Enum.Font.Gotham, 2, 16)

	local track, added = UiKit.bar(row, UiKit.GOLD)
	track.Position = UDim2.new(0, 3, 1, -4)
	track.Size = UDim2.new(1, -3, 0, 4)
	local fill = create("Frame", track, { Size = UDim2.fromScale(0, 1), BackgroundColor3 = trait.color, BorderSizePixel = 0, ZIndex = 2 })
	return { trait = trait, less = less, more = more, value = value, level = level, fill = fill, added = added }
end

function TraitList.New(parent, size)
	local self = setmetatable({
		frame = create("Frame", parent, { Name = "Traits", Size = UDim2.fromOffset(size.X, size.Y), BackgroundTransparency = 1 }),
		remote = ReplicatedStorage:WaitForChild("Upgrade"),
		rows = {},
		added = {}, -- What has been put in each one, not spent yet.
	}, TraitList)
	self:_buildHeader()
	local lines = math.ceil(#TraitCatalog.LIST / COLUMNS)
	local width = (size.X + GAP) / COLUMNS - GAP
	local height = math.min(MOST_HEIGHT, (size.Y - TraitList.HEADER + GAP) / lines - GAP)
	for index, trait in ipairs(TraitCatalog.LIST) do
		local x, y = (index - 1) % COLUMNS * (width + GAP), (index - 1) // COLUMNS * (height + GAP)
		self.rows[index] = self:_newRow(trait, x, TraitList.HEADER + y, width, height)
	end
	self:Update()
	return self
end

------------------------------------------------------------------------------- Spending the points

-- Those that are neither spent nor put anywhere.
function TraitList:_pointsLeft()
	local points = TraitCatalog.PointsLeft(player)
	for _, added in pairs(self.added) do
		points -= added
	end
	return points
end

function TraitList:_add(trait, step)
	local added = self.added[trait.id] or 0
	local level = TraitCatalog.LevelOf(player, trait.id)
	if step > 0 and (self:_pointsLeft() <= 0 or level + added >= TraitCatalog.MOST) or added + step < 0 then
		return
	end
	self.added[trait.id] = added + step > 0 and added + step or nil
	self:Update()
end

local function enable(button, isOn)
	button.BackgroundTransparency = isOn and 0.4 or 0.8
	button.TextTransparency = isOn and 0 or 0.7
	button.UIStroke.Transparency = isOn and 0.25 or 0.8
	button.AutoButtonColor = isOn
end

function TraitList:Update()
	local points = self:_pointsLeft()
	local isChanged = next(self.added) ~= nil
	self.confirm.Visible, self.undo.Visible = isChanged, isChanged
	local isSpent = false
	for _, trait in ipairs(TraitCatalog.LIST) do
		isSpent = isSpent or TraitCatalog.LevelOf(player, trait.id) > 0
	end
	local canReset = isSpent and not isChanged
	self.reset.Visible, self.resetPrice.Visible = canReset, canReset
	self.reset.Text = self.isSure and SURE or RESET
	local taken = isChanged and 2 * PILL.X + 25 or canReset and PILL.X + PRICE_WIDTH + 16 or 2
	self.points.Position = UDim2.new(1, -taken, 0, 0)
	self.points.AnchorPoint = Vector2.new(1, 0)
	self.points.Size = UDim2.fromOffset(200, PILL.Y)
	self.points.Text = points > 0 and writePoints(points) or "No points left"
	self.points.TextColor3 = points > 0 and UiKit.GOLD or UiKit.TEXT_DIM
	for _, row in ipairs(self.rows) do
		local trait = row.trait
		local added = self.added[trait.id] or 0
		local level = TraitCatalog.LevelOf(player, trait.id)
		local total = level + added
		row.value.Text = TraitCatalog.Write(trait, total)
		row.value.TextColor3 = added > 0 and UiKit.GOLD or total > 0 and UiKit.TEXT or UiKit.TEXT_DIM
		row.level.Text = ("%d / %d"):format(total, TraitCatalog.MOST)
		row.level.TextColor3 = added > 0 and UiKit.GOLD or UiKit.TEXT_DIM
		row.fill.Size = UDim2.fromScale(level / TraitCatalog.MOST, 1)
		row.added.Size = UDim2.fromScale(total / TraitCatalog.MOST, 1)
		row.less.Visible = added > 0
		enable(row.more, points > 0 and total < TraitCatalog.MOST)
	end
end

return TraitList
