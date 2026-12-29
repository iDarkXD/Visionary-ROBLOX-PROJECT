local Guard = require(script.Parent.Guard)
--[[
	Settings (ModuleScript, server only)

	What the players choose in the settings of the menu. It is saved with what they carry, and it is in
	attributes of the player, those that they have chosen. Through the RemoteEvent SaveSetting, from the client: name, value.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PlayerInventory = require(script.Parent.PlayerInventory)

local Settings = {}

-- What can be chosen...
local TYPES = {
	LowGraphics = "boolean",
	FineSurfaces = "boolean",
	LookSensitivity = "number",
	AimSensitivity = "number",
	ReticleStyle = "number",
	ReticleColor = "number",
	HideMinimap = "boolean", -- See HudOptions.
	HideCompass = "boolean",
	HideKeyHints = "boolean",
}
local LEAST, MOST = 0.1, 3 -- ...and, of numbers, between what (see Sensitivity, on the client)...
local CHOICES = { ReticleStyle = 6, ReticleColor = 5 } -- ...or which of a list, from 1 (see Reticle).

local function isValid(name, value)
	if type(value) ~= TYPES[name] then
		return false
	elseif CHOICES[name] then
		return value == math.floor(value) and value >= 1 and value <= CHOICES[name]
	end
	return type(value) ~= "number" or value >= LEAST and value <= MOST -- Not NaN either.
end

-- { [name] = value }, or nil if it is not loaded.
local function dataOf(player)
	local record = PlayerInventory.GetRecord(player)
	if not record then
		return nil
	end
	local saved = type(record.settings) == "table" and record.settings or {}
	local data = {}
	for name in pairs(TYPES) do
		if isValid(name, saved[name]) then
			data[name] = saved[name]
		end
	end
	record.settings = data
	return data
end

local function onPlayerAdded(player)
	PlayerInventory.WaitUntilLoaded(player)
	for name, value in pairs(dataOf(player) or {}) do
		player:SetAttribute(name, value)
	end
end

local function save(player, name, value)
	if type(name) ~= "string" or TYPES[name] == nil or not isValid(name, value) then
		return
	end
	PlayerInventory.WaitUntilLoaded(player)
	local data = dataOf(player)
	if data then
		data[name] = value
		player:SetAttribute(name, value)
	end
end

function Settings.Start()
	Guard.Connect(ReplicatedStorage:WaitForChild("SaveSetting"), save)
	Players.PlayerAdded:Connect(onPlayerAdded)
	for _, player in ipairs(Players:GetPlayers()) do
		task.spawn(onPlayerAdded, player)
	end
end

return Settings
