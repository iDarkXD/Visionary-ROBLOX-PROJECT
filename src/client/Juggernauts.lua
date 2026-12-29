--[[
	Juggernauts (ModuleScript, client only)

	What is seen, heard and felt of the Juggernaut (see ZombieKinds, on the server) besides its
	body, which is BodyAnimator's: its steps shake the ground, it roars before charging, its blows
	raise the dust, and its health is at the top of the screen when it is near.

		Juggernauts.Start(isVisible)  -- isVisible() says when to show its health.
]]

local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")

local BossBar = require(script.Parent:WaitForChild("BossBar"))
local CameraFeel = require(script.Parent:WaitForChild("CameraFeel"))
local Effects = require(script.Parent:WaitForChild("Effects"))

local Juggernauts = {}

local TAG, KIND = "Zombie", "Juggernaut"
local STEP = 6.5 -- Studs between one step and the next.
local STEP_SHAKE, ROAR_SHAKE, SLAM_SHAKE = 0.16, 0.35, 0.9
local SLAM_SECONDS = 0.9 -- From starting a blow to hitting: the windUp of ZombieKinds.
local SLAM_AHEAD = 5 -- Studs.
local FEET = 1.5 -- From its middle to the ground: times the height of its root part.
local DUST = Color3.fromRGB(128, 116, 98)

local SHOWN_DISTANCE = 130 -- Of its health.

local alive = {} -- [model] = { humanoid, root, walked (since the last step) }

local function groundOf(data)
	return data.root.Position - Vector3.yAxis * data.root.Size.Y * FEET
end

local function slam(model, data)
	task.wait(SLAM_SECONDS)
	if alive[model] == data then
		local position = groundOf(data) + data.root.CFrame.LookVector * SLAM_AHEAD
		Effects.Sound("Slam", position)
		Effects.Dust(position, Vector3.yAxis, 22, DUST)
		CameraFeel.Shake(SLAM_SHAKE, position)
	end
end

local function add(model)
	local humanoid, root = model:WaitForChild("Humanoid", 10), model:WaitForChild("HumanoidRootPart", 10)
	if model:GetAttribute("Kind") ~= KIND or not humanoid or not root then
		return
	end
	local data = { humanoid = humanoid, root = root, walked = 0 }
	alive[model] = data
	model:GetAttributeChangedSignal("Charges"):Connect(function()
		Effects.Sound("Roar", root.Position)
		CameraFeel.Shake(ROAR_SHAKE, root.Position)
	end)
	model:GetAttributeChangedSignal("Attacks"):Connect(function()
		slam(model, data)
	end)
	humanoid.Died:Once(function()
		Effects.Sound("Roar", root.Position)
	end)
end

local function walk(data, deltaTime)
	data.walked += (data.root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)).Magnitude * deltaTime
	if data.walked > STEP then
		data.walked = 0
		local ground = groundOf(data)
		Effects.Sound("Stomp", ground)
		Effects.Dust(ground, Vector3.yAxis, 4, DUST)
		CameraFeel.Shake(STEP_SHAKE, ground)
	end
end

-- Goes on with their steps. Returns the nearest one, if it is near enough.
local function update(deltaTime)
	local eyes = workspace.CurrentCamera.CFrame.Position
	local nearest, nearestDistance = nil, SHOWN_DISTANCE
	for model, data in pairs(alive) do
		if data.humanoid.Health <= 0 or not data.root:IsDescendantOf(workspace) then
			alive[model] = nil
		else
			walk(data, deltaTime)
			local distance = (eyes - data.root.Position).Magnitude
			if distance < nearestDistance then
				nearest, nearestDistance = data, distance
			end
		end
	end
	return nearest
end

function Juggernauts.Start(isVisible)
	local bar = BossBar.New("VisionaryJuggernaut", "JUGGERNAUT")
	CollectionService:GetInstanceAddedSignal(TAG):Connect(add)
	for _, model in ipairs(CollectionService:GetTagged(TAG)) do
		task.spawn(add, model)
	end
	RunService.Heartbeat:Connect(function(deltaTime)
		local nearest = update(deltaTime)
		bar.Update(nearest and isVisible() and nearest.humanoid or nil, deltaTime)
	end)
end

return Juggernauts
