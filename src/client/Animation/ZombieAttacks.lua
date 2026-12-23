--[[
	ZombieAttacks (ModuleScript, client only)

	How the zombies strike, as moves of BodyMoves. In all of them the weight goes back first, the
	hips push, the chest follows them and the arms arrive last; and the body stays for a moment where
	it has hit. They hit at HIT seconds, and those of the Juggernaut at GIANT_HIT: the same as `windUp`
	in ZombieKinds, on the server.

		ZombieAttacks.Pick(body) -> another one, not the last that it did
]]

local Keyframes = require(script.Parent.Parent:WaitForChild("Keyframes"))
local Poses = require(script.Parent:WaitForChild("BodyPoses"))

local at, turn = Poses.at, Poses.turn
local HARD, QUICK = Keyframes.HARD, Keyframes.QUICK
local WIND = { Enum.EasingStyle.Quad, Enum.EasingDirection.Out } -- Gathering strength: it slows down at the end.
local SLAM = { Enum.EasingStyle.Cubic, Enum.EasingDirection.In } -- Heavier: slow to start.
local v = Vector3.new

local ZombieAttacks = {}

local HIT, GIANT_HIT = 0.45, 0.9
local LUNGE_SPEED = 7 -- Studs a second: from there on, it may throw itself at them.

-- Both arms from over its head, with all its weight.
local Slam = {
	hips = {
		{ 0, at(0, 0, 0, -4) },
		{ 0.3, at(0, 0.04, 0.32, 12), WIND },
		{ HIT, at(0, -0.42, -0.5, -14), SLAM },
		{ 0.56, at(0, -0.54, -0.52, -17), QUICK },
		{ 0.72, at(0, -0.48, -0.45, -14) },
		{ 1.2, at(0, 0, 0, -4) },
	},
	waist = {
		{ 0, turn(-14) },
		{ 0.3, turn(26, 4), WIND },
		{ HIT, turn(-32, -4), SLAM },
		{ 0.56, turn(-38, -4), QUICK },
		{ 0.72, turn(-34, -2) },
		{ 1.2, turn(-14) },
	},
	neck = {
		{ 0, turn(6) },
		{ 0.3, turn(-20, 0, 10), WIND },
		{ HIT, turn(34, 0, -6), SLAM },
		{ 0.56, turn(22, 0, -10) },
		{ 0.8, turn(44, 0, -4) },
		{ 1.2, turn(6) },
	},
	right = {
		{ 0, v(0.9, 0.2, -1.2) },
		{ 0.16, v(1.15, 1.5, -1.1) },
		{ 0.32, v(0.75, 2.2, 0.35), WIND },
		{ HIT, v(0.45, 0.05, -1.55), SLAM },
		{ 0.58, v(0.4, -0.45, -1.35), QUICK },
		{ 0.76, v(0.5, -0.4, -1.3) },
		{ 1.2, v(0.9, 0.2, -1.2) },
	},
	left = {
		{ 0, v(-0.9, 0.1, -1.1) },
		{ 0.18, v(-1.1, 1.45, -1.1) },
		{ 0.33, v(-0.7, 2.15, 0.3), WIND },
		{ HIT, v(-0.4, 0, -1.5), SLAM },
		{ 0.58, v(-0.35, -0.5, -1.3), QUICK },
		{ 0.76, v(-0.5, -0.45, -1.25) },
		{ 1.2, v(-0.9, 0.1, -1.1) },
	},
	rightStep = {
		{ 0, v(0, 0, 0) },
		{ 0.2, v(0, 0, 0) },
		{ 0.34, v(0, 0.35, -0.35) },
		{ 0.44, v(0, 0, -0.8), HARD },
		{ 0.8, v(0, 0, -0.8) },
		{ 1, v(0, 0.2, -0.4) },
		{ 1.2, v(0, 0, 0) },
	},
}

-- One claw across, from far behind: the whole body turns after it. `side`: 1, the right one.
local function claw(side)
	local function x(place)
		return place * v(side, 1, 1)
	end
	local near, far = side > 0 and "right" or "left", side > 0 and "left" or "right"
	return {
		hips = {
			{ 0, at(0, 0, 0, -4) },
			{ 0.28, at(side * 0.12, -0.12, 0.2, 2, -22 * side, -5 * side), WIND },
			{ HIT, at(side * -0.08, -0.32, -0.45, -14, 26 * side, 6 * side), SLAM },
			{ 0.6, at(side * -0.16, -0.38, -0.5, -16, 38 * side, 8 * side), QUICK },
			{ 1.15, at(0, 0, 0, -4) },
		},
		waist = {
			{ 0, turn(-14) },
			{ 0.3, turn(4, -44 * side, -8 * side), WIND },
			{ HIT, turn(-22, 30 * side, 10 * side), SLAM },
			{ 0.6, turn(-26, 48 * side, 14 * side), QUICK },
			{ 0.74, turn(-26, 44 * side, 12 * side) },
			{ 1.15, turn(-14) },
		},
		neck = {
			{ 0, turn(6) },
			{ 0.3, turn(4, 48 * side, 12 * side), WIND },
			{ HIT, turn(24, -34 * side, -8 * side), HARD },
			{ 0.62, turn(22, -58 * side, -14 * side) },
			{ 1.15, turn(6) },
		},
		[near] = {
			{ 0, x(v(0.9, 0.2, -1.2)) },
			{ 0.3, x(v(2.75, 1.65, 0.75)), WIND },
			{ 0.36, x(v(2.85, 1.45, 0.65)) },
			{ HIT, x(v(1.1, 0.6, -1.6)), SLAM },
			{ 0.56, x(v(-0.35, -0.3, -1.1)), QUICK },
			{ 0.74, x(v(-0.3, -0.4, -1.05)) },
			{ 1.15, x(v(0.9, 0.2, -1.2)) },
		},
		[near .. "Wrist"] = { { 0, turn(-18) }, { 0.3, turn(-55), WIND }, { HIT, turn(25), HARD }, { 1.15, turn(-18) } },
		[far] = {
			{ 0, x(v(-0.9, 0.1, -1.1)) },
			{ 0.3, x(v(-1.1, 0.5, -1.45)), WIND },
			{ 0.5, x(v(-2.2, -0.2, 0.75)) },
			{ 0.74, x(v(-2.15, -0.35, 0.7)) },
			{ 1.15, x(v(-0.9, 0.1, -1.1)) },
		},
		[near .. "Step"] = {
			{ 0, v(0, 0, 0) },
			{ 0.22, v(0, 0, 0) },
			{ 0.34, v(0, 0.3, -0.45) },
			{ 0.44, v(0, 0, -0.95), HARD },
			{ 0.78, v(0, 0, -0.95) },
			{ 0.98, v(0, 0.2, -0.45) },
			{ 1.15, v(0, 0, 0) },
		},
	}
end

-- With the back of the hand: the arm unwinds from the other shoulder.
local Backhand = {
	hips = {
		{ 0, at(0, 0, 0, -4) },
		{ 0.28, at(-0.12, -0.2, 0.15, -4, 30, 4), WIND },
		{ HIT, at(0.1, -0.22, -0.35, -8, -22, -5), SLAM },
		{ 0.6, at(0.16, -0.25, -0.35, -8, -34, -7), QUICK },
		{ 1.15, at(0, 0, 0, -4) },
	},
	waist = {
		{ 0, turn(-14) },
		{ 0.3, turn(-20, 46, 6), WIND },
		{ HIT, turn(-6, -26, -8), SLAM },
		{ 0.6, turn(-2, -46, -12), QUICK },
		{ 0.74, turn(-4, -42, -10) },
		{ 1.15, turn(-14) },
	},
	neck = {
		{ 0, turn(6) },
		{ 0.3, turn(12, -52, -10), WIND },
		{ HIT, turn(10, 34, 6), HARD },
		{ 0.62, turn(4, 56, 14) },
		{ 1.15, turn(6) },
	},
	right = {
		{ 0, v(0.9, 0.2, -1.2) },
		{ 0.3, v(-0.55, 1, -0.75), WIND, v(0.8, 0.2, -1) },
		{ HIT, v(1.6, 0.85, -1.6), SLAM, v(0.6, -0.8, 0.3) },
		{ 0.57, v(3, 0.75, 0.15), QUICK },
		{ 0.74, v(2.9, 0.5, 0.2) },
		{ 1.15, v(0.9, 0.2, -1.2) },
	},
	left = {
		{ 0, v(-0.9, 0.1, -1.1) },
		{ 0.3, v(-1.7, -0.6, 0.45), WIND },
		{ 0.5, v(-1, 0.3, -1.3) },
		{ 0.74, v(-1, 0.2, -1.25) },
		{ 1.15, v(-0.9, 0.1, -1.1) },
	},
	leftStep = {
		{ 0, v(0, 0, 0) },
		{ 0.22, v(0, 0, 0) },
		{ 0.34, v(0, 0.28, -0.35) },
		{ 0.44, v(0.05, 0, -0.75), HARD },
		{ 0.78, v(0.05, 0, -0.75) },
		{ 0.98, v(0, 0.2, -0.35) },
		{ 1.15, v(0, 0, 0) },
	},
}

-- It grabs them, pulls, and bites: the head goes in and tears to the sides.
local Bite = {
	hips = {
		{ 0, at(0, 0, 0, -4) },
		{ 0.24, at(0, -0.15, -0.2, -10), WIND },
		{ HIT, at(0, -0.22, -0.55, -14, 6), HARD },
		{ 0.62, at(0.06, -0.26, -0.4, -10, -8) },
		{ 0.78, at(-0.06, -0.26, -0.42, -10, 8) },
		{ 1.2, at(0, 0, 0, -4) },
	},
	waist = {
		{ 0, turn(-14) },
		{ 0.24, turn(-4), WIND },
		{ HIT, turn(-34, 6), HARD },
		{ 0.6, turn(-28, -14, -6) },
		{ 0.76, turn(-30, 14, 6) },
		{ 0.9, turn(-12, -4) },
		{ 1.2, turn(-14) },
	},
	neck = {
		{ 0, turn(6) },
		{ 0.26, turn(34, 10, 8), WIND },
		{ HIT, turn(-16, -10, 20), SLAM },
		{ 0.56, turn(-10, 30, 28), QUICK },
		{ 0.67, turn(-12, -34, -24) },
		{ 0.78, turn(-8, 26, 22) },
		{ 0.92, turn(26, -12, -6), QUICK },
		{ 1.2, turn(6) },
	},
	right = {
		{ 0, v(0.9, 0.2, -1.2) },
		{ 0.12, v(1.6, 0.6, -0.9) },
		{ 0.27, v(0.75, 0.75, -1.75), HARD },
		{ HIT, v(0.6, 0.45, -0.95), HARD },
		{ 0.78, v(0.6, 0.4, -0.9) },
		{ 0.92, v(1.1, 0.3, -1.4), QUICK },
		{ 1.2, v(0.9, 0.2, -1.2) },
	},
	left = {
		{ 0, v(-0.9, 0.1, -1.1) },
		{ 0.13, v(-1.6, 0.6, -0.9) },
		{ 0.28, v(-0.75, 0.7, -1.75), HARD },
		{ HIT, v(-0.6, 0.4, -0.95), HARD },
		{ 0.78, v(-0.6, 0.35, -0.9) },
		{ 0.92, v(-1.1, 0.3, -1.4), QUICK },
		{ 1.2, v(-0.9, 0.1, -1.1) },
	},
	leftStep = {
		{ 0, v(0, 0, 0) },
		{ 0.16, v(0, 0.3, -0.4) },
		{ 0.28, v(0, 0, -0.75), HARD },
		{ 0.9, v(0, 0, -0.75) },
		{ 1.05, v(0, 0.2, -0.35) },
		{ 1.2, v(0, 0, 0) },
	},
}

-- It throws itself at them with both hands, and has to catch itself after it.
local Lunge = {
	hips = {
		{ 0, at(0, 0, 0, -4) },
		{ 0.24, at(0, -0.5, 0.3, -16), WIND },
		{ HIT, at(0, -0.3, -1, -24), SLAM },
		{ 0.6, at(0, -0.75, -1.05, -20), QUICK },
		{ 0.8, at(0.05, -0.7, -0.8, -18, 0, 4) },
		{ 1.25, at(0, 0, 0, -4) },
	},
	waist = {
		{ 0, turn(-14) },
		{ 0.24, turn(-26, 8), WIND },
		{ HIT, turn(-16, -6), SLAM },
		{ 0.6, turn(-38, -8), QUICK },
		{ 0.8, turn(-34, 8) },
		{ 1.25, turn(-14) },
	},
	neck = {
		{ 0, turn(6) },
		{ 0.24, turn(38, -6), WIND },
		{ HIT, turn(42, 4, 6) },
		{ 0.6, turn(26, 8, 12), QUICK },
		{ 0.8, turn(40, -8) },
		{ 1.25, turn(6) },
	},
	right = {
		{ 0, v(0.9, 0.2, -1.2) },
		{ 0.25, v(1.6, 0.35, 0.35), WIND },
		{ HIT, v(0.7, 1.2, -1.75), SLAM },
		{ 0.6, v(0.45, 0, -1.6), QUICK },
		{ 0.8, v(0.7, -0.6, -1.35) },
		{ 1.25, v(0.9, 0.2, -1.2) },
	},
	left = {
		{ 0, v(-0.9, 0.1, -1.1) },
		{ 0.25, v(-1.6, 0.3, 0.35), WIND },
		{ 0.47, v(-0.7, 1.1, -1.75), SLAM },
		{ 0.62, v(-0.45, -0.1, -1.55), QUICK },
		{ 0.8, v(-0.75, -0.6, -1.3) },
		{ 1.25, v(-0.9, 0.1, -1.1) },
	},
	rightStep = {
		{ 0, v(0, 0, 0) },
		{ 0.22, v(0, 0, 0) },
		{ 0.35, v(0, 0.45, -0.7) },
		{ 0.46, v(0, 0, -1.5), HARD },
		{ 0.85, v(0, 0, -1.5) },
		{ 1.05, v(0, 0.25, -0.7) },
		{ 1.25, v(0, 0, 0) },
	},
}

-- The Juggernaut: slow and huge. Both fists on the ground...
local Hammer = {
	blendIn = 0.15,
	blendOut = 0.4,
	hips = {
		{ 0, at(0, 0, 0) },
		{ 0.6, at(0, 0.05, 0.4, 14), WIND },
		{ 0.74, at(0, 0.08, 0.45, 16) },
		{ GIANT_HIT, at(0, -0.6, -0.55, -17), SLAM },
		{ 1.02, at(0, -0.72, -0.55, -20), QUICK },
		{ 1.3, at(0, -0.65, -0.5, -17) },
		{ 1.95, at(0, 0, 0) },
	},
	waist = {
		{ 0, turn(-6) },
		{ 0.6, turn(24), WIND },
		{ 0.74, turn(28) },
		{ GIANT_HIT, turn(-36), SLAM },
		{ 1.02, turn(-43), QUICK },
		{ 1.3, turn(-39) },
		{ 1.95, turn(-6) },
	},
	neck = {
		{ 0, turn(0) },
		{ 0.6, turn(-22), WIND },
		{ GIANT_HIT, turn(30), SLAM },
		{ 1.02, turn(20) },
		{ 1.3, turn(42) },
		{ 1.95, turn(0) },
	},
	right = {
		{ 0, v(1.4, -0.4, -0.7) },
		{ 0.3, v(1.5, 1.2, -1.1) },
		{ 0.62, v(0.45, 2.3, 0.3), WIND },
		{ 0.76, v(0.4, 2.25, 0.45) },
		{ GIANT_HIT, v(0.35, -0.2, -1.55), SLAM },
		{ 1.02, v(0.35, -0.6, -1.3), QUICK },
		{ 1.3, v(0.4, -0.55, -1.3) },
		{ 1.95, v(1.4, -0.4, -0.7) },
	},
	left = {
		{ 0, v(-1.4, -0.4, -0.7) },
		{ 0.3, v(-1.5, 1.2, -1.1) },
		{ 0.62, v(-0.45, 2.3, 0.3), WIND },
		{ 0.76, v(-0.4, 2.25, 0.45) },
		{ GIANT_HIT, v(-0.35, -0.2, -1.55), SLAM },
		{ 1.02, v(-0.35, -0.6, -1.3), QUICK },
		{ 1.3, v(-0.4, -0.55, -1.3) },
		{ 1.95, v(-1.4, -0.4, -0.7) },
	},
	rightStep = {
		{ 0, v(0, 0, 0) },
		{ 0.6, v(0, 0, 0) },
		{ 0.78, v(0.1, 0.4, -0.4) },
		{ 0.89, v(0.15, 0, -0.85), HARD },
		{ 1.4, v(0.15, 0, -0.85) },
		{ 1.7, v(0, 0.2, -0.4) },
		{ 1.95, v(0, 0, 0) },
	},
}

-- ...an arm that sweeps away all there is around...
local Sweep = {
	blendIn = 0.15,
	blendOut = 0.4,
	hips = {
		{ 0, at(0, 0, 0) },
		{ 0.6, at(0.15, -0.25, 0.25, 0, -34, -4), WIND },
		{ 0.72, at(0.16, -0.28, 0.28, 0, -37, -4) },
		{ GIANT_HIT, at(-0.05, -0.4, -0.35, -10, 26, 6), SLAM },
		{ 1.08, at(-0.15, -0.45, -0.35, -10, 52, 8), QUICK },
		{ 1.3, at(-0.14, -0.42, -0.32, -9, 48, 7) },
		{ 1.95, at(0, 0, 0) },
	},
	waist = {
		{ 0, turn(-6) },
		{ 0.6, turn(-4, -50, -6), WIND },
		{ 0.72, turn(-4, -54, -7) },
		{ GIANT_HIT, turn(-22, 26, 8), SLAM },
		{ 1.08, turn(-24, 54, 12), QUICK },
		{ 1.3, turn(-22, 50, 11) },
		{ 1.95, turn(-6) },
	},
	neck = {
		{ 0, turn(0) },
		{ 0.6, turn(4, 62, 6), WIND },
		{ GIANT_HIT, turn(16, -30), HARD },
		{ 1.08, turn(14, -62, -8) },
		{ 1.3, turn(14, -60, -8) },
		{ 1.95, turn(0) },
	},
	right = {
		{ 0, v(1.4, -0.4, -0.7) },
		{ 0.6, v(2.9, 0.9, 0.6), WIND },
		{ 0.74, v(2.95, 0.8, 0.6) },
		{ GIANT_HIT, v(1.6, 0.2, -1.6), SLAM },
		{ 1.05, v(-0.2, 0, -1.4), QUICK },
		{ 1.3, v(-0.2, -0.1, -1.3) },
		{ 1.95, v(1.4, -0.4, -0.7) },
	},
	left = {
		{ 0, v(-1.4, -0.4, -0.7) },
		{ 0.6, v(-0.6, 0.4, -1.35), WIND },
		{ GIANT_HIT, v(-2.2, 0.1, 0.4) },
		{ 1.3, v(-2.3, -0.1, 0.6) },
		{ 1.95, v(-1.4, -0.4, -0.7) },
	},
	rightStep = {
		{ 0, v(0, 0, 0) },
		{ 0.62, v(0, 0, 0) },
		{ 0.77, v(0.1, 0.35, -0.4) },
		{ 0.89, v(0, 0, -0.9), HARD },
		{ 1.4, v(0, 0, -0.9) },
		{ 1.7, v(0, 0.2, -0.4) },
		{ 1.95, v(0, 0, 0) },
	},
}

-- ...or a foot, and the ground shakes.
local Stomp = {
	blendIn = 0.15,
	blendOut = 0.4,
	hips = {
		{ 0, at(0, 0, 0) },
		{ 0.58, at(-0.4, 0.02, 0.2, 10, 0, 9), WIND },
		{ 0.74, at(-0.42, 0.04, 0.24, 12, 0, 10) },
		{ GIANT_HIT, at(0.15, -0.55, -0.4, -16, 0, -5), SLAM },
		{ 1.02, at(0.16, -0.68, -0.4, -18, 0, -5), QUICK },
		{ 1.3, at(0.14, -0.6, -0.36, -16, 0, -4) },
		{ 1.95, at(0, 0, 0) },
	},
	waist = {
		{ 0, turn(-6) },
		{ 0.6, turn(10, -10, -6), WIND },
		{ GIANT_HIT, turn(-30, 8, 4), SLAM },
		{ 1.02, turn(-38, 8, 4), QUICK },
		{ 1.3, turn(-32, 6, 3) },
		{ 1.95, turn(-6) },
	},
	neck = {
		{ 0, turn(0) },
		{ 0.6, turn(-16), WIND },
		{ GIANT_HIT, turn(20), SLAM },
		{ 1.3, turn(34) },
		{ 1.95, turn(0) },
	},
	right = {
		{ 0, v(1.4, -0.4, -0.7) },
		{ 0.6, v(2.5, 1.3, -0.4), WIND },
		{ GIANT_HIT, v(2, -0.4, 0.6), SLAM },
		{ 1.3, v(2, -0.4, 0.5) },
		{ 1.95, v(1.4, -0.4, -0.7) },
	},
	left = {
		{ 0, v(-1.4, -0.4, -0.7) },
		{ 0.6, v(-2.5, 1.1, -0.5), WIND },
		{ GIANT_HIT, v(-2, -0.4, 0.5), SLAM },
		{ 1.3, v(-2, -0.4, 0.4) },
		{ 1.95, v(-1.4, -0.4, -0.7) },
	},
	rightStep = {
		{ 0, v(0, 0, 0) },
		{ 0.58, v(0.1, 1.35, -0.75), WIND },
		{ 0.76, v(0.1, 1.5, -0.8) },
		{ GIANT_HIT, v(0.1, 0, -0.8), SLAM },
		{ 1.4, v(0.1, 0, -0.8) },
		{ 1.7, v(0, 0.2, -0.4) },
		{ 1.95, v(0, 0, 0) },
	},
}

ZombieAttacks.MOVES = {
	Slam = Slam,
	RightClaw = claw(1),
	LeftClaw = claw(-1),
	Backhand = Backhand,
	Bite = Bite,
	Lunge = Lunge,
	Hammer = Hammer,
	Sweep = Sweep,
	Stomp = Stomp,
}
local STANDING = { "Slam", "RightClaw", "LeftClaw", "Backhand", "Bite" }
local GIANT = { "Hammer", "Sweep", "Stomp" }

function ZombieAttacks.Pick(body)
	local names = body.juggernaut and GIANT or STANDING
	local name
	if not body.juggernaut and body.speed > LUNGE_SPEED and body.lastStrike ~= "Lunge" then
		name = "Lunge"
	else
		repeat
			name = names[math.random(#names)]
		until name ~= body.lastStrike
	end
	body.lastStrike = name
	return ZombieAttacks.MOVES[name]
end

return ZombieAttacks
