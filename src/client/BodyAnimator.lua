--[[
	BodyAnimator (ModuleScript, client only)

	Moves the bodies of everybody, players and zombies, on each client: with the animations of
	AnimationCatalog (which ones, see BodyChoices), and over them what is not recorded:
		- the legs of the walks under the animations of weapons, which move the whole body (LegPoses)
		- the chest and the head, to where it looks
		- the hands on what it holds, if no animation holds it
		- the attacks of the zombies (ZombieAttacks), and what it does when it is hit (HitReactions)
	If no animation plays on it, it is all done here: the feet on the ground, the hands on what it
	holds and the weight where it goes.

		BodyAnimator.Start()
		BodyAnimator.Attack(character)  -- It just shot, or struck, with what it holds.

	It follows these attributes of the character:
		Stance      see Movement
		LookPitch   how high it looks, in degrees (see Movement)
		Prying      since when it is breaking a crate open (see Crates)
		Reloading   since when it is reloading (see Magazines)
		Aiming      it aims with its weapon (see Aiming)
		Lean        it leans out to a side: -1 to the left, 1 to the right (see Peek)
		Attacks     of a zombie, how many times it has attacked (see Zombies)
		Kind        of a zombie, a name of ZombieKinds
		HitAt...    the last time that it was hit, and how (see HitMarks)
		GoneAt      of a dead zombie, when its body disappears: it fades away before

	The people of the town, with the tag "Person", are moved too (see Townsfolk).

	The local player's character plays its animations on this client, and everybody sees them;
	the other players' characters, on theirs.
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local AnimationCatalog = require(Shared:WaitForChild("AnimationCatalog"))
local Body = require(Shared:WaitForChild("Body"))
local HeldItem = require(Shared:WaitForChild("HeldItem"))
local BodyChoices = require(script.Parent:WaitForChild("BodyChoices"))
local BodyTracks = require(script.Parent:WaitForChild("BodyTracks"))
local Effects = require(script.Parent:WaitForChild("Effects"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local HoldPoses = require(script.Parent:WaitForChild("HoldPoses"))
local Keyframes = require(script.Parent:WaitForChild("Keyframes"))
local LegPoses = require(script.Parent:WaitForChild("LegPoses"))
local Movement = require(script.Parent:WaitForChild("Movement"))
local Spring = require(script.Parent:WaitForChild("Spring"))
local WeaponParts = require(script.Parent:WaitForChild("WeaponParts"))
local WeaponHandling = require(script.Parent:WaitForChild("Handling"):WaitForChild("WeaponHandling"))

local BodyAnimator = {}

local ANIMATIONS = AnimationCatalog.ANIMATIONS
local ZOMBIE_TAG, PERSON_TAG = "Zombie", "Person"
local RANGE = 250 -- Studs from the camera; farther bodies stay still.
local BodyMoves = require(script.Parent:WaitForChild("Animation"):WaitForChild("BodyMoves"))
local HitReactions = require(script.Parent:WaitForChild("Animation"):WaitForChild("HitReactions"))
local Poses = require(script.Parent:WaitForChild("Animation"):WaitForChild("BodyPoses"))
local ZombieAttacks = require(script.Parent:WaitForChild("Animation"):WaitForChild("ZombieAttacks"))
local TURN = Poses.TURN
local HIPS = Poses.HIPS
local WAIST = Poses.WAIST
local SHRUG = Poses.SHRUG
local STANCES = Poses.STANCES

-- Studs, of a body of the normal size (see Body). Heights are from the middle of the body.
local GROUND = Body.GROUND -- The floor, standing still.

local CHEST = Vector3.new(0, 0.55, 0)

local SHOULDER = Body.JOINTS.RightShoulder.at
local ARM = Body.LIMBS.RightArm.upper + Body.LIMBS.RightArm.lower

local HOLDER = CFrame.new(Body.REST[HeldItem.HOLDER])
local AIRBORNE = 3.7 -- Farther than this from the floor, it is in the air.

local STANCE_RESPONSE = 14 -- The same as in Movement.
local HELD_RESPONSE = 16
local AIM_SECONDS = 2.5 -- With the weapon up, after attacking.
local MAX_NECK = math.rad(85)
local CRAWL_SPEED = 9 -- Faster than this while prone, it skids.
local FADE_SECONDS = 1 -- What a dead zombie takes to fade away.
local LEAN_TILT, LEAN_RESPONSE = math.rad(22), 12 -- Of the waist, leaning out (see Peek).

local bodies = {} -- [character] = what is remembered of it from one frame to the next

local function ease(list, name, goal, rate, deltaTime)
	list[name] += (goal - list[name]) * (1 - math.exp(-rate * deltaTime))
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

local function updateState(body, now, deltaTime)
	local root, weights = body.root, body.weights
	local stance = stanceOf(body.character)
	body.stance = stance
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
		body.phase += (body.zombie and 0.75 or 1.1) * deltaTime + speed * 0.058 * deltaTime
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

	local aiming = now - body.attackedAt < AIM_SECONDS or body.character:GetAttribute("Aiming") or stance ~= nil and stance ~= "Stand"
	ease(weights, "aiming", aiming and 1 or 0, 10, deltaTime)
end

-- What it holds: its HoldPoses, or nil.
local function updateHeld(body, now, deltaTime)
	local model = HeldItem.Of(body.character)
	if model ~= body.held then
		if body.held and body.held.Parent then WeaponParts.Rest(body.held) end
		body.motionName, body.motionSeconds = nil, nil
		body.held, body.grip, body.heldSince = model, nil, now
		body.leftHand, body.magazineOut = nil, nil
		body.handling, body.takenOver, body.steady = WeaponHandling.New(), 0, 0
	end
	if model and not body.grip then
		body.grip = model:FindFirstChild(HeldItem.JOINT)
	end
	local hold = body.grip and HoldPoses.Of(model) or nil
	body.hold = hold or body.hold
	ease(body.weights, "held", hold and 1 or 0, HELD_RESPONSE, deltaTime)
	ease(body, "twist", hold and hold.twist * Poses.lerp(1, 0.4, body.weights.run) or 0, 10, deltaTime)
	return hold
end

------------------------------------------------------------------------------- Posing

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
		wanted = Poses.turn(10, 0, 14 + math.sin(body.phase * TURN) * 6)
	end
	local axis, angle = (chest.Rotation:Inverse() * wanted):ToAxisAngle()
	return CFrame.fromAxisAngle(axis, math.min(angle, MAX_NECK))
end

local function apply(body, name, pose)
	Body.Pose(body.joints[name], pose, body.scale)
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

------------------------------------------------------------------------------- Over the animations

local LEG_JOINTS = { "Root", "RightHip", "RightKnee", "RightAnkle", "LeftHip", "LeftKnee", "LeftAnkle" }

-- A joint of one of LegPoses, at that time of it.
local function legPose(poses, joint, seconds)
	local times, keys = poses.times, poses[joint]
	seconds = math.clamp(seconds, 0, poses.length)
	local low, high = 1, #times
	while high - low > 1 do
		local middle = (low + high) // 2
		if times[middle] <= seconds then
			low = middle
		else
			high = middle
		end
	end
	local span = times[high] - times[low]
	return keys[low]:Lerp(keys[high], span > 0 and math.clamp((seconds - times[low]) / span, 0, 1) or 0)
end

-- Under an animation of a weapon, which moves the whole body, the legs go on walking (or crouching).
local function keepLegs(body, walks, amount)
	local total = 0
	for _, walk in ipairs(walks) do
		total += walk.weight
	end
	if total < 0.01 then
		return
	end
	amount *= math.min(1, total)
	for _, joint in ipairs(LEG_JOINTS) do
		local pose, sum = nil, 0
		for _, walk in ipairs(walks) do
			local one = legPose(LegPoses[walk.name], joint, walk.seconds)
			sum += walk.weight
			pose = pose and pose:Lerp(one, walk.weight / sum) or one
		end
		local motor = body.joints[joint]
		pose = pose.Rotation + pose.Position * body.scale
		motor.Transform = motor.Transform:Lerp(pose, amount)
	end
end

-- These five clips start on the right heel. Keep the recorded upper body and
-- rhythm, but solve the short block legs against the floor. Average the cycle
-- on a circle so a crossfade through frame zero doesn't switch feet.
local function groundStride(body, walks)
	local x, y, running = 0, 0, 0
	for _, walk in ipairs(walks) do
		if BodyTracks.Strides[walk.name] then
			local angle = TURN * walk.seconds / LegPoses[walk.name].length
			x += math.cos(angle) * walk.weight
			y += math.sin(angle) * walk.weight
			if walk.name == "Jugador_Correr" then
				running += walk.weight
			end
		end
	end
	local weight = math.min(1, math.sqrt(x*x + y*y))
	if weight < 0.01 then return end
	local phase = math.atan2(y, x) / TURN
	local run = math.min(1, running / weight)
	local root = body.joints.Root
	local contact = math.cos(phase * TURN * 2)
	local drop = Poses.lerp(0.17 + 0.08 * contact, 0.15 + 0.09 * math.sin(phase * TURN * 2), run)
	local transform = root.Transform
	root.Transform = transform + Vector3.yAxis * (-drop * body.scale - transform.Y) * weight
	transform = root.Transform
	local hips = HIPS * (transform.Rotation + transform.Position / body.scale) * HIPS:Inverse()
	local direction = body.direction
	local lateral = math.abs(direction.X)
	local stride = Poses.lerp(0.84, 1.05, run) * (1 - 0.48 * lateral)
	for _, side in ipairs({1, -1}) do
		local along, lift = Poses.stepAt(phase + (side == 1 and 0 or 0.5), Poses.lerp(0.5, 0.34, run))
		local sole = Vector3.new(side * 0.5, GROUND + lift * Poses.lerp(0.29, 0.65, run), 0)
			+ direction * (along * stride)
		local pose = Poses.plant(hips, side, sole, body.heading * 0.35, lift * direction.Z * Poses.lerp(15, 32, run))
		local limb = Body.LIMBS[side == 1 and "RightLeg" or "LeftLeg"]
		for i, joint in ipairs(limb.joints) do
			local motor = body.joints[joint]
			motor.Transform = motor.Transform:Lerp(pose[i], weight)
		end
	end
end

-- Where the chest is, from the joints as the animations left them.
local function chestOf(body)
	local joints, scale = body.joints, body.scale
	local root, waist = joints.Root.Transform, joints.Waist.Transform
	root = root.Rotation + root.Position / scale
	waist = waist.Rotation + waist.Position / scale
	return HIPS * root * HIPS:Inverse() * WAIST * waist * WAIST:Inverse()
end

-- The parts of the weapon, with the animation that plays with it, and what is heard of them.
local function moveParts(body, motion, name, seconds)
	local held, character = body.held, body.character
	if not motion then
		if body.motionName then
			WeaponParts.Rest(held)
			body.motionName = nil
		end
		return
	end
	local last = body.motionSeconds or -1
	if body.motionName ~= name or seconds < last then
		last = -1
	end
	for _, sound in ipairs(WeaponParts.Sounds(motion)) do
		if not Sfx.HasReload(character) and sound[1] > last and sound[1] <= seconds then
			Effects.Sound(sound[2], held:GetPivot().Position)
		end
	end
	body.motionName, body.motionSeconds = name, seconds
	local hands = { Left = character:FindFirstChild("LeftHand"), Right = character:FindFirstChild("RightHand") }
	local pose = WeaponParts.Pose(motion, held, seconds)
	local camera = workspace.CurrentCamera
	local firstPerson = character == Players.LocalPlayer.Character and camera and camera:FindFirstChild("ViewModel")
	WeaponParts.Exchange(held, pose, held.PrimaryPart and held.PrimaryPart.CFrame, hands.Left and hands.Left.Position, not firstPerson)
	WeaponParts.Apply(held, pose, hands)
	return pose.moved
end

-- The head goes with what they eat or drink (see SupplyUses).
local function tiltHead(body, move, seconds)
	if move and move.head then
		local neck = body.joints.Neck
		neck.Transform = Keyframes.At(move.head, seconds) * neck.Transform
	end
end

-- What its pieces do in its own way to reload (see WeaponHandling). -> where that has the hands.
local function handle(body, move, seconds, deltaTime)
	local pose = WeaponHandling.Step(body.handling, body.held, move, seconds, deltaTime)
	if move and move.wide then
		local moved = {}
		for name, frame in pairs(pose.moved) do
			moved[name] = frame.Rotation + frame.Position * move.wide
		end
		pose.moved = moved
		pose.left, pose.right = pose.left and pose.left * move.wide, pose.right and pose.right * move.wide
	end
	if pose.left or pose.right or next(pose.moved) then
		body.isHandled = true
		WeaponParts.Apply(body.held, pose, {})
		for _, part in ipairs(body.held:GetDescendants()) do
			if part:IsA("BasePart") and part ~= body.held.PrimaryPart then
				part.LocalTransparencyModifier = pose.gone[part.Name] and 1 or 0
			end
		end
	elseif body.isHandled then
		body.isHandled = false
		WeaponParts.Rest(body.held)
	end
	return pose
end

-- Over the animation that holds a weapon: the left hand goes to where this one is held, and the whole
-- weapon to where its own way to reload it or to aim with it has it. label: what the animation has
-- the left hand on (see WeaponParts.LeftHand).
local function holdItsWay(body, hold, move, seconds, label, moved, deltaTime)
	local pose = handle(body, move, seconds, deltaTime)
	local chest = chestOf(body)
	local grip = body.grip
	local transform = grip.Transform
	local place = chest * HOLDER * grip.C0 * (transform.Rotation + transform.Position / body.scale)
	ease(body, "takenOver", pose.left and 1 or body.weights.aiming, 14, deltaTime)
	local under = Vector3.new(0, -(hold.under or 0), 0)
	if body.takenOver > 0.01 then
		local goal = withinReach(chest, poseHeld(body, hold, chest, move, seconds))
		body.heldPose = (body.heldPose or place):Lerp(goal, 1 - math.exp(-HELD_RESPONSE * deltaTime))
		place = place:Lerp(body.heldPose, body.takenOver)
			* WeaponHandling.Raise(body.handling, body.held, move and 0 or body.weights.aiming, deltaTime)
		grip.Transform = grip.C0:Inverse() * HOLDER:Inverse() * chest:Inverse() * place
		local right = Poses.reach(chest, 1, place * ((pose.right or Vector3.zero) + under))
		for i, joint in ipairs(Body.LIMBS.RightArm.joints) do
			local motor = body.joints[joint]
			motor.Transform = motor.Transform:Lerp(right[i], body.takenOver)
		end
	else
		body.heldPose = nil
	end
	local isSteady = pose.left ~= nil or label == "Support" or label == "Pump"
	ease(body, "steady", isSteady and 1 or 0, 16, deltaTime)
	if not hold.twoHands or body.steady < 0.01 then
		return
	end
	local hand = pose.left or WeaponHandling.Support(body.held)
	if label == "Pump" and moved and moved.Pump then
		hand = moved.Pump * hand
	end
	body.leftHand = (body.leftHand or hand):Lerp(hand, pose.left and pose.sure or 1 - math.exp(-HELD_RESPONSE * deltaTime))
	local left = Poses.reach(chest, -1, place * (body.leftHand + under))
	for i, joint in ipairs(Body.LIMBS.LeftArm.joints) do
		local motor = body.joints[joint]
		motor.Transform = motor.Transform:Lerp(left[i], body.steady)
	end
end

local function afterTracks(body, playing, hold, move, seconds, deltaTime)
	if body.zombie or body.person then
		return
	end
	local walks, weapon, holding = {}, 0, false
	local motion, motionName, motionSeconds
	local label, strongest = nil, 0
	for _, track in ipairs(playing) do
		local name = BodyTracks.NameOf(track)
		local info = name and ANIMATIONS[name]
		local weight = track.WeightCurrent
		if info and weight > 0.01 then
			if info.held and weight > 0.5 then
				holding = true
			end
			if info.held and weight > 0.5 and track.Priority.Value > strongest then
				label, strongest = WeaponParts.LeftHand(name, track.TimePosition / info.rate), track.Priority.Value
			end
			local parts = weight > 0.5 and track.Priority == Enum.AnimationPriority.Action2 and WeaponParts.Of(name)
			if parts then
				motion, motionName, motionSeconds = parts, name, track.TimePosition / info.rate
			end
			if LegPoses[name] then
				table.insert(walks, { name = name, seconds = track.TimePosition / info.rate, weight = weight })
			elseif info.full and name:sub(1, 5) == "Arma_" then
				weapon = math.max(weapon, weight)
			end
		end
	end
	if weapon > 0.01 then
		keepLegs(body, walks, weapon)
	end
	groundStride(body, walks)

	-- To where it looks: with a weapon, it aims with the chest.
	local joints = body.joints
	local upright = 1 - body.lying
	local armed = holding and body.weights.held > 0.5 and body.hold and body.hold.kick ~= nil
	local look = body.look * upright
	-- Leaning out to a side (see Peek): the chest goes over, and the head not quite as much.
	local lean = (body.character:GetAttribute("Lean") or 0) * upright
	body.lean = (body.lean or 0) + (lean - (body.lean or 0)) * (1 - math.exp(-LEAN_RESPONSE * deltaTime))
	joints.Waist.Transform = CFrame.Angles(look * (armed and 0.7 or 0.15), 0, -body.lean * LEAN_TILT) * joints.Waist.Transform
	joints.Neck.Transform = CFrame.Angles(look * (armed and 0.15 or 0.6), 0, body.lean * LEAN_TILT * 0.4) * joints.Neck.Transform

	if not body.held then
		body.heldPose = nil
		return
	end
	showMagazine(body, nil, 0)
	local moved = moveParts(body, motion, motionName, motionSeconds)
	if holding and hold and WeaponHandling.Has(body.held:GetAttribute("ItemId")) then
		holdItsWay(body, hold, move, seconds, label, moved, deltaTime)
		return
	elseif holding or not hold then
		body.heldPose = nil
		return
	end
	-- Nothing holds it: the hands go to it, as when there are no animations.
	tiltHead(body, move, seconds)
	local chest = chestOf(body)
	local pose = handle(body, move, seconds, deltaTime)
	local goal = withinReach(chest, poseHeld(body, hold, chest, move, seconds))
	local amount = 1 - math.exp(-HELD_RESPONSE * deltaTime)
	body.heldPose = (body.heldPose or goal):Lerp(goal, move and not move.soft and 1 or amount)
	body.grip.Transform = body.grip.C0:Inverse() * HOLDER:Inverse() * chest:Inverse() * body.heldPose
	local under = Vector3.new(0, -(hold.under or 0), 0)
	applyLimb(body, "RightArm", Poses.reach(chest, 1, body.heldPose * ((pose.right or Vector3.zero) + under)))
	if hold.twoHands then
		local leftHand = pose.left or HoldPoses.LeftHand(body.held, move, seconds)
		body.leftHand = (body.leftHand or leftHand):Lerp(leftHand, pose.left and pose.sure or amount)
		applyLimb(body, "LeftArm", Poses.reach(chest, -1, body.heldPose * (body.leftHand + under)))
	end
end

-- What a zombie does to attack, over the rest (see ZombieAttacks).
local function strike(body, now)
	local move, seconds = body.strike, now - body.attackedAt
	if move and seconds < BodyMoves.Length(move) then
		BodyMoves.Apply(body, move, seconds)
	else
		body.strike = nil
	end
end

local function animate(body, now, deltaTime)
	updateState(body, now, deltaTime)
	Sfx.Step(body)
	local hold = updateHeld(body, now, deltaTime)
	local move, seconds
	if hold then
		move, seconds = HoldPoses.MoveOf(hold, body.character, body.attackedAt, body.heldSince)
	end

	local animator = body.animator
	if not animator or not animator.Parent then
		if body.tracks then
			body.tracks:Destroy()
			body.tracks = nil
		end
		animator = body.humanoid:FindFirstChildOfClass("Animator")
		body.animator = animator
	end
	if animator and animator.Parent then
		if body.character == Players.LocalPlayer.Character or body.zombie or body.person then
			body.tracks = body.tracks or BodyTracks.New(animator)
			BodyChoices.Update(body, body.tracks, now)
		end
		local playing = animator:GetPlayingAnimationTracks()
		if #playing > 0 then
			afterTracks(body, playing, hold, move, seconds, deltaTime)
			strike(body, now)
			HitReactions.Apply(body.reaction, body, deltaTime)
			return
		end
	end

	local hips, chest, waist = Poses.poseTorso(body, move, seconds, now)
	apply(body, "Root", HIPS:Inverse() * hips * HIPS)
	apply(body, "Waist", waist)
	apply(body, "Neck", poseHead(body, chest))
	applyLimb(body, "RightLeg", Poses.poseLeg(body, hips, 1, now))
	applyLimb(body, "LeftLeg", Poses.poseLeg(body, hips, -1, now))

	if body.zombie then
		applyLimb(body, "RightArm", Poses.poseZombieArm(body, 1, now))
		applyLimb(body, "LeftArm", Poses.poseZombieArm(body, -1, now))
		strike(body, now)
		HitReactions.Apply(body.reaction, body, deltaTime)
		return
	end
	local right, left = Poses.poseFreeArm(body, chest, 1, now), Poses.poseFreeArm(body, chest, -1, now)
	local rightHand = Vector3.zero
	if hold then
		tiltHead(body, move, seconds)
		local pose = handle(body, move, seconds, deltaTime)
		rightHand = pose.right or rightHand
		local goal = withinReach(chest, poseHeld(body, hold, chest, move, seconds))
		local amount = 1 - math.exp(-HELD_RESPONSE * deltaTime)
		body.heldPose = (body.heldPose or goal):Lerp(goal, move and not move.soft and 1 or amount)
		body.grip.Transform = body.grip.C0:Inverse() * HOLDER:Inverse() * chest:Inverse() * body.heldPose
		local leftHand = pose.left or HoldPoses.LeftHand(body.held, move, seconds)
		body.leftHand = (body.leftHand or leftHand):Lerp(leftHand, pose.left and pose.sure or amount)
		showMagazine(body, move, seconds)
	end
	local held = body.weights.held
	if held > 0.01 and body.heldPose then
		local under = Vector3.new(0, -(body.hold.under or 0), 0)
		Poses.blend(right, Poses.reach(chest, 1, body.heldPose * (rightHand + under)), held)
		if body.hold.twoHands and body.leftHand then
			Poses.blend(left, Poses.reach(chest, -1, body.heldPose * (body.leftHand + under)), held)
		end
	else
		body.heldPose = nil
	end
	applyLimb(body, "RightArm", right)
	applyLimb(body, "LeftArm", left)
	HitReactions.Apply(body.reaction, body, deltaTime)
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

	local animator = humanoid:FindFirstChildOfClass("Animator")
	local isPerson = not isZombie and CollectionService:HasTag(character, PERSON_TAG)
	if not animator and (isZombie or isPerson) then
		animator = Instance.new("Animator") -- Only on this client: it moves them on its own.
		animator.Parent = humanoid
	end
	local body = {
		character = character,
		humanoid = humanoid,
		root = root,
		animator = animator,
		zombie = isZombie,
		person = isPerson,
		juggernaut = character:GetAttribute("Kind") == "Juggernaut",
		scale = character:GetScale(),
		floorParams = floorParams,
		seed = math.random() * 100,
		-- How much it is doing each thing, from 0 to 1.
		weights = { Crouch = 0, Slide = 0, Dive = 0, Prone = 0, move = 0, run = 0, air = 0, held = 0, aiming = 0 },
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
		shotAt = -math.huge,
		landing = Spring.New(0, 130, 15),
		kick = Spring.New(0, 260, 22),
		flinch = Spring.New(Vector3.zero, 160, 13),
		reaction = HitReactions.New(),
	}
	bodies[character] = body
	humanoid.Died:Once(function()
		if body.tracks then
			body.tracks:Destroy()
		end
	end)

	local health = humanoid.Health
	humanoid.HealthChanged:Connect(function(newHealth)
		if newHealth < health and not BodyChoices.IsHit(body) then
			body.flinch.speed += Vector3.new(-160, 0, (math.random() - 0.5) * 260)
		end
		health = newHealth
	end)
	character:GetAttributeChangedSignal("HitAt"):Connect(function()
		body.hitAt = os.clock()
		HitReactions.Hit(body.reaction, body)
	end)
	character:GetAttributeChangedSignal("Attacks"):Connect(function()
		body.attackedAt = os.clock()
		body.strike = isZombie and ZombieAttacks.Pick(body) or nil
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
			if bodies[character].tracks then
				bodies[character].tracks:Destroy()
			end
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
	-- Whoever the player talks to greets them, or attends to them.
	game:GetService("ProximityPromptService").PromptTriggered:Connect(function(prompt)
		local person = prompt:FindFirstAncestorWhichIsA("Model")
		local body = person and bodies[person]
		if body and body.person and body.tracks then
			BodyChoices.Talked(body, body.tracks)
		end
	end)
	-- After the animations of the frame, before the physics.
	RunService.PreSimulation:Connect(update)
end

return BodyAnimator
