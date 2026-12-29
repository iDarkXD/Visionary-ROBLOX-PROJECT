--[[
	Perks (ModuleScript, shared)

	What the skills that the players have learnt do for them (see SkillCatalog). Each part of the game
	that a skill changes asks here, by its name:

		Perks.Of(player, "Tough")      -> what it is worth: the number in its description. 0 if they do
		                                  not have it. `player` can be nil.
		Perks.Share(player, "Tough")   -> the same, over 100: for what is a percentage.
		Perks.Has(player, "Phantom")   -> boolean
		Perks.Roll(player, "Miracle")  -> whether it happens this time, if it is a chance.
		Perks.RollAt(player, "Thrifty", luck, count)  -> the same, but always the same for them.
		Perks.Best(players, "Looter")  -> the most that it is worth among them, over 100.

	And some of what changes in more than one place (with the traits too: see TraitCatalog):

		Perks.Magazine(player, attack)       -> the shots that a weapon (see ItemCatalog) holds
		Perks.ReloadSeconds(player, attack, isEmpty)  -- isEmpty: it had no shots left (see Magazines)
		Perks.OpenSeconds(player, seconds)   -> what takes them to open a crate
]]

local SkillCatalog = require(script.Parent:WaitForChild("SkillCatalog"))
local TraitCatalog = require(script.Parent:WaitForChild("TraitCatalog"))

local Perks = {}

local NONE = {}

local exists = {}
for _, class in ipairs(SkillCatalog.CLASSES) do
	for _, skill in ipairs(class.skills) do
		if not skill.perk then
			continue -- The Sign.
		end
		assert(exists[skill.perk] == nil or exists[skill.perk] == class, "Perks: two classes have a " .. skill.perk)
		exists[skill.perk] = class
	end
end

-- [player] = { class, skills (their attributes, when it was worked out), values ({ [perk] = number }) }
local known = setmetatable({}, { __mode = "k" })

local function valuesOf(player)
	local class, skills = player:GetAttribute("Class"), player:GetAttribute("Skills")
	if not class then
		return NONE
	end
	local data = known[player]
	if not data or data.class ~= class or data.skills ~= skills then
		data = { class = class, skills = skills, values = {} }
		known[player] = data
		local info, learned = SkillCatalog.ClassOf(class), SkillCatalog.StateOf(player).learned
		-- In order: the second one of a skill takes the place of the first one.
		for _, skill in ipairs(info and info.skills or {}) do
			if learned[skill.place] and skill.perk then
				data.values[skill.perk] = skill.value
			end
		end
	end
	return data.values
end

function Perks.Of(player, perk)
	assert(exists[perk], perk)
	return player and valuesOf(player)[perk] or 0
end

function Perks.Share(player, perk)
	return Perks.Of(player, perk) / 100
end

function Perks.Has(player, perk)
	return Perks.Of(player, perk) > 0
end

function Perks.Roll(player, perk)
	return math.random() < Perks.Share(player, perk)
end

-- The same as Roll, but the same `luck` and `count` always give the same answer, so that the
-- server and the client can agree on it (as for which shots of a magazine take no ammo).
function Perks.RollAt(player, perk, luck, count)
	return Random.new(luck * 4096 + count):NextNumber() < Perks.Share(player, perk)
end

function Perks.Best(players, perk)
	local best = 0
	for _, player in ipairs(players) do
		best = math.max(best, Perks.Share(player, perk))
	end
	return best
end

function Perks.Magazine(player, attack)
	return math.round(attack.magazine * (1 + Perks.Share(player, "Big Mag")))
end

function Perks.ReloadSeconds(player, attack, isEmpty)
	local seconds = attack.reload * (isEmpty and not attack.oneByOne and attack.emptyReload or 1)
	return seconds / (1 + Perks.Share(player, "Reloader") + TraitCatalog.Share(player, "Dexterity"))
end

function Perks.OpenSeconds(player, seconds)
	return seconds * (1 - Perks.Share(player, "Crowbar"))
end

return Perks
