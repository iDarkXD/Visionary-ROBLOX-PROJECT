--[[
	ItemSlot (ModuleScript, client only)

	Tactical Decay inventory/stash/hotbar item slot with real 3D ViewportFrame previews,
	3px left military rarity bar + progressive glow (Rare+ only), Michroma slot index,
	Oswald quantity readout, and Hazard Amber selection frame + 2px top accent bar.

		local slot = ItemSlot.New(parent)
		slot.frame                    -- The TextButton: place it and connect to it.
		slot:SetEntry(entry)          -- { id, amount?, rarity? }, or nil to empty it.
		slot:SetLocked(locked)        -- Stripes and a padlock.
		slot:SetSelected(selected)
		slot:SetTarget(isTarget)      -- true / false while dragging: can it be dropped here? nil otherwise.
		slot:SetNumber("1")           -- Top-left corner in Michroma (Amber when selected).
		slot:SetRole("PRIMARY")       -- Bottom-right role tag on wide hotbar slots.
		slot:SetHint("Helmet")        -- What goes there, below. Over stripes while it is empty.
		slot:SetWide()                -- Wider than tall: item lies horizontally with 3D preview.
		slot:SetDetail("8 / 36")      -- Bottom-right detail readout.
		slot:Reveal(delay)            -- Pop-in reveal animation.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Theme = require(Shared:WaitForChild("Theme"))
local WeaponBuild = require(Shared:WaitForChild("WeaponBuild"))
local ItemIcon = require(script.Parent:WaitForChild("ItemIcon"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label, outline = UiKit.create, UiKit.label, UiKit.outline

local ItemSlot = {}
ItemSlot.__index = ItemSlot

local EMPTY_STRIPES, LOCKED_STRIPES = 0.9, 0.82
local EMPTY = Theme.SLOT_EMPTY_TRANSPARENCY
local FULL = Theme.SLOT_FULL_TRANSPARENCY
local LIT = Theme.SLOT_LIT_TRANSPARENCY
local WIDE_ICON = UDim2.fromScale(0.9, 0.84)
local REVEAL_SECONDS = 0.35

function ItemSlot.New(parent)
	local frame = create("TextButton", parent, {
		Name = "Empty",
		Text = "",
		AutoButtonColor = false,
		BackgroundColor3 = Theme.CHARCOAL,
		BorderSizePixel = 0,
	})
	local topAccent = create("Frame", frame, {
		Name = "SelectedAccent",
		Size = UDim2.new(1, 0, 0, 2),
		BackgroundColor3 = Theme.AMBER,
		BorderSizePixel = 0,
		Visible = false,
		ZIndex = 5,
	})
	local self = setmetatable({
		frame = frame,
		stroke = outline(frame, Theme.GUNMETAL, 0.15, 1),
		topAccent = topAccent,
	}, ItemSlot)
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
	local key = entry and entry.id .. "/" .. (entry.rarity or "") .. "/" .. WeaponBuild.LookKey(entry)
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
		local count = entry and entry.amount or 1
		self.amount.Text = count > 1 and ("x" .. count) or ""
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
	if self.selected == selected then
		return
	end
	self.selected = selected
	self:_update()
end

function ItemSlot:SetTarget(isTarget)
	if self.target == isTarget then
		return
	end
	self.target = isTarget
	self:_update()
end

function ItemSlot:SetNumber(number)
	if not self.numberLabel then
		local text = label(self.frame, number, 10, Theme.FONT_TECH)
		text.Name = "SlotNumber"
		text.Position = UDim2.fromOffset(6, 3)
		text.Size = UDim2.fromOffset(20, 14)
		text.TextColor3 = Theme.MUTED
		text.TextStrokeTransparency = 0.65
		text.ZIndex = 4
		self.numberLabel = text
	else
		self.numberLabel.Text = number
	end
	self:_update()
end

function ItemSlot:SetRole(roleText)
	if not self.roleLabel then
		local text = label(self.frame, "", 10, Theme.FONT_BODY)
		text.Name = "RoleTag"
		text.Position = UDim2.new(0, 6, 1, -15)
		text.Size = UDim2.new(1, -12, 0, 12)
		text.TextXAlignment = Enum.TextXAlignment.Right
		text.TextColor3 = Theme.MUTED
		text.TextTransparency = 0.15
		text.TextStrokeTransparency = 0.65
		text.ZIndex = 4
		self.roleLabel = text
	end
	self.roleLabel.Text = string.upper(roleText or "")
	self:_update()
end

function ItemSlot:SetHint(hint)
	self.stripes = UiKit.stripes(self.frame, EMPTY_STRIPES)
	local text = label(self.frame, string.upper(hint), 10, Theme.FONT_BODY)
	text.Name = "Hint"
	text.Position = UDim2.new(0, 4, 1, -15)
	text.Size = UDim2.new(1, -8, 0, 12)
	text.TextXAlignment = Enum.TextXAlignment.Center
	text.TextColor3 = Theme.MUTED
	text.TextTransparency = 0.2
	text.TextStrokeTransparency = 0.65
	text.ZIndex = 4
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
		local text = label(self.content, "", 12, Theme.FONT_BODY)
		text.Name = "Detail"
		text.Position = UDim2.new(0, 0, 1, -17)
		text.Size = UDim2.new(1, -6, 0, 14)
		text.TextXAlignment = Enum.TextXAlignment.Right
		text.TextColor3 = Theme.BONE
		text.TextStrokeTransparency = 0.55
		text.ZIndex = 4
		self.detail = text
	end
	self.detail.Text = detail or ""
	if self.roleLabel then
		self.roleLabel.Visible = (detail == nil or detail == "")
	end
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
		stroke.Color, stroke.Transparency, stroke.Thickness = Theme.AMBER, 0, self.hovered and 2.5 or 1.5
		self.topAccent.Visible = false
	elseif self.selected then
		stroke.Color, stroke.Transparency, stroke.Thickness = Theme.AMBER, 0, 1.5
		self.topAccent.Visible = true
	elseif lit then
		stroke.Color, stroke.Transparency, stroke.Thickness = rarity.color, 0.1, 1
		self.topAccent.Visible = false
	elseif accent then
		stroke.Color, stroke.Transparency, stroke.Thickness = accent, 0.2, 1
		self.topAccent.Visible = false
	elseif self.entry then
		stroke.Color, stroke.Transparency, stroke.Thickness = Theme.BORDER, 0.2, 1
		self.topAccent.Visible = false
	else
		stroke.Color, stroke.Transparency, stroke.Thickness = Theme.GUNMETAL, 0.2, 1
		self.topAccent.Visible = false
	end

	self.frame.BackgroundColor3 = self.selected and Theme.PANEL or Theme.CHARCOAL
	self.frame.BackgroundTransparency = lit and LIT or self.entry and FULL or EMPTY

	if self.numberLabel then
		self.numberLabel.TextColor3 = self.selected and Theme.AMBER or Theme.MUTED
	end
	if self.roleLabel then
		local hasDetail = self.detail and self.detail.Text ~= ""
		self.roleLabel.Visible = not hasDetail
		self.roleLabel.TextColor3 = self.selected and Theme.BONE or Theme.MUTED
	end
	if self.hint then
		self.hint.Visible = not (self.entry and self.isWide)
		self.stripes.Visible = not self.entry
	end
end

function ItemSlot:_showItem(entry)
	local item = ItemCatalog.ITEMS[entry.id]
	local rarityName = entry.rarity or item.rarity
	local rarity = ItemCatalog.RARITIES[rarityName]
	local color, accent = rarity.color, rarity.accent
	local glowStrength = Theme.RARITY_GLOW[rarityName] or 0

	local content = create("Frame", self.frame, {
		Name = "Item",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		ClipsDescendants = true,
	})

	-- Military 3px left rarity tag + progressive glow (Rare+ only; Common/Uncommon stay matte).
	UiKit.rarityBar(content, color, glowStrength, accent)

	local size = self.frame.Size
	local aspect = size.Y.Offset > 0 and (size.X.Offset / size.Y.Offset) or 1.88
	local icon = self.isWide and ItemIcon.NewWide(content, entry.id, aspect, entry)
		or ItemIcon.New(content, entry.id, entry)
	if icon and self.isWide then
		icon.AnchorPoint = Vector2.new(0.5, 0.5)
		icon.Position = UDim2.fromScale(0.52, 0.48)
		icon.Size = WIDE_ICON
		icon.ZIndex = 2
	elseif icon then
		icon.AnchorPoint = Vector2.new(0.5, 0.5)
		icon.Position = UDim2.fromScale(0.52, 0.48)
		icon.Size = UDim2.fromScale(0.86, 0.86)
		icon.ZIndex = 2
	else
		local name = label(content, string.upper(item.name), 11, Theme.FONT_BODY)
		name.Position = UDim2.fromOffset(6, 4)
		name.Size = UDim2.new(1, -10, 1, -8)
		name.TextWrapped = true
		name.TextXAlignment = Enum.TextXAlignment.Center
		name.ZIndex = 2
	end

	-- Quantity (xN) at bottom-right in Oswald Display font.
	local amount = label(content, "", 14, Theme.FONT_DISPLAY)
	amount.Name = "Amount"
	amount.Position = UDim2.new(0, 0, 1, -19)
	amount.Size = UDim2.new(1, -5, 0, 17)
	amount.TextXAlignment = Enum.TextXAlignment.Right
	amount.TextColor3 = Theme.BONE
	amount.TextStrokeTransparency = 0.55
	amount.ZIndex = 4

	self.content, self.amount, self.rarity = content, amount, rarity
end

-- Sharp Tactical Decay padlock for locked vault/inventory slots.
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
		Size = UDim2.fromOffset(8, 12),
		BackgroundTransparency = 1,
	})
	create("UIStroke", shackle, { Color = Theme.MUTED, Thickness = 2 })
	create("Frame", icon, {
		Position = UDim2.fromOffset(0, 9),
		Size = UDim2.fromOffset(16, 11),
		BackgroundColor3 = Theme.MUTED,
		BorderSizePixel = 0,
	})
	self.padlock = stripes
end

return ItemSlot
