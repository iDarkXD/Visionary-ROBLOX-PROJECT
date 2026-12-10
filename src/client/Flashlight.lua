--[[
	Flashlight (ModuleScript, client only)

	The flashlights of the players, on every client. Each one turns theirs on and off (see
	Inputs): the server says who has it on with the attribute "Light" of their character.

		Flashlight.Start(CameraController)

	TODO: decision pending. Everybody has one; it could be an item to find.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Effects = require(script.Parent:WaitForChild("Effects"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))

local Flashlight = {}

local COLOR = Color3.fromRGB(255, 243, 220)
-- The beam, and what it lights around.
local LIGHTS = {
	{ Angle = 55, Range = 60, Brightness = 6, Shadows = true },
	{ Angle = 110, Range = 30, Brightness = 0.8, Shadows = false },
}
-- Where it is: in first person, from the camera, on the side with nothing in the hands.
-- Otherwise from the head, because there the arms do not get in the way.
local FROM_CAMERA = CFrame.new(-0.5, 0.15, -0.3)
local FROM_HEAD = CFrame.new(0, 0.2, -0.75)
local RESPONSE = 18 -- How fast it turns to where they look.

local player = Players.LocalPlayer
local controller -- CameraController
local lamps = {} -- [character] = { attachment, frame }

local function livingHead(character)
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	return humanoid and humanoid.Health > 0 and character:FindFirstChild("Head") or nil
end

local function newLamp()
	local attachment = Instance.new("Attachment")
	attachment.Name = "Flashlight"
	for _, properties in ipairs(LIGHTS) do
		local light = Instance.new("SpotLight")
		light.Color = COLOR
		for name, value in pairs(properties) do
			light[name] = value
		end
		light.Parent = attachment
	end
	attachment.Parent = workspace.Terrain
	return { attachment = attachment }
end

-- Where the light of that head comes out, and where it points.
local function aimOf(head)
	if head.Parent == player.Character and controller.IsFirstPerson() then
		return controller.GetAimCFrame() * FROM_CAMERA
	end
	return head.CFrame * FROM_HEAD
end

local function update(deltaTime)
	for _, other in ipairs(Players:GetPlayers()) do
		local character = other.Character
		local head = character and character:GetAttribute("Light") and livingHead(character)
		if head then
			local lamp = lamps[character] or newLamp()
			lamps[character] = lamp
			local aim = aimOf(head)
			lamp.frame = (lamp.frame or aim):Lerp(aim, 1 - math.exp(-RESPONSE * deltaTime)).Rotation + aim.Position
			lamp.attachment.WorldCFrame = lamp.frame
			lamp.seen = true
		end
	end
	for character, lamp in pairs(lamps) do
		if not lamp.seen then
			lamp.attachment:Destroy()
			lamps[character] = nil
		end
		lamp.seen = false
	end
end

function Flashlight.Start(cameraController)
	controller = cameraController
	local setLight = ReplicatedStorage:WaitForChild("SetLight")
	Inputs.OnPressed("Light", function()
		local character = player.Character
		local head = livingHead(character)
		if head then
			local isOn = not character:GetAttribute("Light")
			character:SetAttribute("Light", isOn or nil) -- Without waiting for the server.
			setLight:FireServer(isOn)
			Effects.Sound("LightSwitch", head.Position)
		end
	end)
	-- After the camera is where it is going to be seen from.
	RunService:BindToRenderStep("VisionaryFlashlight", Enum.RenderPriority.Last.Value + 1, update)
end

return Flashlight
