--[[
	ViewModel (ModuleScript, client only)

	In first person, the arms of the player and what they hold, as their own eyes see them. What
	others see is moved by BodyAnimator.

	They play the animations made for first person (FirstPerson, with the names of AnimationCatalog:
	see BodyChoices for which) and what the parts of the weapon do with them (WeaponParts). Where
	there is none, and while aiming, they are moved here.

		ViewModel.Start(CameraController)
		ViewModel.Attack()     -- The player just shot, or struck, with what they hold.
		ViewModel.GetMuzzle()  -> Vector3, where their shots come out; nil if it is not on screen

	It also tells Aiming where the glass of the optic is, each frame, for its reticle to be seen in
	it (see Aiming.PlaceDot).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Body = require(Shared:WaitForChild("Body"))
local HeldItem = require(Shared:WaitForChild("HeldItem"))
local AnimationCatalog = require(script.Parent:WaitForChild("PackAnimations"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Aiming = require(script.Parent:WaitForChild("Aiming"))
local BodyChoices = require(script.Parent:WaitForChild("BodyChoices"))
local CameraFeel = require(script.Parent:WaitForChild("CameraFeel"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local HoldPoses = require(script.Parent:WaitForChild("HoldPoses"))
local Keyframes = require(script.Parent:WaitForChild("Keyframes"))
local Movement = require(script.Parent:WaitForChild("Movement"))
local Spring = require(script.Parent:WaitForChild("Spring"))
local WeaponParts = require(script.Parent:WaitForChild("WeaponParts"))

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
-- Sights whose body hides the view ("FadeAimed", see WeaponLook): how much they fade, and from how
-- much aiming.
local FADE_AIMED, FADE_FROM = 0.85, 0.7
local OPTIC_GLASS = 0.8 -- Of an optic without a glass of its own: share of its front that is seen through.
local RESPONSE = 28 -- How fast it goes from one position to another.
local RUN_FADE = 0.32 -- Seconds from rest to full sprint, reversible mid-transition.
local CLIP_RESPONSE = 40 -- From one animation to the next.
local CLIP_JOINTS = { "RightShoulder", "RightElbow", "LeftShoulder", "LeftElbow", "Held" }
local ANIMATIONS = AnimationCatalog.ANIMATIONS
local clipFolder = script.Parent:WaitForChild("FirstPerson")

local player = Players.LocalPlayer
local controller -- CameraController

-- While it is on screen: { character, itemId, model, hold, held, heldSince, pieces, pose (of
-- what is held), left (where the left hand is in it) }.
local view
-- What the character has in the hands, and since when: also while it is not on screen, so that
-- going back to first person does not take it out again.
local heldModel, heldSince
local attackedAt = -math.huge
local punches = 0 -- With nothing in the hands, each attack is a punch: one hand and then the other.
local PUNCHES = { "Jugador_Puno_Der", "Jugador_Puno_Izq" }
local GUARD_SECONDS = 3 -- The fists stay up this long after punching.
local lastCamera
local muzzle
local running, sliding, blocked = 0, 0, 0
local clips = {} -- [name] = the module's table, or false
local clipWeight = 0
local clipFrames = {} -- [joint] = where the animations had it, seen from the camera
local usingSince -- os.clock() since the player uses up what they hold
local draw = Spring.New(0, 90, 15)
local sway = Spring.New(Vector3.zero, 110, 14)
local kick = Spring.New(0, 260, 20)

------------------------------------------------------------------------------- What is on screen

local function hide()
	if view then
		view.model:Destroy()
		table.clear(clipFrames)
		clipWeight = 0
		kick.value, kick.speed = 0, 0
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
	view = { character = character, itemId = itemId, look = look, shirt = shirtOf(character), model = model, pieces = {}, heldSince = heldSince or os.clock() }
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
	if not (view.hold and view.hold.draw) then
		draw.value, draw.speed = 1, 0 -- What has no move of its own to be taken out comes up from below.
	end
end

------------------------------------------------------------------------------- The animations

local function clipOf(name)
	name = AnimationCatalog.clips[name] or name
	if not name then
		return nil
	elseif clips[name] == nil then
		local module = clipFolder:FindFirstChild(name)
		clips[name] = module and require(module) or false
	end
	return clips[name] or nil
end

local function keyAt(keys, seconds)
	if seconds <= keys[1][1] then
		return keys[1][2]
	end
	local low, high = 1, #keys
	if seconds >= keys[high][1] then
		return keys[high][2]
	end
	while high - low > 1 do
		local middle = (low + high) // 2
		if keys[middle][1] <= seconds then
			low = middle
		else
			high = middle
		end
	end
	local before, after = keys[low], keys[high]
	return before[2]:Lerp(after[2], (seconds - before[1]) / math.max(after[1] - before[1], 1e-4))
end

-- The animation that the arms play now, and how far into it (seconds of its own); nil if none.
local function clipNow(character, hold, now, action, since, duration)
	local held = view.held
	local itemId = held and held:GetAttribute("ItemId")
	local prefix = held and BodyChoices.HOLDS[held:GetAttribute("Hold")]
	local item = itemId and ItemCatalog.ITEMS[itemId]

	if action then
		if action == "Jugador_Rebuscar_Suelo" then action = "Jugador_Rebuscar" end
		local clip = clipOf(action)
		local elapsed = math.max(0, workspace:GetServerTimeNow() - since)
		return action, duration and elapsed * clip.length / duration or elapsed
	end
	-- Using up food, drinks or medicine.
	local use = itemId and BodyChoices.USES[itemId]
	if player:GetAttribute("UsingSlot") and use then
		usingSince = usingSince or now
		local seconds = player:GetAttribute("UseSeconds") or ANIMATIONS[use].length
		return use, (now - usingSince) * ANIMATIONS[use].length / math.max(seconds, 0.1)
	end
	usingSince = nil
	if not prefix or not item then
		if not hold then
			-- Punching, and the guard for a while after.
			local punch = PUNCHES[punches % 2 + 1]
			if now - attackedAt < clipOf(punch).length then
				return punch, now - attackedAt
			elseif now - attackedAt < GUARD_SECONDS and not Movement.IsRunning() then
				return "Jugador_Punos_Guardia", now - attackedAt
			end
			local state = character.Humanoid:GetState()
			if Movement.GetStance() == "Slide" then
				return "Jugador_Deslizarse", now
			elseif state == Enum.HumanoidStateType.Swimming then
				return "Jugador_Nadar", now
			elseif state == Enum.HumanoidStateType.Climbing then
				return "Jugador_Trepar", now
			elseif state == Enum.HumanoidStateType.Freefall and character.HumanoidRootPart.AssemblyLinearVelocity.Y < -8 then
				view.fallingAt = now
				return "Jugador_Caer", now
			elseif view.fallingAt and now - view.fallingAt < clipOf("Jugador_Aterrizar").length
				and character.Humanoid.FloorMaterial ~= Enum.Material.Air then
				return "Jugador_Aterrizar", now - view.fallingAt
			end
		end
		if Movement.IsRunning() and not hold then
			return "Jugador_Correr", now
		end
		return nil
	end

	-- Reloading.
	local reloadSince = character:GetAttribute("Reloading")
	local reload = BodyChoices.ReloadOf(itemId, character:GetAttribute("ReloadEmpty"))
	local _, seconds = HoldPoses.ReloadOf(itemId, character)
	if reloadSince and reload and seconds then
		local elapsed = workspace:GetServerTimeNow() - reloadSince
		if now - attackedAt > elapsed then
			return reload, elapsed * ANIMATIONS[reload].length / math.max(seconds, 0.1)
		end
	end
	-- Shooting, not while aiming (see heldFrame).
	local group = BodyChoices.WeaponGroup(itemId)
	local shot = group and "Arma_" .. group .. "_Disparar"
	if shot and ANIMATIONS[shot] and item.attack then
		local length = ANIMATIONS[shot].length
		local speed = length / math.min(length, item.attack.seconds or length)
		if (now - attackedAt) * speed < length then
			return shot, (now - attackedAt) * speed
		end
	end
	-- Looking at it, until it ends, or it attacks, or takes something else (see Combat).
	local inspect, inspectSince = BodyChoices.InspectOf(itemId), character:GetAttribute("Inspecting")
	if inspect and inspectSince then
		local elapsed = workspace:GetServerTimeNow() - inspectSince
		if elapsed >= 0 and elapsed < ANIMATIONS[inspect].length and now - attackedAt > elapsed and now - view.heldSince > elapsed then
			return inspect, elapsed
		end
	end
	if now - view.heldSince < ANIMATIONS[prefix .. "_Sacar"].length then
		return prefix .. "_Sacar", now - view.heldSince
	end
	return prefix .. "_Quieto", now - view.heldSince
end

-- Where the animations put the arms and what they hold, seen from the camera, into `local`.
local function playClip(name, seconds, deltaTime)
	local clip = clipOf(name)
	clipWeight += ((clip and 1 or 0) - clipWeight) * (1 - math.exp(-14 * deltaTime))
	if not clip then
		return nil
	end
	if clip.loop then
		seconds %= clip.length
	end
	-- The shot clips were authored with a raised starting pose. Apply only
	-- the change from frame zero to the same idle pose as the hands.
	local prefix = view.held and BodyChoices.HOLDS[view.held:GetAttribute("Hold")]
	local rest = prefix and name:find("_Disparar") and clipOf(prefix .. "_Quieto")
	local restTime = rest and (os.clock() - view.heldSince) % rest.length
	local sprint = prefix and name == prefix .. "_Quieto" and clipOf(prefix .. "_Correr")
	local blend, strideTime
	if sprint then
		local target = Movement.IsRunning() and os.clock() - attackedAt > 0.5 and 1 or 0
		local step = deltaTime / RUN_FADE
		local previous = view.runBlend or 0
		local t = previous + math.clamp(target - previous, -step, step)
		view.runBlend = t
		blend = t * t * (3 - 2 * t)
		view.strideTime = t > 0 and ((view.strideTime or 0) + deltaTime) % sprint.length or 0
		strideTime = view.strideTime
	else
		view.runBlend = 0
	end
	local amount = 1 - math.exp(-CLIP_RESPONSE * deltaTime)
	for _, joint in ipairs(CLIP_JOINTS) do
		local keys = clip.tracks[joint]
		if keys then
			local goal = keyAt(keys, seconds)
			if sprint and blend > 0 and sprint.tracks[joint] then
				goal = goal:Lerp(keyAt(sprint.tracks[joint], strideTime), blend)
			end
			if rest and rest.tracks[joint] then
				local base = keyAt(rest.tracks[joint], restTime)
				local delta = keys[1][2]:ToObjectSpace(goal)
				local recovery = math.clamp((1 - seconds / clip.length) * 3, 0, 1)
				goal = base * CFrame.identity:Lerp(delta, 0.45 * recovery)
			end
			clipFrames[joint] = clipFrames[joint] and clipFrames[joint]:Lerp(goal, amount) or goal
		else
			clipFrames[joint] = nil
		end
	end
	local motion = WeaponParts.Of(name)
	return motion and view.held and WeaponParts.Pose(motion, view.held, seconds)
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
		local backup = hold.sightAt and Aiming.UsesBackup() and view.held:GetAttribute("Backup")
		local sight = hold.sightAt and view.held:GetAttribute("Sight")
		if backup then
			-- Leaning as much as they lean (to the other side), with them in the middle of the view, as
			-- far from the eye as the optic would be.
			local cant = math.rad(view.held:GetAttribute("Cant") or 0) * math.sign(backup.X - (sight and sight.X or 0))
			local leant = CFrame.Angles(0, 0, cant):VectorToWorldSpace(backup)
			local depth = sight and sight.Z or backup.Z
			pose = pose:Lerp(CFrame.new(-leant.X, -leant.Y, -hold.sightAt - depth) * CFrame.Angles(0, 0, cant), aim)
		elseif sight then
			-- With the sight in the middle of the view.
			pose = pose:Lerp(CFrame.new(-sight.X, -sight.Y, -hold.sightAt - sight.Z), aim)
		end
	end
	local isSudden = move ~= nil and not move.soft
	view.pose = (view.pose or pose):Lerp(pose, isSudden and 1 or 1 - math.exp(-RESPONSE * deltaTime))
	return CFrame.identity:Lerp(DRAWN_FROM, math.clamp(draw.value, 0, 1))
		* CFrame.identity:Lerp(SLIDING, sliding)
		* view.pose * CFrame.new(0, 0, kick.value * 0.22) * CFrame.Angles(kick.value * 0.035, 0, 0)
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

-- Where the glass of the optic is now, for the reticle of a red dot (see Aiming.PlaceDot): the
-- one nearest the eye; or, if it has none, the front of the optic.
-- How far a part reaches from its middle along a direction.
local function reach(part, direction)
	local frame, size = part.CFrame, part.Size
	return (math.abs(frame.RightVector:Dot(direction)) * size.X
		+ math.abs(frame.UpVector:Dot(direction)) * size.Y
		+ math.abs(frame.LookVector:Dot(direction)) * size.Z) / 2
end

local function placeDot(camera, held)
	local nearest, best = nil, math.huge
	for _, lens in ipairs(view.lenses or {}) do
		local distance = (lens.Position - camera.Position).Magnitude
		if distance < best then
			nearest, best = lens, distance
		end
	end
	if nearest then
		-- The glass is as wide as the lens across the barrel, not along it.
		local radius = math.max(reach(nearest, held.RightVector), reach(nearest, held.UpVector))
		Aiming.PlaceDot(nearest.Position, radius, held.LookVector)
		return
	end
	local optic = view.held:FindFirstChild("Optic")
	if optic and optic:IsA("Model") then
		local box, size = optic:GetBoundingBox()
		local across = math.min(size.X, size.Y, size.Z) -- The optic is longer than it is wide.
		Aiming.PlaceDot(box.Position, across / 2 * OPTIC_GLASS, held.LookVector)
	else
		Aiming.PlaceDot(nil)
	end
end

local function update(deltaTime)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local interaction, since, duration
	local model
	if character then
		interaction, since, duration = BodyChoices.Interaction(character)
		model = HeldItem.Of(character)
		if interaction and interaction ~= "Jugador_Abrir_Caja" then model = nil end
	end
	if model ~= heldModel then
		heldModel, heldSince = model, os.clock()
	end
	if not (root and humanoid and humanoid.Health > 0 and controller.IsControllable() and controller.IsFirstPerson())
		or Aiming.IsScoped() then
		hide()
		return
	end
	local itemId = model and model:GetAttribute("ItemId")
	local look = model and model:GetAttribute("Look")
	if not view or view.character ~= character or view.itemId ~= itemId or view.look ~= look or not view.model.Parent
		or view.shirt ~= shirtOf(character) then
		show(character, itemId, look)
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

	local space = camera * motion(camera, root, deltaTime):Lerp(CFrame.identity, AIM_STEADY * Aiming.GetAmount())
	local now = os.clock()
	local clipName, clipSeconds = clipNow(character, hold, now, interaction, since, duration)
	local parts = playClip(clipName, clipSeconds or 0, deltaTime)
	-- While aiming, the sight is where it has to be: that is done here.
	local animated = clipWeight * (1 - Aiming.GetAmount())
	local hands = { Right = bareHand("Right"), Left = bareHand("Left") }
	local frames = {}
	if hold then
		local inHand = heldFrame(hold, move, seconds, deltaTime)
		if clipFrames.Held and animated > 0.01 then
			inHand = inHand:Lerp(clipFrames.Held, animated)
		end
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
		if not view.fading then
			view.fading = {}
			for _, part in ipairs(view.held:GetDescendants()) do
				if part:IsA("BasePart") and part:GetAttribute("FadeAimed") then
					table.insert(view.fading, part)
				end
			end
		end
		if not view.lenses then
			view.lenses = {}
			for _, part in ipairs(view.held:GetDescendants()) do
				if part:IsA("BasePart") and part:GetAttribute("OpticLens") then
					table.insert(view.lenses, part)
				end
			end
		end
		local fade = Aiming.UsesBackup() and 0
			or FADE_AIMED * math.clamp((Aiming.GetAmount() - FADE_FROM) / (1 - FADE_FROM), 0, 1)
		for _, part in ipairs(view.fading) do
			part.LocalTransparencyModifier = fade
		end
	else
		muzzle = nil
	end
	for side in pairs(SIDES) do
		local upper, lower = armFrames(side, hands[side])
		local shoulder, elbow = clipFrames[side .. "Shoulder"], clipFrames[side .. "Elbow"]
		if shoulder and elbow and animated > 0.01 then
			upper, lower = upper:Lerp(shoulder, animated), lower:Lerp(elbow, animated)
		end
		frames[side .. "Shoulder"], frames[side .. "Elbow"] = space * upper, space * lower
	end

	if view.held then
		local palm = frames.LeftElbow * Vector3.new(0, -LOWER, 0)
		WeaponParts.Exchange(view.held, parts, frames.Held, palm, true)
	end
	local moved, places = {}, {}
	for _, piece in ipairs(view.pieces) do
		local place = frames[piece.owner] * piece.offset
		local name = piece.part.Name
		if not parts then piece.grab = nil end
		if parts and (piece.owner == "Held" or piece.owner == "Magazine") then
			-- What the parts of the weapon do in the animation, instead.
			place = frames.Held * (parts.moved[name] or CFrame.identity) * piece.offset
			local hand = parts.inHand[name]
			if hand then
				local holder = frames[hand .. "Elbow"]
				piece.grab = piece.grab or holder:ToObjectSpace(place)
				place = holder * piece.grab
			else
				piece.grab = nil
			end
		end
		table.insert(moved, piece.part)
		table.insert(places, place)
	end
	workspace:BulkMoveTo(moved, places, Enum.BulkMoveMode.FireCFrameChanged)
	if view.held and frames.Held then
		placeDot(camera, frames.Held)
	end
end

function ViewModel.Attack()
	if not (view and view.hold) then
		punches += 1
	end
	attackedAt = os.clock()
	kick.speed += 14 * (view and view.hold and view.hold.kick or 0)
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
