--[[
	HitReactions (ModuleScript, client only)

	What a body does when it is hit, over anything else that it is doing: it gives way to where it
	is pushed, around the place where it was hit. A shot is short and sharp, and moves above all the
	part that it hits; a blow or a blast takes the whole body with it. Several in a row add up. The
	server says what has hit it (see HitMarks).

		local state = HitReactions.New()
		HitReactions.Hit(state, body)               -- With the attributes that its character has now.
		HitReactions.Apply(state, body, deltaTime)  -- On each frame, after everything else.
		HitReactions.Force(character) -> how strong its last hit was: about 1
]]

local Spring = require(script.Parent.Parent:WaitForChild("Spring"))
local BodyMoves = require(script.Parent:WaitForChild("BodyMoves"))

local HitReactions = {}

-- How much each thing gives way, in degrees or studs, to a hit of force 1.
local GIVES = {
	Shot = {
		chest = 13,
		twist = 17,
		head = 7,
		headHit = 40,
		arm = 12,
		armHit = 62,
		hips = 0.12,
		drop = 0.06,
		buckle = 0.42,
	},
	Blow = {
		chest = 24,
		twist = 20,
		head = 20,
		headHit = 46,
		arm = 34,
		armHit = 58,
		hips = 0.4,
		drop = 0.16,
		buckle = 0.45,
	},
	Blast = {
		chest = 32,
		twist = 8,
		head = 26,
		headHit = 34,
		arm = 60,
		armHit = 60,
		hips = 0.6,
		drop = 0.22,
		buckle = 0.22,
	},
}
local GIANT = 0.3 -- What the Juggernaut feels of it.
local MOST_ANGLE, MOST_SHIFT = 60, 0.85 -- However many they are.
local STILL = 0.02
local LEANING = 22 -- Degrees that the hips lean for each stud that they move, or go down to a side.
-- Stiffness and damping. The head goes back before the chest, and the arms after it.
local SPRINGS = {
	chest = { 100, 11 },
	head = { 190, 15 },
	hips = { 75, 10.5 },
	Right = { 90, 10 },
	Left = { 90, 10 },
}

-- The speed for a spring to get as far as 1 before it comes back.
local function speedFor(stiffness, damping)
	local pace = math.sqrt(stiffness)
	local ratio = damping / (2 * pace)
	return pace * math.exp(ratio / math.sqrt(1 - ratio * ratio) * math.acos(ratio))
end

local PUSH = {}
for name, info in pairs(SPRINGS) do
	PUSH[name] = speedFor(info[1], info[2])
end

local function limit(vector, most)
	return vector.Magnitude > most and vector.Unit * most or vector
end

-- A turn around that vector, as many degrees as it is long.
local function around(vector)
	local angle = vector.Magnitude
	return angle > 1e-3 and CFrame.fromAxisAngle(vector / angle, math.rad(angle)) or CFrame.identity
end

function HitReactions.New()
	local state = { active = false }
	for name, info in pairs(SPRINGS) do
		state[name] = Spring.New(Vector3.zero, info[1], info[2])
	end
	return state
end

function HitReactions.Force(character)
	local damage = character:GetAttribute("HitDamage") or 10
	return math.min(1.6, 0.6 + damage / 60)
end

function HitReactions.Hit(state, body)
	local character = body.character
	local gives = GIVES[character:GetAttribute("HitKind")] or GIVES.Blow
	local direction = body.root.CFrame:VectorToObjectSpace(character:GetAttribute("HitDirection") or Vector3.zero)
	local flat = Vector3.new(direction.X, 0, direction.Z)
	flat = flat.Magnitude > 0.05 and flat.Unit or Vector3.zero
	local part = character:GetAttribute("HitPart") or "UpperTorso"
	local force = HitReactions.Force(character) * (body.juggernaut and GIANT or 1)
	local side = part:find("^Right") and 1 or part:find("^Left") and -1 or 0
	local isArm, isLeg = part:find("Arm") or part:find("Hand"), part:find("Leg") or part:find("Foot")

	local function push(name, amount)
		state[name].speed += amount * force * PUSH[name]
	end
	-- The top of the body goes to where it is pushed, and around the side that was hit.
	local over = Vector3.yAxis:Cross(flat)
	local twist = side ~= 0 and Vector3.new(side, 0, 0):Cross(flat).Y or (math.random() - 0.5) * 0.7
	push("chest", over * gives.chest * (isLeg and -0.5 or 1) + Vector3.yAxis * twist * gives.twist)
	if part == "Head" then
		push("head", over * gives.headHit + Vector3.new(0, twist, math.random() - 0.5) * 20)
	else
		push("head", -over * gives.head) -- It is left behind.
	end
	local drop = isLeg and gives.buckle or gives.drop
	push("hips", flat * gives.hips * (isLeg and 0.4 or 1) + Vector3.new(isLeg and side * 0.12 or 0, -drop, 0))
	for name, sign in pairs({ Right = 1, Left = -1 }) do
		local amount = isArm and side == sign and gives.armHit or gives.arm * (0.7 + math.random() * 0.6)
		push(name, flat * amount + Vector3.new(sign * amount * 0.3, 0, 0))
	end
	state.active = true
end

function HitReactions.Apply(state, body, deltaTime)
	if not state.active then
		return
	end
	local isMoving = false
	for name in pairs(SPRINGS) do
		local spring = state[name]
		spring:Update(deltaTime)
		isMoving = isMoving or spring.value.Magnitude > STILL or spring.speed.Magnitude > STILL
	end
	state.active = isMoving
	local upright = 1 - body.lying
	if not isMoving or upright < 0.01 then
		return
	end

	local joints, scale = body.joints, body.scale
	local shift = limit(state.hips.value, MOST_SHIFT) * upright
	BodyMoves.Ground(body, function()
		local root = joints.Root
		local lean = around(Vector3.new(shift.Z, 0, -shift.X) * LEANING)
		root.Transform = CFrame.new(shift * scale)
			* CFrame.new(root.Transform.Position)
			* lean
			* root.Transform.Rotation
	end)
	joints.Waist.Transform = around(limit(state.chest.value, MOST_ANGLE) * upright) * joints.Waist.Transform
	joints.Neck.Transform = around(limit(state.head.value, MOST_ANGLE) * upright) * joints.Neck.Transform
	-- The hands that hold something stay on it.
	local free = (1 - body.weights.held) * upright
	if free > 0.01 then
		for _, side in ipairs({ "Right", "Left" }) do
			local shoulder = joints[side .. "Shoulder"]
			local toward = limit(state[side].value, MOST_ANGLE)
			local along = -shoulder.Transform.UpVector
			shoulder.Transform = around(along:Cross(toward) * free) * shoulder.Transform
		end
	end
end

return HitReactions
