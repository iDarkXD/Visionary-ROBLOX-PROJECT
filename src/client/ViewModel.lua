--[[
	ViewModel (ModuleScript, client only)

	In first person, the arms of the player and what they hold, as their own eyes see them. What
	others see is moved by BodyAnimator.

		ViewModel.Start(CameraController)
		ViewModel.Attack()     -- The player just shot, or struck, with what they hold.
		ViewModel.GetMuzzle()  -> Vector3, where their shots come out; nil if it is not on screen
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local HeldItem = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("HeldItem"))
local CameraFeel = require(script.Parent:WaitForChild("CameraFeel"))
local HoldPoses = require(script.Parent:WaitForChild("HoldPoses"))
local Keyframes = require(script.Parent:WaitForChild("Keyframes"))
local Movement = require(script.Parent:WaitForChild("Movement"))
local Spring = require(script.Parent:WaitForChild("Spring"))

local ViewModel = {}

local TURN = 2 * math.pi
local SIDES = { Right = "Right Arm", Left = "Left Arm" }

-- In studs, seen from the camera.
local ARM = Vector3.new(0.27, 1.8, 0.27) -- Thinner than it is, so that it does not fill the screen.
local PALM = 0.14 -- From the end of the arm to where it holds things.
local SHOULDERS = { Right = Vector3.new(0.6, -1.3, -0.3), Left = Vector3.new(-0.5, -1.3, -0.3) }
local OUT_OF_SIGHT = { Right = Vector3.new(0.6, -2.6, -0.3), Left = Vector3.new(-0.5, -2.6, -0.3) }
local BARE_RUN = Vector3.new(0.5, -0.72, -1.15) -- The right hand running with nothing in it.

local DRAWN_FROM = CFrame.new(0, -0.8, 0.25) * CFrame.Angles(math.rad(-45), 0, 0) -- Where things are taken out from.
local SLIDING = CFrame.new(-0.06, -0.05, 0) * CFrame.Angles(0, 0, math.rad(14))
local WALL_DISTANCE = 2.6 -- Nearer than this to a wall, it is held closer.
local AT_WALL = CFrame.new(0.05, -0.12, 0.45) * CFrame.Angles(math.rad(18), math.rad(16), 0)
local SWAY, MAX_SWAY = 0.022, 0.09 -- How much it is left behind when turning.
local RESPONSE = 28 -- How fast it goes from one position to another.

local player = Players.LocalPlayer
local controller -- CameraController

-- While it is on screen: { character, itemId, model, hold, held, heldSince, pieces, pose (of
-- what is held), left (where the left hand is in it) }.
local view
-- What the character has in the hands, and since when: also while it is not on screen, so that
-- going back to first person does not take it out again.
local heldModel, heldSince
local attackedAt = -math.huge
local lastCamera
local muzzle
local running, sliding, blocked = 0, 0, 0
local draw = Spring.New(0, 90, 15)
local sway = Spring.New(Vector3.zero, 110, 14)
local kick = Spring.New(0, 260, 20)

------------------------------------------------------------------------------- What is on screen

local function hide()
	if view then
		view.model:Destroy()
		view = nil
	end
	lastCamera, muzzle = nil, nil
end

-- `owner`: what moves it, "Held", "Magazine" or the name of an arm. `offset`: where it is in it.
local function addPiece(part, owner, offset)
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.LocalTransparencyModifier = 0
	table.insert(view.pieces, { part = part, owner = owner, offset = offset })
end

-- The arm, with the sleeves and the gloves over it (see Wardrobe), all made thinner.
local function addArm(character, side)
	local arm = character:FindFirstChild(SIDES[side])
	if not arm then
		return
	end
	local scale = ARM / arm.Size
	local function add(part, offset)
		local copy = part:Clone()
		copy:ClearAllChildren()
		copy.Size = part.Size * scale
		copy.Transparency = 0
		copy.Parent = view.model
		addPiece(copy, side, CFrame.new(offset.Position * scale))
	end
	add(arm, CFrame.identity)
	local worn = character:FindFirstChild("Worn")
	for _, part in ipairs(worn and worn:GetDescendants() or {}) do
		if part:IsA("BasePart") and part:GetAttribute("Limb") == arm.Name then
			add(part, arm.CFrame:ToObjectSpace(part.CFrame))
		end
	end
end

local function show(character, itemId)
	hide()
	local model = Instance.new("Model")
	model.Name = "ViewModel"
	view = { character = character, itemId = itemId, model = model, pieces = {}, heldSince = heldSince or os.clock() }

	-- With a humanoid, the arms wear the player's shirt.
	local humanoid = Instance.new("Humanoid")
	humanoid.EvaluateStateMachine = false
	humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	humanoid.Parent = model
	for _, class in ipairs({ "Shirt", "BodyColors" }) do
		local clothes = character:FindFirstChildOfClass(class)
		if clothes then
			clothes:Clone().Parent = model
		end
	end
	for side in pairs(SIDES) do
		addArm(character, side)
	end

	local held = itemId and HeldItem.New(itemId)
	if held then
		view.held = held
		view.hold = HoldPoses[held:GetAttribute("Hold")]
		for _, part in ipairs(held:GetDescendants()) do
			if part:IsA("BasePart") then
				local owner = part.Name == HeldItem.MAGAZINE and "Magazine" or "Held"
				addPiece(part, owner, held.PrimaryPart.CFrame:ToObjectSpace(part.CFrame))
			elseif part:IsA("WeldConstraint") then
				part:Destroy()
			end
		end
		held.Parent = model
	end
	model.Parent = workspace.CurrentCamera
	if not (view.hold and view.hold.draw) then
		draw.value, draw.speed = 1, 0 -- What has no move of its own to be taken out comes up from below.
	end
end

------------------------------------------------------------------------------- Where things are, seen from the camera

local function ease(value, goal, rate, deltaTime)
	return value + (goal - value) * (1 - math.exp(-rate * deltaTime))
end

local function clampTo(vector, limit)
	return vector.Magnitude > limit and vector.Unit * limit or vector
end

-- How things move in the hands because of how the player does.
local function motion(camera, root, deltaTime)
	local phase, move, run = CameraFeel.GetSteps()
	local step, hop = math.sin(phase * TURN), math.abs(math.sin(phase * TURN))
	local now = os.clock()

	-- They are left behind by the turns of the view, and by falling.
	local turned = lastCamera and lastCamera:ToObjectSpace(camera) or CFrame.identity
	lastCamera = camera
	local pitch, yaw = turned:ToOrientation()
	sway.goal = clampTo(Vector3.new(yaw, -pitch, 0) / math.max(deltaTime, 1 / 240) * SWAY, MAX_SWAY)
	sway:Update(deltaTime)
	kick:Update(deltaTime)
	draw:Update(deltaTime)

	local velocity = root.CFrame:VectorToObjectSpace(root.AssemblyLinearVelocity)
	local lag = Vector3.new(
		-math.clamp(velocity.X, -20, 20) * 0.002,
		-math.clamp(velocity.Y, -40, 40) * 0.0035,
		math.clamp(velocity.Z, -30, 30) * 0.0012
	)
	local bob = Vector3.new(step * (0.018 + 0.03 * run), -hop * (0.016 + 0.03 * run), 0) * move
	local breath = Vector3.new(math.sin(now * 0.8) * 0.004, math.sin(now * 1.6) * 0.005, 0) * (1 - move)
	return CFrame.new(sway.value + bob + breath + lag)
		* CFrame.fromOrientation(
			sway.value.Y * 1.2 + math.sin(now * 1.6) * 0.003,
			-sway.value.X * 1.6 + step * 0.012 * move,
			-sway.value.X * 1.2 - math.clamp(velocity.X / 16, -1, 1) * 0.05 + step * 0.02 * move
		)
end

-- How near a wall is ahead: from 0, far, to 1.
local function wallAhead(camera)
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = { view.character, view.model }
	params.RespectCanCollide = true
	local hit = workspace:Raycast(camera.Position, camera.LookVector * WALL_DISTANCE, params)
	return hit and 1 - (hit.Distance / WALL_DISTANCE) or 0
end

-- Where what the player holds is.
local function heldFrame(hold, move, seconds, deltaTime)
	local poses = hold.view
	local pose
	if move then
		pose = Keyframes.At(move.view, seconds)
	else
		pose = CFrame.identity:Lerp(AT_WALL, blocked) * poses.rest:Lerp(poses.run, running)
	end
	local isSudden = move ~= nil and not move.soft
	view.pose = (view.pose or pose):Lerp(pose, isSudden and 1 or 1 - math.exp(-RESPONSE * deltaTime))
	return CFrame.identity:Lerp(DRAWN_FROM, math.clamp(draw.value, 0, 1))
		* CFrame.identity:Lerp(SLIDING, sliding)
		* view.pose * CFrame.new(0, 0, kick.value * 0.22) * CFrame.Angles(kick.value * 0.12, 0, 0)
end

-- Where the left hand is in it.
local function leftHand(move, seconds, deltaTime)
	local hand = HoldPoses.LeftHand(view.held, move, seconds)
	view.left = (view.left or hand):Lerp(hand, 1 - math.exp(-RESPONSE * deltaTime))
	return view.left
end

local function armFrame(side, hand)
	local shoulder = SHOULDERS[side]
	local direction = (hand - shoulder).Unit
	return CFrame.new(hand - direction * (ARM.Y / 2 - PALM)) * CFrame.fromRotationBetweenVectors(-Vector3.yAxis, direction)
end

-- With nothing in them, hands are only seen running.
local function bareHand(side)
	local phase = CameraFeel.GetSteps()
	local sign = side == "Right" and 1 or -1
	local swing = math.sin(phase * TURN) * sign
	local hand = Vector3.new(BARE_RUN.X * sign - swing * 0.06 * sign, BARE_RUN.Y + swing * 0.16, BARE_RUN.Z - swing * 0.28)
	return OUT_OF_SIGHT[side]:Lerp(hand, running)
end

local function update(deltaTime)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local model = character and HeldItem.Of(character)
	if model ~= heldModel then
		heldModel, heldSince = model, os.clock()
	end
	if not (root and humanoid and humanoid.Health > 0 and controller.IsControllable() and controller.IsFirstPerson()) then
		hide()
		return
	end
	local itemId = model and model:GetAttribute("ItemId")
	if not view or view.character ~= character or view.itemId ~= itemId or not view.model.Parent then
		show(character, itemId)
	end
	view.heldSince = heldSince

	local camera = controller.GetAimCFrame()
	local stance = Movement.GetStance()
	local hold = view.hold
	local move, seconds
	if hold then
		move, seconds = HoldPoses.MoveOf(hold, character, attackedAt, view.heldSince)
	end
	local isRunning = Movement.IsRunning() and os.clock() - attackedAt > 0.5
	running = ease(running, isRunning and 1 or 0, 9, deltaTime)
	sliding = ease(sliding, (stance == "Slide" or stance == "Dive") and 1 or 0, 10, deltaTime)
	blocked = ease(blocked, wallAhead(camera), 12, deltaTime)

	local space = camera * motion(camera, root, deltaTime)
	local hands = { Right = bareHand("Right"), Left = bareHand("Left") }
	local frames = {}
	if hold then
		local inHand = heldFrame(hold, move, seconds, deltaTime)
		frames.Held = space * inHand
		frames.Magazine = frames.Held
		hands.Right, hands.Left = inHand.Position, OUT_OF_SIGHT.Left
		if hold.twoHands then
			local left = leftHand(move, seconds, deltaTime)
			hands.Left = inHand * left
			if HoldPoses.IsMagazineOut(move, seconds) then
				frames.Magazine *= CFrame.new(left - view.held:GetAttribute("Feed"))
			end
		end
		local point = view.held:GetAttribute("Muzzle")
		muzzle = point and frames.Held * point
	else
		muzzle = nil
	end
	for side in pairs(SIDES) do
		frames[side] = space * armFrame(side, hands[side])
	end

	local parts, places = {}, {}
	for _, piece in ipairs(view.pieces) do
		table.insert(parts, piece.part)
		table.insert(places, frames[piece.owner] * piece.offset)
	end
	workspace:BulkMoveTo(parts, places, Enum.BulkMoveMode.FireCFrameChanged)
end

function ViewModel.Attack()
	attackedAt = os.clock()
	kick.speed += 9 * (view and view.hold and view.hold.kick or 0)
end

function ViewModel.GetMuzzle()
	return muzzle
end

function ViewModel.Start(cameraController)
	controller = cameraController
	-- After the camera is where it is going to be seen from.
	RunService:BindToRenderStep("VisionaryViewModel", Enum.RenderPriority.Last.Value + 1, update)
end

return ViewModel
