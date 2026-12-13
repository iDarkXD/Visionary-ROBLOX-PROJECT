--[[
	WorkshopUpgrade (ModuleScript, client only)

	The page of WorkshopMenu where weapons and gear get better: on the left what the player has
	that can, in the middle its tier (see CraftCatalog.TierCost) and, of weapons, their parts (see
	WeaponBuild.PART_EFFECTS and CraftCatalog.UpgradeCost), with what the next one does and costs,
	and on the right its numbers.

		local page = WorkshopUpgrade.New(view)  -- view: see WorkshopMenu.
		page:Refresh()   page:First()   page:ActOnSelected(guiObject)   page:Destroy()
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CraftCatalog = require(Shared:WaitForChild("CraftCatalog"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local WeaponBuild = require(Shared:WaitForChild("WeaponBuild"))
local WeaponData = require(Shared:WaitForChild("Kit"):WaitForChild("WeaponData"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))
local WorkshopGrid = require(script.Parent:WaitForChild("WorkshopGrid"))
local WorkshopInfo = require(script.Parent:WaitForChild("WorkshopInfo"))

local create, label = UiKit.create, UiKit.label

local WorkshopUpgrade = {}
WorkshopUpgrade.__index = WorkshopUpgrade

local COLUMNS = 3
local GAP = 10
local ROW = 48
local BUTTON_WIDTH = 92
local STATS_WIDTH = 210
local NOTHING = "You carry nothing that can be upgraded here."
local WEAPON_TIER = "more damage, less spread and recoil"

-- What its next tier does, in words.
local function tierText(id)
	local item = ItemCatalog.ITEMS[id]
	if item.attack then
		return WEAPON_TIER
	end
	local list = {}
	if item.armor then
		table.insert(list, "more armor")
	end
	if item.holds then
		table.insert(list, "holds more")
	end
	return #list > 0 and table.concat(list, ", ") or "only its tier"
end
local FIELD_NAMES = { damage = "damage", reach = "reach", seconds = "fire time", reload = "reload", spread = "spread", recoil = "recoil" }

-- What a level of a part does, in words.
local function effectText(part)
	local list = {}
	for field, times in pairs(WeaponBuild.PART_EFFECTS[part]) do
		table.insert(list, ("%s %+d%%"):format(FIELD_NAMES[field] or field, math.round((times - 1) * 100)))
	end
	table.sort(list)
	return table.concat(list, ", ")
end

function WorkshopUpgrade.New(view)
	local self = setmetatable({ view = view, rows = {} }, WorkshopUpgrade)
	local canvas, top, size = view.canvas, view.top, view.size
	self.root = create("Frame", canvas, { Name = "Upgrade", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) })

	self.weapons = WorkshopGrid.New(self.root, COLUMNS, function(thing)
		self:_show(thing)
	end, function() end)
	local leftWidth = WorkshopGrid.Width(COLUMNS)
	self.weapons.frame.Position = UDim2.fromOffset(-3, top - 3)
	self.weapons.frame.Size = UDim2.fromOffset(leftWidth, size.Y - top + 3)

	local middleX = leftWidth + GAP
	self.list = UiKit.scroller(self.root, "Parts")
	self.list.Position = UDim2.fromOffset(middleX, top)
	self.list.Size = UDim2.fromOffset(size.X - middleX - STATS_WIDTH - GAP, size.Y - top)

	self.name = label(self.root, "", 14, Enum.Font.GothamBold)
	self.name.Position = UDim2.fromOffset(size.X - STATS_WIDTH, top)
	self.name.Size = UDim2.fromOffset(STATS_WIDTH, 40)
	self.name.TextYAlignment = Enum.TextYAlignment.Top
	self.name.TextWrapped = true
	self.stats = label(self.root, "", 12, Enum.Font.Gotham)
	self.stats.RichText = true
	self.stats.TextYAlignment = Enum.TextYAlignment.Top
	self.stats.TextColor3 = UiKit.TEXT_DIM
	self.stats.Position = UDim2.fromOffset(size.X - STATS_WIDTH, top + 44)
	self.stats.Size = UDim2.fromOffset(STATS_WIDTH, size.Y - top - 44)
	return self
end

-- A row of the list. part: of the weapon, or nil for its tier.
function WorkshopUpgrade:_row(index, thing, part)
	local entry = thing.entry
	local level, most, effects, cost
	if part then
		level, most, effects = WeaponBuild.Of(entry).levels[part] or 0, WeaponBuild.MOST_LEVEL, effectText(part)
		cost = CraftCatalog.UpgradeCost(entry.id, level + 1)
	else
		level, most = ItemCatalog.TierOf(entry), ItemCatalog.MostTier(entry.id)
		effects = tierText(entry.id)
		cost = CraftCatalog.TierCost(entry.id, level + 1)
	end
	local row = create("Frame", self.list, {
		Name = part or "Tier",
		Position = UDim2.fromOffset(0, (index - 1) * ROW),
		Size = UDim2.new(1, -6, 0, ROW - 4),
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.6,
	})
	local title = label(row, ('%s   <font color="#%s" size="12">%s %d/%d   ·   %s</font>'):format(part or "Tier",
		UiKit.TEXT_DIM:ToHex(), part and "Level" or "Tier", level, most, effects), 13, Enum.Font.GothamBold)
	title.RichText = true
	title.Position = UDim2.fromOffset(8, 3)
	title.Size = UDim2.new(1, -BUTTON_WIDTH - 20, 0, 18)
	local detail = label(row, "", 11, Enum.Font.Gotham)
	detail.RichText = true
	detail.TextColor3 = UiKit.TEXT_DIM
	detail.TextTruncate = Enum.TextTruncate.AtEnd
	detail.Position = UDim2.fromOffset(8, 22)
	detail.Size = UDim2.new(1, -BUTTON_WIDTH - 20, 0, 18)
	if cost then
		detail.Text = WorkshopInfo.Cost(cost.needs, cost.virions)
		local button = UiKit.pill(row, part and "Upgrade" or "To Tier " .. level + 1, BUTTON_WIDTH, 26)
		button.Position = UDim2.new(1, -BUTTON_WIDTH - 8, 0.5, -13)
		button.TextTransparency = WorkshopInfo.CanPay(cost.needs, cost.virions) and 0 or 0.5
		button.Activated:Connect(function()
			if part then
				self.view.send("Upgrade", thing.container, thing.slot, entry.id, part)
			else
				self.view.send("Tier", thing.container, thing.slot, entry.id)
			end
		end)
	else
		detail.Text = "At its best"
	end
	return row
end

function WorkshopUpgrade:_show(thing)
	for _, row in ipairs(self.rows) do
		row:Destroy()
	end
	self.rows = {}
	self.name.Text = thing and ItemCatalog.ITEMS[thing.entry.id].name or ""
	self.stats.Text = thing and WorkshopInfo.Stats(thing.entry) or ""
	if not thing then
		return
	end
	if ItemCatalog.HasTiers(thing.entry.id) then
		table.insert(self.rows, self:_row(1, thing, nil))
	end
	local parts = WeaponData[thing.entry.id] and WeaponData[thing.entry.id].parts or {}
	for _, part in ipairs(WeaponBuild.PARTS) do
		if parts[part] and WeaponBuild.PART_EFFECTS[part] then
			table.insert(self.rows, self:_row(#self.rows + 1, thing, part))
		end
	end
	self.list.CanvasSize = UDim2.fromOffset(0, #self.rows * ROW)
end

function WorkshopUpgrade:Refresh()
	local station = self.view.station
	local weapons = WorkshopInfo.Worn(InventoryClient.Get(), function(entry)
		return station == "WeaponBench" and WeaponData[entry.id] ~= nil or CraftCatalog.TierStation(entry.id) == station
	end)
	if not self.weapons.chosen and weapons[1] then
		self.weapons.chosen = weapons[1]
	end
	self.weapons:Set(weapons)
	if #weapons == 0 then
		self.name.Text = NOTHING
	end
end

function WorkshopUpgrade:First()
	return self.weapons:First()
end

function WorkshopUpgrade:ActOnSelected()
	return false
end

function WorkshopUpgrade:Destroy()
	self.root:Destroy()
end

return WorkshopUpgrade
