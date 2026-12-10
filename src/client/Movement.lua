--[[
	Movement (ModuleScript, client only)

	How the player moves, besides walking (the keys are in Inputs):
		Run      while there is stamina
		Crouch   and stand up again. While running, slide
		Dive     throw themself to the ground, and stand up again
		Jumping also stands up

	The player's own client moves the character. The server puts its stance (a name of STANCES,
	or nothing when standing) in the attribute "Stance" of the character, and how high it looks in
	"LookPitch", so that every client can pose its body (see BodyAnimator).

		Movement.Init()
		Movement.GetStamina() -> 0 to 1, whether the player has to recover before running again
		Movement.GetStance()  -> a name of STANCES
		Movement.IsRunning()  -> boolean
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local ItemCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ItemCatalog"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))

local Movement = {}

-- speed: times the normal walking speed. drop: studs the body goes down. camera: studs the
-- camera goes down besides.
local STANCES = {
	Stand = { speed = 1, drop = 0, camera = 0 },
	Crouch = { speed = 0.5, drop = 1, camera = 0 },
	Slide = { speed = 1, drop = 1.7, camera = 0.5 },
	Dive = { speed = 1, drop = 1.2, camera = 0.9 },
	Prone = { speed = 0.28, drop = 1.7, camera = 1.5 },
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

local LOOK_SECONDS, LOOK_STEP = 0.1, 3 -- How often the server is told how high it looks, and from how many degrees.

local player = Players.LocalPlayer

-- The local character: { character, humanoid, root, stance, since (when it took it), direction
-- (of the slide or dive), standingHeight (nil while standing), speed, cameraDrop }.
local own

local stamina = MAX_STAMINA
local lastSpent = 0
local exhausted = false
local running = false
local runToggled = false -- Without a keyboard, the button does not have to be held.
local sentLook, sentLookAt = 0, 0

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

-- Whether the player can change their stance right now.
local function isFree()
	return own ~= nil and own.humanoid.Health > 0 and own.stance ~= "Slide" and own.stance ~= "Dive"
end

local function onCrouch()
	if not isFree() then
		return
	elseif running and isGrounded() and canSpend(SLIDE_COST) then
		slide()
	else
		setStance(own.stance == "Crouch" and STAND or "Crouch")
	end
end

local function onDive()
	if not isFree() then
		return
	elseif own.stance == "Prone" then
		setStance(STAND)
	elseif isMoving() and isGrounded() and canSpend(DIVE_COST) then
		dive()
	else
		setStance("Prone")
	end
end

local function onRun()
	runToggled = not runToggled
	if isFree() then
		setStance(STAND)
	end
end

local function wantsToRun()
	if Inputs.IsKeyboard() then
		return Inputs.IsDown("Run")
	end
	return runToggled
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
			setStance(wantsToRun() and STAND or "Crouch")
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

	if exhausted or not isMoving() then
		runToggled = false
	end
	running = own.stance == STAND and not exhausted and isMoving() and wantsToRun()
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
		local wanted = own.standingHeight - stance.drop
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

local function sendLook()
	local camera = workspace.CurrentCamera
	local now = os.clock()
	if not camera or now - sentLookAt < LOOK_SECONDS then
		return
	end
	local look = math.round(math.deg(math.asin(math.clamp(camera.CFrame.LookVector.Y, -1, 1))))
	if math.abs(look - sentLook) >= LOOK_STEP then
		sentLook, sentLookAt = look, now
		ReplicatedStorage.SetLook:FireServer(look)
	end
end

function Movement.GetStance()
	return own and own.stance or STAND
end

function Movement.IsRunning()
	return running
end

-------------------------------------------------------------------------------

local function update(deltaTime)
	local blend = 1 - math.exp(-RESPONSE * deltaTime)
	if own and own.humanoid.Parent and own.humanoid.Health > 0 then
		updateOwn(deltaTime, blend)
		sendLook()
	else
		running = false
	end
end

function Movement.Init()
	Inputs.OnPressed("Crouch", onCrouch)
	Inputs.OnPressed("Dive", onDive)
	Inputs.OnPressed("Run", onRun)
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
