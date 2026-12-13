--[[
	ItemSlot (ModuleScript, client only)

	A slot with an item, the same in the stash and in the inventory.

		local slot = ItemSlot.New(parent)
		slot.frame                    -- The TextButton: place it and connect to it.
		slot:SetEntry(entry)          -- { id, amount?, rarity? }, or nil to empty it.
		slot:SetLocked(locked)        -- Stripes and a padlock.
		slot:SetSelected(selected)
		slot:SetTarget(isTarget)      -- true / false while dragging: can it be dropped here? nil otherwise.
		slot:SetNumber("1")           -- In the bottom left corner.
		slot:SetHint("Helmet")        -- What goes there, below. Over stripes while it is empty.
		slot:SetWide()                -- Wider than tall, with the size of its frame in pixels: its
		                              -- item is lying down, with its name.
		slot:SetDetail("8 / 36")      -- In the bottom right corner.
		slot:Reveal(delay)            -- Makes its item pop up after those seconds.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local ItemCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ItemCatalog"))
local WeaponBuild = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("WeaponBuild"))
local ItemIcon = require(script.Parent:WaitForChild("ItemIcon"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label, outline = UiKit.create, UiKit.label, UiKit.outline

local ItemSlot = {}
ItemSlot.__index = ItemSlot

local CORNER = 16 -- Pixels, of the triangle with the colour of the rarity.
local EMPTY_STRIPES, LOCKED_STRIPES = 0.9, 0.8 -- Their transparency.
local EMPTY, FULL, LIT = 0.5, 0.3, 0.15 -- That of the slots.
local LINE = Color3.fromRGB(62, 67, 70)
local WIDE_ICON = UDim2.fromScale(0.94, 0.9) -- The size of the item, where the slot is wide.
local REVEAL_SECONDS = 0.35

function ItemSlot.New(parent)
	local frame = create("TextButton", parent, {
		Name = "Empty",
		Text = "",
		AutoButtonColor = false,
		BackgroundColor3 = UiKit.DARK,
		BorderSizePixel = 0,
	})
	local self = setmetatable({ frame = frame, stroke = outline(frame, LINE, 0.4) }, ItemSlot)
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
	local key = entry and entry.id .. "/" .. (entry.rarity or "") .. "/" .. ItemCatalog.TierOf(entry) .. "/" .. WeaponBuild.LookKey(entry)
	if key ~= self.key then
		self.key = key
		if self.content then
			self.content:Destroy()
			self.content, self.amount, self.rarity, self.detail = nil, nil, nil, nil
		end
		if entry then
			self:_showItem(entry)
		end
	end
	if self.amount then
		self.amount.Text = (entry.amount or 1) > 1 and "x" .. entry.amount or ""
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
	local text = label(self.frame, number, 11, Enum.Font.GothamBold)
	text.Position = UDim2.new(0, 5, 1, -17)
	text.Size = UDim2.fromOffset(14, 14)
	text.TextColor3 = UiKit.TEXT_DIM
	text.TextStrokeTransparency = 0.5
	text.ZIndex = 3
end

function ItemSlot:SetHint(hint)
	self.stripes = UiKit.stripes(self.frame, EMPTY_STRIPES)
	local text = label(self.frame, hint, 9, Enum.Font.GothamBold)
	text.Position = UDim2.new(0, 0, 1, -14)
	text.Size = UDim2.new(1, 0, 0, 12)
	text.TextXAlignment = Enum.TextXAlignment.Center
	text.TextColor3 = UiKit.TEXT_DIM
	text.TextTransparency = 0.25
	text.TextStrokeTransparency = 0.6
	text.ZIndex = 3
	self.hint = text
	self:_update()
end

function ItemSlot:SetWide()
	self.isWide = true
end

function ItemSlot:SetDetail(detail)
	if not self.content then
		return
	end
	if not self.detail then
		local text = label(self.content, "", 12, Enum.Font.GothamBold)
		text.Position = UDim2.new(0, 0, 1, -19)
		text.Size = UDim2.new(1, -6, 0, 15)
		text.TextXAlignment = Enum.TextXAlignment.Right
		text.TextStrokeTransparency = 0.5
		text.ZIndex = 2
		self.detail = text
	end
	self.detail.Text = detail or ""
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
		stroke.Color = self.selected and rarity and UiKit.TEXT or lit and rarity.color or accent or LINE
		stroke.Transparency = (lit or accent) and 0 or 0.4
		stroke.Thickness = 1
	end
	self.frame.BackgroundTransparency = lit and LIT or self.entry and FULL or EMPTY
	if self.hint then
		self.hint.Visible = not (self.entry and self.isWide)
		self.stripes.Visible = not self.entry
	end
end

function ItemSlot:_showItem(entry)
	local item = ItemCatalog.ITEMS[entry.id]
	local _, rarity = ItemCatalog.TierRarity(entry)
	local color, accent = rarity.color, rarity.accent
	local content = create("Frame", self.frame, {
		Name = "Item",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
	})

	-- The rarity shines from a corner. The rarities with an accent fill the whole slot, blending
	-- their two colours.
	local glow = create("Frame", content, {
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Color3.new(1, 1, 1),
		BorderSizePixel = 0,
	})
	create("UIGradient", glow, {
		Rotation = 45,
		Color = ColorSequence.new(accent or color, color),
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, accent and 0.45 or 0.75),
			NumberSequenceKeypoint.new(0.5, accent and 0.75 or 0.95),
			NumberSequenceKeypoint.new(1, accent and 0.35 or 1),
		}),
	})

	-- To tell it at a glance.
	local corner = create("Frame", content, {
		Size = UDim2.fromOffset(CORNER, CORNER),
		BackgroundColor3 = accent or color,
		BorderSizePixel = 0,
	})
	create("UIGradient", corner, {
		Rotation = 45,
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.499, 0),
			NumberSequenceKeypoint.new(0.5, 1),
			NumberSequenceKeypoint.new(1, 1),
		}),
	})

	local size = self.frame.Size
	local icon = self.isWide and ItemIcon.NewWide(content, entry.id, size.X.Offset / size.Y.Offset, entry)
		or ItemIcon.New(content, entry.id, entry)
	if icon and self.isWide then
		icon.AnchorPoint = Vector2.new(0.5, 0.5)
		icon.Position = UDim2.fromScale(0.5, 0.54)
		icon.Size = WIDE_ICON
		local name = label(content, item.name, 11, Enum.Font.GothamBold)
		name.Position = UDim2.fromOffset(0, 4)
		name.Size = UDim2.new(1, -6, 0, 14)
		name.TextXAlignment = Enum.TextXAlignment.Right
		name.TextStrokeTransparency = 0.5
		name.ZIndex = 2
	elseif icon then
		icon.AnchorPoint = Vector2.new(0.5, 0.5)
		icon.Position = UDim2.fromScale(0.5, 0.5)
		icon.Size = UDim2.fromScale(0.92, 0.92)
	else
		local name = label(content, item.name, 10, Enum.Font.GothamBold)
		name.Size = UDim2.fromScale(1, 1)
		name.TextWrapped = true
		name.TextXAlignment = Enum.TextXAlignment.Center
	end
	local amount = label(content, "", 11, Enum.Font.GothamBold)
	amount.Position = UDim2.fromOffset(0, 3)
	amount.Size = UDim2.new(1, -5, 0, 13)
	amount.TextXAlignment = Enum.TextXAlignment.Right
	amount.TextStrokeTransparency = 0.5

	self.content, self.amount, self.rarity = content, amount, rarity
end

-- Diagonal stripes and a padlock, all drawn with frames.
function ItemSlot:_showPadlock()
	local stripes = UiKit.stripes(self.frame, LOCKED_STRIPES)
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
	UiKit.round(shackle, 4)
	create("UIStroke", shackle, { Color = UiKit.TEXT_DIM, Thickness = 2 })
	local body = create("Frame", icon, {
		Position = UDim2.fromOffset(0, 9),
		Size = UDim2.fromOffset(16, 11),
		BackgroundColor3 = UiKit.TEXT_DIM,
		BorderSizePixel = 0,
	})
	UiKit.round(body, 3)
	self.padlock = stripes
end

return ItemSlot
