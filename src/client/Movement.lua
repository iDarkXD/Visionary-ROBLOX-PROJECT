--[[
	Movement (ModuleScript, client only)

	How the player moves, besides walking:
		Shift (hold)  run, while there is stamina
		C             crouch, and stand up again. While running, slide
		Z             throw themself to the ground, and stand up again
		Space         also stands up

	The player's own client moves the character. The attribute "Stance" of the character (a name
	of STANCES, or nothing when standing) lets every client pose its body, on top of whatever
	animation is playing or, in some stances, instead of it. The attribute "Reaching", set by
	Crates on the server, raises its arms.

		Movement.Init()
		Movement.GetStamina() -> 0 to 1, whether the player has to recover before running again
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local ItemCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ItemCatalog"))

local Movement = {}

local RUN_KEY = Enum.KeyCode.LeftShift
local CROUCH_KEY = Enum.KeyCode.C
local DIVE_KEY = Enum.KeyCode.Z

-- speed and height: times the normal walking speed and hip height. camera: studs it goes down.
local STANCES = {
	Stand = { speed = 1, height = 1, camera = 0 },
	Crouch = { speed = 0.5, height = 0.56, camera = 0 },
	Slide = { speed = 1, height = 0.36, camera = 0.9 },
	Dive = { speed = 1, height = 0.6, camera = 1 },
	Prone = { speed = 0.28, height = 0.34, camera = 1.7 },
}
local STAND = "Stand"
local RUN_SPEED = 1.5 -- Times the normal walking speed.
local RESPONSE = 14 -- How fast the body goes from one stance to another.

local SLIDE_SECONDS = 0.85
local SLIDE_SPEED, SLIDE_END_SPEED = 36, 14 -- Studs per second.
local DIVE_SPEED, DIVE_LIFT = 32, 24
local DIVE_MIN_SECONDS, DIVE_PUSH_SECONDS = 0.25, 0.9

-- TODO: decision pending (stamina balance).
local MAX_STAMINA = 100
local RUN_COST = 12 -- Per second.
local SLIDE_COST, DIVE_COST = 15, 20
local RECOVERY = 18 -- Per second...
local RECOVERY_DELAY = 0.8 -- ...after these seconds without spending any.
local RECOVERED = 20 -- After running out, what it takes to run again.

-- Degrees each joint turns in each stance.
local POSES = {
	-- Left foot forward, right knee near the ground.
	Crouch = {
		LeftHip = 80, LeftKnee = -84, LeftAnkle = 4, RightHip = 30, RightKnee = -108, RightAnkle = 46,
		Waist = -14, Neck = 10,
	},
	-- Leaning back, feet first.
	Slide = {
		Root = 56, Waist = -10, Neck = -28, LeftHip = 30, LeftKnee = -4, RightHip = 52, RightKnee = -88,
		RightAnkle = 16, LeftShoulder = -42, RightShoulder = 20, LeftElbow = 24, RightElbow = 62,
	},
	-- Flat in the air, arms ahead.
	Dive = {
		Root = -70, Waist = 6, Neck = 38, LeftShoulder = 158, RightShoulder = 158, LeftHip = -6, RightHip = -10,
		LeftKnee = -14, RightKnee = -24, LeftAnkle = -30, RightAnkle = -30,
	},
	-- Lying face down, on the elbows.
	Prone = {
		Root = -84, Waist = 8, Neck = 46, LeftShoulder = 128, RightShoulder = 128, LeftElbow = 48, RightElbow = 48,
		LeftHip = -4, RightHip = -4, LeftAnkle = -44, RightAnkle = -44,
	},
}
-- How much of the animation that is playing shows in each stance. All of it, if not here.
local ANIMATED = { Slide = 0, Dive = 0, Prone = 0.4 }
local REACHING = { LeftShoulder = 58, RightShoulder = 58, LeftElbow = 22, RightElbow = 22, Waist = -16 }
local JOINTS = {
	"Root", "Waist", "Neck", "LeftShoulder", "RightShoulder", "LeftElbow", "RightElbow",
	"LeftHip", "RightHip", "LeftKnee", "RightKnee", "LeftAnkle", "RightAnkle",
}
local EMPTY = {}

local player = Players.LocalPlayer

-- The local character: { character, humanoid, root, stance, since (when it took it), direction
-- (of the slide or dive), standingHeight (nil while standing), speed, cameraDrop }.
local own

local stamina = MAX_STAMINA
local lastSpent = 0
local exhausted = false
local running = false

local posed = {} -- [character] = { [joint name] = { joint, angle, animated, base, applied } }

------------------------------------------------------------------------------- Stamina

local function spend(amount)
	stamina = math.max(0, stamina - amount)
	lastSpent = os.clock()
	if stamina == 0 then
		exhausted = true
	end
end

local function canSpend(amount)
	return not exhausted and stamina >= amount
end

local function recover(amount)
	stamina = math.min(MAX_STAMINA, stamina + amount)
	if stamina >= RECOVERED then
		exhausted = false
	end
end

function Movement.GetStamina()
	return stamina / MAX_STAMINA, exhausted
end

------------------------------------------------------------------------------- Stances

local function isGrounded()
	return own.humanoid.FloorMaterial ~= Enum.Material.Air
end

local function isMoving()
	return own.humanoid.MoveDirection.Magnitude > 0.1
end

local function setStance(stance)
	if stance == own.stance then
		return
	end
	if not own.standingHeight then
		own.standingHeight = own.humanoid.HipHeight
	end
	own.stance = stance
	own.since = os.clock()
	ReplicatedStorage.SetStance:FireServer(stance)
end

-- Moves the character along the ground, leaving alone whether it rises or falls.
local function push(speed)
	local velocity = own.direction * speed
	own.root.AssemblyLinearVelocity = Vector3.new(velocity.X, own.root.AssemblyLinearVelocity.Y, velocity.Z)
end

local function slide()
	spend(SLIDE_COST)
	own.direction = own.humanoid.MoveDirection.Unit
	setStance("Slide")
end

local function dive()
	spend(DIVE_COST)
	own.direction = own.humanoid.MoveDirection.Unit
	setStance("Dive")
	own.humanoid:ChangeState(Enum.HumanoidStateType.Freefall)
	push(DIVE_SPEED)
	own.root.AssemblyLinearVelocity += Vector3.new(0, DIVE_LIFT, 0)
end

local function onInputBegan(input, gameProcessed)
	if gameProcessed or not own or own.humanoid.Health <= 0 or UserInputService:GetFocusedTextBox() then
		return
	end
	local key, stance = input.KeyCode, own.stance
	if stance == "Slide" or stance == "Dive" then
		return
	elseif key == CROUCH_KEY then
		if running and isGrounded() and canSpend(SLIDE_COST) then
			slide()
		else
			setStance(stance == "Crouch" and STAND or "Crouch")
		end
	elseif key == DIVE_KEY then
		if stance == "Prone" then
			setStance(STAND)
		elseif isMoving() and isGrounded() and canSpend(DIVE_COST) then
			dive()
		else
			setStance("Prone")
		end
	elseif key == RUN_KEY then
		setStance(STAND)
	end
end

local function watchCharacter(character)
	own, running = nil, false
	stamina, exhausted = MAX_STAMINA, false
	local humanoid = character:WaitForChild("Humanoid", 10)
	local root = character:WaitForChild("HumanoidRootPart", 10)
	if not humanoid or not root or player.Character ~= character then
		return
	end
	own = { character = character, humanoid = humanoid, root = root, stance = STAND, since = 0, speed = 1, cameraDrop = 0 }
	local mine = own
	local standing = {
		[Enum.HumanoidStateType.Jumping] = true,
		[Enum.HumanoidStateType.Swimming] = true,
		[Enum.HumanoidStateType.Climbing] = true,
		[Enum.HumanoidStateType.Seated] = true,
	}
	humanoid.StateChanged:Connect(function(_, newState)
		if own == mine and standing[newState] then
			setStance(STAND)
		end
	end)
end

-- Goes on with what takes time: sliding and diving.
local function updateStance()
	local elapsed = os.clock() - own.since
	if own.stance == "Slide" then
		if elapsed < SLIDE_SECONDS then
			push(SLIDE_SPEED + (SLIDE_END_SPEED - SLIDE_SPEED) * elapsed / SLIDE_SECONDS)
		else
			setStance(UserInputService:IsKeyDown(RUN_KEY) and STAND or "Crouch")
		end
	elseif own.stance == "Dive" then
		if elapsed > DIVE_MIN_SECONDS and isGrounded() then
			setStance("Prone")
		elseif elapsed < DIVE_PUSH_SECONDS then
			push(DIVE_SPEED)
		end
	end
end

local function updateOwn(deltaTime, blend)
	local humanoid = own.humanoid
	updateStance()

	running = own.stance == STAND and not exhausted and isMoving()
		and UserInputService:IsKeyDown(RUN_KEY) and not UserInputService:GetFocusedTextBox()
	if running then
		spend(RUN_COST * deltaTime)
	elseif os.clock() - lastSpent > RECOVERY_DELAY then
		recover(RECOVERY * deltaTime)
	end

	local stance = STANCES[own.stance]
	local speed = stance.speed * (running and RUN_SPEED or 1)
	if speed ~= own.speed then
		-- Scaled, so that what other systems do to the speed is kept.
		humanoid.WalkSpeed = humanoid.WalkSpeed / own.speed * speed
		own.speed = speed
	end

	if own.standingHeight then
		local wanted = own.standingHeight * stance.height
		local height = humanoid.HipHeight + (wanted - humanoid.HipHeight) * blend
		if math.abs(wanted - height) < 0.005 then
			height = wanted
			if own.stance == STAND then
				own.standingHeight = nil
			end
		end
		humanoid.HipHeight = height
	end

	local drop = own.cameraDrop + (stance.camera - own.cameraDrop) * blend
	if math.abs(stance.camera - drop) < 0.005 then
		drop = stance.camera
	end
	if drop ~= own.cameraDrop then
		humanoid.CameraOffset += Vector3.new(0, own.cameraDrop - drop, 0)
		own.cameraDrop = drop
	end
end

------------------------------------------------------------------------------- Posing bodies

-- A stance with a pose, or nil.
local function stanceOf(character)
	local stance = own and own.character == character and own.stance or character:GetAttribute("Stance")
	return POSES[stance] and stance or nil
end

local function reachOf(character)
	return character:GetAttribute("Reaching") and REACHING or EMPTY
end

-- Finds the joint the first time: limbs may arrive after the character.
local function findJoint(character, name)
	local joint = character:FindFirstChild(name, true)
	return joint and (joint:IsA("Motor6D") or joint:IsA("AnimationConstraint")) and joint or nil
end

-- Returns whether the character is still posed.
local function poseCharacter(character, joints, blend)
	local stance, reaching = stanceOf(character), reachOf(character)
	local pose = POSES[stance] or EMPTY
	local armed = character:FindFirstChildOfClass("Tool") ~= nil
	local active = stance ~= nil or reaching ~= EMPTY

	for _, name in ipairs(JOINTS) do
		local target, animated = (pose[name] or 0) + (reaching[name] or 0), ANIMATED[stance] or 1
		if armed and (name == "RightShoulder" or name == "RightElbow") then
			-- The animation raises the arm: what is in the hand keeps pointing ahead.
			target, animated = name == "RightShoulder" and -(pose.Root or 0) or 0, 1
		end
		local data = joints[name]
		if not data then
			data = { angle = 0, animated = 1 }
			joints[name] = data
		end
		data.angle += (target - data.angle) * blend
		data.animated += (animated - data.animated) * blend
		if target == 0 and animated == 1 and math.abs(data.angle) < 0.2 and data.animated > 0.99 then
			data.angle, data.animated, data.applied = 0, 1, nil
			continue
		end
		active = true
		if not (data.joint and data.joint.Parent) then
			data.joint = findJoint(character, name)
		end
		local joint = data.joint
		if joint then
			-- What the animation wants. If nothing has touched the joint since the last frame,
			-- its transform is still ours: turning it again would never stop.
			local base = joint.Transform
			if base == data.applied then
				base = data.base
			end
			joint.Transform = CFrame.Angles(math.rad(data.angle), 0, 0) * CFrame.identity:Lerp(base, data.animated)
			data.base, data.applied = base, joint.Transform
		end
	end
	return active
end

local function updatePoses(blend)
	for _, other in ipairs(Players:GetPlayers()) do
		local character = other.Character
		if character and not posed[character]
			and (stanceOf(character) or reachOf(character) ~= EMPTY) then
			posed[character] = {}
		end
	end
	for character, joints in pairs(posed) do
		if not character:IsDescendantOf(workspace) or not poseCharacter(character, joints, blend) then
			posed[character] = nil
		end
	end
end

-------------------------------------------------------------------------------

local function update(deltaTime)
	local blend = 1 - math.exp(-RESPONSE * deltaTime)
	if own and own.humanoid.Parent and own.humanoid.Health > 0 then
		updateOwn(deltaTime, blend)
	end
	updatePoses(blend)
end

function Movement.Init()
	UserInputService.InputBegan:Connect(onInputBegan)
	ReplicatedStorage:WaitForChild("UseItem").OnClientEvent:Connect(function(itemId)
		recover(ItemCatalog.ITEMS[itemId].use.stamina or 0)
	end)
	player.CharacterAdded:Connect(watchCharacter)
	if player.Character then
		task.spawn(watchCharacter, player.Character)
	end
	-- After the animations of the frame, before the physics.
	RunService.PreSimulation:Connect(update)
end

return Movement
