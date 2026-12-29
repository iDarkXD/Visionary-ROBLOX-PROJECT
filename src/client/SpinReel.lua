--[[
	SpinReel (ModuleScript, client only)

	A row of cards that runs sideways until one of them, the prize, stops in the middle.

		local reel = SpinReel.New(parent, { size (Vector2, of the row), card (Vector2, of each one) })
		reel.frame
		reel.isSpinning
		reel:Fill(newItem)                  -- newItem() -> one of the cards: { icon, name, note, color,
			-- sparks (how many it throws if it is the prize) }.
		reel:Spin(prize, newItem, onEnd)    -- prize: the card that it stops at.
		reel:Skip()                         -- To the end.
		reel:Destroy()
]]

local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local StarrySky = require(script.Parent:WaitForChild("StarrySky"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local SpinReel = {}
SpinReel.__index = SpinReel

local GAP = 8 -- Between the cards.
local CARDS = 42 -- The ones that go by.
local SPIN_SECONDS, SETTLE_SECONDS = 5.2, 0.35
local OFF = 0.36 -- It does not stop right in the middle of the card, at first: the most that it misses by.
local EDGE = 0.16 -- The share of each side where the cards fade.
local WON_SCALE, SHADE = 1.08, 0.45
local SPARK_SECONDS = 0.9
-- Sounds that come with Roblox.
local TICK, WON = "rbxasset://sounds/clickfast.wav", "rbxasset://sounds/electronicpingshort.wav"
local TICK_APART = 0.04 -- Seconds.

local function newSound(parent, id, volume)
	return create("Sound", parent, { SoundId = id, Volume = volume })
end

function SpinReel.New(parent, info)
	local size = info.size
	local self = setmetatable({
		frame = create("Frame", parent, { Name = "Reel", Size = UDim2.fromOffset(size.X, size.Y), BackgroundTransparency = 1 }),
		size = size,
		card = info.card,
		step = info.card.X + GAP,
		side = math.ceil(size.X / 2 / (info.card.X + GAP)) + 1, -- How many are seen beside the middle one.
		items = {},
		cards = {},
		middle = 1, -- The number of the one in the middle.
		isSpinning = false,
		random = Random.new(),
	}, SpinReel)
	self.glow = create("ImageLabel", self.frame, { -- Behind the cards.
		Name = "Glow",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(size.Y * 2.6, size.Y * 2.6),
		BackgroundTransparency = 1,
		Image = StarrySky.GLOW,
		ImageTransparency = 1,
	})
	self.window = create("CanvasGroup", self.frame, {
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
	})
	create("UIGradient", self.window, {
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(EDGE, 0),
			NumberSequenceKeypoint.new(1 - EDGE, 0),
			NumberSequenceKeypoint.new(1, 1),
		}),
	})
	self.row = create("Frame", self.window, { Name = "Row", Size = UDim2.fromScale(0, 1), BackgroundTransparency = 1 })
	for number, arrow in ipairs({ "▼", "▲" }) do
		local mark = label(self.frame, arrow, 14, UiKit.FONT_TECH)
		mark.TextColor3 = UiKit.GOLD
		mark.AnchorPoint = Vector2.new(0.5, 0.5)
		mark.Position = UDim2.fromScale(0.5, number - 1)
		mark.Size = UDim2.fromOffset(20, 14)
		mark.TextXAlignment = Enum.TextXAlignment.Center
	end
	self.tick, self.won = newSound(self.frame, TICK, 0.25), newSound(self.frame, WON, 0.4)
	return self
end

function SpinReel:Destroy()
	self:_stop()
	self.frame:Destroy()
end

------------------------------------------------------------------------------- The cards

function SpinReel:_newCard(number, item)
	local size = self.card
	local card = create("Frame", self.row, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.new(0, (number - 1) * self.step, 0.5, 0),
		Size = UDim2.fromOffset(size.X, size.Y),
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.25,
		BorderSizePixel = 0,
	})
	-- Its colour comes up from the bottom.
	local wash = create("Frame", card, {
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = item.color,
		BorderSizePixel = 0,
	})
	create("UIGradient", wash, { Rotation = 90, Transparency = NumberSequence.new(1, 0.55) })
	create("Frame", card, {
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.fromScale(0, 1),
		Size = UDim2.new(1, 0, 0, 3),
		BackgroundColor3 = item.color,
		BorderSizePixel = 0,
	})
	local function text(content, textSize, font, y, height, color)
		local part = label(card, content, textSize, font)
		part.Position = UDim2.new(0, 4, y, 0)
		part.Size = UDim2.new(1, -8, height, 0)
		part.TextXAlignment = Enum.TextXAlignment.Center
		part.TextColor3 = color
	end
	text(item.icon, math.floor(size.Y * 0.3), UiKit.FONT_DISPLAY, 0.1, 0.42, UiKit.TEXT)
	text(string.upper(item.name), 15, UiKit.FONT_DISPLAY, 0.56, 0.16, UiKit.TEXT)
	text(item.note, 13, UiKit.FONT_BODY, 0.73, 0.16, item.color)
	local shade = create("Frame", card, {
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
	})
	local scale = create("UIScale", card, {})
	return { frame = card, shade = shade, scale = scale }
end

function SpinReel:_show(items, middle)
	self.row:ClearAllChildren()
	self.items, self.cards = items, {}
	for number, item in ipairs(items) do
		self.cards[number] = self:_newCard(number, item)
	end
	self.middle = middle
	self.glow.ImageTransparency = 1
	self:_moveTo(middle)
end

-- To have there, in the middle, a number of card, with decimals.
function SpinReel:_moveTo(number)
	self.row.Position = UDim2.fromOffset(self.size.X / 2 - (number - 1) * self.step, 0)
end

function SpinReel:Fill(newItem)
	self:_stop()
	local items = {}
	for number = 1, self.side * 2 + 1 do
		items[number] = newItem()
	end
	self:_show(items, self.side + 1)
end

------------------------------------------------------------------------------- Running

function SpinReel:_stop()
	if self.connection then
		self.connection:Disconnect()
		self.connection = nil
	end
	self.isSpinning = false
end

-- Sparks, from the middle.
function SpinReel:_celebrate(color, amount)
	local frame, random = self.frame, self.random
	local info = TweenInfo.new(SPARK_SECONDS, Enum.EasingStyle.Quart, Enum.EasingDirection.Out)
	for _ = 1, amount do
		local size = random:NextInteger(14, 34)
		local spark = create("ImageLabel", frame, {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromOffset(size, size),
			BackgroundTransparency = 1,
			Image = StarrySky.FLARE,
			ImageColor3 = color:Lerp(Color3.new(1, 1, 1), random:NextNumber(0, 0.6)),
			ZIndex = 3,
		})
		local angle = random:NextNumber(0, 2 * math.pi)
		local distance = self.size.Y * random:NextNumber(0.5, 1.3)
		local tween = TweenService:Create(spark, info, {
			Position = UDim2.new(0.5, math.cos(angle) * distance * 1.6, 0.5, math.sin(angle) * distance * 0.7),
			ImageTransparency = 1,
		})
		tween.Completed:Once(function()
			spark:Destroy()
		end)
		tween:Play()
	end
end

function SpinReel:_finish()
	self:_stop()
	self:_moveTo(self.middle)
	local item = self.items[self.middle]
	local info = TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
	for number, card in ipairs(self.cards) do
		if number == self.middle then
			UiKit.outline(card.frame, item.color, 0).Thickness = 2
			TweenService:Create(card.scale, info, { Scale = WON_SCALE }):Play()
		elseif math.abs(number - self.middle) <= self.side then
			TweenService:Create(card.shade, info, { BackgroundTransparency = SHADE }):Play()
		end
	end
	self.glow.ImageColor3 = item.color
	TweenService:Create(self.glow, info, { ImageTransparency = 0.2 }):Play()
	self:_celebrate(item.color, item.sparks)
	self.won:Play()
	self.onEnd()
end

function SpinReel:Spin(prize, newItem, onEnd)
	-- It goes on from the cards that are in sight.
	local items = {}
	for number = self.middle - self.side, self.middle + self.side do
		table.insert(items, self.items[number] or newItem())
	end
	local from = self.side + 1
	local to = from + CARDS
	for number = #items + 1, to + self.side do
		items[number] = number == to and prize or newItem()
	end
	self:_stop()
	self:_show(items, to)
	self:_moveTo(from)

	self.isSpinning, self.onEnd = true, onEnd
	local stop = to + self.random:NextNumber(-OFF, OFF)
	local startedAt, passed, tickedAt = os.clock(), from, 0
	self.connection = RunService.RenderStepped:Connect(function()
		local now = os.clock()
		local time = now - startedAt
		local place
		if time < SPIN_SECONDS then
			local amount = TweenService:GetValue(time / SPIN_SECONDS, Enum.EasingStyle.Quart, Enum.EasingDirection.Out)
			place = from + (stop - from) * amount
		elseif time < SPIN_SECONDS + SETTLE_SECONDS then
			local amount = TweenService:GetValue((time - SPIN_SECONDS) / SETTLE_SECONDS, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
			place = stop + (to - stop) * amount
		else
			self:_finish()
			return
		end
		self:_moveTo(place)
		-- A click for each card that goes by.
		local nearest = math.round(place)
		if nearest ~= passed then
			passed = nearest
			if now - tickedAt > TICK_APART and time < SPIN_SECONDS then
				tickedAt = now
				self.tick:Play()
			end
		end
	end)
end

function SpinReel:Skip()
	if self.isSpinning then
		self:_finish()
	end
end

return SpinReel
