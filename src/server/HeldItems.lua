--[[
	HeldItems (ModuleScript, server only)

	What everybody sees in the hands of each player (see HeldItem). It lasts as long as their
	character.

		HeldItems.Set(player, itemId)       -- What they have in the hand; nil for nothing.
		HeldItems.Override(player, itemId)  -- Something in its place for a while; nil to go back.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local HeldItem = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("HeldItem"))

local HeldItems = {}

local hands = {} -- [player] = { own, instead }: item ids.

local function refresh(player)
	local character = player.Character
	if not character then
		return
	end
	local itemId = hands[player] and (hands[player].instead or hands[player].own)
	local current = HeldItem.Of(character)
	if current and current:GetAttribute("ItemId") == itemId then
		return
	elseif current then
		current:Destroy()
	end
	local model = itemId and HeldItem.New(itemId)
	if model then
		HeldItem.Attach(model, character)
	end
end

local function change(player, field, itemId)
	hands[player] = hands[player] or {}
	if hands[player][field] ~= itemId then
		hands[player][field] = itemId
		refresh(player)
	end
end

function HeldItems.Set(player, itemId)
	change(player, "own", itemId)
end

function HeldItems.Override(player, itemId)
	change(player, "instead", itemId)
end

local function watchPlayer(player)
	player.CharacterRemoving:Connect(function()
		hands[player] = nil
	end)
end

function HeldItems.Start()
	Players.PlayerAdded:Connect(watchPlayer)
	for _, player in ipairs(Players:GetPlayers()) do
		watchPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		hands[player] = nil
	end)
end

return HeldItems
