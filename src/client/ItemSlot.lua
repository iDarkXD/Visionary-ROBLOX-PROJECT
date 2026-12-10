--[[
	ItemSlot (ModuleScript, client only)

	A slot with an item, the same in the stash and in the inventory.

		local slot = ItemSlot.New(parent)
		slot.frame                    -- The TextButton: place it and connect to it.
		slot:SetEntry(entry)          -- { id, amount?, rarity? }, or nil to empty it.
		slot:SetLocked(locked)        -- Stripes and a padlock.
		slot:SetSelected(selected)
		slot:SetTarget(isTarget)      -- true / false while dragging: can it be dropped here? nil otherwise.
		slot:SetNumber("1")           -- In the top left corner.
		slot:SetHint("Helmet")        -- What goes there, shown while it is empty.
		slot:Reveal(delay)            -- Makes its item pop up after those seconds.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local ItemCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ItemCatalog"))
local ItemIcon = require(script.Parent:WaitForChild("ItemIcon"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label, round, outline = UiKit.create, UiKit.label, UiKit.round, UiKit.outline

local ItemSlot = {}
ItemSlot.__index = ItemSlot

local RADIUS = 8
local STRIPES = 9
local EMPTY_TRANSPARENCY = 0.45
local REVEAL_SECONDS = 0.35

function ItemSlot.New(parent)
	local frame = create("TextButton", parent, {
		Name = "Empty",
		Text = "",
		AutoButtonColor = false,
		BackgroundColor3 = UiKit.DARK,
		BorderSizePixel = 0,
	})
	round(frame, RADIUS)
	local self = setmetatable({ frame = frame, stroke = outline(frame, UiKit.LINE, 0.7) }, ItemSlot)
	frame.MouseEnter:Connect(function()
		self.hovered = true
		self:_update()
	end)
	frame.MouseLeave:Connect(function()
		self.hovered = false
		self:_update()
	end)
	self:_update()
	return self
end

function ItemSlot:SetEntry(entry)
	local key = entry and entry.id .. "/" .. (entry.rarity or "")
	if key ~= self.key then
		self.key = key
		if self.content then
			self.content:Destroy()
			self.content, self.amount, self.bar, self.rarity = nil, nil, nil, nil
		end
		if entry then
			self:_showItem(entry)
		end
	end
	if self.amount then
		self.amount.Text = entry.amount and tostring(entry.amount) or ""
	end
	self.entry = entry
	self.frame.Name = entry and entry.id or self.locked and "Locked" or "Empty"
	self:_update()
end

function ItemSlot:SetLocked(locked)
	if locked == (self.locked or false) then
		return
	end
	self.locked = locked
	if locked then
		self:_showPadlock()
	else
		self.padlock:Destroy()
		self.padlock = nil
	end
	self.frame.Name = locked and "Locked" or self.entry and self.entry.id or "Empty"
	self:_update()
end

function ItemSlot:SetSelected(selected)
	self.selected = selected
	self:_update()
end

function ItemSlot:SetTarget(isTarget)
	self.target = isTarget
	self:_update()
end

function ItemSlot:SetNumber(number)
	local text = label(self.frame, number, 13, Enum.Font.GothamBold)
	text.Position = UDim2.fromOffset(8, 5)
	text.Size = UDim2.fromOffset(16, 16)
	text.TextColor3 = UiKit.GOLD
	text.TextStrokeTransparency = 0.5
	text.ZIndex = 3
end

function ItemSlot:SetHint(hint)
	local text = label(self.frame, hint, 10, Enum.Font.GothamBold)
	text.Size = UDim2.fromScale(1, 1)
	text.TextXAlignment = Enum.TextXAlignment.Center
	text.TextWrapped = true
	text.TextColor3 = UiKit.TEXT_DIM
	text.TextTransparency = 0.45
	self.hint = text
	self:_update()
end

function ItemSlot:Reveal(delay)
	if self.content then
		local scale = create("UIScale", self.content, { Scale = 0 })
		local info = TweenInfo.new(REVEAL_SECONDS, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0, false, delay)
		TweenService:Create(scale, info, { Scale = 1 }):Play()
	end
end

function ItemSlot:_update()
	local rarity = self.rarity
	local lit = self.entry and (self.hovered or self.selected)
	local accent = rarity and rarity.accent
	local stroke = self.stroke
	if self.target then
		stroke.Color, stroke.Transparency, stroke.Thickness = UiKit.GOLD, 0, self.hovered and 3 or 2
	else
		stroke.Color = lit and rarity.color or accent or UiKit.LINE
		stroke.Transparency = self.selected and rarity and 0 or lit and 0.1 or accent and 0 or 0.7
		stroke.Thickness = self.selected and rarity and 2 or 1
	end
	self.frame.BackgroundTransparency = lit and 0.12 or (self.entry and 0.3 or EMPTY_TRANSPARENCY)
	if self.bar then
		self.bar.BackgroundTransparency = lit and 0 or 0.35
	end
	if self.hint then
		self.hint.Visible = not self.entry
	end
end

function ItemSlot:_showItem(entry)
	local item = ItemCatalog.ITEMS[entry.id]
	local rarity = ItemCatalog.RARITIES[entry.rarity or item.rarity]
	local color, accent = rarity.color, rarity.accent
	local content = create("Frame", self.frame, {
		Name = "Item",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
	})

	-- The rarity shines from the bottom of the slot, like the light of the chests. The
	-- rarities with an accent fill the whole slot, blending their two colours.
	local glow = create("Frame", content, {
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Color3.new(1, 1, 1),
		BorderSizePixel = 0,
	})
	round(glow, RADIUS)
	create("UIGradient", glow, {
		Rotation = accent and 60 or 90,
		Color = ColorSequence.new(accent or color, color),
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, accent and 0.45 or 1),
			NumberSequenceKeypoint.new(0.35, accent and 0.7 or 0.96),
			NumberSequenceKeypoint.new(1, accent and 0.08 or 0.55),
		}),
	})
	local bar = create("Frame", content, {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.fromScale(0.5, 1),
		Size = UDim2.new(1, -16, 0, 2),
		BackgroundColor3 = color,
		BorderSizePixel = 0,
	})

	local icon = ItemIcon.New(content, entry.id)
	if icon then
		icon.AnchorPoint = Vector2.new(0.5, 0.5)
		icon.Position = UDim2.fromScale(0.5, 0.5)
		icon.Size = UDim2.fromScale(0.92, 0.92)
	else
		local name = label(content, item.name, 12, Enum.Font.GothamBold)
		name.Size = UDim2.fromScale(1, 1)
		name.TextWrapped = true
		name.TextXAlignment = Enum.TextXAlignment.Center
	end
	local amount = label(content, "", 14, Enum.Font.GothamBold)
	amount.Position = UDim2.fromOffset(0, 5)
	amount.Size = UDim2.new(1, -8, 0, 16)
	amount.TextXAlignment = Enum.TextXAlignment.Right
	amount.TextStrokeTransparency = 0.5

	self.content, self.amount, self.bar, self.rarity = content, amount, bar, rarity
end

-- Diagonal stripes and a padlock, all drawn with frames.
function ItemSlot:_showPadlock()
	local stripes = create("Frame", self.frame, {
		Name = "Padlock",
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = UiKit.LINE,
		BorderSizePixel = 0,
	})
	round(stripes, RADIUS)
	local keys = {}
	for i = 0, STRIPES * 2 do
		keys[i + 1] = NumberSequenceKeypoint.new(i / (STRIPES * 2), i % 2 == 0 and 1 or 0.8)
	end
	create("UIGradient", stripes, { Rotation = 45, Transparency = NumberSequence.new(keys) })

	local icon = create("Frame", stripes, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(16, 20),
		BackgroundTransparency = 1,
	})
	local shackle = create("Frame", icon, {
		Position = UDim2.fromOffset(4, 2),
		Size = UDim2.fromOffset(8, 14),
		BackgroundTransparency = 1,
	})
	round(shackle, 4)
	create("UIStroke", shackle, { Color = UiKit.TEXT_DIM, Thickness = 2 })
	local body = create("Frame", icon, {
		Position = UDim2.fromOffset(0, 9),
		Size = UDim2.fromOffset(16, 11),
		BackgroundColor3 = UiKit.TEXT_DIM,
		BorderSizePixel = 0,
	})
	round(body, 3)
	self.padlock = stripes
end

return ItemSlot
