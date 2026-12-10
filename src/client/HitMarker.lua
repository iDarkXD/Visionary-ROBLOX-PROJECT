--[[
	HitMarker (ModuleScript, client only)

	The mark in the middle of the screen when the player hurts something: white, or red if that
	was the end of it. It is bigger for hits in the head.

		HitMarker.Show(isHead, isDead)
]]

local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create = UiKit.create

local HitMarker = {}

local SECONDS, DEAD_SECONDS = 0.22, 0.45
local SIZE, HEAD_SIZE = 9, 13 -- Pixels.
local GAP = 7
local WHITE, RED = Color3.fromRGB(250, 250, 250), Color3.fromRGB(255, 60, 50)

local gui
local current

local function newMark(size, color)
	local mark = create("CanvasGroup", gui, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(64, 64),
		BackgroundTransparency = 1,
	})
	for _, corner in ipairs({ Vector2.new(1, 1), Vector2.new(-1, 1), Vector2.new(1, -1), Vector2.new(-1, -1) }) do
		local offset = corner * (GAP + size / 2) * 0.71
		local line = create("Frame", mark, {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.new(0.5, offset.X, 0.5, offset.Y),
			Size = UDim2.fromOffset(size, 2),
			Rotation = corner.X * corner.Y * 45,
			BackgroundColor3 = color,
			BorderSizePixel = 0,
		})
		create("UIStroke", line, { Color = Color3.new(), Transparency = 0.6, Thickness = 1 })
	end
	return mark
end

function HitMarker.Show(isHead, isDead)
	gui = gui or create("ScreenGui", Players.LocalPlayer:WaitForChild("PlayerGui"), {
		Name = "VisionaryHitMarker",
		ResetOnSpawn = false,
		ScreenInsets = Enum.ScreenInsets.None,
	})
	if current then
		current:Destroy()
	end
	local mark = newMark(isHead and HEAD_SIZE or SIZE, isDead and RED or WHITE)
	current = mark
	local fade = TweenService:Create(mark, TweenInfo.new(isDead and DEAD_SECONDS or SECONDS, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
		GroupTransparency = 1,
	})
	fade.Completed:Once(function()
		if current == mark then
			current = nil
		end
		mark:Destroy()
	end)
	fade:Play()
end

return HitMarker
