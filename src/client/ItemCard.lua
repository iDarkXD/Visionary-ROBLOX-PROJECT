--[[
	ItemCard (ModuleScript, client only)

	Card with the details of an item.

		local card = ItemCard.New(parent, onAction, onDrop)  -- Optional: pressing its buttons.
		card.frame                                   -- Place it, HEIGHT pixels high, or FULL_HEIGHT
		                                             -- with the button; it starts hidden.
		card:Show(entry, actionText, canDrop)        -- actionText: label of the button, or nil for none.
		card:Hide()
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Perks = require(Shared:WaitForChild("Perks"))
local SurvivalCatalog = require(Shared:WaitForChild("SurvivalCatalog"))
local WeaponBuild = require(Shared:WaitForChild("WeaponBuild"))
local ItemIcon = require(script.Parent:WaitForChild("ItemIcon"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local ItemCard = {}
ItemCard.__index = ItemCard

local EDGE, PICTURE = 8, 60
local TEXT_X = EDGE + PICTURE + 10
local DESCRIPTION_Y, DESCRIPTION_HEIGHT = EDGE + PICTURE + 6, 42
local BUTTON_HEIGHT, DROP_WIDTH = 30, 58

ItemCard.HEIGHT = DESCRIPTION_Y + DESCRIPTION_HEIGHT + 6
ItemCard.FULL_HEIGHT = ItemCard.HEIGHT + BUTTON_HEIGHT + EDGE

function ItemCard.New(parent, onAction, onDrop)
	local frame = create("Frame", parent, {
		Name = "Details",
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.25,
		BorderSizePixel = 0,
		Visible = false,
	})
	local self = setmetatable({ frame = frame }, ItemCard)
	self.picture = create("Frame", frame, {
		Position = UDim2.fromOffset(EDGE, EDGE),
		Size = UDim2.fromOffset(PICTURE, PICTURE),
		BackgroundTransparency = 0.85,
		BorderSizePixel = 0,
	})

	local function line(x, y, height, size, font, color)
		local text = label(frame, "", size, font)
		text.Position = UDim2.fromOffset(x, y)
		text.Size = UDim2.new(1, -x - EDGE, 0, height)
		text.TextColor3 = color
		text.TextTruncate = Enum.TextTruncate.AtEnd
		return text
	end
	self.name = line(TEXT_X, EDGE + 2, 20, 17, UiKit.FONT_DISPLAY, UiKit.TEXT)
	self.kind = line(TEXT_X, EDGE + 23, 14, 10, UiKit.FONT_TECH, UiKit.TEXT)
	self.facts = line(TEXT_X, EDGE + 40, 14, 12, UiKit.FONT_BODY, UiKit.TEXT_DIM)
	self.description = line(EDGE, DESCRIPTION_Y, DESCRIPTION_HEIGHT, 13, UiKit.FONT_BODY, UiKit.TEXT_DIM)
	self.description.TextWrapped = true
	self.description.TextYAlignment = Enum.TextYAlignment.Top

	local function newButton(title, isMain, onPressed)
		local button, text = UiKit.button(frame, title, nil, isMain)
		text.Position, text.Size = UDim2.new(), UDim2.fromScale(1, 1)
		text.TextSize = 13
		text.TextXAlignment = Enum.TextXAlignment.Center
		button.Activated:Connect(onPressed)
		return button, text
	end
	if onAction then
		self.button, self.buttonText = newButton("", true, onAction)
		self.button.Position = UDim2.fromOffset(EDGE, ItemCard.HEIGHT)
	end
	if onDrop then
		self.drop = newButton("Drop", false, onDrop)
		self.drop.AnchorPoint = Vector2.new(1, 0)
		self.drop.Position = UDim2.new(1, -EDGE, 0, ItemCard.HEIGHT)
		self.drop.Size = UDim2.fromOffset(DROP_WIDTH, BUTTON_HEIGHT)
	end
	return self
end

-- How many there are, what it weighs...
local function factsOf(entry)
	local item, loaded = ItemCatalog.ITEMS[entry.id], ItemCatalog.GetLoaded(entry)
	local armor = item.slot and WeaponBuild.GetArmor(entry) or 0
	local facts = { UiKit.kilos(ItemCatalog.GetWeight(entry)) }
	if entry.condition then table.insert(facts, ("%d%% DUR"):format(math.ceil(entry.condition))) end
	if entry.amount then
		table.insert(facts, 1, "x" .. entry.amount)
	end
	if loaded then
		table.insert(facts, ("%d/%d"):format(loaded, Perks.Magazine(Players.LocalPlayer, ItemCatalog.GetAttack(entry))))
	end
	if item.pockets then
		table.insert(facts, ("+%d slots, %s"):format(WeaponBuild.GetPockets(entry), UiKit.kilos(WeaponBuild.GetHolds(entry))))
	end
	if armor > 0 then
		table.insert(facts, ("%d armor"):format(armor))
	end
	return table.concat(facts, "  ·  ")
end

function ItemCard:Show(entry, actionText, canDrop)
	local item = ItemCatalog.ITEMS[entry.id]
	local _, rarity = ItemCatalog.TierRarity(entry)
	local color = rarity.color
	local shown = entry.id .. "|" .. WeaponBuild.LookKey(entry)
	if self.shownId ~= shown then
		self.shownId = shown
		self.picture:ClearAllChildren()
		ItemIcon.New(self.picture, entry.id, entry)
	end
	self.picture.BackgroundColor3 = color
	self.name.Text = string.upper(item.name)
	self.kind.Text = string.upper(ItemCatalog.TierName(entry) .. "  ·  " .. item.category)
	self.kind.TextColor3 = color
	self.facts.Text = factsOf(entry)
	local does = SurvivalCatalog.Describe(entry.id)
	self.description.Text = does and item.description .. "\n" .. does or item.description
	if self.button then
		self.button.Visible = actionText ~= nil
		self.buttonText.Text = actionText or ""
		self.button.Size = UDim2.new(1, -2 * EDGE - (canDrop and DROP_WIDTH + 6 or 0), 0, BUTTON_HEIGHT)
	end
	if self.drop then
		self.drop.Visible = canDrop == true
	end
	self.frame.Visible = true
end

function ItemCard:Hide()
	self.frame.Visible = false
end

return ItemCard
