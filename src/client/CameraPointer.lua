local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")

local CameraPointer = {}

local player = Players.LocalPlayer
local gameSettings = UserSettings():GetService("UserGameSettings")
local REVEAL_KEY = Enum.KeyCode.L
local CURSOR_TRANSPARENCY = 0.55
local SHOULDER_OFFSET = Vector3.new(1.75, 0, 0)

local cursor
local crosshair
local barrel -- In third person, where the barrel shoots (see Weapons).
local barrelPoint
local savedIconEnabled
local shiftLockActive = false
local shiftLockWanted = true -- The player can turn it off, to use the mouse in third person.
local savedMouseBehavior
local savedRotationType
local shoulderHumanoid
local windowFocused = true
local crosshairHidden = false
local unlockReasons = {} -- reason -> true while a modal UI needs a free mouse.

-- Removes only the offset we added, so changes other systems made to CameraOffset
-- (crouch, lean, bobbing...) are kept and the shoulder offset never accumulates.
local function restoreShoulder()
	if shoulderHumanoid and shoulderHumanoid.Parent then
		shoulderHumanoid.CameraOffset -= SHOULDER_OFFSET
	end
	shoulderHumanoid = nil
end

-- Roblox may still report its own first-person capture when shift-lock starts; that
-- state must never be what we "restore" to.
local function sanitizeMouseBehavior(behavior)
	if behavior == Enum.MouseBehavior.LockCenter or behavior == Enum.MouseBehavior.LockCurrentPosition then
		return Enum.MouseBehavior.Default
	end
	return behavior
end

local function sanitizeRotationType(rotationType)
	if rotationType == Enum.RotationType.CameraRelative then
		return Enum.RotationType.MovementRelative
	end
	return rotationType
end

local function releaseShiftLock(nativeFirstPerson)
	restoreShoulder()
	if not shiftLockActive then
		return
	end
	shiftLockActive = false

	-- Roblox takes over both properties when its camera enters first person.
	if not nativeFirstPerson then
		if UserInputService.MouseBehavior == Enum.MouseBehavior.LockCenter then
			UserInputService.MouseBehavior = savedMouseBehavior
		end
		if gameSettings.RotationType == Enum.RotationType.CameraRelative then
			gameSettings.RotationType = savedRotationType
		end
	end
	savedMouseBehavior = nil
	savedRotationType = nil
end

function CameraPointer.Init()
	local gui = Instance.new("ScreenGui")
	gui.Name = "VisionaryCameraPointer"
	gui.ScreenInsets = Enum.ScreenInsets.None
	gui.ResetOnSpawn = false
	gui.Parent = player:WaitForChild("PlayerGui")

	cursor = Instance.new("ImageLabel")
	cursor.Name = "Pointer"
	cursor.BackgroundTransparency = 1
	cursor.Image = "rbxasset://textures/Cursors/KeyboardMouse/ArrowCursor.png"
	-- Roblox cursor sprites are drawn centred on the mouse position, so centre ours too
	-- to match the ray returned by CameraController.GetAimCFrame().
	cursor.AnchorPoint = Vector2.new(0.5, 0.5)
	cursor.Position = UDim2.fromScale(0.5, 0.5)
	cursor.Size = UDim2.fromOffset(24, 24)
	cursor.Visible = false
	cursor.Parent = gui

	crosshair = Instance.new("Frame")
	crosshair.Name = "Crosshair"
	crosshair.AnchorPoint = Vector2.new(0.5, 0.5)
	crosshair.Position = UDim2.fromScale(0.5, 0.5)
	crosshair.Size = UDim2.fromOffset(22, 22)
	crosshair.BackgroundTransparency = 1
	crosshair.Visible = false
	crosshair.Parent = gui

	for _, direction in ipairs({ Vector2.xAxis, -Vector2.xAxis, Vector2.yAxis, -Vector2.yAxis }) do
		local arm = Instance.new("Frame")
		arm.AnchorPoint = Vector2.new(0.5, 0.5)
		arm.Position = UDim2.new(0.5, direction.X * 7, 0.5, direction.Y * 7)
		arm.Size = UDim2.fromOffset(2 + math.abs(direction.X) * 4, 2 + math.abs(direction.Y) * 4)
		arm.BackgroundColor3 = Color3.fromRGB(245, 245, 245)
		arm.BorderSizePixel = 1
		arm.BorderColor3 = Color3.fromRGB(20, 20, 20)
		arm.Parent = crosshair
	end

	barrel = Instance.new("Frame")
	barrel.Name = "Barrel"
	barrel.AnchorPoint = Vector2.new(0.5, 0.5)
	barrel.Size = UDim2.fromOffset(10, 10)
	barrel.BackgroundTransparency = 1
	barrel.Visible = false
	barrel.Parent = gui
	local ring = Instance.new("UIStroke")
	ring.Color = Color3.fromRGB(245, 245, 245)
	ring.Thickness = 1.5
	ring.Transparency = 0.15
	ring.Parent = barrel
	local round = Instance.new("UICorner")
	round.CornerRadius = UDim.new(0.5, 0)
	round.Parent = barrel

	UserInputService.WindowFocusReleased:Connect(function()
		windowFocused = false
	end)
	UserInputService.WindowFocused:Connect(function()
		windowFocused = true
	end)
end

function CameraPointer.ReleaseShiftLock()
	releaseShiftLock(false)
end

function CameraPointer.ToggleShiftLock()
	shiftLockWanted = not shiftLockWanted
end

function CameraPointer.SetUnlocked(reason, unlocked)
	assert(type(reason) == "string", "CameraPointer.SetUnlocked: reason must be a string")
	unlockReasons[reason] = unlocked and true or nil
end

function CameraPointer.IsUnlocked()
	return next(unlockReasons) ~= nil
end

-- In first person, while the player aims with the sights of a weapon (see Aiming).
function CameraPointer.SetCrosshairHidden(hidden)
	crosshairHidden = hidden
end

function CameraPointer.SetBarrelPoint(point)
	barrelPoint = point
end

local function isAlive()
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	return humanoid ~= nil and humanoid.Health > 0
end

function CameraPointer.Update(camera, controllable, firstPerson)
	local free = controllable
		and windowFocused
		and next(unlockReasons) == nil
		and not GuiService.MenuIsOpen
		and not UserInputService:GetFocusedTextBox()
	local hasMouse = UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse
	local armed = player:GetAttribute("HeldSlot") ~= nil -- With a weapon in the hand (see ItemUse).
	local active = free and hasMouse
	local hidden = crosshairHidden and firstPerson
	local nativeFirstPerson = firstPerson and UserInputService.MouseBehavior == Enum.MouseBehavior.LockCenter
	barrel.Visible = barrelPoint ~= nil and free and not firstPerson and isAlive()
	if barrelPoint then
		barrel.Position = UDim2.fromOffset(barrelPoint.X, barrelPoint.Y)
	end

	if not active or (firstPerson and not nativeFirstPerson) or (not firstPerson and not shiftLockWanted) then
		releaseShiftLock(false)
		cursor.Visible = false
		crosshair.Visible = free and armed and not hasMouse and not hidden
		if savedIconEnabled ~= nil then
			UserInputService.MouseIconEnabled = savedIconEnabled
			savedIconEnabled = nil
		end
		return
	end

	if savedIconEnabled == nil then
		savedIconEnabled = UserInputService.MouseIconEnabled
	end
	UserInputService.MouseIconEnabled = false
	cursor.Visible = nativeFirstPerson and not armed
	crosshair.Visible = (not firstPerson or armed) and not hidden and isAlive()
	if firstPerson then
		releaseShiftLock(true)
		cursor.ImageTransparency = UserInputService:IsKeyDown(REVEAL_KEY) and 0 or CURSOR_TRANSPARENCY
		return
	end

	if not shiftLockActive then
		shiftLockActive = true
		savedMouseBehavior = sanitizeMouseBehavior(UserInputService.MouseBehavior)
		savedRotationType = sanitizeRotationType(gameSettings.RotationType)
	end
	UserInputService.MouseBehavior = Enum.MouseBehavior.LockCenter
	gameSettings.RotationType = Enum.RotationType.CameraRelative

	local subject = camera.CameraSubject
	local humanoid = subject and subject:IsA("Humanoid") and subject.Parent == player.Character
		and subject.Health > 0 and subject or nil
	if humanoid ~= shoulderHumanoid then
		restoreShoulder()
		if humanoid then
			shoulderHumanoid = humanoid
			humanoid.CameraOffset += SHOULDER_OFFSET
		end
	end
end

return CameraPointer
