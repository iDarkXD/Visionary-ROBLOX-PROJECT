--[[
	SkillCatalog (ModuleScript, shared)

	The classes of the players, and the skills of each one. Everybody starts as a COMMONER; the first
	skill they learn is of a class, and they can only learn the ones of that class, unless they leave it,
	which has a price. Skills, on the server, teaches them; SkillTree, on the client, shows them, a branch
	for each class; and Perks tells the rest of the game what they are worth.

		SkillCatalog.COMMONER
		SkillCatalog.CLASSES    -- A list, clockwise from the one at the top, of { name, role, color,
			-- emblem (its shape: how many sides, 0 for a circle, and how many degrees it is turned),
			-- skills }. Skills are lists of { place, name, icon, description, level (the least to learn
			-- it), cost (in points), needs (a list of the ones that have to be learnt before), perk and
			-- value (see Perks) }.
		SkillCatalog.LEAVE_PRICE -- What it takes to leave a class, for another one: { currency, amount }.
			-- The first one is free.
		SkillCatalog.ClassOf(name) -> class, or nil
		SkillCatalog.SkillAt(class, place) -> skill, or nil

		SkillCatalog.StateOf(player)  -> { class (its name, or nil), learned ({ [place] = true }),
			-- branchXp ({ [class] = number }) }
		SkillCatalog.LevelOf(state, class)   -> level of their branch, XP since it began, XP it takes to pass it
		SkillCatalog.ReadXp(xp)              -> the same
		SkillCatalog.PointsLeft(state, class) -> number
		SkillCatalog.Problem(state, class, skill) -> why they cannot learn it now, or nil if they can

	Each class has a level of its own, the one of its branch, that has nothing to do with the level of the
	player: it goes up with the Branch Spins (see SpinCatalog), and it is kept even if they leave the class.
	Each level gives a point to learn skills of that class.

	Their state is in attributes of the player: "Class", "Skills" and, for each class, BRANCH_XP and its name
	(see Skills).

	All the classes have the same shape. First of all, the Sign of the class (its emblem, which does
	nothing by itself: learning it, for free, is what makes them of that class). After it, from the
	middle outwards:

		Left -> LeftOuter1 -> LeftOuter2      Core1 -> Core2      Right -> RightOuter1 -> RightOuter2
		     -> LeftInner1 -> LeftInner2                                -> RightInner1 -> RightInner2

	And all of them lead to the last one, Crown, which needs all the others. The Sign has no `perk`.

	TODO: decision pending. The numbers are a first proposal for the team to balance.
]]

local SkillCatalog = {}

SkillCatalog.COMMONER = "Commoner"
SkillCatalog.BRANCH_XP = "BranchXp"
SkillCatalog.MAX_LEVEL = 15 -- Of a branch.
SkillCatalog.LEAVE_PRICE = { currency = "HonorCoins", amount = 10 }

local XP_PER_LEVEL = 100

-- Each place, the skill of the class that goes there (the same one twice means that it gets better),
-- the least level (of the branch) and the points it takes, and the place that comes before.
SkillCatalog.SIGN = "Sign" -- Its place.
local PLACES = {
	{ place = "Left", skill = "Left", level = 1, cost = 1, after = SkillCatalog.SIGN },
	{ place = "Right", skill = "Right", level = 1, cost = 1, after = SkillCatalog.SIGN },
	{ place = "Core1", skill = "Core", level = 1, cost = 1, after = SkillCatalog.SIGN },
	{ place = "LeftOuter1", skill = "LeftOuter", level = 4, cost = 1, after = "Left" },
	{ place = "LeftInner1", skill = "LeftInner", level = 4, cost = 1, after = "Left" },
	{ place = "RightInner1", skill = "RightInner", level = 4, cost = 1, after = "Right" },
	{ place = "RightOuter1", skill = "RightOuter", level = 4, cost = 1, after = "Right" },
	{ place = "LeftOuter2", skill = "LeftOuter", level = 7, cost = 1, after = "LeftOuter1" },
	{ place = "LeftInner2", skill = "LeftInner", level = 7, cost = 1, after = "LeftInner1" },
	{ place = "RightInner2", skill = "RightInner", level = 7, cost = 1, after = "RightInner1" },
	{ place = "RightOuter2", skill = "RightOuter", level = 7, cost = 1, after = "RightOuter1" },
	{ place = "Core2", skill = "Core", level = 9, cost = 1, after = "Core1" },
	{ place = "Crown", skill = "Crown", level = 15, cost = 3, isLast = true },
}
local SECOND = " II"

-- skills: { [a skill of PLACES] = { name, icon, description, value } }. The value is what Perks gives, and
-- it is written where the description says %d. Of the ones that get better there are two, and there may
-- be two descriptions too.
local function newClass(name, role, color, emblemSides, emblemTurn, skills)
	local sign = {
		place = SkillCatalog.SIGN,
		isSign = true,
		name = "Sign of the " .. name,
		icon = "✦",
		description = ("Take the sign of the %ss, and their skills can be learnt."):format(name),
		level = 1,
		cost = 0,
		needs = {},
	}
	local list, byPlace = { sign }, { [sign.place] = sign }
	for _, info in ipairs(PLACES) do
		local skill = skills[info.skill]
		local tier = info.place:sub(-1) == "2" and 2 or 1
		local function ofTier(value)
			return type(value) == "table" and value[tier] or value
		end
		local value = ofTier(skill[4])
		local entry = {
			place = info.place,
			perk = skill[1],
			value = value,
			name = skill[1] .. (tier == 2 and SECOND or ""),
			icon = skill[2],
			description = ofTier(skill[3]):format(value),
			level = info.level,
			cost = info.cost,
			needs = info.isLast and table.clone(list) or { byPlace[info.after] },
		}
		byPlace[info.place] = entry
		table.insert(list, entry)
	end
	return {
		name = name,
		role = role,
		color = color,
		emblem = { sides = emblemSides, turn = emblemTurn },
		skills = list,
		byPlace = byPlace,
	}
end

SkillCatalog.CLASSES = {
	newClass("Survivalist", "Endurance. Lasts longer than anybody, with less.", Color3.fromRGB(64, 224, 208), 4, 0, {
		Left = { "Tough", "❤️", "You have %d%% more health.", 25 },
		Right = { "Endurance", "⚡", "You have %d%% more stamina.", 30 },
		Core = { "Thick Skin", "🛡️", "Zombies hurt you %d%% less.", { 12, 25 } },
		LeftOuter = { "Strong Back", "🎒", "You can carry %d%% more weight.", { 20, 40 } },
		LeftInner = { "Iron Gut", "🥫", "Food and drinks also give you back %d health.", { 10, 20 } },
		RightInner = { "Second Wind", "💨", "Your stamina comes back %d%% faster.", { 30, 60 } },
		RightOuter = { "Pack Mule", "🥾", "Carrying too much slows you down %d%% less.", { 35, 70 } },
		Crown = { "Last Breath", "🕊️", "Every %d minutes, you can survive a blow that would kill you.", 3 },
	}),
	newClass("Stalker", "Stealth. The night hides you, not them.", Color3.fromRGB(150, 104, 255), 4, 0, {
		Left = { "Night Eyes", "👁️", "You see much better in the dark.", 1 },
		Right = { "Quiet", "🤫", "Zombies have to be %d%% nearer to notice you.", 25 },
		Core = { "Ambush", "🌙", "You hurt zombies that are not after you %d%% more.", { 50, 100 } },
		LeftOuter = { "Long Beam", "🔦", "Your flashlight reaches %d%% farther.", { 40, 80 } },
		LeftInner = { "Shadow", "👤", "While you crouch, they have to be another %d%% nearer.", { 30, 60 } },
		RightInner = { "Blind Side", "🙈", "From behind them, zombies have to be %d%% nearer to notice you.", { 40, 80 } },
		RightOuter = { "Lost Trail", "🍂", "Zombies that chase you give up %d%% sooner.", { 30, 60 } },
		Crown = { "Nightmare", "🦇", "At night, zombies do not notice you until you attack.", 1 },
	}),
	newClass("Scavenger", "Supplies. Finds what others walk past.", Color3.fromRGB(242, 196, 84), 0, 0, {
		Left = { "Crowbar", "🔧", "You open crates and bags %d%% faster.", 35 },
		Right = { "Haggler", "💰", "The trader pays you %d%% more for your loot.", 20 },
		Core = { "Lucky", "🍀", "The gear in your crates has a %d%% chance of being of a better rarity.", { 15, 30 } },
		LeftOuter = { "Thorough", "📦", { "There is %d more thing in the crates you open.", "There are %d more things in the crates you open." }, { 1, 2 } },
		LeftInner = { "Big Pockets", "👖", "Your clothes and backpack hold %d%% more weight.", { 25, 50 } },
		RightInner = { "Bargain", "🏷️", "The store sells you things %d%% cheaper.", { 10, 20 } },
		RightOuter = { "Looter", "💼", "Zombies that you hurt leave a bag %d%% more often.", { 25, 50 } },
		Crown = { "Jackpot", "🎰", "%d%% of the crates you open have a second prize.", 25 },
	}),
	newClass("Medic", "Healing. Keeps everybody on their feet.", Color3.fromRGB(96, 214, 108), 4, 45, {
		Left = { "Calm Hands", "💊", "You heal yourself %d%% faster.", 30 },
		Right = { "First Aid", "🩹", "What you heal with gives you back %d%% more health.", 40 },
		Core = { "Regrowth", "💚", "Out of danger, you get back %d more health each second.", { 1, 2 } },
		LeftOuter = { "Adrenaline", "🧪", "Healing yourself gives you back %d%% of your stamina.", { 35, 70 } },
		LeftInner = { "On the Go", "🏃", "You move %d%% faster while you heal yourself.", { 20, 40 } },
		RightInner = { "Field Medic", "🤝", "When you heal yourself, players near you get %d%% of it.", { 40, 80 } },
		RightOuter = { "Med Bag", "🧰", "%d%% more medicine fits in each slot.", { 50, 100 } },
		Crown = { "Miracle", "✨", "%d%% of the times, what you heal with is not used up.", 35 },
	}),
	newClass("Butcher", "Close combat. Does not need a single bullet.", Color3.fromRGB(255, 150, 72), 8, 22.5, {
		Left = { "Sharp Edge", "🔪", "Your blades hurt %d%% more.", 30 },
		Right = { "Quick Hands", "👐", "You strike %d%% faster.", 20 },
		Core = { "Bloodthirst", "🩸", "You get back %d health when you kill with a blade.", { 6, 12 } },
		LeftOuter = { "Long Arm", "📏", "Your blades reach %d%% farther.", { 15, 30 } },
		LeftInner = { "Backstab", "🗡️", "Your blades hurt %d%% more from behind.", { 50, 100 } },
		RightInner = { "Cleave", "🪓", { "Each blow can hit %d more zombie.", "Each blow can hit %d more zombies." }, { 1, 2 } },
		RightOuter = { "Shove", "👊", { "Your blows push zombies back.", "Your blows push zombies much farther back." }, { 16, 28 } },
		Crown = { "Berserker", "🔥", "The less health you have, the more your blades hurt: up to %d%%.", 100 },
	}),
	newClass("Soldier", "Firearms. Makes every bullet count.", Color3.fromRGB(255, 88, 88), 3, 0, {
		Left = { "Steady", "🎯", "Your weapons kick %d%% less.", 40 },
		Right = { "Reloader", "🔄", "You reload %d%% faster.", 30 },
		Core = { "Firepower", "💥", "Your guns hurt %d%% more.", { 10, 20 } },
		LeftOuter = { "Sharp Eye", "🔭", "Your shots spread %d%% less while you aim.", { 35, 70 } },
		LeftInner = { "Piercing", "🏹", { "Your bullets go through %d zombie.", "Your bullets go through %d zombies." }, { 1, 2 } },
		RightInner = { "Big Mag", "🔋", "Your magazines hold %d%% more shots.", { 20, 40 } },
		RightOuter = { "Thrifty", "💎", "%d%% of your shots take no ammo.", { 10, 20 } },
		Crown = { "Executioner", "💀", "Your headshots hurt %d%% more.", 60 },
	}),
	newClass("Hunter", "Big game. Goes after what the rest run from.", Color3.fromRGB(196, 96, 255), 5, 0, {
		Left = { "Tracker", "📡", "You see zombies through the walls, up to %d meters away.", 20 },
		Right = { "Giant Slayer", "🗿", "You hurt Juggernauts %d%% more.", 35 },
		Core = { "Instinct", "⭐", "You get %d%% more XP from each kill.", { 20, 40 } },
		LeftOuter = { "Bounty", "💵", "You get %d%% more Virions for each Juggernaut.", { 50, 100 } },
		LeftInner = { "Weak Spot", "🔍", "The armor of Juggernauts stops %d%% less of your damage.", { 30, 60 } },
		RightInner = { "Game Meat", "🍖", "%d%% of the zombies you hurt leave food.", { 8, 16 } },
		RightOuter = { "Trophy", "🏆", "%d%% of the gear that Juggernauts leave is of a better rarity.", { 50, 100 } },
		Crown = { "Apex", "👑", "Each kill in a row makes you hurt %d%% more, up to 5 times.", 10 },
	}),
	newClass("Scout", "Exploring. Gets there first, and gets out alive.", Color3.fromRGB(72, 190, 255), 6, 0, {
		Left = { "Fleet", "👟", "You run %d%% faster.", 12 },
		Right = { "Slider", "🛷", "You slide %d%% farther.", 40 },
		Core = { "Pathfinder", "🧭", "You see crates and bags through the walls, up to %d meters away.", { 15, 30 } },
		LeftOuter = { "High Jump", "🦘", "You jump %d%% higher.", { 25, 50 } },
		LeftInner = { "Light Feet", "🍃", "You move %d%% faster while you crouch.", { 30, 60 } },
		RightInner = { "Acrobat", "🤸", "Sliding and diving take %d%% less stamina.", { 35, 70 } },
		RightOuter = { "Quick Draw", "🤠", "Your weapons are ready %d%% sooner when you take them out.", { 40, 80 } },
		Crown = { "Phantom", "👻", "While you dive, nothing can hurt you.", 1 },
	}),
}

-- How each class gets XP for its branch, besides the spins (see ClassXp, on the server).
SkillCatalog.EARNS = {
	Survivalist = "Branch XP: eating, drinking, and every minute alive.",
	Stalker = "Branch XP: kills at night.",
	Scavenger = "Branch XP: crates opened and bags searched.",
	Medic = "Branch XP: the health you give back.",
	Butcher = "Branch XP: kills with blades.",
	Soldier = "Branch XP: kills with firearms, more with headshots.",
	Hunter = "Branch XP: Juggernauts, and a little for any kill.",
	Scout = "Branch XP: the ground you cover.",
}

function SkillCatalog.ClassOf(name)
	for _, class in ipairs(SkillCatalog.CLASSES) do
		if class.name == name then
			return class
		end
	end
	return nil
end

function SkillCatalog.SkillAt(class, place)
	return class.byPlace[place]
end

function SkillCatalog.StateOf(player)
	local learned = {}
	for place in (player:GetAttribute("Skills") or ""):gmatch("[^,]+") do
		learned[place] = true
	end
	local branchXp = {}
	for _, class in ipairs(SkillCatalog.CLASSES) do
		branchXp[class.name] = player:GetAttribute(SkillCatalog.BRANCH_XP .. class.name) or 0
	end
	return { class = player:GetAttribute("Class"), learned = learned, branchXp = branchXp }
end

function SkillCatalog.ReadXp(xp)
	local level = xp // XP_PER_LEVEL + 1
	if level >= SkillCatalog.MAX_LEVEL then
		return SkillCatalog.MAX_LEVEL, XP_PER_LEVEL, XP_PER_LEVEL
	end
	return level, xp % XP_PER_LEVEL, XP_PER_LEVEL
end

function SkillCatalog.LevelOf(state, class)
	return SkillCatalog.ReadXp(state.branchXp[class.name] or 0)
end

function SkillCatalog.PointsLeft(state, class)
	local points = (SkillCatalog.LevelOf(state, class))
	if state.class == class.name then
		for place in pairs(state.learned) do
			points -= SkillCatalog.SkillAt(class, place).cost
		end
	end
	return points
end

function SkillCatalog.Problem(state, class, skill)
	if state.class and state.class ~= class.name then
		return "You are a " .. state.class
	elseif state.learned[skill.place] then
		return "Learned"
	end
	local count, missing = 0, nil
	for _, needed in ipairs(skill.needs) do
		if state.learned[needed.place] then
			count += 1
		else
			missing = missing or needed
		end
	end
	if missing and #skill.needs == 1 then
		return "Learn " .. missing.name .. " first"
	elseif missing then
		return ("Learn all the rest first  %d/%d"):format(count, #skill.needs)
	elseif (SkillCatalog.LevelOf(state, class)) < skill.level then
		return "Requires branch level " .. skill.level
	elseif SkillCatalog.PointsLeft(state, class) < skill.cost then
		return "Not enough points"
	end
	return nil
end

return SkillCatalog
