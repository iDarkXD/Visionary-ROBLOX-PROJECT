--[[
	SurvivalHud (ModuleScript, client only)

	Above the health and stamina (see Hud): food, water and body temperature, and a tag for each
	thing that is wrong (bleeding, infection...). Also what blindness looks like. The values are the
	player's attributes (see SurvivalCatalog).

		local survival = SurvivalHud.New(vitalsPanel)
		survival:Place(isTouch)  -- Above the panel; with touch, at its side.
		survival:Update()        -- Each frame.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local SurvivalCatalog = require(Shared:WaitForChild("SurvivalCatalog"))
local Theme = require(Shared:WaitForChild("Theme"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create = UiKit.create

local SurvivalHud = {}
SurvivalHud.__index = SurvivalHud

local GAP = 6
local METER_HEIGHT, TAG_HEIGHT = 26, 20
local TOUCH_WIDTH = 300
local BLIND_FADE = 1.5 -- Seconds, at the end, that the eyes take to clear.
local BLIND_BLUR = 28
local WATER = Color3.fromRGB(90, 180, 240)
local COLD, HOT = Color3.fromRGB(110, 190, 255), Color3.fromRGB(255, 130, 60)

local player = Players.LocalPlayer
local get = SurvivalCatalog.Get

local function newMeter(parent, title, order)
	local meter = create("Frame", parent, {
		Name = title,
		LayoutOrder = order,
		Size = UDim2.new(1 / 3, -GAP * 2 / 3, 1, 0),
		BackgroundColor3 = Theme.CHARCOAL,
		BackgroundTransparency = Theme.HUD_TRANSPARENCY,
		BorderSizePixel = 0,
	})
	UiKit.outline(meter, Theme.BORDER, 0.2, 1)
	local name = UiKit.label(meter, title, 11, Theme.FONT_TECH)
	name.Position = UDim2.fromOffset(7, 0)
	name.Size = UDim2.new(0.5, -7, 1, -3)
	name.TextColor3 = Theme.MUTED
	local value = UiKit.label(meter, "", 17, Theme.FONT_DISPLAY)
	value.Position = UDim2.new(0.5, 0, 0, 0)
	value.Size = UDim2.new(0.5, -7, 1, -3)
	value.TextXAlignment = Enum.TextXAlignment.Right
	local fill = create("Frame", meter, {
		Name = "Fill",
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.fromScale(0, 1),
		Size = UDim2.new(1, 0, 0, 2),
		BorderSizePixel = 0,
	})
	return { value = value, fill = fill, title = name }
end

local function newTag(parent, order)
	local tag = create("TextLabel", parent, {
		LayoutOrder = order,
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, TAG_HEIGHT),
		BackgroundColor3 = Theme.CHARCOAL,
		BackgroundTransparency = Theme.HUD_TRANSPARENCY,
		BorderSizePixel = 0,
		Font = Theme.FONT_TECH,
		TextSize = 10,
		Visible = false,
	})
	create("UIPadding", tag, { PaddingLeft = UDim.new(0, 7), PaddingRight = UDim.new(0, 7) })
	return tag, UiKit.outline(tag, Theme.BORDER, 0.1, 1)
end

function SurvivalHud.New(vitalsPanel)
	local self = setmetatable({}, SurvivalHud)
	self.frame = create("Frame", vitalsPanel, {
		Name = "Survival",
		BackgroundTransparency = 1,
		Size = UDim2.new(1, 0, 0, METER_HEIGHT + GAP + TAG_HEIGHT),
	})
	self.layout = create("UIListLayout", self.frame, {
		FillDirection = Enum.FillDirection.Vertical,
		SortOrder = Enum.SortOrder.LayoutOrder,
		Padding = UDim.new(0, GAP),
	})
	local tags = create("Frame", self.frame, { Name = "Conditions", LayoutOrder = 1, BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, TAG_HEIGHT) })
	create("UIListLayout", tags, { FillDirection = Enum.FillDirection.Horizontal, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 4) })
	local meters = create("Frame", self.frame, { Name = "Meters", LayoutOrder = 2, BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, METER_HEIGHT) })
	create("UIListLayout", meters, { FillDirection = Enum.FillDirection.Horizontal, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, GAP) })
	self.food = newMeter(meters, "FOOD", 1)
	self.water = newMeter(meters, "WATER", 2)
	self.temp = newMeter(meters, "TEMP", 3)
	self.tags = {}
	for index, name in ipairs(SurvivalCatalog.ORDER) do
		local tag, stroke = newTag(tags, index)
		self.tags[name] = { label = tag, stroke = stroke }
	end

	self.alert = UiKit.label(self.frame, "", 12, Theme.FONT_TECH)
	self.alert.Name = "WorldEvent"
	self.alert.Size = UDim2.new(1, 0, 0, TAG_HEIGHT)
	self.alert.BackgroundColor3 = Theme.CHARCOAL
	self.alert.BackgroundTransparency = 0.2
	self.alert.BorderSizePixel = 0
	self.alert.TextXAlignment = Enum.TextXAlignment.Center
	self.alert.LayoutOrder = 0
	self.alert.Visible = false
	-- Blindness: everything white and blurred.
	self.blindGui = create("ScreenGui", player:WaitForChild("PlayerGui"), {
		Name = "VisionaryBlind",
		ResetOnSpawn = false,
		IgnoreGuiInset = true,
		ScreenInsets = Enum.ScreenInsets.None,
		DisplayOrder = 3,
		Enabled = false,
	})
	self.whiteout = create("Frame", self.blindGui, {
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Color3.fromRGB(245, 245, 240),
		BorderSizePixel = 0,
	})
	self.blur = create("BlurEffect", workspace.CurrentCamera, { Name = "Blindness", Size = 0, Enabled = false })
	return self
end

function SurvivalHud:Place(isTouch)
	if isTouch then
		self.frame.AnchorPoint = Vector2.new(0, 0)
		self.frame.Position = UDim2.new(1, GAP, 0, 0)
		self.frame.Size = UDim2.fromOffset(TOUCH_WIDTH, METER_HEIGHT + GAP + TAG_HEIGHT)
		self.layout.VerticalAlignment = Enum.VerticalAlignment.Top
	else
		self.frame.AnchorPoint = Vector2.new(0, 1)
		self.frame.Position = UDim2.fromOffset(0, -GAP)
		self.frame.Size = UDim2.new(1, 0, 0, METER_HEIGHT + GAP + TAG_HEIGHT)
		self.layout.VerticalAlignment = Enum.VerticalAlignment.Bottom
	end
end

local function showMeter(meter, text, share, color)
	meter.value.Text = text
	meter.value.TextColor3 = color
	meter.fill.Size = UDim2.new(math.clamp(share, 0, 1), 0, 0, 2)
	meter.fill.BackgroundColor3 = color
end

-- Amber when low, red when empty.
local function levelColor(value, usual)
	if value <= 0 then
		return Theme.RED
	elseif value < SurvivalCatalog.LOW then
		return Theme.AMBER
	end
	return usual
end

function SurvivalHud:_updateTags()
	local blindLeft = get(player, "BlindUntil") - workspace:GetServerTimeNow()
	for name, tag in pairs(self.tags) do
		local info = SurvivalCatalog.CONDITIONS[name]
		local text
		if name == "Bleeding" then
			local level = get(player, "Bleeding")
			text = level > 0 and (level >= 2 and info.heavy or info.name)
		elseif name == "Blindness" then
			text = blindLeft > 0 and info.name
		elseif name == "Fracture" then
			text = get(player, "Fracture") > 0 and info.name
		else
			local value = get(player, name)
			text = value >= info.from and ("%s %d%%"):format(info.name, math.floor(value))
		end
		tag.label.Visible = text ~= nil and text ~= false
		if tag.label.Visible then
			tag.label.Text = string.upper(text)
			tag.label.TextColor3 = info.color
			tag.stroke.Color = info.color
		end
	end
	return blindLeft
end

function SurvivalHud:_updateBlindness(blindLeft)
	local strength = blindLeft > 0 and math.min(1, blindLeft / BLIND_FADE) or 0
	self.blindGui.Enabled = strength > 0
	self.whiteout.BackgroundTransparency = 1 - strength * 0.96
	self.blur.Enabled = strength > 0
	self.blur.Size = BLIND_BLUR * strength
	if self.blur.Parent ~= workspace.CurrentCamera then
		self.blur.Parent = workspace.CurrentCamera
	end
end

function SurvivalHud:Update()
	local hunger, thirst, temp = get(player, "Hunger"), get(player, "Thirst"), get(player, "BodyTemp")
	showMeter(self.food, ("%d"):format(math.ceil(hunger)), hunger / SurvivalCatalog.FULL, levelColor(hunger, Theme.GREEN))
	showMeter(self.water, ("%d"):format(math.ceil(thirst)), thirst / SurvivalCatalog.FULL, levelColor(thirst, WATER))
	local tempColor = temp < SurvivalCatalog.FREEZING and Theme.RED or temp < SurvivalCatalog.COLD and COLD
		or temp > SurvivalCatalog.BURNING and Theme.RED or temp > SurvivalCatalog.HOT and HOT or Theme.BONE
	local title = self.temp.title
	title.Text = temp < SurvivalCatalog.FREEZING and "HYPO" or temp > SurvivalCatalog.BURNING and "HEAT"
		or temp < SurvivalCatalog.COLD and "COLD" or temp > SurvivalCatalog.HOT and "HOT" or "TEMP"
	title.TextColor3 = title.Text == "TEMP" and Theme.MUTED or tempColor
	-- The bar is full at 37 degrees, and empty 4 away.
	showMeter(self.temp, ("%.1f°"):format(temp), 1 - math.abs(temp - SurvivalCatalog.BODY_TEMP) / 4, tempColor)
	local moon = workspace:GetAttribute("BloodMoon")
	local rain = player:GetAttribute("FalloutRain")
	local stage = player:GetAttribute("MutationStage") or 0
	local alert = moon and "BLOOD MOON" or rain and "RADIOACTIVE RAIN" or ""
	if stage > 0 then
		local pending = #(player:GetAttribute("MutationPath") or "") < stage
		alert ..= (alert ~= "" and "  /  " or "") .. "MUTATION " .. stage .. (pending and "  +" or "")
	end
	self.alert.Visible = alert ~= ""
	self.alert.Text = alert
	self.alert.TextColor3 = rain and Theme.GREEN or moon and Theme.RED or Theme.AMBER
	self:_updateBlindness(self:_updateTags())
end

return SurvivalHud
