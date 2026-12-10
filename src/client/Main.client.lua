local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")

local BodyAnimator = require(script.Parent:WaitForChild("BodyAnimator"))
local CameraController = require(script.Parent:WaitForChild("CameraController"))
local CameraFeel = require(script.Parent:WaitForChild("CameraFeel"))
local ChestEffects = require(script.Parent:WaitForChild("ChestEffects"))
local DayNight = require(script.Parent:WaitForChild("DayNight"))
local Effects = require(script.Parent:WaitForChild("Effects"))
local Flashlight = require(script.Parent:WaitForChild("Flashlight"))
local HitMarker = require(script.Parent:WaitForChild("HitMarker"))
local HoldPrompt = require(script.Parent:WaitForChild("HoldPrompt"))
local Hud = require(script.Parent:WaitForChild("Hud"))
local HurtEffect = require(script.Parent:WaitForChild("HurtEffect"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local InventoryMenu = require(script.Parent:WaitForChild("InventoryMenu"))
local Movement = require(script.Parent:WaitForChild("Movement"))
local NightLights = require(script.Parent:WaitForChild("NightLights"))
local StartMenu = require(script.Parent:WaitForChild("StartMenu"))
local TouchControls = require(script.Parent:WaitForChild("TouchControls"))
local VaultEffects = require(script.Parent:WaitForChild("VaultEffects"))
local ViewModel = require(script.Parent:WaitForChild("ViewModel"))
local Weapons = require(script.Parent:WaitForChild("Weapons"))
local ZombieSounds = require(script.Parent:WaitForChild("ZombieSounds"))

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

-- With the controls of the world, rather than those of a screen in front of it.
local function isInControl()
	return isPlaying() and not InventoryMenu.IsOpen()
end

-- Our own screens replace them, and the inventory uses the key of the first one (Tab).
for _, name in ipairs({ "PlayerList", "Backpack", "Health" }) do
	StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType[name], false)
end

Inputs.Start()
Effects.Start()
ChestEffects.Start()
VaultEffects.Start()
DayNight.Start(StartMenu.IsOpen)
NightLights.Start()
ZombieSounds.Start()
HurtEffect.Start()
Movement.Init()
BodyAnimator.Start()
CameraFeel.Start(CameraController)
ViewModel.Start(CameraController)
Flashlight.Start(CameraController)
Weapons.Start(CameraController, isInControl)
Weapons.OnHit(HitMarker.Show)
TouchControls.Start(isInControl)
HoldPrompt.Start()
InventoryMenu.Init(CameraController, isPlaying)
Hud.Init(isInControl)
InventoryClient.Start()
RunService.Heartbeat:Connect(function()
	Inputs.SetPlaying(isInControl())
end)
StartMenu.Open(CameraController, enterWorld, getReadyHumanoid)

print("Visionary Roblox Project: cliente conectado.")
