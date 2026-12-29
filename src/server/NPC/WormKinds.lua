--[[
	WormKinds (ModuleScript, server only)

	The Sandworm, the boss of the pyramid, and the three worms it calls (see Worms). The names are those of
	SandwormMotion.Bodies. Distances are in studs, speeds in studs per second, and times in seconds.

		health             of the boss, for one player; `perPlayer`, more for each other one who fights it
		armor              share of the damage that each zone of the body does not take (see Zone in WormBody)
		tip, reach         from the middle of its head to the tip of its jaws, and how near that has to pass to hurt
		blows              of each move: { damage, push, bleed, infect, blinds }, as in ZombieKinds
		speed              under the sand the boss, and over it the others
		rest               between one attack and the next
		margin             forgiven, from a piece to where a player says they hit it: what they see is late

	TODO: decision pending. All these numbers are a first proposal for the team to balance.
]]

return {
	Sandworm = {
		health = 12000,
		perPlayer = 7000,
		armor = { Armor = 0.85, Flesh = 0.45, Mouth = 0, Weak = 0 },
		sac = { share = 0.06, burst = 0.03 }, -- Of all its health: what each one takes, and what it loses as it bursts.
		plate = 0.02, -- Of all its health, what it takes to pull one off.
		tip = 17,
		reach = 13,
		margin = 12,
		blows = {
			Emerge = { damage = 50, push = 62, bleed = 0.5 },
			Slam = { damage = 65, push = 52, bleed = 0.8, infect = 0.2 },
			Breach = { damage = 60, push = 66, bleed = 0.6 },
			SandSpit = { damage = 6, blinds = 1.5 }, -- Each time (see SPRAY in WormBoss).
		},
		speed = 44,
		turn = math.rad(75), -- A second, to face who it hears.
		rest = NumberRange.new(1.2, 2),
		furyRest = NumberRange.new(0.6, 1.1),
		stun = 4.5, -- When a sac bursts; and not again for `stunEvery` after that.
		stunEvery = 10,
		bounty = 400,
		bagScale = 2.2,
		corpse = 14,
	},

	SandwormHatchling = {
		health = 60,
		armor = { Flesh = 0 },
		tip = 1.4,
		reach = 3.4,
		margin = 6,
		blows = {
			Emerge = { damage = 6 },
			Bite = { damage = 11, bleed = 0.25, infect = 0.15 },
			Leap = { damage = 14, push = 16, bleed = 0.25 },
		},
		speed = 17,
		leaps = 0.3, -- Chance, instead of going on crawling, each time that it could.
		rest = NumberRange.new(0.5, 1.1),
		bagScale = 0.8,
		corpse = 5,
	},

	SandwormSpitter = {
		health = 150,
		armor = { Flesh = 0.1, Weak = 0 },
		tip = 2.4,
		reach = 4,
		margin = 7,
		blows = {
			Emerge = { damage = 10 },
			Bite = { damage = 16, bleed = 0.3, infect = 0.3 },
		},
		throws = "Acid",
		far = NumberRange.new(38, 70), -- From where it spits.
		spits = NumberRange.new(3, 4), -- Before it changes place.
		rest = NumberRange.new(1.4, 2.4),
		bagScale = 1,
		corpse = 6,
	},

	SandwormArmored = {
		health = 700,
		armor = { Armor = 0.75, Weak = 0 },
		tip = 4,
		reach = 6,
		margin = 8,
		blows = {
			Emerge = { damage = 25, push = 30 },
			Bite = { damage = 34, push = 34, bleed = 0.6, infect = 0.2 },
			Leap = { damage = 38, push = 46, bleed = 0.5 },
		},
		speed = 13.5,
		leaps = 0.45,
		rest = NumberRange.new(1, 1.8),
		bounty = 60,
		bagScale = 1.4,
		corpse = 8,
	},
}
