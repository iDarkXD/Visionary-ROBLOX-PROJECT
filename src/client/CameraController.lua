--[[
	CameraController (ModuleScript, client only)

	First/third person toggle (V), shift-lock toggle in third person (L) plus a small cosmetic "drag" that makes the view
	lag slightly behind fast horizontal turns.

	Public API (call Init once, from Main.client.lua):
		CameraController.Init()
		CameraController.GetAimCFrame()    -> CFrame currently shown on screen (use for aiming/raycasts)
		CameraController.GetBaseCFrame()   -> CFrame without the drag offset
		CameraController.SetDragEnabled(enabled: boolean)  -- e.g. disable while aiming down sights
		CameraController.IsDragEnabled()   -> boolean
		CameraController.IsFirstPerson()   -> boolean (chosen perspective; ignores wall compression)
		CameraController.SetPointerUnlocked(reason: string, unlocked: boolean)
			-- Modal UIs: frees the mouse while any reason is active. In first person the
			-- screen must also contain a visible GuiButton with Modal = true (Roblox rule).

	Weapon systems: build shot rays from GetAimCFrame(). It returns the same value at any
	point of the frame (input events, RenderStepped, Heartbeat), so the bullet always goes
	where the on-screen crosshair points. Do not read workspace.CurrentCamera.CFrame directly
	for aiming: depending on when it is read it may or may not include the drag offset.
]]

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local CameraPointer = require(script.Parent.CameraPointer)
local CameraController = {}

local TOGGLE_KEY = Enum.KeyCode.V
local SHIFT_LOCK_KEY = Enum.KeyCode.L -- In third person. In first person, CameraPointer uses it.
local THIRD_PERSON_DISTANCE = 8
local DRAG_INTENSITY = 0.012 -- Seconds of angular lag. Set to 0 to disable.
local DRAG_MAX_ANGLE = math.rad(3)
local DRAG_RESPONSE = 18 -- Higher values make the effect respond and settle faster.
local MIN_HORIZONTAL_LOOK = 0.05 -- Below this the view is almost vertical and yaw is not reliable.

local player = Players.LocalPlayer

local initialized = false
local dragEnabled = true
local previousYaw
local dragAngle = 0

-- Drag bookkeeping for the frame currently on screen.
local renderedCamera
local appliedOffset -- World-space transform the drag multiplied onto the base CFrame.
local appliedCFrame
local baseCFrame
local displayedCFrame

local function isCameraControllable(camera)
	return camera ~= nil and camera.CameraType == Enum.CameraType.Custom and not UserInputService.VREnabled
end

-- Removes the drag offset before Roblox updates the camera. Only our own offset is undone,
-- so changes other scripts made after us (recoil, shake...) are kept and the drag never
-- accumulates into the real camera rotation.
local function restoreCamera()
	-- If another system took the camera over (Scriptable cutscene, menu, death or spectator
	-- camera), its CFrame no longer belongs to us: forget the offset without touching it.
	if renderedCamera and renderedCamera.Parent and isCameraControllable(renderedCamera) then
		local current = renderedCamera.CFrame
		if current == appliedCFrame then
			renderedCamera.CFrame = baseCFrame
		else
			renderedCamera.CFrame = appliedOffset:Inverse() * current
		end
	end
	renderedCamera = nil
	appliedOffset = nil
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

local function onDragStep(deltaTime)
	local camera = workspace.CurrentCamera
	local controllable = isCameraControllable(camera)
	CameraPointer.Update(camera, controllable, controllable and isViewFirstPerson())
	if not controllable then
		resetDrag()
		return
	end

	local cameraCFrame = camera.CFrame
	baseCFrame = cameraCFrame
	displayedCFrame = cameraCFrame

	if not dragEnabled or DRAG_INTENSITY <= 0 then
		previousYaw = nil
		dragAngle = 0
		return
	end

	local targetAngle = computeTargetAngle(cameraCFrame.LookVector, deltaTime)
	local blend = 1 - math.exp(-DRAG_RESPONSE * deltaTime)
	dragAngle += (targetAngle - dragAngle) * blend
	if math.abs(dragAngle) < 0.0001 then
		return
	end

	-- Orbit around the focus point: in third person the character stays centred,
	-- in first person the focus is the head so this is a rotation in place.
	local pivot = camera.Focus.Position
	local offset = CFrame.new(pivot) * CFrame.Angles(0, dragAngle, 0) * CFrame.new(-pivot)

	renderedCamera = camera
	appliedOffset = offset
	camera.CFrame = offset * cameraCFrame
	appliedCFrame = camera.CFrame
	displayedCFrame = appliedCFrame
end

local function onInputBegan(input, gameProcessed)
	if gameProcessed or UserInputService:GetFocusedTextBox() then
		return
	end
	if input.KeyCode == SHIFT_LOCK_KEY and not isViewFirstPerson() then
		CameraPointer.ToggleShiftLock()
	end
	if input.KeyCode ~= TOGGLE_KEY then
		return
	end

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

function CameraController.SetDragEnabled(enabled)
	dragEnabled = enabled == true
	if not dragEnabled then
		resetDrag()
	end
end

function CameraController.IsDragEnabled()
	return dragEnabled
end

function CameraController.IsFirstPerson()
	return isViewFirstPerson()
end

-- Modal screens (inventory, stash, shop, map, reports...) call this so the mouse is free.
-- Each screen uses its own reason; the pointer stays free while any reason is active.
function CameraController.SetPointerUnlocked(reason, unlocked)
	CameraPointer.SetUnlocked(reason, unlocked)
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

	UserInputService.InputBegan:Connect(onInputBegan)
	player.CharacterAdded:Connect(resetDrag)
	workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(resetDrag)

	-- Restore the native pose before Roblox reads it for movement or updates its camera.
	RunService:BindToRenderStep("VisionaryRestoreCamera", Enum.RenderPriority.Input.Value - 1, restoreCamera)
	RunService:BindToRenderStep("VisionaryCameraDrag", Enum.RenderPriority.Last.Value, onDragStep)
end

return CameraController
