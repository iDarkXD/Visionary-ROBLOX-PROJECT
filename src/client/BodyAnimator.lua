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
		ReloadEmpty, Inspecting    see HoldPoses
		Attacks     of a zombie, how many times it has attacked (see Zombies)

	Animations played on the character's Animator win over this, in the joints that they move.
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local HeldItem = require(Shared:WaitForChild("HeldItem"))
local R6 = require(Shared:WaitForChild("R6"))
local HoldPoses = require(script.Parent:WaitForChild("HoldPoses"))
local Keyframes = require(script.Parent:WaitForChild("Keyframes"))
local Movement = require(script.Parent:WaitForChild("Movement"))
local Spring = require(script.Parent:WaitForChild("Spring"))

local BodyAnimator = {}

local ZOMBIE_TAG = "Zombie"
local RANGE = 250 -- Studs from the camera; farther bodies stay still.
local TURN = 2 * math.pi

-- Studs, of an R6 body. Heights are from the middle of the body.
local GROUND = -3 -- The floor, standing still.
local LEG, ARM = 2, 1.4 -- From the joint to the sole, and to the palm.
local HIPS = CFrame.new(0, -1, 0)
local CHEST = Vector3.new(0, 0.55, 0)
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

-- The zombies' way to strike, on top of their arms.
local ZOMBIE_ATTACK = {
	{ 0, turn(0) },
	{ 0.4, turn(75, 0, 0) },
	{ 0.55, turn(-45, 0, 0), Keyframes.HARD },
	{ 0.95, turn(0) },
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
	local hit = workspace:Raycast(root.Position, Vector3.new(0, -AIRBORNE, 0), body.floorParams)
	local floor = hit and hit.Position.Y - root.Position.Y or GROUND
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
	for _, name in ipairs(STANCES) do
		ease(weights, name, stance == name and 1 or 0, STANCE_RESPONSE, deltaTime)
	end
	body.lying = math.min(1, weights.Slide + weights.Dive + weights.Prone)

	local velocity = root.CFrame:VectorToObjectSpace(root.AssemblyLinearVelocity)
	body.velocity = body.velocity:Lerp(velocity, 1 - math.exp(-12 * deltaTime))
	updateGround(body, velocity, deltaTime)

	local flat = Vector3.new(body.velocity.X, 0, body.velocity.Z)
	local speed = flat.Magnitude
	body.speed = speed
	ease(weights, "move", math.clamp((speed - 0.5) / 5, 0, 1), 12, deltaTime)
	ease(weights, "run", math.clamp((speed - 17) / 5, 0, 1), 8, deltaTime)
	if speed > 0.6 then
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

	local aiming = now - body.attackedAt < AIM_SECONDS or stance ~= nil and stance ~= "Stand"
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

-- The torso, seen from the middle of the character.
local function poseTorso(body, move, seconds, now)
	local weights = body.weights
	local upright = 1 - body.lying
	local swing, sway = math.cos(body.phase * TURN), math.sin(body.phase * TURN)
	local ahead = math.clamp(-body.velocity.Z / 16, -1, 1.4)
	local aside = math.clamp(body.velocity.X / 16, -1, 1)
	local landing = body.landing.value

	local hips = HIPS
	for _, name in ipairs(STANCES) do
		hips = hips:Lerp(HIPS_IN[name], weights[name])
	end

	-- Breathing, and the weight on one leg and the other.
	local breath = math.sin(now * 1.7 + body.seed)
	local rest = math.sin(now * 0.45 + body.seed) * (1 - weights.move) * upright
	local bob = weights.move * lerp(0.1, 0.2, weights.run) * (1 + math.cos(body.phase * 2 * TURN)) / 2
	local shift = CFrame.new(sway * 0.07 * weights.move + rest * 0.05, -bob - math.max(0, landing), 0)

	local pitch = -ahead * lerp(5, 11, weights.run) - landing * 26 + breath * 0.5 + body.flinch.value.X
	local roll = -aside * 5 + math.clamp(body.spin * body.speed * 0.09, -9, 9)
		- sway * 2.5 * weights.move - rest * 1.2 + body.flinch.value.Z
	local yaw = -swing * lerp(5, 9, weights.run) * weights.move + rest * 3
	if body.zombie then
		pitch -= 12
		roll += sway * 7 * weights.move
		yaw *= 1.8
	end
	pitch += math.deg(body.look) * 0.2 * weights.held

	local torso = shift * hips
		* CFrame.fromOrientation(math.rad(pitch * upright), 0, math.rad(roll * lerp(0.35, 1, upright)))
		* CFrame.Angles(0, (body.heading * 0.65 + math.rad(body.twist)) * upright + math.rad(yaw) * lerp(0.5, 1, upright), 0)
	if move and move.torso then
		torso *= Keyframes.At(move.torso, seconds)
	end
	return torso * HIPS:Inverse()
end

local function poseLeg(body, torso, side, now)
	local weights = body.weights
	local name, index = side > 0 and "RightLeg" or "LeftLeg", side > 0 and 1 or 2
	local ground = Vector3.new(0, body.ground, 0)

	local foot = FEET_IN.Stand[index]:Lerp(FEET_IN.Crouch[index], weights.Crouch)
	foot = CFrame.Angles(0, body.heading * 0.6 + math.rad(body.twist) * 0.5 * (1 - weights.Crouch), 0) * foot + ground

	-- Walking.
	local duty = math.clamp(0.62 - body.speed * 0.011, 0.36, 0.6)
	local along, lift = stepAt(body.phase + (side > 0 and 0 or 0.5), duty)
	local reach = math.min(1.55, 0.35 + body.speed * 0.085) * lerp(1, 0.75, weights.Crouch)
	if body.zombie and side < 0 then
		reach *= 0.6 -- It limps.
		lift *= 0.3
	end
	local step = ground + Vector3.new(side * 0.45, lift * lerp(0.5, 0.85, weights.run), 0) + body.direction * along * reach
	foot = foot:Lerp(step, weights.move * (1 - weights.Slide))

	-- In the air, one knee up.
	local hip = torso * Vector3.new(side * 0.5, -1, 0)
	foot = foot:Lerp(hip + (side > 0 and Vector3.new(0, -1.35, -0.8) or Vector3.new(0, -1.8, 0.6)), weights.air)
	foot = foot:Lerp(FEET_IN.Slide[index] + ground, weights.Slide)

	local pose = R6.Reach(name, torso:PointToObjectSpace(foot), LEG, 1.15, 0.05)
	if weights.Dive > 0.01 then
		pose = pose:Lerp(R6.Turn(name, turn(-8 + math.sin(now * 8 + side) * 7, 0, side * 5)), weights.Dive)
	end
	if weights.Prone > 0.01 then
		-- Crawling, one knee and then the other.
		local bend = math.max(0, math.sin((body.phase + (side > 0 and 0 or 0.5)) * TURN)) * weights.move
		pose = pose:Lerp(R6.Turn(name, at(0, 0.5 * bend, 0, -2, 0, side * (9 + 30 * bend))), weights.Prone)
	end
	return pose
end

-- An arm with nothing to hold.
local function poseFreeArm(body, torso, side, now)
	local weights = body.weights
	local name = side > 0 and "RightArm" or "LeftArm"
	-- Against the leg of its side.
	local swing = -side * math.cos(body.phase * TURN) * weights.move

	local pitch = 4 + swing * lerp(30, 58, weights.run) + 12 * weights.run
	local inward = math.max(0, swing) * 16
	local outward = 5 + 3 * weights.run + math.sin(now * 1.7 + body.seed) * 1.2
	pitch = lerp(pitch, 34 + swing * 12, weights.Crouch)
	inward = lerp(inward, 14, weights.Crouch)
	pitch = lerp(pitch, 24 + math.sin(now * 9 + side) * 8, weights.air)
	outward = lerp(outward, 42 + math.cos(now * 9 + side) * 6, weights.air)
	local pose = R6.Turn(name, turn(pitch, inward * side, outward * side))

	if weights.Slide > 0.01 then
		-- One hand on the ground and the other keeping the balance.
		local sliding = side > 0
			and R6.Reach(name, torso:PointToObjectSpace(Vector3.new(1.4, body.ground + 0.25, 0.75)), ARM, 0.4, 0.2)
			or R6.Turn(name, turn(58, 0, -34))
		pose = pose:Lerp(sliding, weights.Slide)
	end
	if weights.Dive > 0.01 then
		pose = pose:Lerp(R6.Turn(name, turn(164, 0, side * 6)), weights.Dive)
	end
	if weights.Prone > 0.01 then
		local along = stepAt(body.phase + (side > 0 and 0.5 or 0), 0.5) * weights.move
		local hand = Vector3.new(side * 0.95, body.ground + 0.2, -1.75 - 0.5 * along)
		pose = pose:Lerp(R6.Reach(name, torso:PointToObjectSpace(hand), ARM, 0.7, 0.4), weights.Prone)
	end
	return pose
end

local function poseZombieArm(body, side, now)
	local name = side > 0 and "RightArm" or "LeftArm"
	local seed = body.seed + side * 2
	local pitch = (side > 0 and 84 or 70) + math.sin(now * 1.9 + seed) * 6 + math.cos(body.phase * TURN) * side * 7
	local pose = turn(pitch, side * (4 + math.sin(now * 1.3 + seed) * 4), 0)
	local strike = now - body.attackedAt - (side > 0 and 0 or 0.06)
	if strike < Keyframes.Length(ZOMBIE_ATTACK) then
		pose *= Keyframes.At(ZOMBIE_ATTACK, strike)
	end
	return R6.Turn(name, pose)
end

-- Where what it holds is, seen from the middle of the character.
local function poseHeld(body, hold, torso, move, seconds)
	local weights, poses = body.weights, hold.body
	local level = CFrame.new(torso * CHEST)
	local aim = level * CFrame.Angles(body.look, 0, 0)
	local pose
	if move then
		pose = (move.aimed and aim or level * CFrame.Angles(body.look * 0.5, 0, 0)) * Keyframes.At(move.body, seconds)
	else
		pose = level * CFrame.Angles(body.look * 0.5, 0, 0) * poses.rest
		if poses.aim then
			pose = pose:Lerp(aim * poses.aim, weights.aiming)
		end
		pose = pose:Lerp(level * poses.run, weights.run * (1 - weights.aiming))
		pose = pose:Lerp(aim * poses.low, math.min(1, weights.Dive + weights.Prone))
	end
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

local function poseHead(body, torso)
	local wanted = CFrame.Angles(body.look * 0.85, 0, 0)
	if body.zombie then
		wanted = turn(10, 0, 14 + math.sin(body.phase * TURN) * 6)
	end
	local axis, angle = (torso.Rotation:Inverse() * wanted):ToAxisAngle()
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
	body.applied[name] = R6.Pose(joint, pose)
end

local function animate(body, now, deltaTime)
	updateState(body, now, deltaTime)
	local hold = updateHeld(body, now, deltaTime)
	local move, seconds
	if hold then
		move, seconds = HoldPoses.MoveOf(hold, body.character, body.attackedAt, body.heldSince)
	end
	body.animated = isAnimated(body)

	local torso = poseTorso(body, move, seconds, now)
	apply(body, "Root", torso)
	apply(body, "Neck", poseHead(body, torso))
	apply(body, "RightLeg", poseLeg(body, torso, 1, now))
	apply(body, "LeftLeg", poseLeg(body, torso, -1, now))

	if body.zombie then
		apply(body, "RightArm", poseZombieArm(body, 1, now))
		apply(body, "LeftArm", poseZombieArm(body, -1, now))
		return
	end
	local right, left = poseFreeArm(body, torso, 1, now), poseFreeArm(body, torso, -1, now)
	if hold then
		local goal = poseHeld(body, hold, torso, move, seconds)
		local blend = 1 - math.exp(-HELD_RESPONSE * deltaTime)
		body.heldPose = (body.heldPose or goal):Lerp(goal, move and not move.soft and 1 or blend)
		body.grip.Transform = body.grip.C0:Inverse() * torso:Inverse() * body.heldPose
		local leftHand = HoldPoses.LeftHand(body.held, move, seconds)
		body.leftHand = (body.leftHand or leftHand):Lerp(leftHand, blend)
		showMagazine(body, move, seconds)
	end
	local held = body.weights.held
	if held > 0.01 and body.heldPose then
		local inTorso = torso:Inverse() * body.heldPose
		right = right:Lerp(R6.Reach("RightArm", inTorso.Position, ARM, 0.7, 0.6), held)
		if body.hold.twoHands and body.leftHand then
			left = left:Lerp(R6.Reach("LeftArm", inTorso * body.leftHand, ARM, 0.7, 0.6), held)
		end
	else
		body.heldPose = nil
	end
	apply(body, "RightArm", right)
	apply(body, "LeftArm", left)
end

------------------------------------------------------------------------------- Whose bodies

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
		landing = Spring.New(0, 130, 15),
		kick = Spring.New(0, 260, 22),
		flinch = Spring.New(Vector3.zero, 160, 13),
		applied = {},
		tracks = {},
	}
	bodies[character] = body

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
	end)
end

local function isPosable(body)
	if body.humanoid.Health <= 0 or not body.character:IsDescendantOf(workspace) then
		return false
	end
	if not body.joints then
		-- Its parts may arrive after the character.
		body.joints = R6.FindJoints(body.character)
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
	-- After the animations of the frame, before the physics.
	RunService.PreSimulation:Connect(update)
end

return BodyAnimator
