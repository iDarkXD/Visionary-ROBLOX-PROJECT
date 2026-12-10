local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")

local CameraController = require(script.Parent:WaitForChild("CameraController"))
local ChestEffects = require(script.Parent:WaitForChild("ChestEffects"))
local HoldPrompt = require(script.Parent:WaitForChild("HoldPrompt"))
local Hud = require(script.Parent:WaitForChild("Hud"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local InventoryMenu = require(script.Parent:WaitForChild("InventoryMenu"))
local Movement = require(script.Parent:WaitForChild("Movement"))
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

-- In the world, rather than in the start menu.
local function isPlaying()
	return not StartMenu.IsOpen() and getReadyHumanoid() ~= nil
end

-- Our own screens replace them, and the inventory uses the key of the first one (Tab).
for _, name in ipairs({ "PlayerList", "Backpack", "Health" }) do
	StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType[name], false)
end

ChestEffects.Start()
Movement.Init()
HoldPrompt.Start()
InventoryMenu.Init(CameraController, isPlaying)
Hud.Init(function()
	return isPlaying() and not InventoryMenu.IsOpen()
end)
InventoryClient.Start()
StartMenu.Open(CameraController, enterWorld, getReadyHumanoid)

print("Visionary Roblox Project: cliente conectado.")
