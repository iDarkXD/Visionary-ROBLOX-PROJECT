--[[
	ZombieKinds (ModuleScript, server only)

	The kinds of zombies there are (see Zombies). Distances are in studs, speeds in studs per
	second, and times in seconds.

		health, damage     the damage, of each blow
		armor              share of the damage that it does not take, except in the head
		scale              how big it is
		clothes, skins     a name of WornModels, and the colours it can be
		range, reach       from where it attacks, and up to where it hits
		slams              it hits everybody within reach, and not only the one it is after
		push               how far it throws whoever it hits: speed
		stop               it does not get nearer than this
		windUp, cooldown   from starting to strike to hitting, and from one attack to the next
		walk, chase, nightChase   speeds
		sight, nightSight  from where it sees the players
		lose, loseAfter    when it gives up: farther than that, or without seeing them for that long
		charge             every so often, it runs at whoever it is after: { from, to (distances), windUp,
		                   seconds, speed, rest }
		forget             it disappears with no player nearer than this
		radius, height     to find its way
		bagScale           how big the bag it leaves is (what there is inside, in LootTable)
		bounty             Virions for each one who has hurt it, once it is dead
		bleed, infect      chance that a blow opens a wound, and that it infects (see Survival)
		blinds             seconds that a blow leaves them blind

	TODO: decision pending. All these numbers are a first proposal for the team to balance.
]]

local rgb = Color3.fromRGB

local kinds = {
	Zombie = {
		bite = true,
		health = 100,
		damage = 12,
		armor = 0,
		scale = 1,
		clothes = "Zombie",
		skins = { rgb(112, 128, 92), rgb(126, 132, 108), rgb(98, 116, 96) },
		range = 5,
		reach = 7,
		stop = 3,
		windUp = 0.45,
		cooldown = 1.5,
		walk = 6,
		chase = 13,
		nightChase = 16.5,
		sight = 45,
		nightSight = 60,
		lose = 95,
		loseAfter = 8,
		forget = 170,
		radius = 1.6,
		height = 5,
		bagScale = 1,
		bleed = 0.3,
		infect = 0.35,
	},

	-- The boss of the night: slow, until it charges.
	Juggernaut = {
		health = 1500,
		damage = 45,
		armor = 0.55,
		scale = 1.65,
		clothes = "Juggernaut",
		skins = { rgb(78, 88, 70) },
		range = 8,
		reach = 12,
		slams = true,
		push = 46,
		stop = 5,
		windUp = 0.9,
		cooldown = 2.6,
		walk = 7,
		chase = 11.5,
		nightChase = 11.5,
		charge = { from = 18, to = 70, windUp = 1.1, seconds = 2.6, speed = 31, rest = 9 },
		sight = 130,
		nightSight = 130,
		lose = 220,
		loseAfter = 30,
		forget = 320,
		radius = 3,
		height = 9,
		bagScale = 1.8,
		bounty = 150,
		bleed = 0.8,
		infect = 0.2,
		blinds = 4,
	},
}

-- Variants inherit the normal rig and drop table until their dedicated outfits arrive.
local function variant(name, color, fields)
	local kind = table.clone(kinds.Zombie)
	kind.skins = { color }
	kind.variant = name
	for k, v in pairs(fields) do kind[k] = v end
	kinds[name] = kind
end

variant("Runner", rgb(152, 122, 97), {
	health = 78, damage = 9, walk = 9, chase = 16, nightChase = 18, cooldown = 1.2,
	charge = { from = 13, to = 52, windUp = 0.4, seconds = 1.45, speed = 27, rest = 5 },
})
variant("Spitter", rgb(133, 161, 70), {
	health = 90, damage = 8, bite = false, infect = 0.12, scale = 0.95,
	chase = 11, nightChase = 13, sight = 68, nightSight = 82,
})
variant("Exploder", rgb(164, 87, 53), {
	health = 108, bite = false, scale = 1.12, chase = 12, nightChase = 14, stop = 2,
})
variant("Screamer", rgb(163, 153, 171), {
	health = 82, damage = 7, sight = 74, nightSight = 88, lose = 115,
})
variant("HalfTurned", rgb(179, 146, 123), {
	health = 93, damage = 10, walk = 5, chase = 12, nightChase = 14, windUp = 0.3, cooldown = 1.1,
})
-- Manual OPS encounter only, outside the population rolls.
variant("Mutant", rgb(99, 137, 108), {
	health = 235, damage = 22, scale = 1.24, chase = 13, nightChase = 16,
	charge = { from = 12, to = 42, windUp = 0.9, seconds = 1.1, speed = 26, rest = 7 },
})
kinds.Juggernaut.rage = { threshold = 0.4, damage = 55, push = 62, cooldown = 1.9,
	chase = 15, nightChase = 15, range = 10, reach = 15,
	charge = { from = 14, to = 84, windUp = 0.85, seconds = 2.8, speed = 38, rest = 5 } }

return kinds
