--[[
	Settings (ModuleScript, server only)

	What the players choose in the settings of the menu. It is saved with what they carry, and it is in
	attributes of the player, those that they have chosen. Through the RemoteEvent SaveSetting, from the client: name, value.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PlayerInventory = require(script.Parent.PlayerInventory)

local Settings = {}

local TYPES = { LowGraphics = "boolean", FineSurfaces = "boolean" } -- What can be chosen.

-- { [name] = value }, or nil if it is not loaded.
local function dataOf(player)
	local record = PlayerInventory.GetRecord(player)
	if not record then
		return nil
	end
	local saved = type(record.settings) == "table" and record.settings or {}
	local data = {}
	for name, kind in pairs(TYPES) do
		if type(saved[name]) == kind then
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
	if type(name) ~= "string" or TYPES[name] == nil or type(value) ~= TYPES[name] then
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
	ReplicatedStorage:WaitForChild("SaveSetting").OnServerEvent:Connect(save)
	Players.PlayerAdded:Connect(onPlayerAdded)
	for _, player in ipairs(Players:GetPlayers()) do
		task.spawn(onPlayerAdded, player)
	end
end

return Settings
