--[[
	ProgressRing (ModuleScript, client only)

	A circle that is drawn little by little, to show how much is left of something.

		local ring = ProgressRing.New(parent, diameter, color)
		ring.frame      -- Place it.
		ring:Set(0.25)  -- From 0 to 1.
]]

local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create = UiKit.create

local ProgressRing = {}
ProgressRing.__index = ProgressRing

local THICKNESS = 5

local function circle(parent, position, diameter, color, transparency)
	local frame = create("Frame", parent, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = position,
		Size = UDim2.fromOffset(diameter, diameter),
		BackgroundTransparency = 1,
	})
	create("UICorner", frame, { CornerRadius = UDim.new(1, 0) })
	return create("UIStroke", frame, { Color = color, Thickness = THICKNESS, Transparency = transparency })
end

-- A window to one half of the circle: to the right (side 1) or to the left (-1). Returns the
-- gradient that hides half of the circle; turning it lets the window see more or less of the rest.
local function half(parent, side, diameter, color)
	local window = create("Frame", parent, {
		AnchorPoint = Vector2.new(side > 0 and 0 or 1, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(diameter / 2 + THICKNESS, diameter + 2 * THICKNESS),
		BackgroundTransparency = 1,
		ClipsDescendants = true,
	})
	local stroke = circle(window, UDim2.fromScale(side > 0 and 0 or 1, 0.5), diameter, color, 0)
	return create("UIGradient", stroke, {
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.499, 0),
			NumberSequenceKeypoint.new(0.5, 1),
			NumberSequenceKeypoint.new(1, 1),
		}),
	})
end

function ProgressRing.New(parent, diameter, color)
	local frame = create("Frame", parent, {
		Name = "Ring",
		Size = UDim2.fromOffset(diameter, diameter),
		BackgroundTransparency = 1,
	})
	circle(frame, UDim2.fromScale(0.5, 0.5), diameter, UiKit.LINE, 0.75)
	local self = setmetatable({
		frame = frame,
		right = half(frame, 1, diameter, color),
		left = half(frame, -1, diameter, color),
	}, ProgressRing)
	self:Set(0)
	return self
end

function ProgressRing:Set(progress)
	local angle = math.clamp(progress, 0, 1) * 360
	self.right.Rotation = math.min(angle, 180)
	self.left.Rotation = math.max(angle, 180)
end

return ProgressRing
