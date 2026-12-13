--[[
	Ragdoll (ModuleScript, server only)

	Bodies that fall limp when they die, instead of in pieces. For those whose humanoid has
	BreakJointsOnDeath turned off (see Avatar).

		Ragdoll.Watch(character, poseOf)
			-- poseOf: optional. When it dies, it says where some limbs are, if they are not at rest:
			-- nil, or a list of { joint name (see Body), rotation around the joint }, from the body
			-- outwards. The clients may have shown them like that, while the server never moved them.
]]

local PhysicsService = game:GetService("PhysicsService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Body = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Body"))

local Ragdoll = {}

-- How far each joint goes, in degrees: those that go to all sides, how much they bend and twist...
local SOCKETS = {
	Waist = { bend = 25, twist = 25 },
	Neck = { bend = 35, twist = 45 },
	Shoulder = { bend = 100, twist = 60 },
	Hip = { bend = 75, twist = 20 },
}
-- ...and those that only go to one, from how much to how much. The rest stay as they are.
local HINGES = { Elbow = { 0, 130 }, Knee = { -130, 0 } }

-- What makes it lose its balance, or it could stay on its feet: radians per second...
local TOPPLE_SPIN = 3.5
local MOVING = 2 -- ...towards where it was going, at that many studs per second or more.

-- The limbs of a body do not collide with one another, or the arms would prop it up.
local GROUP = "Limp"
PhysicsService:RegisterCollisionGroup(GROUP)
PhysicsService:CollisionGroupSetCollidable(GROUP, GROUP, false)

local DOWN = CFrame.Angles(0, 0, -math.pi / 2) -- Sockets bend away from their X axis.

local random = Random.new()

local function loosen(joint, constraint, axes)
	local part0, part1 = joint.Part0, joint.Part1
	if not part0 or not part1 then
		return
	end
	local attachment0, attachment1 = Instance.new("Attachment"), Instance.new("Attachment")
	attachment0.CFrame, attachment1.CFrame = joint.C0 * axes, joint.C1 * axes
	attachment0.Parent, attachment1.Parent = part0, part1
	constraint.Attachment0, constraint.Attachment1 = attachment0, attachment1
	constraint.LimitsEnabled = true
	constraint.Parent = part1
	joint.Enabled = false
end

-- The limbs where they were seen, before they fall: each part turned around its joint, with all
-- that hangs from it.
local function pose(joints, list)
	for _, entry in ipairs(list) do
		local joint = joints[entry[1]]
		if joint and joint.Part0 and joint.Part1 then
			joint.Enabled = false
			joint.Part1.CFrame = joint.Part0.CFrame * joint.C0 * entry[2] * joint.C1:Inverse()
		end
	end
end

local function fall(character, poseOf)
	local joints = Body.FindJoints(character)
	if not joints then
		return
	end
	local list = poseOf and poseOf()
	if list then
		pose(joints, list)
	end
	for name, joint in pairs(joints) do
		local kind = name:gsub("^Right", ""):gsub("^Left", "")
		local limits, range = SOCKETS[kind], HINGES[kind]
		if limits then
			local socket = Instance.new("BallSocketConstraint")
			socket.UpperAngle = limits.bend
			socket.TwistLimitsEnabled = true
			socket.TwistLowerAngle, socket.TwistUpperAngle = -limits.twist, limits.twist
			loosen(joint, socket, DOWN)
		elseif range then
			local hinge = Instance.new("HingeConstraint")
			hinge.LowerAngle, hinge.UpperAngle = range[1], range[2]
			loosen(joint, hinge, CFrame.identity)
		end
	end
	for name in pairs(Body.REST) do
		local part = character:FindFirstChild(name)
		if part then
			part.CollisionGroup = GROUP
			part.CanCollide = name ~= "HumanoidRootPart"
			if part:CanSetNetworkOwnership() then
				part:SetNetworkOwner(nil)
			end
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

function Ragdoll.Watch(character, poseOf)
	local humanoid = character:WaitForChild("Humanoid", 10)
	if humanoid then
		humanoid.Died:Once(function()
			fall(character, poseOf)
		end)
	end
end

return Ragdoll
