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

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Body = require(Shared:WaitForChild("Body"))
local HeldItem = require(Shared:WaitForChild("HeldItem"))
local Aiming = require(script.Parent:WaitForChild("Aiming"))
local CameraFeel = require(script.Parent:WaitForChild("CameraFeel"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local HoldPoses = require(script.Parent:WaitForChild("HoldPoses"))
local Keyframes = require(script.Parent:WaitForChild("Keyframes"))
local Movement = require(script.Parent:WaitForChild("Movement"))
local Spring = require(script.Parent:WaitForChild("Spring"))

local ViewModel = {}

local TURN = 2 * math.pi
local SIDES = { Right = 1, Left = -1 }

-- In studs, seen from the camera.
local THIN = Vector3.new(0.27, 0.9, 0.27) -- Times as they are, so that the arms do not fill the screen.
local UPPER, LOWER = Body.LIMBS.RightArm.upper * THIN.Y, Body.LIMBS.RightArm.lower * THIN.Y
local SHOULDERS = { Right = Vector3.new(0.72, -1.1, 0.1), Left = Vector3.new(-0.62, -1.1, 0.1) }
local ELBOWS = Vector3.new(0.7, -1, 0.2) -- Where they point, the right one.
local OUT_OF_SIGHT = { Right = Vector3.new(0.6, -2.6, -0.3), Left = Vector3.new(-0.5, -2.6, -0.3) }
local BARE_RUN = Vector3.new(0.5, -0.72, -1.15) -- The right hand running with nothing in it.

local DRAWN_FROM = CFrame.new(0, -0.8, 0.25) * CFrame.Angles(math.rad(-45), 0, 0) -- Where things are taken out from.
local SLIDING = CFrame.new(-0.06, -0.05, 0) * CFrame.Angles(0, 0, math.rad(14))
local WALL_DISTANCE = 2.6 -- Nearer than this to a wall, it is held closer.
local AT_WALL = CFrame.new(0.05, -0.12, 0.45) * CFrame.Angles(math.rad(18), math.rad(16), 0)
local SWAY, MAX_SWAY = 0.022, 0.09 -- How much it is left behind when turning.
local AIM_HAND = 0.2 -- How much lower the right hand is while aiming, so that it does not cover the sight.
local AIM_STEADY = 0.8 -- Share of all that movement that goes away while aiming.
local RESPONSE = 28 -- How fast it goes from one position to another.

local player = Players.LocalPlayer
local controller -- CameraController

-- While it is on screen: { character, itemId, model, hold, held, heldSince, pieces, pose (of
-- what is held), left (where the left hand is in it) }.
local view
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

-- `owner`: what moves it, "Held", "Magazine" or a part of an arm. `offset`: where it is in it.
local function addPiece(part, owner, offset)
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.LocalTransparencyModifier = 0
	table.insert(view.pieces, { part = part, owner = owner, offset = offset })
end

-- A part of an arm, with the sleeves and the gloves over it (see Wardrobe), all made thinner.
-- `joint`: the one it turns around.
local function addLimb(character, name, joint)
	local limb = character:FindFirstChild(name)
	if not limb then
		return
	end
	local start = Body.REST[name] - Body.JOINTS[joint].at
	local function add(part, offset)
		local copy = part:Clone()
		copy:ClearAllChildren()
		copy.Size = part.Size * THIN
		copy.Transparency = 0
		copy.Parent = view.model
		addPiece(copy, joint, CFrame.new((start + offset) * THIN))
	end
	add(limb, Vector3.zero)
	local worn = character:FindFirstChild("Worn")
	for _, part in ipairs(worn and worn:GetDescendants() or {}) do
		if part:IsA("BasePart") and part:GetAttribute("Limb") == name then
			add(part, limb.CFrame:PointToObjectSpace(part.Position))
		end
	end
end

-- What the weapon in the hand has on it (see WeaponBuild), as the inventory says.
local function buildOf(itemId)
	local state = InventoryClient.Get()
	local entry = state and state.Hotbar[player:GetAttribute("HeldSlot") or 0]
	return entry and entry.id == itemId and entry.build or nil
end

-- What the shirt that the character wears looks like (see WornModels), or "".
local function shirtOf(character)
	local shirt = character:FindFirstChildOfClass("Shirt")
	return shirt and shirt.ShirtTemplate or ""
end

local function show(character, itemId, look)
	hide()
	local model = Instance.new("Model")
	model.Name = "ViewModel"
	view = { character = character, itemId = itemId, look = look, shirt = shirtOf(character), model = model, pieces = {}, heldSince = os.clock() }
	-- Roblox only draws a shirt on the arms of a model with an R15 Humanoid. This one does nothing else.
	local shirt = character:FindFirstChildOfClass("Shirt")
	if shirt then
		local body = Instance.new("Humanoid")
		body.RigType = Enum.HumanoidRigType.R15
		body.EvaluateStateMachine = false
		body.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		body.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
		body.Parent = model
		shirt:Clone().Parent = model
	end

	for side in pairs(SIDES) do
		addLimb(character, side .. "UpperArm", side .. "Shoulder")
		addLimb(character, side .. "LowerArm", side .. "Elbow")
		addLimb(character, side .. "Hand", side .. "Elbow")
	end

	local held = itemId and HeldItem.New(itemId, buildOf(itemId))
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
	draw.value, draw.speed = 1, 0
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
		local aim = Aiming.GetAmount()
		pose = CFrame.identity:Lerp(AT_WALL, blocked * (1 - aim)) * poses.rest:Lerp(poses.run, running)
		local sight = hold.sightAt and view.held:GetAttribute("Sight")
		if sight then
			-- With the sight in the middle of the view.
			pose = pose:Lerp(CFrame.new(-sight.X, -sight.Y, -hold.sightAt - sight.Z), aim)
		end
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

-- Where the two parts of the arm are: from the shoulder, and from the elbow.
local function armFrames(side, hand)
	local shoulder = SHOULDERS[side]
	local pole = ELBOWS * Vector3.new(SIDES[side], 1, 1)
	local upper, lower = Body.Bend(shoulder, UPPER, LOWER, 1, hand, pole, 1)
	upper = CFrame.new(shoulder) * upper
	return upper, upper * CFrame.new(0, -UPPER, 0) * lower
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
	if not (root and humanoid and humanoid.Health > 0 and controller.IsControllable() and controller.IsFirstPerson())
		or Aiming.IsScoped() then
		hide()
		return
	end
	local model = HeldItem.Of(character)
	local itemId = model and model:GetAttribute("ItemId")
	local look = model and model:GetAttribute("Look")
	if not view or view.character ~= character or view.itemId ~= itemId or view.look ~= look or not view.model.Parent
		or view.shirt ~= shirtOf(character) then
		show(character, itemId, look)
	end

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

	local space = camera * motion(camera, root, deltaTime):Lerp(CFrame.identity, AIM_STEADY * Aiming.GetAmount())
	local hands = { Right = bareHand("Right"), Left = bareHand("Left") }
	local frames = {}
	if hold then
		local inHand = heldFrame(hold, move, seconds, deltaTime)
		frames.Held = space * inHand
		frames.Magazine = frames.Held
		hands.Right = inHand * Vector3.new(0, -AIM_HAND * Aiming.GetAmount(), 0)
		hands.Left = OUT_OF_SIGHT.Left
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
		local upper, lower = armFrames(side, hands[side])
		frames[side .. "Shoulder"], frames[side .. "Elbow"] = space * upper, space * lower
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
