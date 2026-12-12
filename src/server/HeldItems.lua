--[[
	HeldItems (ModuleScript, server only)

	What everybody sees in the hands of each player (see HeldItem). It lasts as long as their
	character.

		HeldItems.Set(player, itemId, build?)  -- What they have in the hand; nil for nothing. build:
		                                       -- what the weapon has on it (see WeaponBuild).
		HeldItems.Override(player, itemId)     -- Something in its place for a while; nil to go back.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local HeldItem = require(Shared:WaitForChild("HeldItem"))
local WeaponBuild = require(Shared:WaitForChild("WeaponBuild"))

local HeldItems = {}

local hands = {} -- [player] = { own, instead (item ids), build (of the own one) }

local function refresh(player)
	local character = player.Character
	if not character then
		return
	end
	local hand = hands[player]
	local itemId = hand and (hand.instead or hand.own)
	local build = hand and not hand.instead and hand.build or nil
	local look = WeaponBuild.LookKey({ id = itemId or "", build = build })
	local current = HeldItem.Of(character)
	if current and current:GetAttribute("ItemId") == itemId and current:GetAttribute("Look") == look then
		return
	elseif current then
		current:Destroy()
	end
	local model = itemId and HeldItem.New(itemId, build)
	if model then
		HeldItem.Attach(model, character)
	end
end

local function change(player, field, itemId, build)
	hands[player] = hands[player] or {}
	local hand = hands[player]
	if hand[field] ~= itemId or field == "own" and hand.build ~= build then
		hand[field] = itemId
		if field == "own" then
			hand.build = build
		end
		refresh(player)
	end
end

function HeldItems.Set(player, itemId, build)
	change(player, "own", itemId, build)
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
