--[[
	ScreenEffects (ModuleScript, client only)

	What the body feels, on the screen (besides HurtEffect's red edges):
		Frost       cold (see SurvivalCatalog: BodyTemp under COLD): frosted edges, colours go pale
		            and blue; heat, a warm tint.
		Blood       bleeding: drops run down the screen, more often if it is heavy; a hard blow
		            splashes a few.
		Heartbeat   little health left: the heart is heard, faster the less there is, and the
		            edges darken with each beat.

		ScreenEffects.Start()

	TODO: decision pending. The heartbeat sound is a free one of the Creator Store (HEARTBEAT_ID).
]]

local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")

local SurvivalCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("SurvivalCatalog"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create = UiKit.create

local ScreenEffects = {}

local FROST_COLOR = Color3.fromRGB(215, 235, 255)
local FROST_DEPTH, FROST_OPACITY = 0.2, 0.55
local FROST_FROM = SurvivalCatalog.COLD + 0.5 -- Degrees: it starts a little before the cold tires.
local COLD_TINT, HEAT_TINT = Color3.fromRGB(205, 225, 255), Color3.fromRGB(255, 228, 200)
local COLD_SATURATION = -0.35
local HEAT_FROM = SurvivalCatalog.HOT - 0.5
local EASE = 2 -- How fast the frost and the tint follow the body, a second.

local BLOOD = Color3.fromRGB(105, 6, 6)
local DROP_EVERY = { 2.2, 0.8 } -- Seconds between drops: light, heavy bleeding.
local DROP_SECONDS = 4.5
local DROP_SIZE = { 0.06, 0.13 } -- Share of the screen's height.
local DROP_SHAPE = 0.4 -- Width for its height.
local DROP_SLIDE = 0.12 -- Share of the screen it runs down, in its life.
local SPLASH_HIT, SPLASH_DROPS = 12, 4 -- A blow this hard splashes this many.

local HEARTBEAT_ID = "rbxassetid://6202853067"
local HEART_FROM = 0.35 -- Share of the health.
local HEART_VOLUME = { 0.25, 0.9 }
local HEART_SPEED = { 0.9, 1.5 } -- Of the sound, from HEART_FROM down to nothing.
local BEATS = { 1.1, 2.2 } -- A second, to darken the edges in time.
local BEAT_OPACITY = 0.45

-- Where each edge is, its size, and the rotation of its gradient: it begins at the border.
local function edgesOf(depth)
	return {
		{ Vector2.new(0, 0), UDim2.fromScale(depth, 1), 0 },
		{ Vector2.new(1, 0), UDim2.fromScale(depth, 1), 180 },
		{ Vector2.new(0, 0), UDim2.fromScale(1, depth), 90 },
		{ Vector2.new(0, 1), UDim2.fromScale(1, depth), 270 },
	}
end

local player = Players.LocalPlayer
local get = SurvivalCatalog.Get
local random = Random.new()

local function newEdges(gui, color, depth)
	local frames = {}
	for _, edge in ipairs(edgesOf(depth)) do
		local frame = create("Frame", gui, {
			AnchorPoint = edge[1],
			Position = UDim2.fromScale(edge[1].X, edge[1].Y),
			Size = edge[2],
			BackgroundColor3 = color,
			BackgroundTransparency = 1,
			BorderSizePixel = 0,
		})
		create("UIGradient", frame, { Rotation = edge[3], Transparency = NumberSequence.new(0, 1) })
		table.insert(frames, frame)
	end
	return frames
end

local function setEdges(frames, opacity)
	for _, frame in ipairs(frames) do
		frame.BackgroundTransparency = 1 - opacity
	end
end

local function lerp(range, share)
	return range[1] + (range[2] - range[1]) * share
end

-- A drop of blood near an edge of the screen, that runs down and fades.
local function addDrop(layer)
	local size = random:NextNumber(DROP_SIZE[1], DROP_SIZE[2])
	local nearLeft = random:NextNumber() < 0.5
	local x = nearLeft and random:NextNumber(0, 0.22) or random:NextNumber(0.78, 1)
	local y = random:NextNumber(0, 0.7)
	local drop = create("Frame", layer, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(x, y),
		Size = UDim2.fromScale(size, size),
		BackgroundColor3 = BLOOD,
		BackgroundTransparency = 0.25,
		BorderSizePixel = 0,
	})
	-- A thin streak, faint where it began and heavy at the drop.
	create("UIAspectRatioConstraint", drop, { AspectRatio = DROP_SHAPE, DominantAxis = Enum.DominantAxis.Height })
	create("UICorner", drop, { CornerRadius = UDim.new(0.5, 0) })
	create("UIGradient", drop, {
		Rotation = 90,
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.55, 0.55),
			NumberSequenceKeypoint.new(1, 0),
		}),
	})
	return { frame = drop, born = os.clock(), x = x, y = y }
end

function ScreenEffects.Start()
	local gui = create("ScreenGui", player:WaitForChild("PlayerGui"), {
		Name = "VisionaryScreenEffects",
		ResetOnSpawn = false,
		DisplayOrder = -2, -- Under HurtEffect's red, and everything else.
		IgnoreGuiInset = true,
		ScreenInsets = Enum.ScreenInsets.None,
	})
	local frost = newEdges(gui, FROST_COLOR, FROST_DEPTH)
	local beat = newEdges(gui, Color3.new(0, 0, 0), FROST_DEPTH)
	local layer = create("Frame", gui, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
	local tint = create("ColorCorrectionEffect", Lighting, { Name = "VisionaryBody", Enabled = false })
	local heart = create("Sound", SoundService, {
		Name = "VisionaryHeartbeat",
		SoundId = HEARTBEAT_ID,
		Looped = true,
		Volume = 0,
	})

	local drops = {}
	local nextDrop = 0
	local cold, heat = 0, 0

	local function splash()
		for _ = 1, SPLASH_DROPS do
			table.insert(drops, addDrop(layer))
		end
	end
	local function watchCharacter(character)
		local humanoid = character:WaitForChild("Humanoid", 10)
		if not humanoid then
			return
		end
		local health = humanoid.Health
		humanoid.HealthChanged:Connect(function(newHealth)
			if health - newHealth >= SPLASH_HIT then
				splash()
			end
			health = newHealth
		end)
	end

	RunService.RenderStepped:Connect(function(deltaTime)
		local now = os.clock()
		local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		local alive = humanoid ~= nil and humanoid.Health > 0

		-- Frost, and the tint of the cold or the heat.
		local temp = get(player, "BodyTemp")
		local coldGoal = alive and math.clamp((FROST_FROM - temp) / (FROST_FROM - SurvivalCatalog.FREEZING), 0, 1) or 0
		local heatGoal = alive and math.clamp((temp - HEAT_FROM) / (SurvivalCatalog.BURNING - HEAT_FROM), 0, 1) or 0
		local ease = math.min(1, EASE * deltaTime)
		cold += (coldGoal - cold) * ease
		heat += (heatGoal - heat) * ease
		setEdges(frost, cold * FROST_OPACITY)
		tint.Enabled = cold > 0.01 or heat > 0.01
		if tint.Enabled then
			local white = Color3.new(1, 1, 1)
			tint.TintColor = white:Lerp(COLD_TINT, cold):Lerp(HEAT_TINT, heat)
			tint.Saturation = COLD_SATURATION * cold + 0.1 * heat
		end

		-- Blood.
		local bleeding = alive and get(player, "Bleeding") or 0
		if bleeding > 0 and now >= nextDrop then
			nextDrop = now + DROP_EVERY[math.min(bleeding, 2)] * random:NextNumber(0.7, 1.3)
			table.insert(drops, addDrop(layer))
		end
		for index = #drops, 1, -1 do
			local drop = drops[index]
			local age = (now - drop.born) / DROP_SECONDS
			if age >= 1 or not alive then
				drop.frame:Destroy()
				table.remove(drops, index)
			else
				drop.frame.Position = UDim2.fromScale(drop.x, drop.y + DROP_SLIDE * age)
				drop.frame.BackgroundTransparency = 0.25 + 0.75 * age * age
			end
		end

		-- The heart.
		local share = humanoid and humanoid.Health / math.max(humanoid.MaxHealth, 1) or 1
		local fear = alive and math.clamp(1 - share / HEART_FROM, 0, 1) or 0
		if fear > 0 then
			if not heart.IsPlaying then
				heart:Play()
			end
			heart.Volume = lerp(HEART_VOLUME, fear)
			heart.PlaybackSpeed = lerp(HEART_SPEED, fear)
			local pulse = math.max(0, math.sin(now * math.pi * 2 * lerp(BEATS, fear))) ^ 4
			setEdges(beat, pulse * BEAT_OPACITY * (0.4 + 0.6 * fear))
		else
			if heart.IsPlaying then
				heart:Stop()
			end
			setEdges(beat, 0)
		end
	end)
	player.CharacterAdded:Connect(watchCharacter)
	if player.Character then
		task.spawn(watchCharacter, player.Character)
	end
end

return ScreenEffects
