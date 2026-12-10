--[[
	NearbyCrates (ModuleScript, client only)

	The crates around the player, to break them open from the inventory: up to four, with no hint
	of what is inside. Pressing one starts on it, and a circle shows how much is left; pressing it
	again stops. It is the server that counts the time and opens it (see Crates).

		local nearby = NearbyCrates.New(parent, width)
		nearby.frame                -- Place it. It is NearbyCrates.HEIGHT tall.
		nearby:SetVisible(visible)  -- Hiding it stops the search.
		nearby:Destroy()
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CrateTiming = require(Shared:WaitForChild("CrateTiming"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local LootChest = require(Shared:WaitForChild("LootChest"))
local ItemIcon = require(script.Parent:WaitForChild("ItemIcon"))
local ProgressRing = require(script.Parent:WaitForChild("ProgressRing"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local NearbyCrates = {}
NearbyCrates.__index = NearbyCrates

local COLUMNS, ROWS = 2, 2
local CELL_HEIGHT, GAP = 84, 6
local ICON, ICON_ANGLES = 84, Vector3.new(-20, 150, 0)
local RING = 46
local REFRESH_SECONDS = 0.2
local METERS = 0.28 -- In a stud.
-- The server counts the time too, so it may finish a little sooner or later than here.
local DONE_MARGIN = 0.4
local OPENING_SECONDS = 2.5 -- The most it waits, once it is done, for what is inside to arrive.

NearbyCrates.HEIGHT = ROWS * (CELL_HEIGHT + GAP) - GAP

------------------------------------------------------------------------------- Finding them

-- What can be broken open from where the player is, nearest first: { chest, title, distance }.
local function findCrates()
	local character = Players.LocalPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local found = {}
	for _, chest in ipairs(root and CollectionService:GetTagged(LootChest.TAG) or {}) do
		local hitbox = chest:IsDescendantOf(workspace) and chest:FindFirstChild("Hitbox")
		local prompt = hitbox and hitbox:FindFirstChildOfClass("ProximityPrompt")
		local distance = hitbox and (hitbox.Position - root.Position).Magnitude
		if prompt and prompt.Enabled and distance <= LootChest.SEARCH_DISTANCE then
			table.insert(found, { chest = chest, title = prompt.ObjectText, distance = distance })
		end
	end
	table.sort(found, function(a, b)
		return a.distance < b.distance
	end)
	local nearest = {}
	for i = 1, math.min(#found, COLUMNS * ROWS) do
		nearest[found[i].chest] = found[i]
	end
	return nearest
end

------------------------------------------------------------------------------- Cells

local function newCell(parent, index, width)
	local button = create("TextButton", parent, {
		Name = "Cell" .. index,
		Text = "",
		AutoButtonColor = false,
		Position = UDim2.fromOffset((index - 1) % COLUMNS * (width + GAP), (index - 1) // COLUMNS * (CELL_HEIGHT + GAP)),
		Size = UDim2.fromOffset(width, CELL_HEIGHT),
		BackgroundColor3 = UiKit.DARK,
		BorderSizePixel = 0,
	})
	UiKit.round(button, 8)
	return { button = button, stroke = UiKit.outline(button, UiKit.LINE, 0.7) }
end

local function fillCell(cell, crate)
	local rarity = ItemCatalog.RARITIES[crate.chest:GetAttribute("Rarity")] or ItemCatalog.RARITIES.Common
	local content = create("Frame", cell.button, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
	cell.chest, cell.content, cell.color = crate.chest, content, rarity.color

	local picture = create("Frame", content, {
		Size = UDim2.fromOffset(ICON, ICON),
		BackgroundTransparency = 1,
	})
	cell.icon = ItemIcon.OfModel(picture, LootChest.New(rarity.color, rarity.chest), ICON_ANGLES)

	cell.ring = ProgressRing.New(picture, RING, rarity.color)
	cell.ring.frame.AnchorPoint = Vector2.new(0.5, 0.5)
	cell.ring.frame.Position = UDim2.fromScale(0.5, 0.5)
	cell.ring.frame.ZIndex = 2
	cell.ring.frame.Visible = false
	cell.seconds = label(cell.ring.frame, "", 14, Enum.Font.GothamBold)
	cell.seconds.Size = UDim2.fromScale(1, 1)
	cell.seconds.TextXAlignment = Enum.TextXAlignment.Center

	local title = label(content, crate.title, 14, Enum.Font.GothamBold)
	title.Position = UDim2.fromOffset(ICON + 2, 10)
	title.Size = UDim2.new(1, -ICON - 10, 0, 34)
	title.TextWrapped = true
	title.TextTruncate = Enum.TextTruncate.AtEnd
	title.TextYAlignment = Enum.TextYAlignment.Top
	title.TextColor3 = rarity.color
	cell.hint = label(content, "", 12, Enum.Font.Gotham)
	cell.hint.Position = UDim2.fromOffset(ICON + 2, 46)
	cell.hint.Size = UDim2.new(1, -ICON - 10, 0, 30)
	cell.hint.TextYAlignment = Enum.TextYAlignment.Top
	cell.hint.TextColor3 = UiKit.TEXT_DIM
end

local function emptyCell(cell)
	if cell.content then
		cell.content:Destroy()
		cell.chest, cell.content, cell.icon, cell.ring, cell.seconds, cell.hint = nil, nil, nil, nil, nil, nil
	end
end

------------------------------------------------------------------------------- Searching

function NearbyCrates:_stop()
	local search = self.search
	self.search = nil
	if search and not search.done then
		self.remote:FireServer(nil)
	end
end

function NearbyCrates:_press(cell)
	if not cell.chest then
		return
	elseif self.search and self.search.chest == cell.chest then
		self:_stop()
		return
	end
	self.search = { chest = cell.chest, since = os.clock() }
	self.remote:FireServer(cell.chest)
end

-- The server says that the search is over: it is open, or it could not be.
function NearbyCrates:_onOver()
	local search = self.search
	if search and os.clock() - search.since > CrateTiming.SECONDS - DONE_MARGIN then
		search.done = os.clock()
	else
		self.search = nil
	end
end

------------------------------------------------------------------------------- Drawing

function NearbyCrates:_refresh()
	local nearest = findCrates()
	local search = self.search
	if search and not search.done and not nearest[search.chest] then
		self:_stop()
	end
	local missing = table.clone(nearest)
	for _, cell in ipairs(self.cells) do
		if cell.chest and not nearest[cell.chest] then
			emptyCell(cell)
		elseif cell.chest then
			missing[cell.chest] = nil -- Each one stays in its cell.
		end
	end
	for _, cell in ipairs(self.cells) do
		local chest, crate = next(missing)
		if chest and not cell.chest then
			missing[chest] = nil
			fillCell(cell, crate)
		end
	end
	for _, cell in ipairs(self.cells) do
		local crate = nearest[cell.chest]
		cell.button.Visible = next(nearest) ~= nil
		cell.button.Selectable = crate ~= nil
		cell.distance = crate and math.ceil(crate.distance * METERS) or nil
	end
	self.none.Visible = next(nearest) == nil
end

function NearbyCrates:_draw()
	local search = self.search
	if search and search.done and os.clock() - search.done > OPENING_SECONDS then
		self.search, search = nil, nil
	end
	for _, cell in ipairs(self.cells) do
		local searching = search ~= nil and cell.chest == search.chest
		local lit = cell.chest ~= nil and (searching or cell.hovered)
		cell.stroke.Color = cell.chest and cell.color or UiKit.LINE
		cell.stroke.Transparency = lit and 0.1 or cell.chest and 0.55 or 0.8
		cell.button.BackgroundTransparency = lit and 0.15 or cell.chest and 0.35 or 0.65
		if cell.chest then
			local left = searching and math.max(0, CrateTiming.SECONDS - (os.clock() - search.since)) or 0
			cell.ring.frame.Visible = searching
			cell.icon.ImageTransparency = searching and 0.75 or 0
			if searching then
				cell.ring:Set(search.done and 1 or 1 - left / CrateTiming.SECONDS)
				cell.seconds.Text = search.done and "" or ("%.1f"):format(left)
			end
			cell.hint.Text = searching and (search.done and "Opening…" or "Breaking open…")
				or ("Unknown loot\n%d m away"):format(cell.distance or 0)
		end
	end
end

-------------------------------------------------------------------------------

function NearbyCrates.New(parent, width)
	local frame = create("Frame", parent, {
		Name = "Nearby",
		Size = UDim2.fromOffset(width, NearbyCrates.HEIGHT),
		BackgroundTransparency = 1,
	})
	local self = setmetatable({
		frame = frame,
		cells = {},
		remote = ReplicatedStorage:WaitForChild("SearchCrate"),
	}, NearbyCrates)
	for index = 1, COLUMNS * ROWS do
		local cell = newCell(frame, index, (width - GAP) / COLUMNS)
		self.cells[index] = cell
		cell.button.Activated:Connect(function()
			self:_press(cell)
		end)
		cell.button.MouseEnter:Connect(function()
			cell.hovered = true
		end)
		cell.button.MouseLeave:Connect(function()
			cell.hovered = false
		end)
	end
	self.none = label(frame, "No crates nearby", 14, Enum.Font.GothamBold)
	self.none.Size = UDim2.fromScale(1, 1)
	self.none.TextXAlignment = Enum.TextXAlignment.Center
	self.none.TextColor3 = UiKit.TEXT_DIM
	self.none.TextTransparency = 0.3
	self.none.BackgroundColor3 = UiKit.DARK
	self.none.BackgroundTransparency = 0.65
	UiKit.round(self.none, 8)
	UiKit.outline(self.none, UiKit.LINE, 0.8)

	local refreshedAt = 0
	self.connections = {
		self.remote.OnClientEvent:Connect(function()
			self:_onOver()
		end),
		RunService.Heartbeat:Connect(function()
			if not frame.Visible then
				return
			end
			if os.clock() - refreshedAt > REFRESH_SECONDS then
				refreshedAt = os.clock()
				self:_refresh()
			end
			self:_draw()
		end),
	}
	return self
end

function NearbyCrates:SetVisible(visible)
	self.frame.Visible = visible
	if not visible then
		self:_stop()
	end
end

function NearbyCrates:Destroy()
	self:_stop()
	for _, connection in ipairs(self.connections) do
		connection:Disconnect()
	end
	self.frame:Destroy()
end

return NearbyCrates
