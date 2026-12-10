--[[
	BodyAnimator (ModuleScript, client only)

	Moves the bodies of everybody, players and zombies, on each client. Nothing is recorded: every
	frame it puts the feet on the ground, the hands on what they hold and the weight where it goes.

		BodyAnimator.Start()
		BodyAnimator.Attack(character)  -- It just shot, or struck, with what it holds.

	It follows these attributes of the character:
		Stance      see Movement
		LookPitch   how high it looks, in degrees (see Movement)
		Prying      since when it is breaking a crate open (see Crates)
		Reloading   since when it is reloading (see Magazines)
		Aiming      it aims with its weapon (see Aiming)
		Attacks     of a zombie, how many times it has attacked (see Zombies)
		WindUp      of a zombie, the seconds from starting a blow to hitting
		Chasing     of a zombie, it goes after somebody
		GoneAt      of a dead zombie, when its body disappears: it fades away before
		Kind        of a zombie, a name of ZombieKinds

	The people of the town, with the tag "Person", are moved too (see Townsfolk).

	Animations played on the character's Animator win over this, in the joints that they move.
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Body = require(Shared:WaitForChild("Body"))
local HeldItem = require(Shared:WaitForChild("HeldItem"))
local HoldPoses = require(script.Parent:WaitForChild("HoldPoses"))
local Keyframes = require(script.Parent:WaitForChild("Keyframes"))
local Movement = require(script.Parent:WaitForChild("Movement"))
local Spring = require(script.Parent:WaitForChild("Spring"))

local BodyAnimator = {}

local ZOMBIE_TAG, PERSON_TAG = "Zombie", "Person"
local RANGE = 250 -- Studs from the camera; farther bodies stay still.
local TURN = 2 * math.pi

-- Studs, of a body of the normal size (see Body). Heights are from the middle of the body.
local GROUND = Body.GROUND -- The floor, standing still.
local HIPS, WAIST = CFrame.new(Body.JOINTS.Root.at), CFrame.new(Body.JOINTS.Waist.at)
local CHEST = Vector3.new(0, 0.55, 0)
local SOLE = Body.JOINTS.RightAnkle.at.Y - GROUND -- From there to the ankle.
local SHOULDER = Body.JOINTS.RightShoulder.at
local ARM = Body.LIMBS.RightArm.upper + Body.LIMBS.RightArm.lower
local SHRUG = 0.35 -- How far from its place a shoulder goes, for the hand to reach.
local HOLDER = CFrame.new(Body.REST[HeldItem.HOLDER])
local AIRBORNE = 3.7 -- Farther than this from the floor, it is in the air.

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

local STANCE_RESPONSE = 14 -- The same as in Movement.
local HELD_RESPONSE = 16
local AIM_SECONDS = 2.5 -- With the weapon up, after attacking.
local MAX_NECK = math.rad(85)
local CRAWL_SPEED = 9 -- Faster than this while prone, it skids.

-- The zombies' ways to strike. The times are those of a blow that hits at ZOMBIE_HIT, and they
-- are stretched to hit when the server says (see strikeTime).
local ZOMBIE_HIT, JUGGERNAUT_HIT = 0.55, 0.9
-- With both arms from above, on top of their arms.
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

-- The body goes with the blow, bending at the waist.
local ZOMBIE_LUNGE = {
	{ 0, turn(0) },
	{ 0.4, turn(10) },
	{ 0.55, turn(-22), Keyframes.HARD },
	{ 1.05, turn(0) },
}
-- Or with one arm, across: around the shoulder, seen from the chest. [side] = its track.
local ZOMBIE_SWIPE, ZOMBIE_SWIPE_LUNGE = {}, {}
for _, side in ipairs({ 1, -1 }) do
	ZOMBIE_SWIPE[side] = {
		{ 0, turn(0) },
		{ 0.4, turn(8, -side * 55, 0) },
		{ 0.55, turn(-12, side * 42, 0), Keyframes.HARD },
		{ 1, turn(0) },
	}
	ZOMBIE_SWIPE_LUNGE[side] = {
		{ 0, turn(0) },
		{ 0.4, turn(4, -side * 20, 0) },
		{ 0.55, turn(-14, side * 24, 0), Keyframes.HARD },
		{ 1.05, turn(0) },
	}
end
local ZOMBIE_SWIPE_ELBOW = {
	{ 0, turn(0) },
	{ 0.4, turn(55) },
	{ 0.55, turn(-10), Keyframes.HARD },
	{ 1, turn(0) },
}
local REACH_SPEED = 9 -- Faster than this, a zombie has its arms up, reaching, even if it goes after nobody.
local LIMP_DUTY = 0.25 -- How much less a lame leg stays on the ground, at most.
local GAZE_DISTANCE, GAZE_YAW = 45, math.rad(70) -- Zombies look at the nearest player, this near.
local EYES = Vector3.new(0, 1.5, 0)
local FADE_SECONDS = 1 -- What a dead zombie takes to fade away.
local LAME_SHARE = 0.7 -- Of the zombies, how many limp.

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

local bodies = {} -- [character] = what is remembered of it from one frame to the next

local function lerp(a, b, amount)
	return a + (b - a) * amount
end

local function ease(list, name, goal, rate, deltaTime)
	list[name] += (goal - list[name]) * (1 - math.exp(-rate * deltaTime))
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

-- The share of the step that a foot spends on the ground, and how far it goes, ahead and behind.
local function gaitOf(body)
	local duty = math.clamp(0.62 - body.speed * 0.011, 0.36, 0.6)
	if body.zombie then
		return duty, math.min(1.4, 0.55 + body.speed * 0.07)
	end
	return duty, math.min(1.4, 0.35 + body.speed * 0.06)
end

-- How it steps with that leg: as gaitOf, and how high it lifts the foot, from 0 to 1. A lame leg
-- stays less on the ground, and goes as much less far so that it does not slide on it.
local function legGaitOf(body, side)
	local duty, stride = gaitOf(body)
	if side == body.limpSide then
		local less = 1 - LIMP_DUTY * body.limp
		return duty * less, stride * less, lerp(1, 0.35, body.limp)
	end
	return duty, stride, 1
end

-- How much a lame zombie rests on its bad leg now, from 0 to 1.
local function limpDip(body)
	if body.limp == 0 then
		return 0
	end
	local duty = legGaitOf(body, body.limpSide)
	local phase = (body.phase + (body.limpSide > 0 and 0 or 0.5)) % 1
	return phase < duty and math.sin(phase / duty * math.pi) * body.limp or 0
end

-- The seconds of the tracks of a blow, `seconds` after it began: they are stretched, or shrunk,
-- for it to hit when the server hurts (see Zombies).
local function strikeTime(body, seconds, hit)
	local windUp = body.character:GetAttribute("WindUp") or hit
	if seconds < windUp then
		return seconds * hit / windUp
	end
	return hit + seconds - windUp
end

------------------------------------------------------------------------------- What it is doing

local function stanceOf(character)
	if character == Players.LocalPlayer.Character then
		return Movement.GetStance()
	end
	return character:GetAttribute("Stance")
end

local function lookOf(body)
	if body.character == Players.LocalPlayer.Character then
		local camera = workspace.CurrentCamera
		return camera and math.asin(math.clamp(camera.CFrame.LookVector.Y, -1, 1)) or 0
	end
	return math.rad(body.character:GetAttribute("LookPitch") or 0)
end

local function updateGround(body, velocity, deltaTime)
	local root = body.root
	local hit = workspace:Raycast(root.Position, Vector3.new(0, -AIRBORNE * body.scale, 0), body.floorParams)
	local floor = hit and (hit.Position.Y - root.Position.Y) / body.scale or GROUND
	ease(body, "ground", floor, 22, deltaTime)
	ease(body.weights, "air", hit and 0 or 1, 12, deltaTime)
	if not hit then
		body.falling = math.min(body.falling, velocity.Y)
	elseif body.falling < 0 then
		body.landing.speed += math.clamp((-body.falling - 14) / 45, 0, 1) * 13
		body.falling = 0
	end
end

-- A zombie looks at the nearest player, turning its head as far as it can.
local function updateGaze(body, deltaTime)
	local root = body.root
	local eyes = root.CFrame * (EYES * body.scale)
	local nearest, nearestDistance = nil, GAZE_DISTANCE * body.scale
	for _, player in ipairs(Players:GetPlayers()) do
		local character = player.Character
		local head = character and character:FindFirstChild("Head")
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local distance = head and (head.Position - eyes).Magnitude
		if distance and humanoid.Health > 0 and distance < nearestDistance then
			nearest, nearestDistance = head, distance
		end
	end
	local yaw, pitch = 0, 0
	if nearest then
		local toward = root.CFrame:VectorToObjectSpace(nearest.Position - eyes).Unit
		yaw = math.clamp(math.atan2(-toward.X, -toward.Z), -GAZE_YAW, GAZE_YAW)
		pitch = math.asin(math.clamp(toward.Y, -1, 1))
	end
	ease(body.weights, "gaze", nearest and 1 or 0, 4, deltaTime)
	ease(body, "gazeYaw", yaw, 6, deltaTime)
	ease(body, "gazePitch", pitch, 6, deltaTime)
end

local function updateState(body, now, deltaTime)
	local root, weights = body.root, body.weights
	local stance = stanceOf(body.character)
	for _, name in ipairs(STANCES) do
		ease(weights, name, stance == name and 1 or 0, STANCE_RESPONSE, deltaTime)
	end
	body.lying = math.min(1, weights.Slide + weights.Dive + weights.Prone)

	local velocity = root.CFrame:VectorToObjectSpace(root.AssemblyLinearVelocity) / body.scale
	body.velocity = body.velocity:Lerp(velocity, 1 - math.exp(-12 * deltaTime))
	updateGround(body, velocity, deltaTime)

	local flat = Vector3.new(body.velocity.X, 0, body.velocity.Z)
	local speed = flat.Magnitude
	body.speed = speed
	-- It goes fast when it slides or dives too, but not on its feet.
	local thrown = stance == "Slide" or stance == "Dive" or (stance == "Prone" and speed > CRAWL_SPEED)
	ease(weights, "move", thrown and 0 or math.clamp((speed - 0.5) / 5, 0, 1), thrown and 24 or 12, deltaTime)
	ease(weights, "run", thrown and 0 or math.clamp((speed - 17) / 5, 0, 1), thrown and 24 or 8, deltaTime)
	if speed > 0.6 and not thrown then
		body.direction = flat.Unit
		if body.zombie then
			-- As fast as the feet do not slide: on the ground, each one goes 2 * stride studs.
			local duty, stride = gaitOf(body)
			body.phase += speed * duty / (2 * stride) * deltaTime
		else
			body.phase += 1.1 * deltaTime + speed * 0.058 * deltaTime
		end
	end

	-- The torso turns to where it walks, as much as it can without looking away.
	local heading = speed > 1.5 and math.atan2(-flat.X, -flat.Z) or 0
	if math.abs(heading) > math.rad(105) then
		heading -= math.sign(heading) * math.pi -- Walking backwards.
	end
	ease(body, "heading", math.clamp(heading, -0.9, 0.9), 9, deltaTime)

	local facing = math.atan2(-root.CFrame.LookVector.X, -root.CFrame.LookVector.Z)
	local turned = (facing - (body.facing or facing) + math.pi) % TURN - math.pi
	body.facing = facing
	ease(body, "spin", deltaTime > 0 and turned / deltaTime or 0, 8, deltaTime)

	ease(body, "look", lookOf(body), 14, deltaTime)
	body.landing:Update(deltaTime)
	body.kick:Update(deltaTime)
	body.flinch:Update(deltaTime)

	if body.zombie then
		local reaching = body.character:GetAttribute("Chasing") or speed > REACH_SPEED or now - body.attackedAt < AIM_SECONDS
		ease(weights, "reach", reaching and 1 or 0, 4, deltaTime)
		updateGaze(body, deltaTime)
	end

	local aiming = now - body.attackedAt < AIM_SECONDS or body.character:GetAttribute("Aiming") or stance ~= nil and stance ~= "Stand"
	ease(weights, "aiming", aiming and 1 or 0, 10, deltaTime)
end

-- What it holds: its HoldPoses, or nil.
local function updateHeld(body, now, deltaTime)
	local model = HeldItem.Of(body.character)
	if model ~= body.held then
		body.held, body.grip, body.heldSince = model, nil, now
		body.leftHand, body.magazineOut = nil, nil
	end
	if model and not body.grip then
		body.grip = model:FindFirstChild(HeldItem.JOINT)
	end
	local hold = body.grip and HoldPoses[model:GetAttribute("Hold")] or nil
	body.hold = hold or body.hold
	ease(body.weights, "held", hold and 1 or 0, HELD_RESPONSE, deltaTime)
	ease(body, "twist", hold and hold.twist * lerp(1, 0.4, body.weights.run) or 0, 10, deltaTime)
	return hold
end

------------------------------------------------------------------------------- Posing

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
	-- A lame zombie drops onto its bad leg.
	local dip = body.zombie and limpDip(body) * weights.move or 0
	local shift = CFrame.new(sway * 0.07 * weights.move + rest * 0.05, -bob - low - math.max(0, landing) - dip * 0.14, 0)

	local pitch = -ahead * lerp(5, 13, weights.run) - landing * 26 + breath * 0.8 + body.flinch.value.X
	local roll = -aside * 5 + math.clamp(body.spin * body.speed * 0.09, -9, 9)
		- sway * 2.5 * weights.move - rest * 1.2 + body.flinch.value.Z
	local yaw = -swing * lerp(6, 11, weights.run) * weights.move + rest * 3
	if body.zombie then
		pitch -= 14
		roll += sway * 7 * weights.move - (body.limpSide or 0) * dip * 8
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
	if body.zombie and not body.juggernaut then
		local strike = strikeTime(body, now - body.attackedAt, ZOMBIE_HIT)
		if strike < Keyframes.Length(ZOMBIE_LUNGE) then
			waist *= Keyframes.At(body.swipe and ZOMBIE_SWIPE_LUNGE[body.swipe] or ZOMBIE_LUNGE, strike)
		end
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
	local duty, stride, high = legGaitOf(body, side)
	local along, lift = stepAt(body.phase + (side > 0 and 0 or 0.5), duty)
	stride *= lerp(1, 0.75, weights.Crouch)
	lift *= high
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
		local strike = strikeTime(body, now - body.attackedAt, JUGGERNAUT_HIT)
		if strike < Keyframes.Length(JUGGERNAUT_ATTACK) then
			shoulder *= Keyframes.At(JUGGERNAUT_ATTACK, strike)
			elbow *= Keyframes.At(JUGGERNAUT_ELBOW, strike)
		end
		return { shoulder, elbow, CFrame.identity }
	end
	local weights = body.weights
	-- Up to the front, reaching for whoever it goes after...
	local pitch = (side > 0 and 78 or 62) + math.sin(now * 1.9 + seed) * 6 + math.cos(body.phase * TURN) * side * 7
	local shoulder = turn(pitch, side * (4 + math.sin(now * 1.3 + seed) * 4), 0)
	local elbow = turn((side > 0 and 14 or 34) + math.sin(now * 2.3 + seed) * 8)
	local wrist = turn(-18)
	-- ...or hanging, swinging with its steps while it wanders.
	if weights.reach < 0.99 then
		local swing = -side * math.cos(body.phase * TURN) * weights.move
		local hanging = turn(8 + swing * 18 + math.sin(now * 1.9 + seed) * 3, side * 4, side * 7)
		shoulder = hanging:Lerp(shoulder, weights.reach)
		elbow = turn(22 + swing * 8 + math.sin(now * 2.3 + seed) * 5):Lerp(elbow, weights.reach)
		wrist = turn(-8):Lerp(wrist, weights.reach)
	end
	local seconds = now - body.attackedAt
	if body.swipe then
		if body.swipe == side then
			local strike = strikeTime(body, seconds, ZOMBIE_HIT)
			if strike < Keyframes.Length(ZOMBIE_SWIPE[side]) then
				shoulder = Keyframes.At(ZOMBIE_SWIPE[side], strike) * shoulder
				elbow *= Keyframes.At(ZOMBIE_SWIPE_ELBOW, strike)
			end
		end
	else
		local strike = strikeTime(body, seconds - (side > 0 and 0 or 0.06), ZOMBIE_HIT)
		if strike < Keyframes.Length(ZOMBIE_ATTACK) then
			shoulder *= Keyframes.At(ZOMBIE_ATTACK, strike)
			elbow *= Keyframes.At(ZOMBIE_ELBOW, strike)
		end
	end
	return { shoulder, elbow, wrist }
end

-- Where what it holds is, seen from the middle of the character.
local function poseHeld(body, hold, chest, move, seconds)
	local weights, poses = body.weights, hold.body
	local level = CFrame.new(chest * CHEST)
	if move then
		return level * CFrame.Angles(body.look * 0.5, 0, 0) * Keyframes.At(move.body, seconds)
	end
	local aim = level * CFrame.Angles(body.look, 0, 0)
	local pose = level * CFrame.Angles(body.look * 0.5, 0, 0) * poses.rest
	if poses.aim then
		pose = pose:Lerp(aim * poses.aim, hold.points and 1 or weights.aiming)
	end
	pose = pose:Lerp(level * poses.run, weights.run * (1 - weights.aiming))
	pose = pose:Lerp(aim * poses.low, math.min(1, weights.Dive + weights.Prone))
	local kick = body.kick.value
	return pose * CFrame.new(0, 0, kick * 0.5) * CFrame.Angles(kick * 0.3, 0, 0)
end

-- Out of sight while it is in the left hand.
local function showMagazine(body, move, seconds)
	local isOut = HoldPoses.IsMagazineOut(move, seconds)
	if isOut == body.magazineOut then
		return
	end
	body.magazineOut = isOut
	for _, part in ipairs(body.held:GetDescendants()) do
		if part.Name == HeldItem.MAGAZINE and part:IsA("BasePart") then
			part.Transparency = isOut and 1 or 0
		end
	end
end

local function poseHead(body, chest)
	local wanted = CFrame.Angles(body.look * 0.85, 0, 0)
	if body.zombie then
		-- Its head to a side, unless it looks at somebody.
		local gaze = body.weights.gaze
		local roll = (14 + math.sin(body.phase * TURN) * 6) * (1 - 0.6 * gaze)
		wanted = CFrame.Angles(0, body.gazeYaw, 0) * turn(lerp(10, math.deg(body.gazePitch), gaze), 0, roll)
	end
	local axis, angle = (chest.Rotation:Inverse() * wanted):ToAxisAngle()
	return CFrame.fromAxisAngle(axis, math.min(angle, MAX_NECK))
end

-- Whether some animation is playing on it.
local function isAnimated(body)
	local tracks = body.tracks
	for i = #tracks, 1, -1 do
		if not tracks[i].IsPlaying then
			table.remove(tracks, i)
		end
	end
	return #tracks > 0
end

local function apply(body, name, pose)
	local joint = body.joints[name]
	-- If its transform is not the one it was given, an animation is moving it.
	if body.animated and joint.Transform ~= body.applied[name] then
		return
	end
	body.applied[name] = Body.Pose(joint, pose, body.scale)
end

local function applyLimb(body, name, pose)
	for i, joint in ipairs(Body.LIMBS[name].joints) do
		apply(body, joint, pose[i])
	end
end

-- Not so far that the right hand does not get to it.
local function withinReach(chest, pose)
	local shoulder = chest * SHOULDER
	local offset = shoulder - pose.Position
	local excess = offset.Magnitude - ARM - SHRUG
	return excess > 0 and pose + offset.Unit * excess or pose
end

local function animate(body, now, deltaTime)
	updateState(body, now, deltaTime)
	local hold = updateHeld(body, now, deltaTime)
	local move, seconds
	if hold then
		move, seconds = HoldPoses.MoveOf(hold, body.character, body.attackedAt, body.heldSince)
	end
	body.animated = isAnimated(body)

	local hips, chest, waist = poseTorso(body, move, seconds, now)
	apply(body, "Root", HIPS:Inverse() * hips * HIPS)
	apply(body, "Waist", waist)
	apply(body, "Neck", poseHead(body, chest))
	applyLimb(body, "RightLeg", poseLeg(body, hips, 1, now))
	applyLimb(body, "LeftLeg", poseLeg(body, hips, -1, now))

	if body.zombie then
		applyLimb(body, "RightArm", poseZombieArm(body, 1, now))
		applyLimb(body, "LeftArm", poseZombieArm(body, -1, now))
		return
	end
	local right, left = poseFreeArm(body, chest, 1, now), poseFreeArm(body, chest, -1, now)
	if hold then
		local goal = withinReach(chest, poseHeld(body, hold, chest, move, seconds))
		local amount = 1 - math.exp(-HELD_RESPONSE * deltaTime)
		body.heldPose = (body.heldPose or goal):Lerp(goal, move and not move.soft and 1 or amount)
		body.grip.Transform = body.grip.C0:Inverse() * HOLDER:Inverse() * chest:Inverse() * body.heldPose
		local leftHand = HoldPoses.LeftHand(body.held, move, seconds)
		body.leftHand = (body.leftHand or leftHand):Lerp(leftHand, amount)
		showMagazine(body, move, seconds)
	end
	local held = body.weights.held
	if held > 0.01 and body.heldPose then
		local under = Vector3.new(0, -(body.hold.under or 0), 0)
		blend(right, reach(chest, 1, body.heldPose * under), held)
		if body.hold.twoHands and body.leftHand then
			blend(left, reach(chest, -1, body.heldPose * (body.leftHand + under)), held)
		end
	else
		body.heldPose = nil
	end
	applyLimb(body, "RightArm", right)
	applyLimb(body, "LeftArm", left)
end

------------------------------------------------------------------------------- Whose bodies

-- A dead zombie, before its body disappears.
local function fadeAway(character)
	local goneAt = character:GetAttribute("GoneAt")
	if not goneAt then
		return
	end
	local untilFade = goneAt - FADE_SECONDS - workspace:GetServerTimeNow()
	task.delay(math.max(0, untilFade), function()
		local info = TweenInfo.new(math.clamp(goneAt - workspace:GetServerTimeNow(), 0, FADE_SECONDS), Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		for _, item in ipairs(character:GetDescendants()) do
			if (item:IsA("BasePart") or item:IsA("Decal")) and item.Transparency < 1 then
				TweenService:Create(item, info, { Transparency = 1 }):Play()
			end
		end
	end)
end

local function add(character, isZombie)
	if bodies[character] then
		return
	end
	local humanoid = character:WaitForChild("Humanoid", 10)
	local root = character:WaitForChild("HumanoidRootPart", 10)
	if not humanoid or not root or not character:IsDescendantOf(workspace) then
		return
	end
	local floorParams = RaycastParams.new()
	floorParams.FilterDescendantsInstances = { character }
	floorParams.RespectCanCollide = true

	local body = {
		character = character,
		humanoid = humanoid,
		root = root,
		zombie = isZombie,
		juggernaut = character:GetAttribute("Kind") == "Juggernaut",
		scale = character:GetScale(),
		floorParams = floorParams,
		seed = math.random() * 100,
		-- How much it is doing each thing, from 0 to 1.
		weights = {
			Crouch = 0, Slide = 0, Dive = 0, Prone = 0, move = 0, run = 0, air = 0, held = 0, aiming = 0,
			reach = 0, gaze = 0, -- Of zombies.
		},
		lying = 0,
		velocity = Vector3.zero,
		speed = 0,
		direction = -Vector3.zAxis,
		phase = math.random(),
		ground = GROUND,
		falling = 0,
		heading = 0,
		spin = 0,
		look = 0,
		twist = 0,
		attackedAt = -math.huge,
		swipe = nil, -- The arm of a zombie's blow across, or nil if it is with both from above.
		limp = 0, -- How lame a zombie is, from 0 to 1, and of which leg: 1 the right one, -1 the left one.
		limpSide = nil,
		gazeYaw = 0,
		gazePitch = 0,
		landing = Spring.New(0, 130, 15),
		kick = Spring.New(0, 260, 22),
		flinch = Spring.New(Vector3.zero, 160, 13),
		applied = {},
		tracks = {},
	}
	bodies[character] = body
	if isZombie and not body.juggernaut and math.random() < LAME_SHARE then
		body.limp, body.limpSide = lerp(0.5, 1, math.random()), math.random() < 0.5 and 1 or -1
	end

	local animator = humanoid:FindFirstChildOfClass("Animator")
	if animator then
		animator.AnimationPlayed:Connect(function(track)
			table.insert(body.tracks, track)
		end)
	end
	local health = humanoid.Health
	humanoid.HealthChanged:Connect(function(newHealth)
		if newHealth < health then
			body.flinch.speed += Vector3.new(-160, 0, (math.random() - 0.5) * 260)
		end
		health = newHealth
	end)
	character:GetAttributeChangedSignal("Attacks"):Connect(function()
		body.attackedAt = os.clock()
		-- One blow with both arms, the next one across with one, and the next with the other.
		local attacks = character:GetAttribute("Attacks") or 0
		body.swipe = not body.juggernaut and attacks % 2 == 1 and (attacks % 4 == 1 and 1 or -1) or nil
	end)
	if isZombie then
		character:GetAttributeChangedSignal("GoneAt"):Connect(function()
			fadeAway(character)
		end)
		fadeAway(character)
	end
end

local function isPosable(body)
	if body.humanoid.Health <= 0 or not body.character:IsDescendantOf(workspace) then
		return false
	end
	if not body.joints then
		-- Its parts may arrive after the character.
		body.joints = Body.FindJoints(body.character)
	end
	local camera = workspace.CurrentCamera
	return body.joints ~= nil and camera ~= nil
		and (camera.CFrame.Position - body.root.Position).Magnitude < RANGE
end

local function update(deltaTime)
	local now = os.clock()
	for character, body in pairs(bodies) do
		if character.Parent == nil then
			bodies[character] = nil
		elseif isPosable(body) then
			animate(body, now, deltaTime)
		end
	end
end

function BodyAnimator.Attack(character)
	local body = bodies[character]
	if body then
		body.attackedAt = os.clock()
		body.kick.speed += 8 * (body.hold and body.hold.kick or 0)
	end
end

function BodyAnimator.Start()
	local function watchPlayer(player)
		player.CharacterAdded:Connect(add)
		if player.Character then
			task.spawn(add, player.Character)
		end
	end
	Players.PlayerAdded:Connect(watchPlayer)
	for _, player in ipairs(Players:GetPlayers()) do
		watchPlayer(player)
	end

	local function addZombie(zombie)
		add(zombie, true)
	end
	CollectionService:GetInstanceAddedSignal(ZOMBIE_TAG):Connect(addZombie)
	for _, zombie in ipairs(CollectionService:GetTagged(ZOMBIE_TAG)) do
		task.spawn(addZombie, zombie)
	end
	local function addPerson(person)
		add(person, false)
	end
	CollectionService:GetInstanceAddedSignal(PERSON_TAG):Connect(addPerson)
	for _, person in ipairs(CollectionService:GetTagged(PERSON_TAG)) do
		task.spawn(addPerson, person)
	end
	-- After the animations of the frame, before the physics.
	RunService.PreSimulation:Connect(update)
end

return BodyAnimator
