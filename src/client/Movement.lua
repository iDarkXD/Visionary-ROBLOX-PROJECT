--[[
	Movement (ModuleScript, client only)

	How the player moves, besides walking (the keys are in Inputs):
		Run      while there is stamina
		Crouch   and stand up again. While running, slide; again, to stop sliding
		Dive     throw themself to the ground, and stand up again
		Jumping also stands up
	The more they carry, the faster running, sliding and diving tire them. Whoever carries too much
	is slow, and cannot slide or dive; with even more, they cannot move (see InventoryLayout). Skills
	and traits change some of it (see Perks and TraitCatalog). Hunger, thirst, cold, heat, infection,
	radiation and fatigue make stamina come back slower (see SurvivalCatalog).

	The player's own client moves the character. The server puts its stance (a name of STANCES,
	or nothing when standing) in the attribute "Stance" of the character, and how high it looks in
	"LookPitch", so that every client can pose its body (see BodyAnimator).

		Movement.Init()
		Movement.GetStamina() -> 0 to 1, whether the player has to recover before running again
		Movement.GetStance()  -> a name of STANCES
		Movement.IsRunning()  -> boolean
		Movement.GetBurden()  -> "Heavy" or "Stuck", for what they carry, or nil
		Movement.IsThrown()   -> whether they are sliding or diving, rather than on their feet
		Movement.SetAiming(aiming)  -- Meanwhile, slowly and without running (see Aiming).
		Movement.SetLeaning(leaning)  -- Meanwhile, without running (see Peek).
	What the player holds makes them slower, by its `mobility` (see WeaponCatalog).
		Movement.Push(velocity)     -- Something throws the player.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local HeldItem = require(Shared:WaitForChild("HeldItem"))
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Perks = require(Shared:WaitForChild("Perks"))
local SurvivalCatalog = require(Shared:WaitForChild("SurvivalCatalog"))
local TraitCatalog = require(Shared:WaitForChild("TraitCatalog"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))

local Movement = {}

-- speed: times the normal walking speed. drop: studs the body goes down. camera: studs the
-- camera goes down besides.
local STANCES = {
	Stand = { speed = 1, drop = 0, camera = 0 },
	Crouch = { speed = 0.5, drop = 1, camera = 0 },
	Slide = { speed = 0.5, drop = 1.7, camera = 0.5 },
	Dive = { speed = 0.28, drop = 1.2, camera = 0.9 },
	Prone = { speed = 0.28, drop = 1.7, camera = 1.5 },
}
local STAND = "Stand"
local Tree = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Mutations"))
local RUN_SPEED = 1.5 -- Times the normal walking speed.
local AIM_SPEED = 0.65 -- Besides.
-- And for what they carry. Not exactly 0, because the speed is scaled, and scaled back.
local BURDEN_SPEED = { Heavy = 0.4, Stuck = 0.001 }
local RESPONSE = 14 -- How fast the body goes from one stance to another.

-- Sliding and diving. Speeds are in studs per second; running is 24.
local SLIDE_SPEED, SLIDE_END_SPEED = 46, 19
local SLIDE_BRAKE = 25 -- What it slows down each second, on flat ground...
local SLOPE_PULL = 55 -- ...and what the steepest slope adds to that, or takes from it.
local MAX_SLIDE_SPEED, MAX_SLIDE_SECONDS = 60, 2.5
local SLOPE_DEPTH = 8 -- Studs under the player where the ground is looked for.
local SLIDE_TURN = 1.6 -- Radians per second that the player can turn while sliding.
local SLIDE_STOP_SECONDS = 0.25 -- Before this, it cannot be stopped.
local DIVE_SPEED, DIVE_LIFT = 44, 36
local DIVE_MIN_SECONDS, DIVE_MAX_SECONDS = 0.25, 1.2
local SKID_SPEED, SKID_BRAKE, SKID_END_SPEED = 30, 60, 5 -- On their belly, after a dive.
local CRASH_SECONDS, CRASH_SHARE = 0.12, 0.3 -- Going slower than that share of what they should, they have hit something.

local MAX_STAMINA = 100
local RUN_SECONDS = 180 -- What a full bar lasts running, without skills or traits.
local RUN_COST = MAX_STAMINA / RUN_SECONDS -- Per second.
local SLIDE_COST, DIVE_COST = 6, 12
local RECOVERY = 18 -- Per second...
local RECOVERY_DELAY = 0.8 -- ...after these seconds without spending any.
local RECOVERED = 20 -- After running out, what it takes to run again.
local LOAD_COST = 0.6 -- With a full load, running, sliding and diving tire this much more.

local LOOK_SECONDS, LOOK_STEP = 0.1, 3 -- How often the server is told how high it looks, and from how many degrees.

local player = Players.LocalPlayer

-- The local character: { character, humanoid, root, stance, since (when it took it), thrown (the
-- speed it slides at, or dives), direction (where to), standingHeight (nil while standing),
-- speed, cameraDrop, cannotJump }.
local own

local stamina = MAX_STAMINA
local lastSpent = 0
local exhausted = false
local running = false
local aiming = false
local leaning = false
local burden -- See Movement.GetBurden.
local load = 0 -- What they carry, as a share of what they can (see InventoryLayout.GetLoad).
local runToggled = false -- Without a keyboard, the button does not have to be held.
local sentLook, sentLookAt = 0, 0

------------------------------------------------------------------------------- Stamina

local function spend(amount)
	if player.Character and player.Character:GetAttribute("OpsInfiniteStamina") then return end
	stamina = math.max(0, stamina - amount)
	lastSpent = os.clock()
	if stamina == 0 then
		exhausted = true
	end
end

local function canSpend(amount)
	return not exhausted and stamina >= amount
end

local function naturalStamina()
	return MAX_STAMINA * (1 + Perks.Share(player, "Endurance") + TraitCatalog.Share(player, "Stamina"))
end

local function mostStamina()
	return math.max(naturalStamina(), player.Character and player.Character:GetAttribute("OpsStamina") or 0)
end

local function recover(amount)
	stamina = math.min(mostStamina(), stamina + amount)
	if stamina >= RECOVERED then
		exhausted = false
	end
end

-- How much more what they carry tires them.
local function loadFactor()
	return 1 + LOAD_COST * math.min(load, 1)
end

function Movement.GetStamina()
	return math.min(1, stamina / mostStamina()), exhausted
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
	own.thrown = nil
	ReplicatedStorage.SetStance:FireServer(stance)
end

-- Moves the character along the ground, leaving alone whether it rises or falls. Its own legs
-- push too, or else they would be a brake (see updateOwn).
local function push()
	local velocity = own.direction * own.thrown
	own.humanoid:Move(own.direction)
	own.root.AssemblyLinearVelocity = Vector3.new(velocity.X, own.root.AssemblyLinearVelocity.Y, velocity.Z)
end

-- Of sliding or diving.
local function costOf(usual)
	return usual * (1 - Perks.Share(player, "Acrobat")) * loadFactor()
end

local function slide()
	spend(costOf(SLIDE_COST))
	own.direction = own.humanoid.MoveDirection.Unit
	setStance("Slide")
	own.thrown = SLIDE_SPEED
end

local function wantsToRun()
	if Inputs.IsKeyboard() then
		return Inputs.IsDown("Run")
	end
	return runToggled
end

local function stopSliding()
	setStance(wantsToRun() and STAND or "Crouch")
end

local function dive()
	spend(costOf(DIVE_COST))
	own.direction = own.humanoid.MoveDirection.Unit
	setStance("Dive")
	own.thrown = DIVE_SPEED
	own.humanoid:ChangeState(Enum.HumanoidStateType.Freefall)
	push()
	own.root.AssemblyLinearVelocity = own.direction * DIVE_SPEED + Vector3.yAxis * DIVE_LIFT
end

-- Whether the player can change their stance right now.
local function isFree()
	return own ~= nil and own.humanoid.Health > 0 and own.stance ~= "Slide" and own.stance ~= "Dive"
end

local function onCrouch()
	if own and own.stance == "Slide" then
		if os.clock() - own.since > SLIDE_STOP_SECONDS then
			setStance("Crouch")
		end
	elseif not isFree() then
		return
	elseif running and isGrounded() and not burden and canSpend(costOf(SLIDE_COST)) then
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
	elseif burden then
		return
	elseif isMoving() and isGrounded() and canSpend(costOf(DIVE_COST)) then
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

local function watchCharacter(character)
	own, running = nil, false
	stamina, exhausted = mostStamina(), false
	character:GetAttributeChangedSignal("OpsFill"):Connect(function()
		if player.Character==character then stamina,exhausted=mostStamina(),false end
	end)
	local previous = character:GetAttribute("OpsStamina") or 0
	character:GetAttributeChangedSignal("OpsStamina"):Connect(function()
		if player.Character ~= character then return end
		local current = mostStamina()
		stamina = math.min(current, stamina * current / math.max(naturalStamina(),previous))
		previous = character:GetAttribute("OpsStamina") or 0
	end)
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

-- How much the ground goes down ahead: from 0, flat, to 1; or up, to -1.
local function slopeAhead()
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = { own.character }
	params.RespectCanCollide = true
	local hit = workspace:Raycast(own.root.Position, Vector3.yAxis * -SLOPE_DEPTH, params)
	return hit and hit.Normal:Dot(own.direction) or 0
end

-- The player turns a little while sliding, towards where they want to go.
local function steer(deltaTime)
	local wanted = own.humanoid.MoveDirection
	if wanted.Magnitude > 0.1 then
		local angle = own.direction:Angle(wanted.Unit, Vector3.yAxis)
		local most = SLIDE_TURN * deltaTime
		own.direction = CFrame.Angles(0, math.clamp(angle, -most, most), 0) * own.direction
	end
end

-- Goes on with what takes time: sliding and diving. The stance is already
-- "Prone" while skidding after a dive.
local function updateThrow(deltaTime)
	local elapsed = os.clock() - own.since
	local crashed = elapsed > CRASH_SECONDS
		and own.root.AssemblyLinearVelocity:Dot(own.direction) < own.thrown * CRASH_SHARE
	if own.stance == "Slide" then
		local farther = 1 + Perks.Share(player, "Slider") + TraitCatalog.Share(player, "Agility")
		own.thrown = math.min(MAX_SLIDE_SPEED, own.thrown + (slopeAhead() * SLOPE_PULL - SLIDE_BRAKE / farther) * deltaTime)
		if crashed or own.thrown < SLIDE_END_SPEED or elapsed > MAX_SLIDE_SECONDS * farther then
			stopSliding()
			return
		end
		steer(deltaTime)
	elseif own.stance == "Dive" then
		if elapsed > DIVE_MIN_SECONDS and isGrounded() then
			setStance("Prone")
			own.thrown = not crashed and SKID_SPEED or nil
		elseif elapsed > DIVE_MAX_SECONDS or crashed then
			own.thrown = nil -- It only falls.
		end
	else
		own.thrown -= SKID_BRAKE * deltaTime
		if crashed or own.thrown < SKID_END_SPEED then
			own.thrown = nil
		end
	end
	if own.thrown then
		push()
	end
end

-- A dive that has lost its speed ends too.
local function updateFall()
	if own.stance == "Dive" and os.clock() - own.since > DIVE_MIN_SECONDS and isGrounded() then
		setStance("Prone")
	end
end

-- Whether the player is healing themself.
local function isHealing()
	local state, slot = InventoryClient.Get(), player:GetAttribute("UsingSlot")
	local entry = state and slot and state.Hotbar[slot]
	return entry and ItemCatalog.ITEMS[entry.id].use and ItemCatalog.ITEMS[entry.id].use.health ~= nil
end

local function watchBurden(state)
	load = InventoryLayout.GetLoad(state, player)
	burden = load >= InventoryLayout.STUCK and "Stuck" or load >= InventoryLayout.HEAVY and "Heavy" or nil
end

local function updateStuck()
	local isStuck = burden == "Stuck"
	if isStuck ~= (own.cannotJump == true) then
		own.cannotJump = isStuck
		own.humanoid:SetStateEnabled(Enum.HumanoidStateType.Jumping, not isStuck)
	end
	if isStuck and own.thrown then
		own.thrown = nil
		if own.stance == "Slide" then
			setStance("Crouch")
		end
	end
end

-- Of what is in the hands, if it says.
local function heldMobility()
	local held = HeldItem.Of(own.character)
	local state = held and InventoryClient.Get()
	local entry = state and state.Hotbar[player:GetAttribute("HeldSlot") or 0]
	local attack = entry and entry.id == held:GetAttribute("ItemId") and ItemCatalog.GetAttack(entry)
	return math.min(attack and attack.mobility or 1, 1)
end

-- Times the normal one.
local function speedOf(stance)
	local speed = STANCES[stance].speed * heldMobility()
	if running then
		speed *= RUN_SPEED * (1 + (Tree.Has(player, 2, 2) and 0.08 or 0) + (Tree.Has(player, 5, 2) and 0.15 or 0) + Perks.Share(player, "Fleet") + TraitCatalog.Share(player, "Speed"))
	end
	if aiming then
		speed *= AIM_SPEED
	end
	if stance == "Crouch" then
		speed *= 1 + Perks.Share(player, "Light Feet")
	end
	if burden then
		local share = burden == "Heavy" and Perks.Share(player, "Pack Mule") or 0
		speed *= BURDEN_SPEED[burden] + (1 - BURDEN_SPEED[burden]) * share
	end
	if Perks.Has(player, "On the Go") and isHealing() then
		speed *= 1 + Perks.Share(player, "On the Go")
	end
	if SurvivalCatalog.IsLimping(player) then
		speed *= SurvivalCatalog.LIMP
	end
	return speed
end

local function updateOwn(deltaTime, blend)
	local humanoid = own.humanoid
	updateStuck()
	if own.thrown then
		updateThrow(deltaTime)
	else
		updateFall()
	end

	if exhausted or not isMoving() then
		runToggled = false
	end
	running = own.stance == STAND and not exhausted and not aiming and not leaning and burden ~= "Stuck" and isMoving() and wantsToRun()
		and not SurvivalCatalog.IsLimping(player)
	if running then
		spend(RUN_COST * (Tree.Has(player, 4, 2) and 0.75 or 1) * loadFactor() * deltaTime)
	elseif os.clock() - lastSpent > RECOVERY_DELAY then
		recover(RECOVERY * (1 + Perks.Share(player, "Second Wind")) * SurvivalCatalog.StaminaFactor(player) * deltaTime)
	end

	local stance = STANCES[own.stance]
	local speed = speedOf(own.stance)
	local override=own.character:GetAttribute("OpsSpeed")
	local base=humanoid.WalkSpeed/own.speed
	if override and base>0 then speed=override/base end
	if own.thrown then
		speed = own.thrown / (humanoid.WalkSpeed / own.speed)
	end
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

function Movement.GetBurden()
	return burden
end

function Movement.IsThrown()
	return own ~= nil and own.thrown ~= nil
end

function Movement.SetAiming(isAiming)
	aiming = isAiming
end

function Movement.SetLeaning(isLeaning)
	leaning = isLeaning
end

function Movement.Push(velocity)
	if own and own.humanoid.Health > 0 then
		own.thrown = nil
		own.humanoid:ChangeState(Enum.HumanoidStateType.Freefall)
		own.root.AssemblyLinearVelocity += velocity
	end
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
		local use = ItemCatalog.ITEMS[itemId].use
		recover(use.health and mostStamina() * Perks.Share(player, "Adrenaline") or use.stamina or 0)
	end)
	InventoryClient.Listen(watchBurden)
	player.CharacterAdded:Connect(watchCharacter)
	if player.Character then
		task.spawn(watchCharacter, player.Character)
	end
	-- After the animations of the frame, before the physics.
	RunService.PreSimulation:Connect(update)
end

return Movement
