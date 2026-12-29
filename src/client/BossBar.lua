--[[
	BossBar (ModuleScript, client only)

	The health of a boss, at the top of the screen (see Juggernauts and Worms).

		BossBar.New(name, title, options?) -> bar
			-- name: of its ScreenGui. options: { top (pixels), marks (shares of the health with a line on them) }
		bar.Update(humanoid?, deltaTime)  -- Each frame. Without one, it is not shown.
]]

local Players = game:GetService("Players")

local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local BossBar = {}

local SIZE, TOP = Vector2.new(420, 40), 62 -- Under the sign of the fights (see Hud).
local COLOR = UiKit.WARNING
local RESPONSE = 10
local DESIGN_HEIGHT, MIN_SCALE, MAX_SCALE = 600, 0.75, 1.5

function BossBar.New(name, title, options)
	options = options or {}
	local gui = create("ScreenGui", Players.LocalPlayer:WaitForChild("PlayerGui"), {
		Name = name,
		ResetOnSpawn = false,
		Enabled = false,
		ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets,
	})
	local frame = create("Frame", gui, {
		AnchorPoint = Vector2.new(0.5, 0),
		Size = UDim2.fromOffset(SIZE.X, SIZE.Y),
		BackgroundTransparency = 1,
	})
	local scale = create("UIScale", frame, {})
	local function fit()
		scale.Scale = math.clamp(gui.AbsoluteSize.Y / DESIGN_HEIGHT, MIN_SCALE, MAX_SCALE)
		frame.Position = UDim2.new(0.5, 0, 0, (options.top or TOP) * scale.Scale)
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()
	local sign = label(frame, title, 20, UiKit.FONT_DISPLAY)
	sign.Size = UDim2.new(1, 0, 0, 22)
	sign.TextXAlignment = Enum.TextXAlignment.Center
	sign.TextColor3 = UiKit.WARNING
	sign.TextStrokeTransparency = 0.5
	local track = create("Frame", frame, {
		Position = UDim2.fromOffset(0, 26),
		Size = UDim2.new(1, 0, 0, 12),
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.2,
		BorderSizePixel = 0,
	})
	UiKit.outline(track, UiKit.WARNING, 0.3, 1)
	local fill = create("Frame", track, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = COLOR, BorderSizePixel = 0 })
	for _, share in ipairs(options.marks or {}) do
		create("Frame", track, {
			Position = UDim2.new(share, -1, 0, 0),
			Size = UDim2.new(0, 2, 1, 0),
			BackgroundColor3 = UiKit.DARK,
			BorderSizePixel = 0,
			ZIndex = 2,
		})
	end

	local bar, shown, seen = {}, 1, nil
	function bar.Update(humanoid, deltaTime)
		gui.Enabled = humanoid ~= nil
		if humanoid then
			local health = humanoid.Health / math.max(humanoid.MaxHealth, 1)
			shown = seen == humanoid and shown + (health - shown) * (1 - math.exp(-RESPONSE * deltaTime)) or health
			seen = humanoid
			fill.Size = UDim2.fromScale(math.clamp(shown, 0, 1), 1)
		end
	end
	return bar
end

return BossBar
