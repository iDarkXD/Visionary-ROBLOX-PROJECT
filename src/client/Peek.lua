--[[
	Peek (ModuleScript, client only)

	Leaning out to a side to look around a corner, while its key is down (PeekLeft and PeekRight in
	Inputs): the view moves to that side and tilts, and the shots go from there, since they go from
	the view (see CameraController and Weapons). Standing or crouching, and not while running: it
	stops the running (see Movement). The view does not go into walls.

		Peek.Start(isInControl)
		Peek.GetView(firstPerson) -> CFrame to add to the view, from where it would be (see CameraFeel)

	Everybody else sees it because of the attribute "Lean" of the character: -1 to the left, 1 to
	the right (see BodyAnimator).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Inputs = require(script.Parent:WaitForChild("Inputs"))
local Movement = require(script.Parent:WaitForChild("Movement"))

local Peek = {}

local DISTANCE = 1.3 -- Studs to the side, at most.
local DROP = 0.15 -- Studs down, at most.
local TILT = math.rad(14)
local THIRD_PERSON_TILT = 0.35 -- Share of it, seen from behind.
local MARGIN = 0.6 -- Studs from the view to a wall at its side.
local RESPONSE = 12
local STANCES = { Stand = true, Crouch = true }

local player = Players.LocalPlayer
local isInControl
local setLean

local amount = 0 -- From -1, all to the left, to 1, all to the right.
local sent = 0

-- Where the player wants to lean: -1, 0 or 1, if they can.
local function wanted(character, humanoid)
	if not isInControl() or not STANCES[Movement.GetStance()] or Movement.IsThrown() then
		return 0
	end
	local state = humanoid:GetState()
	if state == Enum.HumanoidStateType.Swimming or state == Enum.HumanoidStateType.Climbing
		or character:GetAttribute("Prying") then
		return 0
	end
	return (Inputs.IsDown("PeekRight") and 1 or 0) - (Inputs.IsDown("PeekLeft") and 1 or 0)
end

-- How much of DISTANCE there is room for, to that side of the head.
local function room(character, side)
	local head = character:FindFirstChild("Head")
	local camera = workspace.CurrentCamera
	if not head or not camera or side == 0 then
		return 1
	end
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = { character }
	params.RespectCanCollide = true
	local toward = camera.CFrame.RightVector * side
	local hit = workspace:Raycast(head.Position, toward * (DISTANCE + MARGIN), params)
	return hit and math.max(0, (hit.Distance - MARGIN) / DISTANCE) or 1
end

local function update(deltaTime)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local goal = 0
	if humanoid and humanoid.Health > 0 then
		goal = wanted(character, humanoid)
		goal *= room(character, goal)
	end
	amount += (goal - amount) * (1 - math.exp(-RESPONSE * deltaTime))
	if math.abs(goal - amount) < 0.002 then
		amount = goal
	end
	local side = goal > 0.01 and 1 or goal < -0.01 and -1 or 0
	Movement.SetLeaning(side ~= 0)
	if side ~= sent and character then
		sent = side
		character:SetAttribute("Lean", side ~= 0 and side or nil) -- Without waiting for the server.
		setLean:FireServer(side)
	end
end

function Peek.GetView(firstPerson)
	if amount == 0 then
		return CFrame.identity
	end
	local tilt = TILT * (firstPerson and 1 or THIRD_PERSON_TILT)
	return CFrame.new(amount * DISTANCE, -math.abs(amount) * DROP, 0) * CFrame.Angles(0, 0, -amount * tilt)
end

function Peek.Start(isPlayerInControl)
	isInControl = isPlayerInControl
	setLean = ReplicatedStorage:WaitForChild("SetLean")
	player.CharacterAdded:Connect(function()
		amount, sent = 0, 0
	end)
	-- Before the view is made (see CameraFeel).
	RunService.PreRender:Connect(update)
end

return Peek
