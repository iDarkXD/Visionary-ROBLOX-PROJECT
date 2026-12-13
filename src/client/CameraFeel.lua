--[[
	CameraFeel (ModuleScript, client only)

	What the camera does on its own so that the player feels their body: it follows the steps,
	sinks when landing, leans when sliding or strafing, widens when running or sliding and shakes with the
	blows. It never turns where the player looks: CameraController undoes it on each frame. And it
	leans out to look around corners (see Peek).

		CameraFeel.Start(CameraController)
		CameraFeel.Kick(pitch, yaw)          -- The recoil of a shot, in degrees.
		CameraFeel.Shake(amount, position)   -- A blow there, which is felt less from afar. 1 is a lot.
		CameraFeel.SetZoom(times)            -- How many times nearer things are seen.
		CameraFeel.GetSteps()                -> where in their step the player is (1 is two steps),
		                                        and how much they walk and run, from 0 to 1
]]

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Movement = require(script.Parent:WaitForChild("Movement"))
local Peek = require(script.Parent:WaitForChild("Peek"))
local Spring = require(script.Parent:WaitForChild("Spring"))

local CameraFeel = {}

local TURN = 2 * math.pi
local RUN_FIELD_OF_VIEW, THROWN_FIELD_OF_VIEW = 7, 14 -- Degrees more than normal.
local SHAKE_RANGE = 40 -- Studs.
local SHAKE_ANGLE = 1.4 -- Degrees.
local LEAN = { Slide = -5, Dive = 3 } -- Degrees the view leans to a side.

local player = Players.LocalPlayer

local phase = 0 -- Of the steps.
local fallSpeed = 0
local weights = { move = 0, run = 0, thrown = 0, strafe = 0, lean = 0 }
local landing = Spring.New(0, 120, 12)
local kick = Spring.New(Vector3.zero, 220, 24) -- Degrees.
local shake = Spring.New(Vector3.zero, 320, 16)
local zoom = 1
local widened = 0 -- Degrees added to the field of view of the camera.

function CameraFeel.Kick(pitch, yaw)
	kick.speed += Vector3.new(pitch, yaw, 0) * 22
end

function CameraFeel.Shake(amount, position)
	local camera = workspace.CurrentCamera
	local distance = position and camera and (camera.CFrame.Position - position).Magnitude or 0
	local felt = amount * math.max(0, 1 - distance / SHAKE_RANGE)
	if felt > 0 then
		shake.speed += Random.new():NextUnitVector() * felt * SHAKE_ANGLE * 26
	end
end

function CameraFeel.SetZoom(times)
	zoom = times
end

function CameraFeel.GetSteps()
	return phase, weights.move, weights.run
end

local function ease(name, goal, rate, deltaTime)
	weights[name] += (goal - weights[name]) * (1 - math.exp(-rate * deltaTime))
end

local function bodyOf()
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if humanoid and root and humanoid.Health > 0 then
		return humanoid, root
	end
	return nil
end

-- What is added to the view this frame.
local function update(deltaTime, firstPerson)
	local humanoid, root = bodyOf()
	if not root then
		return CFrame.identity
	end
	local velocity = root.CFrame:VectorToObjectSpace(root.AssemblyLinearVelocity)
	local speed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
	local grounded = humanoid.FloorMaterial ~= Enum.Material.Air
	local stance = Movement.GetStance()
	local thrown = Movement.IsThrown()

	ease("move", grounded and not thrown and math.clamp(speed / 14, 0, 1.2) or 0, 10, deltaTime)
	ease("run", Movement.IsRunning() and 1 or 0, 7, deltaTime)
	ease("thrown", thrown and 1 or 0, thrown and 14 or 6, deltaTime)
	ease("strafe", math.clamp(velocity.X / 16, -1, 1), 8, deltaTime)
	ease("lean", LEAN[stance] or 0, 9, deltaTime)
	if speed > 1 and not thrown then
		phase += (1.1 + speed * 0.058) * deltaTime -- The same steps as in BodyAnimator.
	end

	if not grounded then
		fallSpeed = math.min(fallSpeed, velocity.Y)
	elseif fallSpeed < 0 then
		landing.speed += math.clamp((-fallSpeed - 12) / 50, 0, 1) * 9
		fallSpeed = 0
	end
	landing:Update(deltaTime)
	kick:Update(deltaTime)
	shake:Update(deltaTime)

	local strength = (firstPerson and 1 or 0.3) * weights.move * (1 + 0.9 * weights.run)
	local sway, hop = math.sin(phase * TURN), math.abs(math.sin(phase * TURN))
	local move = Vector3.new(sway * 0.05, hop * 0.07 - 0.035, 0) * strength - Vector3.new(0, landing.value * 0.9, 0)
	local pitch = -hop * 0.25 * strength - landing.value * 5 + kick.value.X * (firstPerson and 0.45 or 1) + shake.value.X
	local yaw = kick.value.Y + shake.value.Y
	local roll = -sway * 0.35 * strength - weights.strafe * 0.8 + weights.lean * (firstPerson and 1 or 0.4) + shake.value.Z
	return Peek.GetView(firstPerson) * CFrame.new(move) * CFrame.fromOrientation(math.rad(pitch), math.rad(yaw), math.rad(roll))
end

local function widen(controllable)
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local wanted = 0
	if controllable then
		local normal = math.rad(camera.FieldOfView - widened)
		local zoomed = math.deg(2 * math.atan(math.tan(normal / 2) / zoom))
		wanted = math.max(weights.run * RUN_FIELD_OF_VIEW, weights.thrown * THROWN_FIELD_OF_VIEW) + zoomed - math.deg(normal)
	end
	if math.abs(wanted - widened) > 1e-4 then
		camera.FieldOfView += wanted - widened
		widened = wanted
	end
end

function CameraFeel.Start(cameraController)
	cameraController.SetFeel(update)
	RunService.PreRender:Connect(function()
		widen(cameraController.IsControllable())
	end)
end

return CameraFeel
