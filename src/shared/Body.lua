--[[
	Body (ModuleScript, shared)

	The body everybody has, players and zombies: an R15 one, with elbows, knees and a waist, that
	looks like the classic R6: it is made of blocks, and as big.

		local joints = Body.FindJoints(character)  -- { [a name of JOINTS] = Motor6D }, or nil if one is missing
		Body.Pose(joints.Neck, cframe, scale)      -- For one frame, over its position at rest.
		Body.Reach("RightArm", target, pole)       -- -> the poses of its two joints, for its end to
			-- be at `target`. Both points are seen from the part that holds the limb (see LIMBS).

	Places are in studs, from the middle of a body of the normal size that stands still, looking
	to -Z. Poses have those same axes (X to the right, Y up) and turn around the joint:
	CFrame.Angles(math.rad(90), 0, 0) raises an arm to the front, bends an elbow or lifts a toe, and
	the opposite bends a knee.
]]

local Body = {}

Body.GROUND = -3

-- The middle of each part.
local REST = {
	HumanoidRootPart = Vector3.zero,
	LowerTorso = Vector3.new(0, -0.8, 0),
	UpperTorso = Vector3.new(0, 0.2, 0),
	Head = Vector3.new(0, 1.5, 0),
}
-- from: the part that holds it. part: the one that it moves. at: where it is.
local JOINTS = {
	Root = { from = "HumanoidRootPart", part = "LowerTorso", at = Vector3.new(0, -1, 0) },
	Waist = { from = "LowerTorso", part = "UpperTorso", at = Vector3.new(0, -0.6, 0) },
	Neck = { from = "UpperTorso", part = "Head", at = Vector3.new(0, 1, 0) },
}
-- joints: from the body to the end of the limb. upper, lower: how long it is down to the elbow or
-- the knee, and from there to the palm or the ankle. bend: to which side.
local LIMBS = {}
local PALM = -0.88 -- The height of it.

for side, sign in pairs({ Right = 1, Left = -1 }) do
	local function part(name, x, y)
		REST[side .. name] = Vector3.new(sign * x, y, 0)
	end
	local function joint(name, from, to, x, y)
		JOINTS[side .. name] = { from = from, part = side .. to, at = Vector3.new(sign * x, y, 0) }
	end
	part("UpperArm", 1.5, 0.369)
	part("LowerArm", 1.5, -0.224)
	part("Hand", 1.5, -0.85)
	part("UpperLeg", 0.5, -1.421)
	part("LowerLeg", 0.5, -2.201)
	part("Foot", 0.5, -2.85)
	joint("Shoulder", "UpperTorso", "UpperArm", 1.5, 0.763)
	joint("Elbow", side .. "UpperArm", "LowerArm", 1.5, 0.035)
	joint("Wrist", side .. "LowerArm", "Hand", 1.5, -0.725)
	joint("Hip", "LowerTorso", "UpperLeg", 0.5, -1)
	joint("Knee", side .. "UpperLeg", "LowerLeg", 0.5, -1.822)
	joint("Ankle", side .. "LowerLeg", "Foot", 0.5, -2.748)

	local function heightOf(name)
		return JOINTS[side .. name].at.Y
	end
	LIMBS[side .. "Arm"] = {
		joints = { side .. "Shoulder", side .. "Elbow", side .. "Wrist" },
		upper = heightOf("Shoulder") - heightOf("Elbow"),
		lower = heightOf("Elbow") - PALM,
		bend = 1,
	}
	LIMBS[side .. "Leg"] = {
		joints = { side .. "Hip", side .. "Knee", side .. "Ankle" },
		upper = heightOf("Hip") - heightOf("Knee"),
		lower = heightOf("Knee") - heightOf("Ankle"),
		bend = -1,
	}
end

Body.REST, Body.JOINTS, Body.LIMBS = REST, JOINTS, LIMBS

-- Puts the parts of a body in their place, and joins them.
function Body.Join(character)
	for name, position in pairs(REST) do
		character[name].CFrame = CFrame.new(position)
	end
	for name, info in pairs(JOINTS) do
		local joint = Instance.new("Motor6D")
		joint.Name = name
		joint.Part0, joint.Part1 = character[info.from], character[info.part]
		joint.C0 = CFrame.new(info.at - REST[info.from])
		joint.C1 = CFrame.new(info.at - REST[info.part])
		joint.Parent = joint.Part1
	end
end

function Body.FindJoints(character)
	local joints = {}
	for name, info in pairs(JOINTS) do
		local part = character:FindFirstChild(info.part)
		local joint = part and part:FindFirstChild(name)
		if not joint or not joint:IsA("Motor6D") then
			return nil
		end
		joints[name] = joint
	end
	return joints
end

function Body.Pose(joint, pose, scale)
	if scale and scale ~= 1 then
		pose = pose.Rotation + pose.Position * scale
	end
	joint.Transform = pose
	return joint.Transform
end

-- For a limb that starts at `from`, made of two parts of those lengths, to reach for `target` with
-- its elbow or its knee towards `pole`, a direction. `bend`: as in LIMBS. If it is too far, the
-- whole limb slides out up to `slide` studs.
function Body.Bend(from, upper, lower, bend, target, pole, slide)
	local offset = target - from
	local distance = offset.Magnitude
	if distance < 0.01 then
		return CFrame.identity, CFrame.identity
	end
	local direction = offset / distance
	local out = direction * math.clamp(distance - upper - lower, 0, slide or 0)
	local span = math.clamp(distance, math.abs(upper - lower) + 0.05, upper + lower - 0.001)

	local side = pole - direction * pole:Dot(direction)
	if side.Magnitude < 0.01 then
		side = direction:Cross(Vector3.xAxis)
	end
	side = side.Unit
	local cosine = (upper * upper + span * span - lower * lower) / (2 * upper * span)
	local along = direction * cosine + side * math.sqrt(math.max(0, 1 - cosine * cosine))
	local x, y = side:Cross(direction) * bend, -along
	local inside = math.acos(math.clamp((upper * upper + lower * lower - span * span) / (2 * upper * lower), -1, 1))
	return CFrame.fromMatrix(out, x, y, x:Cross(y)), CFrame.Angles(bend * (math.pi - inside), 0, 0)
end

function Body.Reach(name, target, pole, slide)
	local limb = LIMBS[name]
	return Body.Bend(JOINTS[limb.joints[1]].at, limb.upper, limb.lower, limb.bend, target, pole, slide)
end

return Body
