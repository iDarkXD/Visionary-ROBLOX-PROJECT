--[[
	Currencies (ModuleScript, shared)

	What players pay with. How much they have of each one is an attribute of the player, with the
	name of its id (see PlayerInventory.AddMoney). They keep it even if they die.

		Currencies.LIST           -- Each one has: id, name, letter (on its coin), color.
		Currencies.BY_ID
		Currencies.Write(amount)  -> "1,234"
		Currencies.Name(amount, id) -> "1,234 Virions"
]]

local Currencies = {}

-- TODO: decision pending (how the last two are earned, and what they are for).
Currencies.LIST = {
	{ id = "Virions", name = "Virions", letter = "V", color = Color3.fromRGB(142, 224, 78) },
	{ id = "HonorCoins", name = "Honor Coins", letter = "H", color = Color3.fromRGB(240, 196, 84) },
	{ id = "DeathTokens", name = "Death Tokens", letter = "D", color = Color3.fromRGB(232, 84, 78) },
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
