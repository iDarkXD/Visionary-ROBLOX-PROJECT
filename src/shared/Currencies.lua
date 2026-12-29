--[[
	Currencies (ModuleScript, shared)

	What players pay with. How much they have of each one is an attribute of the player, with the
	name of its id (see PlayerInventory.AddMoney). They keep it even if they die.

		Currencies.LIST           -- Each one has: id, name, letter (on its coin), color.
		Currencies.BY_ID
		Currencies.Write(amount)  -> "1,234"
		Currencies.Name(amount, id) -> "1,234 Virions"
]]

local Theme = require(script.Parent:WaitForChild("Theme"))

local Currencies = {}

-- Honor Coins are only for winning duels against other players (TODO: there are none yet; they go in the
-- coliseum), and they are never sold for Robux.
-- Death Tokens are for killing players outside the safe zone, at most two for each victim (TODO: they cannot
-- hurt each other yet), and they are spent on resetting the traits (see TraitCatalog).
Currencies.LIST = {
	{
		id = "Virions",
		name = "Virions",
		letter = "V",
		color = Theme.GREEN,
		icon = Theme.ASSETS.COIN_VIRION,
	},
	{
		id = "HonorCoins",
		name = "Honor Coins",
		letter = "H",
		color = Theme.HONOR_GOLD,
		icon = Theme.ASSETS.COIN_HONOR,
	},
	{
		id = "DeathTokens",
		name = "Death Tokens",
		letter = "D",
		color = Theme.RED,
		icon = Theme.ASSETS.COIN_DEATH,
	},
}

Currencies.BY_ID = {}
for _, currency in ipairs(Currencies.LIST) do
	Currencies.BY_ID[currency.id] = currency
end

function Currencies.Write(amount)
	local text, changed = tostring(math.floor(math.abs(amount))), 1
	while changed > 0 do
		text, changed = text:gsub("^(%d+)(%d%d%d)", "%1,%2")
	end
	return (amount < 0 and "-" or "") .. text
end

function Currencies.Name(amount, id)
	return Currencies.Write(amount) .. " " .. Currencies.BY_ID[id].name
end

return Currencies
