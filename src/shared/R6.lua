--[[
	R6 (ModuleScript, shared)

	The body everybody has, players and zombies: Roblox's classic one, six blocks held together
	by six joints.

		local joints = R6.FindJoints(character)  -- { Root, Neck, RightArm... }, or nil if one is missing
		R6.Pose(joints.RightArm, cframe)         -- For one frame, over its position at rest.
		R6.Reach("RightArm", target, length)     -- The cframe that makes a limb reach for a point.

	Poses are in the space of the part that holds the limb, with its usual axes (X to the right,
	Y up, -Z ahead), and turn around the joint: CFrame.Angles(math.rad(90), 0, 0) raises an arm to
	the front.
]]

local R6 = {}

-- part: the one that holds the joint. at: where the joint is in it. pivot: where the limb
-- seems to turn, which for R6 is not the same: its joints are at the edge of the limbs.
local JOINTS = {
	Root = { part = "HumanoidRootPart", joint = "RootJoint", at = Vector3.zero, pivot = Vector3.zero },
	Neck = { part = "Torso", joint = "Neck", at = Vector3.new(0, 1, 0), pivot = Vector3.new(0, 1, 0) },
	RightArm = { part = "Torso", joint = "Right Shoulder", at = Vector3.new(1, 0.5, 0), pivot = Vector3.new(1.5, 0.5, 0) },
	LeftArm = { part = "Torso", joint = "Left Shoulder", at = Vector3.new(-1, 0.5, 0), pivot = Vector3.new(-1.5, 0.5, 0) },
	RightLeg = { part = "Torso", joint = "Right Hip", at = Vector3.new(1, -1, 0), pivot = Vector3.new(0.5, -1, 0) },
	LeftLeg = { part = "Torso", joint = "Left Hip", at = Vector3.new(-1, -1, 0), pivot = Vector3.new(-0.5, -1, 0) },
}
R6.JOINTS = JOINTS

-- The parts, from the names of the joints that move them.
R6.PARTS = {
	Root = "Torso", Neck = "Head",
	RightArm = "Right Arm", LeftArm = "Left Arm", RightLeg = "Right Leg", LeftLeg = "Left Leg",
}

local DOWN = -Vector3.yAxis
local AROUND, AROUND_BACK = {}, {} -- Moves that make a pose turn around the pivot, and not around the joint.
for name, info in pairs(JOINTS) do
	AROUND[name] = CFrame.new(info.pivot - info.at)
	AROUND_BACK[name] = AROUND[name]:Inverse()
end

function R6.FindJoints(character)
	local joints = {}
	for name, info in pairs(JOINTS) do
		local part = character:FindFirstChild(info.part)
		local joint = part and part:FindFirstChild(info.joint)
		if not joint or not joint:IsA("Motor6D") then
			return nil
		end
		joints[name] = joint
	end
	return joints
end

-- A turn around the pivot of that joint, as a pose.
function R6.Turn(name, rotation)
	return AROUND[name] * rotation * AROUND_BACK[name]
end

-- The pose of a limb that points from its pivot to `target`. If the target is nearer or farther
-- than `length` the limb slides along itself, in or out of the body, as if it had an elbow or a
-- knee. It slides `inMost` studs at most, or `outMost`.
function R6.Reach(name, target, length, inMost, outMost)
	local offset = target - JOINTS[name].pivot
	local distance = offset.Magnitude
	if distance < 0.01 then
		return CFrame.identity
	end
	local direction = offset / distance
	local slide = math.clamp(distance - length, -inMost, outMost)
	return R6.Turn(name, CFrame.new(direction * slide) * CFrame.fromRotationBetweenVectors(DOWN, direction))
end

-- Poses a joint. What Roblox calls its Transform is the same, seen from the joint's own axes.
function R6.Pose(joint, pose)
	local axes = joint.C0.Rotation
	local transform = axes:Inverse() * pose * axes
	joint.Transform = transform
	return joint.Transform
end

return R6
