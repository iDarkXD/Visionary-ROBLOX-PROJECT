--[[
	Graphics (ModuleScript, client only)

	Low graphics mode for modest and mobile devices: disables shadows, expensive post-processing
	(BloomEffect, SunRaysEffect, DepthOfFieldEffect, Clouds), and distant detail (see FarDetails),
	while adding +0.2 Brightness compensation so night and interiors stay legible without bloom.

		Graphics.Start()
		Graphics.IsLow() -> boolean
		Graphics.SetLow(isLow)
		Graphics.GetBrightnessBoost() -> number (+0.2 when LowGraphics is on, else 0)
]]

local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local FarDetails = require(script.Parent:WaitForChild("FarDetails"))
local TownQuality = require(script.Parent:WaitForChild("TownQuality"))
local SurfaceQuality = require(script.Parent:WaitForChild("SurfaceQuality"))

local Graphics = {}

local ATTRIBUTE = "LowGraphics"
local IS_MOBILE = UserInputService.PreferredInput == Enum.PreferredInput.Touch
local EXPENSIVE = { BloomEffect = true, SunRaysEffect = true, DepthOfFieldEffect = true, Clouds = true }
local LOW_BRIGHTNESS_BOOST = 0.2

local player = Players.LocalPlayer
local isApplied = false
local removed = {} -- [effect] = original parent

-- Detach rather than disable so MenuScene's Enabled toggles do not conflict.
local function remove(effect)
	if isApplied and EXPENSIVE[effect.ClassName] and effect.Parent then
		removed[effect] = effect.Parent
		effect.Parent = nil
	end
end

local function apply()
	local isLow = Graphics.IsLow()
	SurfaceQuality.set(isLow and "Low" or Graphics.HasFineDetail() and "High" or "Medium")
	if isLow == isApplied then
		return
	end
	isApplied = isLow
	Lighting.GlobalShadows = not isLow
	FarDetails.SetHidden(isLow)
	TownQuality.SetLow(isLow)
	if isLow then
		Lighting.Brightness += LOW_BRIGHTNESS_BOOST
		for _, place in ipairs({ Lighting, workspace.Terrain }) do
			for _, effect in ipairs(place:GetChildren()) do
				remove(effect)
			end
		end
	else
		Lighting.Brightness = math.max(0, Lighting.Brightness - LOW_BRIGHTNESS_BOOST)
		for effect, place in pairs(removed) do
			pcall(function()
				effect.Parent = place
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

function Graphics.GetBrightnessBoost()
	return isApplied and LOW_BRIGHTNESS_BOOST or 0
end

function Graphics.HasFineDetail()
	return player:GetAttribute("FineSurfaces") ~= false
end

function Graphics.SetFineDetail(enabled)
	player:SetAttribute("FineSurfaces", enabled)
	ReplicatedStorage.SaveSetting:FireServer("FineSurfaces", enabled)
end

function Graphics.SetLow(isLow)
	player:SetAttribute(ATTRIBUTE, isLow)
	ReplicatedStorage.SaveSetting:FireServer(ATTRIBUTE, isLow)
end

function Graphics.Start()
	TownQuality.Start()
	for _, place in ipairs({ Lighting, workspace.Terrain }) do
		place.ChildAdded:Connect(function(effect)
			task.defer(remove, effect)
		end)
	end
	player:GetAttributeChangedSignal(ATTRIBUTE):Connect(apply)
	player:GetAttributeChangedSignal("FineSurfaces"):Connect(apply)
	apply()
end

return Graphics
