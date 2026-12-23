--[[
	Harm (ModuleScript, server only)

	What hurts the players, given their skills and traits (see Perks and TraitCatalog) and the
	armor they wear: each point of it stops a little less than the one before (see ARMOR).

		Harm.Hurt(character, damage, direction, kind) -> whether it did
			-- direction, kind: where it pushes them, and what it is (see HitMarks)
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Perks = require(Shared:WaitForChild("Perks"))
local TraitCatalog = require(Shared:WaitForChild("TraitCatalog"))
local WeaponBuild = require(Shared:WaitForChild("WeaponBuild"))
local HitMarks = require(script.Parent.HitMarks)
local PlayerInventory = require(script.Parent.PlayerInventory)

local Harm = {}

-- The client says when it dives: more often than that, or for longer, it cannot be.
local DIVE_SECONDS, DIVE_EVERY = 1.3, 1.8
local SPARED_HEALTH, SPARED_SECONDS = 0.1, 1.5 -- After surviving a blow: the share that is left, and how long it lasts.
-- With this many points of armor, half of the damage is stopped. TODO: decision pending.
local ARMOR = 100

local dives = {} -- [player] = when the last one was
local spared = {} -- [player] = when they last survived a blow

-- The share of the damage that what they wear stops.
local function armorShare(player)
	local points = 0
	for _, entry in ipairs(PlayerInventory.GetEquipment(player) or {}) do
		if entry then
			points += WeaponBuild.GetArmor(entry)
		end
	end
	return points / (points + ARMOR)
end

local function isDiving(player)
	return player.Character:GetAttribute("Stance") == "Dive" and os.clock() - (dives[player] or 0) < DIVE_SECONDS
end

function Harm.Hurt(character, damage, direction, kind)
	local player, humanoid = Players:GetPlayerFromCharacter(character), character:FindFirstChildOfClass("Humanoid")
	if not player then
		HitMarks.Mark(character, direction, kind, damage)
		humanoid:TakeDamage(damage)
		return true
	end
	local now = os.clock()
	local sinceSpared = now - (spared[player] or -math.huge)
	if sinceSpared < SPARED_SECONDS or Perks.Has(player, "Phantom") and isDiving(player) then
		return false
	end
	damage *= (1 - Perks.Share(player, "Thick Skin")) * (1 - TraitCatalog.Share(player, "Resistance")) * (1 - armorShare(player))
	HitMarks.Mark(character, direction, kind, damage)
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
