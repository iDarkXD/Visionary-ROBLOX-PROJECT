-- Rest-space poses and joint math. Scheduling, tracks and character state stay in BodyAnimator.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Body = require(Shared:WaitForChild("Body"))
local Keyframes = require(script.Parent.Parent:WaitForChild("Keyframes"))
local TURN = 2 * math.pi
local GROUND = Body.GROUND -- The floor, standing still.
local HIPS, WAIST = CFrame.new(Body.JOINTS.Root.at), CFrame.new(Body.JOINTS.Waist.at)
local SOLE = Body.JOINTS.RightAnkle.at.Y - GROUND -- From there to the ankle.
local SHRUG = 0.35 -- How far from its place a shoulder goes, for the hand to reach.

local function at(x, y, z, pitch, yaw, roll)
	return CFrame.new(x, y, z) * CFrame.fromOrientation(math.rad(pitch or 0), math.rad(yaw or 0), math.rad(roll or 0))
end

local function turn(pitch, yaw, roll)
	return at(0, 0, 0, pitch, yaw, roll)
end

-- Where the hips are in each stance, and how they turn the torso.
local HIPS_IN = {
	Crouch = at(0, -1.1, 0.15, -16, -12),
	Slide = at(0, -0.85, -0.3, 52),
	Dive = at(0, -0.4, 0.8, -76),
	Prone = at(0, -0.74, 0.95, -86),
}
-- And the waist, besides.
local CURL_IN = { Crouch = turn(-14), Slide = turn(-28), Dive = turn(10), Prone = turn(12) }
-- The right foot and the left one, when still.
local FEET_IN = {
	Stand = { Vector3.new(0.55, 0, 0.16), Vector3.new(-0.55, 0, -0.16) },
	Crouch = { Vector3.new(0.6, 0, 1.25), Vector3.new(-0.6, 0, -0.95) },
	Slide = { Vector3.new(0.5, 0.25, -2.6), Vector3.new(-0.5, 0.25, -1.45) },
}
local STANCES = { "Crouch", "Slide", "Dive", "Prone" }

-- The zombies' way to strike, on top of their arms.
local ZOMBIE_ATTACK = {
	{ 0, turn(0) },
	{ 0.4, turn(75, 0, 0) },
	{ 0.55, turn(-45, 0, 0), Keyframes.HARD },
	{ 0.95, turn(0) },
}
local ZOMBIE_ELBOW = {
	{ 0, turn(0) },
	{ 0.4, turn(60) },
	{ 0.55, turn(-10), Keyframes.HARD },
	{ 0.95, turn(0) },
}

-- And the Juggernaut's: both fists from over its head.
local JUGGERNAUT_ATTACK = {
	{ 0, turn(0) },
	{ 0.65, turn(150, 0, 0) },
	{ 0.75, turn(150, 0, 0) },
	{ 0.9, turn(20, 0, 0), Keyframes.HARD },
	{ 1.1, turn(20, 0, 0) },
	{ 1.7, turn(0) },
}
local JUGGERNAUT_ELBOW = {
	{ 0, turn(0) },
	{ 0.65, turn(40, 0, 0) },
	{ 0.75, turn(46, 0, 0) },
	{ 0.9, turn(-30, 0, 0), Keyframes.HARD },
	{ 1.1, turn(-30, 0, 0) },
	{ 1.7, turn(0) },
}

local function lerp(a, b, amount)
	return a + (b - a) * amount
end

-- Where a foot is in its step: from 1, ahead, to -1, behind; and how high, from 0 to 1.
-- `duty` is the share of the step that it spends on the ground, left behind by the body.
local function stepAt(phase, duty)
	phase %= 1
	if phase < duty then
		return 1 - 2 * phase / duty, 0
	end
	local progress = (phase - duty) / (1 - duty)
	return -math.cos(progress * math.pi), math.sin(progress * math.pi)
end

-- The hips and the chest: how the two parts of the torso have moved from where they are in a body
-- that stands still. And the pose of the waist.
local function poseTorso(body, move, seconds, now)
	local weights = body.weights
	local upright = 1 - body.lying
	local swing, sway = math.cos(body.phase * TURN), math.sin(body.phase * TURN)
	local ahead = math.clamp(-body.velocity.Z / 16, -1, 1.4)
	local aside = math.clamp(body.velocity.X / 16, -1, 1)
	local landing = body.landing.value

	local place, curl = HIPS, CFrame.identity
	for _, name in ipairs(STANCES) do
		place = place:Lerp(HIPS_IN[name], weights[name])
		curl = curl:Lerp(CURL_IN[name], weights[name])
	end

	-- Breathing, and the weight on one leg and the other.
	local breath = math.sin(now * 1.7 + body.seed)
	local rest = math.sin(now * 0.45 + body.seed) * (1 - weights.move) * upright
	local bob = weights.move * (lerp(0.08, 0.14, weights.run) + lerp(0.1, 0.2, weights.run) * (1 + math.cos(body.phase * 2 * TURN)) / 2)
	local low = (0.05 + 0.02 * breath) * (1 - weights.move) * upright
	local shift = CFrame.new(sway * 0.07 * weights.move + rest * 0.05, -bob - low - math.max(0, landing), 0)

	local pitch = -ahead * lerp(5, 13, weights.run) - landing * 26 + breath * 0.8 + body.flinch.value.X
	local roll = -aside * 5 + math.clamp(body.spin * body.speed * 0.09, -9, 9)
		- sway * 2.5 * weights.move - rest * 1.2 + body.flinch.value.Z
	local yaw = -swing * lerp(6, 11, weights.run) * weights.move + rest * 3
	if body.zombie then
		pitch -= 14
		roll += sway * 7 * weights.move
		yaw *= 1.6
	end
	pitch += math.deg(body.look) * 0.2 * weights.held

	local lean = CFrame.fromOrientation(math.rad(pitch * upright), 0, math.rad(roll * lerp(0.35, 1, upright)))
	local twist, swinging = math.rad(body.twist) * upright, math.rad(yaw) * lerp(0.5, 1, upright)
	-- The hips go with the legs, and the chest with the arms: each one to a side.
	local pelvis = shift * place * CFrame.identity:Lerp(lean, 0.45)
		* CFrame.Angles(0, body.heading * 0.8 * upright + twist * 0.4 - swinging * 0.7, 0)
	local breast = place.Rotation * curl * lean * CFrame.Angles(0, body.heading * 0.5 * upright + twist + swinging, 0)
	local waist = pelvis.Rotation:Inverse() * breast
	if move and move.torso then
		waist *= Keyframes.At(move.torso, seconds)
	end
	local hips = pelvis * HIPS:Inverse()
	return hips, hips * WAIST * waist * WAIST:Inverse(), waist
end

------------------------------------------------------------------------------- Limbs. Their poses have those of their three joints

-- Towards another one.
local function blend(pose, other, amount)
	if amount > 0.01 then
		for i, cframe in ipairs(other) do
			pose[i] = pose[i]:Lerp(cframe, amount)
		end
	end
	return pose
end

-- A leg with its sole at that point, turned to a side and with the toes up, in degrees.
local function plant(hips, side, sole, yaw, toes)
	local foot = CFrame.new(sole) * CFrame.Angles(0, yaw, 0) * turn(toes)
	local upper, lower = Body.Reach(side > 0 and "RightLeg" or "LeftLeg", hips:PointToObjectSpace(foot * Vector3.new(0, SOLE, 0)), Vector3.new(side * 0.15, 0, -1))
	return { upper, lower, (hips.Rotation * upper.Rotation * lower):Inverse() * foot.Rotation }
end

-- An arm with its palm at that point, and the elbow down, or somewhere else.
local function reach(chest, side, palm, elbow)
	local pole = elbow or Vector3.new(0.75, -1, 0.35)
	local upper, lower = Body.Reach(side > 0 and "RightArm" or "LeftArm", chest:PointToObjectSpace(palm), pole * Vector3.new(side, 1, 1), SHRUG)
	return { upper, lower, CFrame.identity }
end

local function poseLeg(body, hips, side, now)
	local weights = body.weights
	local index = side > 0 and 1 or 2
	local ground = Vector3.new(0, body.ground, 0)
	local yaw = body.heading * 0.6 + math.rad(body.twist) * 0.5 * (1 - weights.Crouch)

	local foot = FEET_IN.Stand[index]:Lerp(FEET_IN.Crouch[index], weights.Crouch)
	foot = CFrame.Angles(0, yaw, 0) * foot + ground
	local toes = side > 0 and -50 * weights.Crouch or 0

	-- Walking.
	local duty = math.clamp(0.62 - body.speed * 0.011, 0.36, 0.6)
	local along, lift = stepAt(body.phase + (side > 0 and 0 or 0.5), duty)
	local stride = math.min(1.4, 0.35 + body.speed * 0.06) * lerp(1, 0.75, weights.Crouch)
	if body.zombie and side < 0 then
		stride *= 0.6 -- It limps.
		lift *= 0.3
	end
	-- The foot that has been left behind goes higher, with the knee bent.
	local rise = lift * lerp(0.45, 0.95, weights.run) + math.max(0, -along) * 0.25 * weights.run
	local step = ground + Vector3.new(side * 0.45, rise, 0) + body.direction * along * stride
	local walking = weights.move * (1 - weights.Slide)
	foot = foot:Lerp(step, walking)
	-- From the heel to the toes: the other way around if it walks backwards.
	local forward = -(CFrame.Angles(0, yaw, 0):VectorToObjectSpace(body.direction).Z)
	toes = lerp(toes, (along * 16 - lift * 30) * forward, walking)

	-- In the air, one knee up.
	local hip = hips * Vector3.new(side * 0.5, Body.JOINTS.RightHip.at.Y, 0)
	foot = foot:Lerp(hip + (side > 0 and Vector3.new(0, -1.3, -0.75) or Vector3.new(0, -1.7, 0.55)), weights.air)
	toes = lerp(toes, -28, weights.air)
	foot = foot:Lerp(FEET_IN.Slide[index] + ground, weights.Slide)
	toes = lerp(toes, 35, weights.Slide)

	local pose = plant(hips, side, foot, yaw, toes)
	blend(pose, { turn(-8 + math.sin(now * 8 + side) * 7, 0, side * 5), turn(-14), turn(-50) }, weights.Dive)
	if weights.Prone > 0.01 then
		-- Crawling, one knee and then the other.
		local bend = math.max(0, math.sin((body.phase + (side > 0 and 0 or 0.5)) * TURN)) * weights.move
		blend(pose, { turn(-2 + 6 * bend, 0, side * (9 + 36 * bend)), turn(-4 - 46 * bend), turn(-60) }, weights.Prone)
	end
	return pose
end

-- An arm with nothing to hold.
local function poseFreeArm(body, chest, side, now)
	local weights = body.weights
	-- Against the leg of its side.
	local swing = -side * math.cos(body.phase * TURN) * weights.move

	local pitch = 2 + swing * lerp(28, 52, weights.run)
	local inward = math.max(0, swing) * 18
	local outward = 5 + 4 * weights.run + math.sin(now * 1.7 + body.seed) * 1.2
	local elbow = 9 + weights.move * lerp(14 + swing * 10, 74 + swing * 14, weights.run)
	pitch = lerp(pitch, 22 + swing * 12, weights.Crouch)
	inward = lerp(inward, 14, weights.Crouch)
	elbow = lerp(elbow, 48, weights.Crouch)
	pitch = lerp(pitch, 12 + math.sin(now * 9 + side) * 8, weights.air)
	outward = lerp(outward, 40 + math.cos(now * 9 + side) * 6, weights.air)
	elbow = lerp(elbow, 38, weights.air)
	local pose = { turn(pitch, inward * side, outward * side), turn(elbow), CFrame.identity }

	if weights.Slide > 0.01 then
		-- One hand on the ground and the other keeping the balance.
		blend(pose, side > 0 and reach(chest, side, Vector3.new(1.5, body.ground + 0.2, 0.85))
			or { turn(58, 0, -34), turn(34), CFrame.identity }, weights.Slide)
	end
	blend(pose, { turn(164, 0, side * 6), turn(12), CFrame.identity }, weights.Dive)
	if weights.Prone > 0.01 then
		local along = stepAt(body.phase + (side > 0 and 0.5 or 0), 0.5) * weights.move
		local hand = Vector3.new(side * 0.95, body.ground + 0.2, -1.75 - 0.5 * along)
		blend(pose, reach(chest, side, hand, Vector3.new(1, 0.1, 0)), weights.Prone)
	end
	return pose
end

local function poseZombieArm(body, side, now)
	local seed = body.seed + side * 2
	if body.juggernaut then
		local swing = -side * math.cos(body.phase * TURN) * body.weights.move
		local shoulder = turn(16 + math.sin(now * 1.4 + seed) * 4 + swing * lerp(16, 46, body.weights.run), side * 4, side * 16)
		local elbow = turn(34 + swing * 10)
		local strike = now - body.attackedAt
		if strike < Keyframes.Length(JUGGERNAUT_ATTACK) then
			shoulder *= Keyframes.At(JUGGERNAUT_ATTACK, strike)
			elbow *= Keyframes.At(JUGGERNAUT_ELBOW, strike)
		end
		return { shoulder, elbow, CFrame.identity }
	end
	local pitch = (side > 0 and 78 or 62) + math.sin(now * 1.9 + seed) * 6 + math.cos(body.phase * TURN) * side * 7
	local shoulder = turn(pitch, side * (4 + math.sin(now * 1.3 + seed) * 4), 0)
	local elbow = turn((side > 0 and 14 or 34) + math.sin(now * 2.3 + seed) * 8)
	local strike = now - body.attackedAt - (side > 0 and 0 or 0.06)
	if strike < Keyframes.Length(ZOMBIE_ATTACK) then
		shoulder *= Keyframes.At(ZOMBIE_ATTACK, strike)
		elbow *= Keyframes.At(ZOMBIE_ELBOW, strike)
	end
	return { shoulder, elbow, turn(-18) }
end

return {
	TURN = TURN,
	HIPS = HIPS,
	WAIST = WAIST,
	SHRUG = SHRUG,
	STANCES = STANCES,
	at = at,
	turn = turn,
	lerp = lerp,
	stepAt = stepAt,
	poseTorso = poseTorso,
	blend = blend,
	plant = plant,
	reach = reach,
	poseLeg = poseLeg,
	poseFreeArm = poseFreeArm,
	poseZombieArm = poseZombieArm,
}
