--[[
	ItemCard (ModuleScript, client only)

	Card with the details of an item, with its model turning around.

		local card = ItemCard.New(parent, onAction)  -- onAction: optional, pressing its button.
		card.frame                                   -- Place it; it starts hidden.
		card:Show(entry, actionText)                 -- actionText: label of the button, or nil for none.
		card:Hide()
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ItemCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ItemCatalog"))
local ItemIcon = require(script.Parent:WaitForChild("ItemIcon"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label, round = UiKit.create, UiKit.label, UiKit.round

local ItemCard = {}
ItemCard.__index = ItemCard

ItemCard.HEIGHT = 124

function ItemCard.New(parent, onAction)
	local frame = create("Frame", parent, {
		Name = "Details",
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.1,
		BorderSizePixel = 0,
		Visible = false,
	})
	round(frame, 14)
	local self = setmetatable({ frame = frame, stroke = UiKit.outline(frame, UiKit.LINE, 0.4) }, ItemCard)
	self.picture = create("Frame", frame, {
		Position = UDim2.fromOffset(12, 12),
		Size = UDim2.fromOffset(100, 100),
		BackgroundTransparency = 0.82,
		BorderSizePixel = 0,
	})
	round(self.picture, 10)

	local function line(y, height, size, font, color)
		local text = label(frame, "", size, font)
		text.Position = UDim2.fromOffset(126, y)
		text.Size = UDim2.new(1, -140, 0, height)
		text.TextColor3 = color
		text.TextTruncate = Enum.TextTruncate.AtEnd
		return text
	end
	self.name = line(14, 24, 20, Enum.Font.GothamBold, UiKit.TEXT)
	self.kind = line(40, 18, 13, Enum.Font.GothamBold, UiKit.TEXT)
	self.description = line(62, 50, 14, Enum.Font.Gotham, UiKit.TEXT_DIM)
	self.description.TextWrapped = true
	self.description.TextYAlignment = Enum.TextYAlignment.Top

	if onAction then
		local button, text = UiKit.button(frame, "", nil, true)
		button.Position = UDim2.fromOffset(12, ItemCard.HEIGHT - 2)
		button.Size = UDim2.new(1, -24, 0, 32)
		text.TextXAlignment = Enum.TextXAlignment.Center
		button.Activated:Connect(onAction)
		self.button, self.buttonText = button, text
	end
	return self
end

function ItemCard:Show(entry, actionText)
	local item, loaded = ItemCatalog.ITEMS[entry.id], ItemCatalog.GetLoaded(entry)
	local rarityName = entry.rarity or item.rarity
	local color = ItemCatalog.RARITIES[rarityName].color
	if self.shownId ~= entry.id then
		self.shownId = entry.id
		self.picture:ClearAllChildren()
		round(self.picture, 10)
		ItemIcon.New(self.picture, entry.id, true)
	end
	self.picture.BackgroundColor3 = color
	self.stroke.Color = color
	self.name.Text = item.name
	self.kind.Text = rarityName .. "  ·  " .. item.category .. (entry.amount and "  ·  x" .. entry.amount or "")
		.. (loaded and ("  ·  %d/%d"):format(loaded, item.attack.magazine) or "")
		.. (item.pockets and "  ·  +" .. item.pockets .. " slots" or "")
	self.kind.TextColor3 = color
	self.description.Text = item.description
	if self.button then
		self.button.Visible = actionText ~= nil
		self.buttonText.Text = actionText or ""
	end
	self.frame.Visible = true
end

function ItemCard:Hide()
	self.frame.Visible = false
end

return ItemCard
