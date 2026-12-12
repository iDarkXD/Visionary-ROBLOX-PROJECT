--[[
	WorkshopCraft (ModuleScript, client only)

	The page of WorkshopMenu where things are made out of materials (see CraftCatalog.RECIPES):
	what can be made at the station, and of the one chosen, what it is and what it takes.

		local page = WorkshopCraft.New(view)  -- view: see WorkshopMenu.
		page:Refresh()   page:First()   page:ActOnSelected(guiObject)   page:Destroy()
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CraftCatalog = require(Shared:WaitForChild("CraftCatalog"))
local ItemCard = require(script.Parent:WaitForChild("ItemCard"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))
local WorkshopGrid = require(script.Parent:WaitForChild("WorkshopGrid"))
local WorkshopInfo = require(script.Parent:WaitForChild("WorkshopInfo"))

local create, label = UiKit.create, UiKit.label

local WorkshopCraft = {}
WorkshopCraft.__index = WorkshopCraft

local GAP = 16
local HELP = "Choose something to see what it takes."

function WorkshopCraft.New(view)
	local self = setmetatable({ view = view }, WorkshopCraft)
	local canvas, top, size = view.canvas, view.top, view.size
	self.root = create("Frame", canvas, { Name = "Craft", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) })
	local columns = math.floor((size.X - 330) / 70)
	self.recipes = WorkshopGrid.New(self.root, columns, function(thing)
		self:_show(thing)
	end, function(thing)
		self:_craft(thing)
	end)
	local gridWidth = WorkshopGrid.Width(columns)
	self.recipes.frame.Position = UDim2.fromOffset(-3, top - 3)
	self.recipes.frame.Size = UDim2.fromOffset(gridWidth, size.Y - top + 3)

	local cardX = gridWidth + GAP
	local cardWidth = size.X - cardX
	self.card = ItemCard.New(self.root, function()
		self:_craft(self.recipes.chosen)
	end)
	self.card.frame.Position = UDim2.fromOffset(cardX, top)
	self.card.frame.Size = UDim2.fromOffset(cardWidth, ItemCard.FULL_HEIGHT)

	self.needs = label(self.root, "", 12, Enum.Font.Gotham)
	self.needs.RichText = true
	self.needs.TextWrapped = true
	self.needs.TextYAlignment = Enum.TextYAlignment.Top
	self.needs.Position = UDim2.fromOffset(cardX, top + ItemCard.FULL_HEIGHT + 8)
	self.needs.Size = UDim2.fromOffset(cardWidth, size.Y - top - ItemCard.FULL_HEIGHT - 8)

	self.hint = label(self.root, HELP, 13, Enum.Font.Gotham)
	self.hint.TextWrapped = true
	self.hint.TextYAlignment = Enum.TextYAlignment.Top
	self.hint.TextColor3 = UiKit.TEXT_DIM
	self.hint.Position = UDim2.fromOffset(cardX, top)
	self.hint.Size = UDim2.fromOffset(cardWidth, 60)
	return self
end

function WorkshopCraft:_show(thing)
	self.card.frame.Visible = thing ~= nil
	self.hint.Visible = thing == nil
	self.needs.Text = ""
	if thing then
		local recipe = thing.recipe
		self.card:Show(thing.entry, "Make")
		self.needs.Text = "It takes:  " .. WorkshopInfo.Cost(recipe.needs, recipe.virions)
	end
end

function WorkshopCraft:_craft(thing)
	if thing then
		self.view.send("Craft", thing.number)
	end
end

function WorkshopCraft:Refresh()
	local list = {}
	for _, number in ipairs(CraftCatalog.ForStation(self.view.station)) do
		local recipe = CraftCatalog.RECIPES[number]
		table.insert(list, {
			key = number,
			number = number,
			recipe = recipe,
			entry = { id = recipe.id, amount = recipe.amount },
			detail = WorkshopInfo.CanPay(recipe.needs, recipe.virions) and "✓" or nil,
		})
	end
	self.recipes:Set(list)
end

function WorkshopCraft:First()
	return self.recipes:First()
end

function WorkshopCraft:ActOnSelected(guiObject)
	return self.recipes:ActOnSelected(guiObject)
end

function WorkshopCraft:Destroy()
	self.root:Destroy()
end

return WorkshopCraft
