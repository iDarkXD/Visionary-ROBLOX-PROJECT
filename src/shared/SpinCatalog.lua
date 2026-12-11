--[[
	SpinCatalog (ModuleScript, shared)

	The spins: things that players find, and that they can exchange for a prize, by luck. There are several
	kinds. Spins, on the server, is what makes them; SpinPage, on the client, is their menu.

		SpinCatalog.KINDS            -- A list of { id, name, icon, color, description, item (of ItemCatalog,
			-- what they find), prizes }. The kinds with no prizes are still to be made.
		SpinCatalog.BY_ID
		SpinCatalog.Roll(random, kind) -> the number of one of its prizes

	The prizes go from worst to best, and they have a name, icon, rarity (of ItemCatalog) and chance (out of
	100; players have to see it). And those of each kind:
		Branch   xp, for the branch of the player's class (see SkillCatalog)

	TODO: decision pending. The prizes are a first proposal for the team to balance.
]]

local SpinCatalog = {}

SpinCatalog.KINDS = {
	{
		id = "Branch",
		name = "Branch Spins",
		icon = "🌌",
		color = Color3.fromRGB(104, 178, 255),
		description = "Raise the level of your branch, and learn all of its skills.",
		item = "BranchSpin",
		prizes = {
			{ name = "Spark", icon = "✨", rarity = "Common", chance = 60, xp = 20 },
			{ name = "Star", icon = "⭐", rarity = "Uncommon", chance = 25, xp = 40 },
			{ name = "Comet", icon = "☄️", rarity = "Rare", chance = 10, xp = 80 },
			{ name = "Planet", icon = "🪐", rarity = "Epic", chance = 4, xp = 150 },
			{ name = "Supernova", icon = "🌟", rarity = "Legendary", chance = 1, xp = 400 },
		},
	},
	{
		id = "Skin",
		name = "Skin Spins",
		icon = "🎨",
		color = Color3.fromRGB(255, 112, 190),
		description = "New looks for your weapons.",
	},
	{
		id = "Gear",
		name = "Gear Spins",
		icon = "🔩",
		color = Color3.fromRGB(255, 160, 72),
		description = "Better attributes for your weapons and gear.",
	},
}

SpinCatalog.BY_ID = {}
for _, kind in ipairs(SpinCatalog.KINDS) do
	SpinCatalog.BY_ID[kind.id] = kind
	local total = 0
	for _, prize in ipairs(kind.prizes or {}) do
		total += prize.chance
	end
	assert(not kind.prizes or total == 100, "SpinCatalog: the chances have to add up to 100: " .. kind.id)
end

function SpinCatalog.Roll(random, kind)
	local luck = random:NextNumber() * 100
	for index, prize in ipairs(kind.prizes) do
		luck -= prize.chance
		if luck < 0 then
			return index
		end
	end
	return 1
end

return SpinCatalog
