--[[
	Sensitivity (ModuleScript, client only)

	How fast the mouse turns the camera, as the player chooses it in the settings (see OptionList):
	one for looking around and one, times that, for aiming down the sights (see Aiming). They are
	attributes of the player, saved by the server (see Settings).

		Sensitivity.LOOK, Sensitivity.AIM          -- Their names.
		Sensitivity.LEAST, Sensitivity.MOST, Sensitivity.STEP
		Sensitivity.Get(name) -> the value, 1 if it has not been chosen
		Sensitivity.Set(name, value)
		Sensitivity.Of(aimed) -> what the mouse is multiplied by; aimed: from 0, not aiming, to 1
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Sensitivity = {}

Sensitivity.LOOK, Sensitivity.AIM = "LookSensitivity", "AimSensitivity"
Sensitivity.LEAST, Sensitivity.MOST, Sensitivity.STEP = 0.1, 3, 0.1

local player = Players.LocalPlayer

function Sensitivity.Get(name)
	local value = player:GetAttribute(name)
	return type(value) == "number" and value or 1
end

function Sensitivity.Set(name, value)
	value = math.round(math.clamp(value, Sensitivity.LEAST, Sensitivity.MOST) / Sensitivity.STEP) * Sensitivity.STEP
	player:SetAttribute(name, value) -- Without waiting for the server.
	ReplicatedStorage.SaveSetting:FireServer(name, value)
end

function Sensitivity.Of(aimed)
	return Sensitivity.Get(Sensitivity.LOOK) * (1 + (Sensitivity.Get(Sensitivity.AIM) - 1) * aimed)
end

return Sensitivity
