--[[
	MeleeHolds (ModuleScript, client only)

	How the melee weapons of MeleeCatalog that are not held like a machete or a knife are held, and
	their blows. HoldPoses takes them: what each field is, and the axes, are explained there.

		Sword      both hands together on the handle, and a cut from the shoulder
		TwoHand    bats and clubs: over the shoulder, and a swing from side to side
		Heavy      axes, hammers and scythes: across the body, over the head and down
		Spear      pointing ahead, and a thrust
		Fists      a punch
		Chainsaw   pushed into what is ahead, again and again
]]

local Keyframes = require(script.Parent:WaitForChild("Keyframes"))

local HARD, QUICK = Keyframes.HARD, Keyframes.QUICK

local function at(x, y, z, pitch, yaw, roll)
	return CFrame.new(x, y, z) * CFrame.fromOrientation(math.rad(pitch or 0), math.rad(yaw or 0), math.rad(roll or 0))
end

-- Of the torso, around the hips.
local function lean(pitch, yaw, roll)
	return at(0, 0, 0, pitch, yaw, roll)
end

-- The moves start and end as it is held.
local function track(rest, seconds, moves)
	table.insert(moves, 1, { 0, rest })
	table.insert(moves, { seconds, rest })
	return moves
end

local MeleeHolds = {}

do
	local rest, view = at(0.42, -0.6, -1, 52, 14, -6), at(0.4, -0.62, -1.25, 50, 16, -8)
	MeleeHolds.Sword = {
		twoHands = true,
		twist = -12,
		under = 0.2,
		body = { rest = rest, run = at(0.75, -0.7, -0.6, 72, -24, -10), low = at(0.6, -0.05, -1.3, 12, 16) },
		view = { rest = view, run = at(0.48, -0.74, -1.05, 74, 4, -16) },
		attack = {
			hit = 0.24,
			body = track(rest, 0.66, {
				{ 0.16, at(0.72, 0.72, -0.42, 112, -26, -14) },
				{ 0.27, at(0.1, -0.08, -1.5, 4, 22, 46), HARD },
				{ 0.38, at(-0.5, -0.72, -1.05, -30, 56, 78), QUICK },
			}),
			torso = track(lean(), 0.66, {
				{ 0.16, lean(8, -26) },
				{ 0.27, lean(-14, 14), HARD },
				{ 0.38, lean(-16, 30), QUICK },
			}),
			view = track(view, 0.66, {
				{ 0.16, at(0.62, 0.02, -1.05, 104, -18, -20) },
				{ 0.27, at(0.08, -0.24, -1.45, 10, 24, 48), HARD },
				{ 0.38, at(-0.45, -0.64, -1.2, -24, 54, 74), QUICK },
			}),
		},
	}
end

do
	local rest, view = at(0.62, -0.42, -0.78, 104, -20, -4), at(0.54, -0.64, -1.2, 66, 6, -14)
	MeleeHolds.TwoHand = {
		twoHands = true,
		twist = -18,
		under = 0.2,
		body = { rest = rest, run = at(0.7, -0.55, -0.62, 112, -26, -8), low = at(0.6, -0.05, -1.3, 14, 16) },
		view = { rest = view, run = at(0.52, -0.7, -1, 96, -4, -22) },
		attack = {
			hit = 0.23,
			body = track(rest, 0.6, {
				{ 0.14, at(0.95, 0.12, -0.42, 62, -72, -30) },
				{ 0.26, at(0.12, -0.05, -1.5, 4, 8, 78), HARD },
				{ 0.37, at(-0.7, 0.05, -0.98, 10, 88, 92), QUICK },
			}),
			torso = track(lean(), 0.6, {
				{ 0.14, lean(4, -40) },
				{ 0.26, lean(-8, 16), HARD },
				{ 0.37, lean(-6, 44), QUICK },
			}),
			view = track(view, 0.6, {
				{ 0.14, at(0.78, -0.2, -0.95, 58, -52, -36) },
				{ 0.26, at(0.08, -0.28, -1.45, 8, 12, 78), HARD },
				{ 0.37, at(-0.6, -0.3, -1.15, 8, 80, 90), QUICK },
			}),
		},
	}
end

do
	-- The left hand is behind the right one, toward the end of the handle: down and to the left.
	local rest, view = at(0.68, -0.42, -0.92, 42, -62, 0), at(0.44, -0.52, -1.35, 48, -40, 6)
	MeleeHolds.Heavy = {
		twoHands = true,
		twist = -10,
		under = 0.2,
		body = { rest = rest, run = at(0.72, -0.5, -0.86, 34, -74, 0), low = at(0.62, 0, -1.35, 10, -20) },
		view = { rest = view, run = at(0.46, -0.66, -1.25, 40, -60, 8) },
		attack = {
			hit = 0.42,
			body = track(rest, 0.95, {
				{ 0.3, at(0.42, 1.02, -0.42, 128, -8, 0) },
				{ 0.45, at(0.12, -0.1, -1.66, 8, 6, 0), HARD },
				{ 0.52, at(0.08, -0.62, -1.6, -26, 6, 0) },
				{ 0.62, at(0.1, -0.6, -1.58, -22, 6, 0) },
			}),
			torso = track(lean(), 0.95, {
				{ 0.3, lean(14, -14) },
				{ 0.45, lean(-20, 6), HARD },
				{ 0.62, lean(-24, 6) },
			}),
			view = track(view, 0.95, {
				{ 0.3, at(0.42, 0.16, -1.15, 112, -8, 0) },
				{ 0.45, at(0.34, -0.42, -1.8, 10, 14, 0), HARD },
				{ 0.52, at(0.36, -0.66, -1.85, -5, 15, 0) },
				{ 0.62, at(0.36, -0.64, -1.83, -3, 15, 0) },
			}),
		},
	}
end

do
	-- The rest of it goes back beside the body.
	local rest, view = at(1, -0.55, -0.5, 6, 20), at(0.62, -0.56, -0.85, 5, 12)
	MeleeHolds.Spear = {
		twoHands = true,
		twist = -40,
		under = 0.2,
		body = { rest = rest, run = at(1.05, -0.5, -0.4, 34, 26), low = at(0.8, -0.05, -0.9, 0, 10) },
		view = { rest = view, run = at(0.6, -0.68, -0.8, 30, 20, 4) },
		attack = {
			hit = 0.2,
			body = track(rest, 0.6, {
				{ 0.12, at(1.08, -0.38, 0, 2, 12) },
				{ 0.21, at(0.62, -0.05, -1.42, 0, 6), HARD },
				{ 0.29, at(0.62, -0.08, -1.36, -1, 6) },
			}),
			torso = track(lean(), 0.6, {
				{ 0.12, lean(4, -14) },
				{ 0.21, lean(-14, 24), HARD },
				{ 0.29, lean(-14, 22) },
			}),
			view = track(view, 0.6, {
				{ 0.12, at(0.66, -0.5, -0.45, 3, 8) },
				{ 0.21, at(0.3, -0.36, -1.6, 2, 4), HARD },
				{ 0.29, at(0.3, -0.38, -1.54, 1, 4) },
			}),
		},
	}
end

do
	local rest, view = at(0.62, -0.05, -1.05, 8, 14, -20), at(0.42, -0.4, -1.1, 14, 14, -24)
	MeleeHolds.Fists = {
		twist = -14,
		under = 0.1,
		body = { rest = rest, run = at(1.1, -0.5, -0.8, 20, 6, -10), low = at(0.6, 0, -1.3) },
		view = { rest = view, run = at(0.5, -0.62, -1, 24, 16, -20) },
		attack = {
			hit = 0.1,
			body = track(rest, 0.3, {
				{ 0.05, at(0.9, -0.1, -0.62, 8, 8, -30) },
				{ 0.11, at(0.12, 0.22, -1.9, 0, 4, -80), HARD },
				{ 0.15, at(0.14, 0.2, -1.84, 0, 4, -80) },
			}),
			torso = track(lean(), 0.3, {
				{ 0.05, lean(2, -22) },
				{ 0.11, lean(-10, 30), HARD },
				{ 0.15, lean(-10, 28) },
			}),
			view = track(view, 0.3, {
				{ 0.05, at(0.52, -0.42, -0.85, 12, 10, -34) },
				{ 0.11, at(0.1, -0.2, -1.85, 2, 4, -80), HARD },
				{ 0.15, at(0.11, -0.21, -1.8, 2, 4, -80) },
			}),
		},
	}
end

do
	local rest, view = at(0.5, -0.72, -0.72, -6, 16), at(0.66, -0.7, -0.95, 12, 28)
	local push, pushView = at(0.4, -0.5, -1.02, 2, 10), at(0.54, -0.6, -1.2, 13, 22)
	MeleeHolds.Chainsaw = {
		twoHands = true,
		twist = -26,
		under = 0.3,
		body = { rest = rest, run = at(0.55, -0.75, -0.65, 14, 38), low = at(0.6, -0.1, -1) },
		view = { rest = view, run = at(0.62, -0.84, -0.9, 20, 46, 8) },
		-- As short as the time between its bites, for one to go on into the next.
		attack = {
			hit = 0.06,
			body = {
				{ 0, push },
				{ 0.06, at(0.42, -0.48, -1.12, 4, 10, 3), HARD },
				{ 0.13, at(0.39, -0.52, -1.06, 0, 11, -3) },
				{ 0.22, push },
			},
			torso = {
				{ 0, lean(-10, 8) },
				{ 0.06, lean(-13, 10) },
				{ 0.13, lean(-11, 7) },
				{ 0.22, lean(-10, 8) },
			},
			view = {
				{ 0, pushView },
				{ 0.06, at(0.53, -0.58, -1.3, 15, 21, 3), HARD },
				{ 0.13, at(0.55, -0.62, -1.23, 12, 23, -3) },
				{ 0.22, pushView },
			},
		},
	}
end

return MeleeHolds
