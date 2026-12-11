--[[
	Flashlight (ModuleScript, client only)

	The light of the flashlights that the players have in their hands (the items with `light` in
	ItemCatalog), on every client. Attacking with one switches it on and off; the server tells the
	others with the attribute "Light" of the character.

		Flashlight.Start(CameraController, isInControl)
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local HeldItem = require(Shared:WaitForChild("HeldItem"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Perks = require(Shared:WaitForChild("Perks"))
local Effects = require(script.Parent:WaitForChild("Effects"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local ViewModel = require(script.Parent:WaitForChild("ViewModel"))

local Flashlight = {}

local COLOR = Color3.fromRGB(255, 243, 220)
-- The beam, and what it lights around.
local LIGHTS = {
	{ Angle = 55, Range = 60, Brightness = 6, Shadows = true },
	{ Angle = 110, Range = 30, Brightness = 0.8, Shadows = false },
}
local LENS = "Lens" -- The parts of its model that shine.
local RESPONSE = 18 -- How fast it turns to where they look.

local player = Players.LocalPlayer
local controller -- CameraController
local lamps = {} -- [character] = { held, attachment, frame }

-- What that character holds if it is a flashlight, and their head. Or nil.
local function flashlightOf(character)
	local held = character and HeldItem.Of(character)
	local item = held and ItemCatalog.ITEMS[held:GetAttribute("ItemId")]
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local head = character and character:FindFirstChild("Head")
	if item and item.light and held.PrimaryPart and head and humanoid and humanoid.Health > 0 then
		return held, head
	end
	return nil
end

local function setLens(held, isOn)
	for _, part in ipairs(held:GetDescendants()) do
		if part.Name == LENS and part:IsA("BasePart") then
			part.Material = isOn and Enum.Material.Neon or Enum.Material.Glass
		end
	end
end

local function newLamp(held, owner)
	local attachment = Instance.new("Attachment")
	attachment.Name = "Flashlight"
	for _, properties in ipairs(LIGHTS) do
		local light = Instance.new("SpotLight")
		light.Color = COLOR
		for name, value in pairs(properties) do
			light[name] = value
		end
		local farther = 1 + Perks.Share(owner, "Long Beam")
		light.Range *= farther
		light.Brightness *= farther
		light.Parent = attachment
	end
	attachment.Parent = workspace.Terrain
	setLens(held, true)
	return { held = held, attachment = attachment }
end

-- Where the light comes out, and where it points.
local function aimOf(character, held, head)
	if character == player.Character and controller.IsFirstPerson() then
		local aim = controller.GetAimCFrame()
		return aim.Rotation + (ViewModel.GetMuzzle() or aim.Position)
	end
	return head.CFrame.Rotation + held.PrimaryPart.CFrame * held:GetAttribute("Muzzle")
end

local function update(deltaTime)
	for _, other in ipairs(Players:GetPlayers()) do
		local character = other.Character
		local held, head = flashlightOf(character)
		if held and character:GetAttribute("Light") then
			local lamp = lamps[character]
			if not lamp or lamp.held ~= held then
				if lamp then
					lamp.attachment:Destroy()
				end
				lamp = newLamp(held, other)
				lamps[character] = lamp
			end
			local aim = aimOf(character, held, head)
			lamp.frame = (lamp.frame or aim):Lerp(aim, 1 - math.exp(-RESPONSE * deltaTime)).Rotation + aim.Position
			lamp.attachment.WorldCFrame = lamp.frame
			lamp.seen = true
		end
	end
	for character, lamp in pairs(lamps) do
		if not lamp.seen then
			lamp.attachment:Destroy()
			setLens(lamp.held, false)
			lamps[character] = nil
		end
		lamp.seen = false
	end
end

function Flashlight.Start(cameraController, isInControl)
	controller = cameraController
	local setLight = ReplicatedStorage:WaitForChild("SetLight")
	Inputs.OnPressed("Attack", function()
		local character = player.Character
		local held = flashlightOf(character)
		if held and isInControl() then
			local isOn = not character:GetAttribute("Light")
			character:SetAttribute("Light", isOn or nil) -- Without waiting for the server.
			setLight:FireServer(isOn)
			Effects.Sound("LightSwitch", held.PrimaryPart.Position)
		end
	end)
	-- After the view of what is in the hands.
	RunService:BindToRenderStep("VisionaryFlashlight", Enum.RenderPriority.Last.Value + 2, update)
end

return Flashlight
