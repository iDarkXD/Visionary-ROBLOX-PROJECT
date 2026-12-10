--[[
	Spring (ModuleScript, client only)

	A value that goes to its goal as if a spring pulled it: late, and a little too far. It can be
	a number or a Vector3.

		local spring = Spring.New(Vector3.zero, 120, 14)  -- start, stiffness, damping
		spring.goal = Vector3.yAxis
		spring.speed += push                              -- A blow.
		local value = spring:Update(deltaTime)
]]

local Spring = {}
Spring.__index = Spring

local STEP = 1 / 120 -- Small, or stiff springs would fly off when the game stutters.
local MAX_TIME = 0.1

function Spring.New(start, stiffness, damping)
	return setmetatable({
		value = start,
		goal = start,
		speed = start * 0,
		stiffness = stiffness,
		damping = damping,
	}, Spring)
end

function Spring:Update(deltaTime)
	local left = math.min(deltaTime, MAX_TIME)
	while left > 0 do
		local step = math.min(left, STEP)
		self.speed += ((self.goal - self.value) * self.stiffness - self.speed * self.damping) * step
		self.value += self.speed * step
		left -= step
	end
	return self.value
end

return Spring
