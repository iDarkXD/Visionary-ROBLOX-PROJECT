--[[
	HudOptions (ModuleScript, client only)

	Which parts of the HUD the player wants to see, as they choose them in the settings (see
	OptionList). Each one is shown unless the player hides it: an attribute of the player
	("Hide" .. name), saved by the server (see Settings).

		HudOptions.PARTS                   -- { name, ... }: Minimap, Compass, KeyHints
		HudOptions.IsShown(name)           -> boolean
		HudOptions.SetShown(name, shown)
		HudOptions.OnChanged(callback)     -- callback(), when the player changes one.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local HudOptions = {}

HudOptions.PARTS = { "Minimap", "Compass", "KeyHints" }

local player = Players.LocalPlayer

local function attributeOf(name)
	return "Hide" .. name
end

function HudOptions.IsShown(name)
	return player:GetAttribute(attributeOf(name)) ~= true
end

function HudOptions.SetShown(name, shown)
	player:SetAttribute(attributeOf(name), not shown) -- At once, without waiting for the server.
	ReplicatedStorage.SaveSetting:FireServer(attributeOf(name), not shown)
end

function HudOptions.OnChanged(callback)
	for _, name in ipairs(HudOptions.PARTS) do
		player:GetAttributeChangedSignal(attributeOf(name)):Connect(callback)
	end
end

return HudOptions
