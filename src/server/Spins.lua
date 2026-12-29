local Guard = require(script.Parent.Guard)
--[[
	Spins (ModuleScript, server only)

	What happens when a player spends a spin (see SpinCatalog). Through the RemoteEvent Spin:
		from the client:  kind (the id of one)
		to the client:    kind, the number of the prize; or nil if they could not
	The spin is taken from what they carry or, if they carry none, from their stash.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local SkillCatalog = require(Shared:WaitForChild("SkillCatalog"))
local SpinCatalog = require(Shared:WaitForChild("SpinCatalog"))
local Boosts = require(script.Parent.Boosts)
local PlayerInventory = require(script.Parent.PlayerInventory)
local Skills = require(script.Parent.Skills)

local Spins = {}

local random = Random.new()

-- Whether a spin of each kind would do something for the player now, and what it does.
local KINDS = {
	Branch = {
		canSpin = function(player)
			local state = SkillCatalog.StateOf(player)
			local class = state.class and SkillCatalog.ClassOf(state.class)
			return class ~= nil and (SkillCatalog.LevelOf(state, class)) < SkillCatalog.MAX_LEVEL
		end,
		give = function(player, prize)
			Skills.AddBranchXp(player, prize.xp)
		end,
	},
	Booster = {
		canSpin = function()
			return true
		end,
		give = Boosts.Add,
	},
}

local function spin(player, id)
	local kind, rules = SpinCatalog.BY_ID[id], KINDS[id]
	if not kind or not rules or not rules.canSpin(player) or not PlayerInventory.TakeOne(player, kind.item) then
		return nil
	end
	local index = SpinCatalog.Roll(random, kind)
	rules.give(player, kind.prizes[index])
	return index
end

function Spins.Start()
	local remote = ReplicatedStorage:WaitForChild("Spin")
	Guard.Connect(remote, function(player, id)
		if type(id) == "string" then
			remote:FireClient(player, id, spin(player, id))
		end
	end)
end

return Spins
