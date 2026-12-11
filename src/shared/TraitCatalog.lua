--[[
	TraitCatalog (ModuleScript, shared)

	The traits of the players' characters, that they make better with the points they get with each level
	(see LevelCatalog). Traits, on the server, keeps them; TraitList, on the client, shows them.

		TraitCatalog.LIST       -- A list of { id (and its name), icon, color, what (it changes), each (by how
			-- much, in percentage, with each point), isLess (it is something that goes down) }.
		TraitCatalog.MOST       -- The most points in each one: not all of them can be at their best.
		TraitCatalog.RESET_PRICE -- What it takes to get all the points back: { currency, amount }.
		TraitCatalog.LevelOf(player, id)  -> the points that they have put in it
		TraitCatalog.Share(player, id)    -> what that changes: 0.1 for 10%. `player` can be nil.
		TraitCatalog.Write(trait, level)  -> "+10%"
		TraitCatalog.PointsLeft(player)   -> number

	They are in attributes of the player: ATTRIBUTE and the id.

	TODO: decision pending. The numbers are a first proposal for the team to balance.
]]

local LevelCatalog = require(script.Parent:WaitForChild("LevelCatalog"))

local TraitCatalog = {}

TraitCatalog.ATTRIBUTE = "Trait"
TraitCatalog.MOST = 50
TraitCatalog.RESET_PRICE = { currency = "DeathTokens", amount = 5 }
TraitCatalog.LIST = {
	{ id = "Strength", icon = "💪", color = Color3.fromRGB(255, 150, 72), what = "Blade damage", each = 1 },
	{ id = "Resistance", icon = "🛡️", color = Color3.fromRGB(150, 170, 200), what = "Damage taken", each = 0.6, isLess = true },
	{ id = "Health", icon = "❤️", color = Color3.fromRGB(255, 88, 88), what = "Total health", each = 1 },
	{ id = "Stamina", icon = "⚡", color = Color3.fromRGB(242, 196, 84), what = "Total stamina", each = 1 },
	{ id = "Speed", icon = "👟", color = Color3.fromRGB(72, 190, 255), what = "Run speed", each = 0.4 },
	{ id = "Agility", icon = "🤸", color = Color3.fromRGB(96, 214, 108), what = "Jump and slide", each = 0.8 },
	{ id = "Dexterity", icon = "🖐️", color = Color3.fromRGB(196, 96, 255), what = "Reload speed", each = 0.8 },
	{ id = "Capacity", icon = "🎒", color = Color3.fromRGB(64, 224, 208), what = "Carry weight", each = 1 },
}

TraitCatalog.BY_ID = {}
for _, trait in ipairs(TraitCatalog.LIST) do
	TraitCatalog.BY_ID[trait.id] = trait
end

function TraitCatalog.LevelOf(player, id)
	assert(TraitCatalog.BY_ID[id], id)
	return player and player:GetAttribute(TraitCatalog.ATTRIBUTE .. id) or 0
end

function TraitCatalog.Share(player, id)
	return TraitCatalog.LevelOf(player, id) * TraitCatalog.BY_ID[id].each / 100
end

function TraitCatalog.Write(trait, level)
	return ("%s%g%%"):format(trait.isLess and "−" or "+", math.round(level * trait.each * 10) / 10)
end

function TraitCatalog.PointsLeft(player)
	local points = LevelCatalog.TraitPoints((LevelCatalog.Read(player:GetAttribute("Xp") or 0)))
	for _, trait in ipairs(TraitCatalog.LIST) do
		points -= TraitCatalog.LevelOf(player, trait.id)
	end
	return points
end

return TraitCatalog
