--[[
	Graphics (ModuleScript, client only)

	The low graphics, for weaker devices: without shadows, without the effects of the light, and with
	less of what is far (see FarDetails). The player chooses them in the settings of the menu, and they
	are remembered (see Settings, on the server). Until then, phones and tablets have them.

		Graphics.Start()
		Graphics.IsLow() -> boolean
		Graphics.SetLow(isLow)
]]

local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local FarDetails = require(script.Parent:WaitForChild("FarDetails"))

local Graphics = {}

local ATTRIBUTE = "LowGraphics" -- Of the player: what they have chosen, if anything.
local IS_MOBILE = UserInputService.PreferredInput == Enum.PreferredInput.Touch
local EXPENSIVE = { BloomEffect = true, SunRaysEffect = true, DepthOfFieldEffect = true, Clouds = true }

local player = Players.LocalPlayer
local isApplied = false
local removed = {} -- [effect] = where it was.

-- They are taken away, rather than disabled, because the scene of the menu enables and disables them
-- (see MenuScene).
local function remove(effect)
	if isApplied and EXPENSIVE[effect.ClassName] and effect.Parent then
		removed[effect] = effect.Parent
		effect.Parent = nil
	end
end

local function apply()
	local isLow = Graphics.IsLow()
	if isLow == isApplied then
		return
	end
	isApplied = isLow
	Lighting.GlobalShadows = not isLow
	FarDetails.SetHidden(isLow)
	if isLow then
		for _, place in ipairs({ Lighting, workspace.Terrain }) do
			for _, effect in ipairs(place:GetChildren()) do
				remove(effect)
			end
		end
	else
		for effect, place in pairs(removed) do
			pcall(function()
				effect.Parent = place -- It fails if it has been destroyed meanwhile.
			end)
		end
		table.clear(removed)
	end
end

function Graphics.IsLow()
	local chosen = player:GetAttribute(ATTRIBUTE)
	if chosen == nil then
		return IS_MOBILE
	end
	return chosen
end

function Graphics.SetLow(isLow)
	player:SetAttribute(ATTRIBUTE, isLow) -- Without waiting for the server.
	ReplicatedStorage.SaveSetting:FireServer(ATTRIBUTE, isLow)
end

function Graphics.Start()
	for _, place in ipairs({ Lighting, workspace.Terrain }) do
		place.ChildAdded:Connect(function(effect)
			task.defer(remove, effect)
		end)
	end
	player:GetAttributeChangedSignal(ATTRIBUTE):Connect(apply)
	apply()
end

return Graphics
