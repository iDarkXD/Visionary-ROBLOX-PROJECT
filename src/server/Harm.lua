--[[
	Harm (ModuleScript, server only)

	What hurts the players, given their skills and traits (see Perks and TraitCatalog).

		Harm.Hurt(character, damage) -> whether it did
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Perks = require(Shared:WaitForChild("Perks"))
local TraitCatalog = require(Shared:WaitForChild("TraitCatalog"))
local PlayerInventory = require(script.Parent.PlayerInventory)

local Harm = {}

-- The client says when it dives: more often than that, or for longer, it cannot be.
local DIVE_SECONDS, DIVE_EVERY = 1.3, 1.8
local SPARED_HEALTH, SPARED_SECONDS = 0.1, 1.5 -- After surviving a blow: the share that is left, and how long it lasts.

local dives = {} -- [player] = when the last one was
local spared = {} -- [player] = when they last survived a blow

local function isDiving(player)
	return player.Character:GetAttribute("Stance") == "Dive" and os.clock() - (dives[player] or 0) < DIVE_SECONDS
end

function Harm.Hurt(character, damage)
	local player, humanoid = Players:GetPlayerFromCharacter(character), character:FindFirstChildOfClass("Humanoid")
	if not player then
		humanoid:TakeDamage(damage)
		return true
	end
	local now = os.clock()
	local sinceSpared = now - (spared[player] or -math.huge)
	if sinceSpared < SPARED_SECONDS or Perks.Has(player, "Phantom") and isDiving(player) then
		return false
	end
	damage *= (1 - Perks.Share(player, "Thick Skin")) * (1 - TraitCatalog.Share(player, "Resistance"))
	local minutes = Perks.Of(player, "Last Breath")
	if damage >= humanoid.Health and minutes > 0 and sinceSpared > minutes * 60 then
		spared[player] = now
		humanoid.Health = humanoid.MaxHealth * SPARED_HEALTH
		PlayerInventory.Notify(player, "Last Breath!", true)
		return true
	end
	humanoid:TakeDamage(damage)
	return true
end

local function watchPlayer(player)
	local function watchCharacter(character)
		character:GetAttributeChangedSignal("Stance"):Connect(function()
			local now = os.clock()
			if character:GetAttribute("Stance") == "Dive" and now - (dives[player] or 0) > DIVE_EVERY then
				dives[player] = now
			end
		end)
	end
	player.CharacterAdded:Connect(watchCharacter)
	if player.Character then
		watchCharacter(player.Character)
	end
end

function Harm.Start()
	Players.PlayerAdded:Connect(watchPlayer)
	for _, player in ipairs(Players:GetPlayers()) do
		watchPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		dives[player], spared[player] = nil, nil
	end)
end

return Harm
