--[[
	Ragdoll (ModuleScript, server only)

	Bodies that fall limp when they die, instead of in pieces. For R6 bodies whose humanoid has
	BreakJointsOnDeath turned off (see Avatar).

		Ragdoll.Watch(character)
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local R6 = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("R6"))

local Ragdoll = {}

-- How far each joint bends and twists, in degrees.
local LIMITS = {
	Neck = { bend = 35, twist = 45 },
	RightArm = { bend = 100, twist = 60 }, LeftArm = { bend = 100, twist = 60 },
	RightLeg = { bend = 75, twist = 20 }, LeftLeg = { bend = 75, twist = 20 },
}

-- What makes it lose its balance, or it could stay on its feet: radians per second...
local TOPPLE_SPIN = 3.5
local MOVING = 2 -- ...towards where it was going, at that many studs per second or more.

local random = Random.new()

local function loosen(joint, limits)
	local part0, part1 = joint.Part0, joint.Part1
	if not part0 or not part1 then
		return
	end
	local attachment0, attachment1 = Instance.new("Attachment"), Instance.new("Attachment")
	attachment0.CFrame, attachment1.CFrame = joint.C0, joint.C1
	attachment0.Parent, attachment1.Parent = part0, part1
	local socket = Instance.new("BallSocketConstraint")
	socket.Attachment0, socket.Attachment1 = attachment0, attachment1
	socket.LimitsEnabled = true
	socket.UpperAngle = limits.bend
	socket.TwistLimitsEnabled = true
	socket.TwistLowerAngle, socket.TwistUpperAngle = -limits.twist, limits.twist
	socket.Parent = part1
	joint.Enabled = false
	part1.CanCollide = true
end

-- Its limbs do not collide with one another, or the arms would prop the body up.
local function keepApart(character)
	local parts = {}
	for _, name in pairs(R6.PARTS) do
		local part = character:FindFirstChild(name)
		for _, other in ipairs(parts) do
			local apart = Instance.new("NoCollisionConstraint")
			apart.Part0, apart.Part1 = part, other
			apart.Parent = part
		end
		table.insert(parts, part)
	end
end

local function fall(character)
	local joints = R6.FindJoints(character)
	if not joints then
		return
	end
	for name, limits in pairs(LIMITS) do
		loosen(joints[name], limits)
	end
	keepApart(character)
	for _, part in ipairs(character:GetChildren()) do
		if part:IsA("BasePart") and part:CanSetNetworkOwnership() then
			part:SetNetworkOwner(nil)
		end
	end

	local torso = joints.Neck.Part0
	local toward = torso.AssemblyLinearVelocity * Vector3.new(1, 0, 1)
	if toward.Magnitude < MOVING then
		local angle = random:NextNumber(0, 2 * math.pi)
		toward = Vector3.new(math.cos(angle), 0, math.sin(angle))
	end
	torso.AssemblyAngularVelocity += Vector3.yAxis:Cross(toward.Unit) * TOPPLE_SPIN
end

function Ragdoll.Watch(character)
	local humanoid = character:WaitForChild("Humanoid", 10)
	if humanoid then
		humanoid.Died:Once(function()
			fall(character)
		end)
	end
end

return Ragdoll
