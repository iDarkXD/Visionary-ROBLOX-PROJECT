--[[
	TouchControls (ModuleScript, client only)

	The buttons of touch screens, around the one that Roblox has to jump. They do the same as the
	keys (see Inputs).

		TouchControls.Start(isInControl)  -- isInControl() says when to show them.
		TouchControls.GetLeft() -> pixels from the left of the screen to the first of those buttons
]]

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Inputs = require(script.Parent:WaitForChild("Inputs"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create = UiKit.create

local TouchControls = {}

-- Roblox's button to jump: where its middle is, from the bottom right corner, and its size. There
-- are two, for small screens (those whose shorter side is up to SMALL_SCREEN pixels) and large ones.
local SMALL_SCREEN = 500
local SMALL_JUMP = { middle = Vector2.new(-60, -55), size = 70 }
local LARGE_JUMP = { middle = Vector2.new(-110, -150), size = 120 }

-- Where each button is from that one, and its size; all of it in times its size.
local AROUND_JUMP = {
	{ action = "Attack", text = "ATTACK", at = Vector2.new(-1.35, -0.8), size = 1.15 },
	{ action = "Aim", text = "AIM", at = Vector2.new(0.05, -2.2), size = 0.82 },
	{ action = "Crouch", text = "CROUCH", at = Vector2.new(0, -1.22), size = 0.82 },
	{ action = "Dive", text = "DIVE", at = Vector2.new(-0.85, -1.72), size = 0.82 },
	{ action = "Run", text = "RUN", at = Vector2.new(-1.85, -1.72), size = 0.82 },
	{ action = "Reload", text = "RELOAD", at = Vector2.new(-2.5, -0.95), size = 0.82 },
}
-- And these, from the top right corner, in pixels.
local TOP_SIZE = 48
local AT_THE_TOP = {
	{ action = "Inventory", text = "BAG", at = Vector2.new(-38, 36) },
	{ action = "View", text = "VIEW", at = Vector2.new(-96, 36) },
}

local left = math.huge -- Where the ones around the jump button start: see GetLeft.

local function newButton(gui, info, corner)
	local isAttack = info.action == "Attack"
	local button = create("TextButton", gui, {
		Name = info.action,
		AnchorPoint = Vector2.new(0.5, 0.5),
		Text = info.text,
		TextSize = 10,
		Font = UiKit.FONT_TECH,
		TextColor3 = isAttack and UiKit.GOLD or UiKit.TEXT,
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.35,
		Selectable = false,
	})
	create("UICorner", button, { CornerRadius = UDim.new(1, 0) })
	UiKit.outline(button, isAttack and UiKit.GOLD or UiKit.LINE, 0.25, isAttack and 1.5 or 1)
	Inputs.AddButton(info.action, button)
	return function(offset, size)
		button.Position = UDim2.new(1, offset.X, corner, offset.Y)
		button.Size = UDim2.fromOffset(size, size)
	end
end

function TouchControls.GetLeft()
	return left
end

function TouchControls.Start(isInControl)
	local gui = create("ScreenGui", Players.LocalPlayer:WaitForChild("PlayerGui"), {
		Name = "VisionaryTouchControls",
		ResetOnSpawn = false,
		Enabled = false,
	})
	for _, info in ipairs(AT_THE_TOP) do
		newButton(gui, info, 0)(info.at, TOP_SIZE)
	end
	local placers = {}
	for index, info in ipairs(AROUND_JUMP) do
		placers[index] = newButton(gui, info, 1)
	end
	local function place()
		local screen = gui.AbsoluteSize
		local jump = math.min(screen.X, screen.Y) <= SMALL_SCREEN and SMALL_JUMP or LARGE_JUMP
		left = math.huge
		for index, info in ipairs(AROUND_JUMP) do
			local middle, size = jump.middle + info.at * jump.size, info.size * jump.size
			placers[index](middle, size)
			left = math.min(left, screen.X + middle.X - size / 2)
		end
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	place()
	RunService.Heartbeat:Connect(function()
		gui.Enabled = Inputs.IsTouch() and isInControl()
	end)
end

return TouchControls
