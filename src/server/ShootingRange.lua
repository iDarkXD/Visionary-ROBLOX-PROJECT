--[[
	ShootingRange (ModuleScript, server only)

	Where players practise: in the parts tagged "ShootingRange" shooting does not spend ammo (see
	Magazines), and the models tagged "Target" fall backwards when they are hit (see Combat), around
	their pivot, and stand up again.

		ShootingRange.IsIn(player)
		ShootingRange.Hit(part) -> whether it is of a target that was up, whether in its middle
]]

local CollectionService = game:GetService("CollectionService")
local TweenService = game:GetService("TweenService")

local ShootingRange = {}

local RANGE_TAG, TARGET_TAG = "ShootingRange", "Target"
local BULLSEYE = "Bullseye" -- The name of the part in the middle.
local FALL = TweenInfo.new(0.22, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
local RISE = TweenInfo.new(0.5, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local FALL_ANGLE = -84
local DOWN_SECONDS = 2.5

local isDown = {} -- [target] = true

function ShootingRange.IsIn(player)
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	if not root then
		return false
	end
	for _, range in ipairs(CollectionService:GetTagged(RANGE_TAG)) do
		local point, half = range.CFrame:PointToObjectSpace(root.Position), range.Size / 2
		if math.abs(point.X) < half.X and math.abs(point.Y) < half.Y and math.abs(point.Z) < half.Z then
			return true
		end
	end
	return false
end

local function turn(target, up, angle, info)
	local value = Instance.new("NumberValue")
	value.Value = angle == 0 and FALL_ANGLE or 0
	value.Changed:Connect(function(degrees)
		target:PivotTo(up * CFrame.Angles(math.rad(degrees), 0, 0))
	end)
	local tween = TweenService:Create(value, info, { Value = angle })
	tween:Play()
	tween.Completed:Wait()
	value:Destroy()
end

local function knockDown(target)
	local up = target:GetPivot()
	isDown[target] = true
	turn(target, up, FALL_ANGLE, FALL)
	task.wait(DOWN_SECONDS)
	turn(target, up, 0, RISE)
	target:PivotTo(up)
	isDown[target] = nil
end

function ShootingRange.Hit(part)
	local target = typeof(part) == "Instance" and part:FindFirstAncestorOfClass("Model")
	if not target or not CollectionService:HasTag(target, TARGET_TAG) or isDown[target] then
		return false, false
	end
	task.spawn(knockDown, target)
	return true, part.Name == BULLSEYE
end

return ShootingRange
