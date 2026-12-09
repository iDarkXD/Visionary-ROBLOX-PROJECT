local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CameraController = require(script.Parent:WaitForChild("CameraController"))
local StartMenu = require(script.Parent:WaitForChild("StartMenu"))

local player = Players.LocalPlayer
local requestSpawn = ReplicatedStorage:WaitForChild("RequestSpawn")
local SPAWN_TIMEOUT = 15

local function getReadyHumanoid()
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if humanoid and humanoid.Health > 0 and character:FindFirstChild("HumanoidRootPart") then
		return humanoid
	end
	return nil
end

local function enterWorld()
	requestSpawn:FireServer()
	local deadline = os.clock() + SPAWN_TIMEOUT
	repeat
		local humanoid = getReadyHumanoid()
		if humanoid then
			return humanoid
		end
		task.wait(0.1)
	until os.clock() >= deadline
	return nil
end

StartMenu.Open(CameraController, enterWorld, getReadyHumanoid)

print("Visionary Roblox Project: cliente conectado.")
