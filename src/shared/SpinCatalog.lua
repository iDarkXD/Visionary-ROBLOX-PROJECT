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
		Booster  boost (a name of BOOSTS), share (more of it, as a share) and minutes, or isPermanent
		         (see Boosts, on the server); note, what it does in short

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
		id = "Booster",
		name = "Booster Spins",
		icon = "🚀",
		color = Color3.fromRGB(120, 230, 140),
		description = "More XP, Virions and branch XP, for a while or for good.",
		item = "BoosterSpin",
		prizes = {
			{ name = "XP Rush", icon = "📈", rarity = "Common", chance = 45, boost = "Xp", share = 0.5, minutes = 15, note = "+50% XP, 15 min" },
			{ name = "Virion Rush", icon = "💰", rarity = "Uncommon", chance = 30, boost = "Virions", share = 0.5, minutes = 15, note = "+50% Virions, 15 min" },
			{ name = "Branch Rush", icon = "🌌", rarity = "Rare", chance = 15, boost = "BranchXp", share = 1, minutes = 20, note = "+100% branch XP, 20 min" },
			{ name = "Veteran", icon = "🎖️", rarity = "Epic", chance = 8, boost = "Xp", share = 0.03, isPermanent = true, note = "+3% XP for good" },
			{ name = "Fortune", icon = "🍀", rarity = "Legendary", chance = 2, boost = "Virions", share = 0.05, isPermanent = true, note = "+5% Virions for good" },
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

-- What boosters make more of, with their names, and the most that the permanent ones add up to.
SpinCatalog.BOOSTS = {
	Xp = { name = "XP", mostPermanent = 0.3 },
	Virions = { name = "Virions", mostPermanent = 0.3 },
	BranchXp = { name = "Branch XP", mostPermanent = 0 },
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
