--[[
	SlideEffects (ModuleScript, client only)

	What is seen and heard of everybody who slides or dives: the dust they raise, the scrape and
	the blow against the ground. Their steps are not heard meanwhile.

		SlideEffects.Start()
]]

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local CameraFeel = require(script.Parent:WaitForChild("CameraFeel"))
local Effects = require(script.Parent:WaitForChild("Effects"))
local Movement = require(script.Parent:WaitForChild("Movement"))

local Sfx = require(script.Parent:WaitForChild("Sfx"))
local SlideEffects = {}

local RANGE = 150 -- Studs from the camera.
local DUST_SECONDS = 0.06
local DUST_SPEED = 10 -- Studs per second; slower than this, they raise none.
local DUST = Color3.fromRGB(150, 140, 122)
local FEET = 2.6 -- Studs under the middle of the body.
local STEPS = "Running" -- The sound of Roblox.

local states = {} -- [character] = { stance, dustAt, volume (of its steps, while they are muted) }

local function stanceOf(character)
	if character == Players.LocalPlayer.Character then
		return Movement.GetStance()
	end
	return character:GetAttribute("Stance")
end

local function groundUnder(character, root)
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = { character }
	params.RespectCanCollide = true
	local hit = workspace:Raycast(root.Position, Vector3.yAxis * -FEET * 1.5, params)
	return hit and hit.Position
end

local function onStance(character, root, stance, previous)
	local feet = root.Position - Vector3.yAxis * FEET
	if stance == "Slide" then
		Effects.Sound("Slide", feet)
	elseif stance == "Dive" then
		Effects.Sound("Swing", root.Position)
	elseif stance == "Prone" and previous == "Dive" then
		Effects.Sound("Thud", feet)
		Effects.Dust(feet, Vector3.yAxis, 14, DUST)
		if character == Players.LocalPlayer.Character then
			CameraFeel.Shake(0.9)
		end
	end
end

local function muteSteps(state, root, muted)
	local steps = root:FindFirstChild(STEPS)
	if not steps or not steps:IsA("Sound") then
		return
	elseif muted then
		state.volume = state.volume or steps.Volume
		steps.Volume = 0
	elseif state.volume then
		steps.Volume, state.volume = state.volume, nil
	end
end

local function update()
	local camera = workspace.CurrentCamera
	for _, player in ipairs(Players:GetPlayers()) do
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		if not root or not camera or (root.Position - camera.CFrame.Position).Magnitude > RANGE then
			continue
		end
		local state = states[character]
		if not state then
			state = { dustAt = 0 }
			states[character] = state
			character.Destroying:Once(function()
				states[character] = nil
			end)
		end

		local stance = stanceOf(character)
		if stance ~= state.stance then
			onStance(character, root, stance, state.stance)
			state.stance = stance
		end
		local velocity = root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)
		local scraping = (stance == "Slide" or stance == "Prone") and velocity.Magnitude > DUST_SPEED
		muteSteps(state, root, Sfx.StepsReady() or scraping or stance == "Dive")
		if scraping and os.clock() - state.dustAt > DUST_SECONDS then
			state.dustAt = os.clock()
			local ground = groundUnder(character, root)
			if ground then
				Effects.Dust(ground, (Vector3.yAxis * 0.6 - velocity.Unit).Unit, 2, DUST)
			end
		end
	end
end

function SlideEffects.Start()
	RunService.Heartbeat:Connect(update)
end

return SlideEffects
