--[[
	CameraController (ModuleScript, client only)

	First/third person toggle and shift-lock toggle in third person (their keys are in Inputs).
	Whoever dies in first person sees their body from outside until they come back.

	It also adds to the view, without turning where the player looks, a small cosmetic "drag" that
	makes it lag slightly behind fast horizontal turns, and the feel of the body (see CameraFeel).

	Public API (call Init once, from Main.client.lua):
		CameraController.Init()
		CameraController.IsControllable()  -> boolean: not in a menu, a cutscene...
		CameraController.SetFeel(feel)     -- feel(deltaTime, firstPerson) -> CFrame to add, each frame
		CameraController.Turn(pitch, yaw)  -- Turns where the player looks, in degrees (up, right),
			-- in a moment: the climb of the recoil (see Weapons).
		CameraController.GetAimCFrame()    -> CFrame currently shown on screen (use for aiming/raycasts)
		CameraController.GetBaseCFrame()   -> CFrame without what is added to it
		CameraController.SetDragEnabled(enabled: boolean)  -- What the player wants: see OptionList.
		CameraController.IsDragEnabled()   -> boolean
		CameraController.SetDragPaused(paused: boolean)    -- There is none meanwhile, such as when aiming.
		CameraController.IsFirstPerson()   -> boolean (chosen perspective; ignores wall compression)
		CameraController.SetCrosshairHidden(hidden: boolean)  -- In first person only.
		CameraController.SetBarrelPoint(point: Vector2?)  -- Third person: where the barrel shoots.
		CameraController.SetPointerUnlocked(reason: string, unlocked: boolean)
			-- Modal UIs: frees the mouse while any reason is active. In first person the
			-- screen must also contain a visible GuiButton with Modal = true (Roblox rule).

	Weapon systems: build shot rays from GetAimCFrame(). It returns the same value at any
	point of the frame (input events, RenderStepped, Heartbeat), so the bullet always goes
	where the on-screen crosshair points (in third person firearms follow the barrel instead:
	see Weapons). Do not read workspace.CurrentCamera.CFrame directly
	for aiming: depending on when it is read it may or may not include what is added to it.
]]

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local CameraPointer = require(script.Parent:WaitForChild("CameraPointer"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))

local CameraController = {}

local THIRD_PERSON_DISTANCE = 8
local DRAG_INTENSITY = 0.012 -- Seconds of angular lag. Set to 0 to disable.
local DRAG_MAX_ANGLE = math.rad(3)
local DRAG_RESPONSE = 18 -- Higher values make the effect respond and settle faster.
local MIN_HORIZONTAL_LOOK = 0.05 -- Below this the view is almost vertical and yaw is not reliable.
local HUMANOID_TIMEOUT = 10
local DEATH_PITCH = math.rad(-28) -- Looking down at the body.

local player = Players.LocalPlayer

local initialized = false
local dragEnabled, dragPaused = true, false
local previousYaw
local dragAngle = 0

local getFeel

-- What was added to the frame currently on screen.
local renderedCamera
local appliedOffset -- World-space transform the drag multiplied onto the base CFrame.
local appliedFeel -- And what the feel of the body multiplied after it.
local appliedCFrame
local baseCFrame
local displayedCFrame
local pendingTurn = Vector2.zero -- Degrees still to turn (see Turn)...
local TURN_RATE = 30 -- ...of which this share goes each second.
local MOST_PITCH = math.rad(80) -- Up or down: it does not turn past that.

local function isCameraControllable(camera)
	return camera ~= nil and camera.CameraType == Enum.CameraType.Custom and not UserInputService.VREnabled
end

-- Removes what was added before Roblox updates the camera. Only our own is undone, so changes
-- other scripts made after us are kept and it never accumulates into the real camera rotation.
local function restoreCamera()
	-- If another system took the camera over (Scriptable cutscene, menu, death or spectator
	-- camera), its CFrame no longer belongs to us: forget the offset without touching it.
	if renderedCamera and renderedCamera.Parent and isCameraControllable(renderedCamera) then
		local current = renderedCamera.CFrame
		if current == appliedCFrame then
			renderedCamera.CFrame = baseCFrame
		else
			renderedCamera.CFrame = appliedOffset:Inverse() * current * appliedFeel:Inverse()
		end
	end
	renderedCamera = nil
	appliedOffset = nil
	appliedFeel = nil
	appliedCFrame = nil
end

local function resetDrag()
	restoreCamera()
	previousYaw = nil
	dragAngle = 0
	displayedCFrame = nil
end

local function computeTargetAngle(look, deltaTime)
	local horizontal = math.sqrt(look.X * look.X + look.Z * look.Z)
	if horizontal < MIN_HORIZONTAL_LOOK then
		previousYaw = nil
		return 0
	end

	local yaw = math.atan2(-look.X, -look.Z)
	local targetAngle = 0
	if previousYaw and deltaTime > 0 then
		local yawDelta = (yaw - previousYaw + math.pi) % (2 * math.pi) - math.pi
		targetAngle = math.clamp(-yawDelta / deltaTime * DRAG_INTENSITY, -DRAG_MAX_ANGLE, DRAG_MAX_ANGLE)
		-- Fade the effect out as the view approaches vertical to avoid jitter and visible roll.
		targetAngle *= horizontal
	end
	previousYaw = yaw
	return targetAngle
end

-- Use the selected mode because an obstacle can temporarily shorten the camera distance.
local function isViewFirstPerson()
	return player.CameraMode == Enum.CameraMode.LockFirstPerson
end

-- The turn that the drag adds to the view, in world space.
local function computeDrag(camera, cameraCFrame, deltaTime)
	if not dragEnabled or dragPaused or DRAG_INTENSITY <= 0 then
		previousYaw = nil
		dragAngle = 0
		return CFrame.identity
	end

	local targetAngle = computeTargetAngle(cameraCFrame.LookVector, deltaTime)
	local blend = 1 - math.exp(-DRAG_RESPONSE * deltaTime)
	dragAngle += (targetAngle - dragAngle) * blend
	if math.abs(dragAngle) < 0.0001 then
		return CFrame.identity
	end

	-- Orbit around the focus point: in third person the character stays centred,
	-- in first person the focus is the head so this is a rotation in place.
	local pivot = camera.Focus.Position
	return CFrame.new(pivot) * CFrame.Angles(0, dragAngle, 0) * CFrame.new(-pivot)
end

-- The camera, after it has turned what it had to now, of what Turn asked for.
local function turned(camera, deltaTime)
	local cameraCFrame = camera.CFrame
	if pendingTurn.Magnitude < 1e-5 then
		pendingTurn = Vector2.zero
		return cameraCFrame
	end
	local step = pendingTurn * math.min(1, TURN_RATE * deltaTime)
	pendingTurn -= step
	local pitchNow = math.asin(math.clamp(cameraCFrame.LookVector.Y, -1, 1))
	local pitch = math.clamp(math.rad(step.X), -MOST_PITCH - pitchNow, MOST_PITCH - pitchNow)
	local rotation = cameraCFrame - cameraCFrame.Position
	cameraCFrame = CFrame.new(cameraCFrame.Position) * CFrame.Angles(0, -math.rad(step.Y), 0) * rotation * CFrame.Angles(pitch, 0, 0)
	camera.CFrame = cameraCFrame
	return cameraCFrame
end

local function onDragStep(deltaTime)
	local camera = workspace.CurrentCamera
	local controllable = isCameraControllable(camera)
	CameraPointer.Update(camera, controllable, controllable and isViewFirstPerson())
	if not controllable then
		pendingTurn = Vector2.zero
		resetDrag()
		return
	end

	local cameraCFrame = turned(camera, deltaTime)
	baseCFrame = cameraCFrame
	displayedCFrame = cameraCFrame

	local offset = computeDrag(camera, cameraCFrame, deltaTime)
	local feel = getFeel and getFeel(deltaTime, isViewFirstPerson()) or CFrame.identity
	if offset == CFrame.identity and feel == CFrame.identity then
		return
	end

	renderedCamera = camera
	appliedOffset = offset
	appliedFeel = feel
	camera.CFrame = offset * cameraCFrame * feel
	appliedCFrame = camera.CFrame
	displayedCFrame = appliedCFrame
end

-- In first person CameraPointer uses the same key, while it is down.
local function toggleShiftLock()
	if not isViewFirstPerson() then
		CameraPointer.ToggleShiftLock()
	end
end

local function toggleView()
	local camera = workspace.CurrentCamera
	if not isCameraControllable(camera) then
		return
	end

	local goToThirdPerson = isViewFirstPerson()
	resetDrag()
	CameraPointer.ReleaseShiftLock()

	if goToThirdPerson then
		player.CameraMode = Enum.CameraMode.Classic
	else
		player.CameraMode = Enum.CameraMode.LockFirstPerson
	end
end

-- Out of the body of whoever dies in first person, and back when they have another one.
local function watchDeath(character)
	local humanoid = character:WaitForChild("Humanoid", HUMANOID_TIMEOUT)
	if not humanoid then
		return
	end
	humanoid.Died:Once(function()
		if character == player.Character and isViewFirstPerson() then
			toggleView()
			local camera = workspace.CurrentCamera
			local _, yaw = camera.CFrame:ToOrientation()
			camera.CFrame = CFrame.new(camera.CFrame.Position) * CFrame.fromOrientation(DEATH_PITCH, yaw, 0)
			player.CharacterAdded:Once(function()
				player.CameraMode = Enum.CameraMode.LockFirstPerson
			end)
		end
	end)
end

function CameraController.GetAimCFrame()
	if displayedCFrame then
		return displayedCFrame
	end
	local camera = workspace.CurrentCamera
	return camera and camera.CFrame
end

function CameraController.GetBaseCFrame()
	if baseCFrame then
		return baseCFrame
	end
	local camera = workspace.CurrentCamera
	return camera and camera.CFrame
end

function CameraController.IsControllable()
	return initialized and isCameraControllable(workspace.CurrentCamera)
end

function CameraController.Turn(pitch, yaw)
	pendingTurn += Vector2.new(pitch, yaw)
end

function CameraController.SetFeel(feel)
	getFeel = feel
end

function CameraController.SetDragEnabled(enabled)
	dragEnabled = enabled == true
	if not dragEnabled then
		resetDrag()
	end
end

function CameraController.IsDragEnabled()
	return dragEnabled
end

function CameraController.SetDragPaused(paused)
	dragPaused = paused == true
	if dragPaused then
		resetDrag()
	end
end

function CameraController.IsFirstPerson()
	return isViewFirstPerson()
end

-- Modal screens (inventory, stash, shop, map, reports...) call this so the mouse is free.
-- Each screen uses its own reason; the pointer stays free while any reason is active.
function CameraController.SetPointerUnlocked(reason, unlocked)
	CameraPointer.SetUnlocked(reason, unlocked)
end

function CameraController.SetCrosshairHidden(hidden)
	CameraPointer.SetCrosshairHidden(hidden)
end

-- In third person, where on the screen the barrel shoots (see Weapons); nil hides the mark.
function CameraController.SetBarrelPoint(point)
	CameraPointer.SetBarrelPoint(point)
end

function CameraController.Init()
	if initialized then
		return
	end
	initialized = true

	-- Equal limits fix the requested zoom while Roblox still handles occlusion.
	player.CameraMinZoomDistance = math.min(player.CameraMinZoomDistance, THIRD_PERSON_DISTANCE)
	player.CameraMaxZoomDistance = THIRD_PERSON_DISTANCE
	player.CameraMinZoomDistance = THIRD_PERSON_DISTANCE
	player.CameraMode = Enum.CameraMode.LockFirstPerson
	CameraPointer.Init()

	Inputs.OnPressed("View", toggleView)
	Inputs.OnPressed("FreeMouse", toggleShiftLock)
	player.CharacterAdded:Connect(resetDrag)
	player.CharacterAdded:Connect(watchDeath)
	if player.Character then
		task.spawn(watchDeath, player.Character)
	end
	workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(resetDrag)

	-- Restore the native pose before Roblox reads it for movement or updates its camera.
	RunService:BindToRenderStep("VisionaryRestoreCamera", Enum.RenderPriority.Input.Value - 1, restoreCamera)
	RunService:BindToRenderStep("VisionaryCameraDrag", Enum.RenderPriority.Last.Value, onDragStep)
end

return CameraController
