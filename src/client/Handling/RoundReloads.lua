--[[
	RoundReloads (ModuleScript, client only)

	Reloading what takes its rounds one by one, or all of them at once in the cylinder: shotguns with
	a tube, revolvers, bolt rifles without a magazine and the big single-shot rifle.

		RoundReloads.Shell(weapon)    -- One shell into the tube: the move is repeated for each one.
		RoundReloads.Single(weapon)   -- One round from above, with the bolt open: also repeated.
		RoundReloads.Internal(weapon) -- The bolt opens, a few rounds go in, and it closes.
		RoundReloads.Breech(weapon)   -- The same with one big round, from the side.
		RoundReloads.Cylinder(weapon) -- A revolver.
	All of them return the move (see MoveBuilder).
]]

local MoveBuilder = require(script.Parent:WaitForChild("MoveBuilder"))

local RoundReloads = {}

local HARD, QUICK = MoveBuilder.HARD, MoveBuilder.QUICK
local around = MoveBuilder.Around

local PALM = 0.07
local UNDER = Vector3.new(0, -PALM, 0) -- From a round to the hand that carries it.
local LIFT = 58 -- Degrees that a bolt turns to open.

function RoundReloads.Shell(weapon)
	local habit, shell = weapon.habit, weapon.parts.Shell
	local show = habit.show
	local move = MoveBuilder.New(weapon)
	move:Group("Shell", { "Shell" })
	move:Show(0, show)
	local grab = shell.at + UNDER
	local below = move:Belt()
	local carried = CFrame.new(below - grab) * around(grab, 30)
	local hand = move:On("Shell", grab)
	move:Move("Shell", 0.06, carried)
	move:Move("Shell", 0.4, CFrame.new(0, -0.17, 0.09) * around(grab, 22))
	move:Move("Shell", 0.52, CFrame.new(0, 0.02, 0), QUICK)
	move:Move("Shell", 0.66, CFrame.new(0, 0.05, -0.34), HARD)
	move:Gone("Shell", 0.66, 1.01)
	move:Sound(0.6, "Shell")
	move:Left(0, below)
	move:Left(0.06, hand)
	move:Left(0.67, hand)
	move:Left(1, below)
	move:Show(0.4, { show[1] - 1, show[2], show[3] - 1 })
	move:Show(0.52, { show[1] + 1, show[2], show[3] }, Vector3.new(0, 0.02, 0))
	move:Show(0.66, { show[1] + 3, show[2] - 1, show[3] + 2 }, Vector3.new(0, 0.03, -0.05), HARD)
	move:Show(1, show)
	return move:Finish()
end

-- One round, from the belt to its place: over the open bolt, and pushed down with the thumb.
local function pressRound(move, weapon, group, place, from, to)
	local function at(share)
		return from + (to - from) * share
	end
	local show = weapon.habit.show
	local grab = place + Vector3.new(0, PALM * 0.8, 0.03)
	local below = move:Belt()
	local carried = CFrame.new(below - grab) * around(grab, -20, 0, 16)
	local hand = move:On(group, grab)
	move:Move(group, at(0.02), carried)
	move:Move(group, at(0.5), CFrame.new(-0.04, 0.26, 0.06) * around(grab, -16))
	move:Move(group, at(0.64), CFrame.new(0, 0.12, 0))
	move:Move(group, at(0.78), CFrame.identity, HARD)
	move:Sound(at(0.78), "Shell")
	move:Left(at(0), below)
	move:Left(at(0.03), hand)
	move:Left(at(0.8), hand)
	move:Left(at(1), below)
	move:Show(at(0.6), { show[1] + 1, show[2], show[3] })
	move:Show(at(0.78), { show[1] - 3, show[2], show[3] + 1 }, Vector3.new(0, -0.04, 0), HARD)
	move:Show(at(1), show)
end

function RoundReloads.Single(weapon)
	local bolt, round = weapon.parts.Bolt, weapon.mag
	local move = MoveBuilder.New(weapon)
	local far = CFrame.new(0, 0, bolt.stroke) * around(bolt.pivot, 0, 0, LIFT)
	move:Group("Bolt", { "Bolt" })
	move:Group("Round", { "MagazineRound" })
	move:Move("Bolt", 0, far)
	move:Move("Bolt", 1, far)
	move:Show(0, weapon.habit.show)
	pressRound(move, weapon, "Round", round.top + Vector3.new(0, 0.08, 0), 0, 1)
	return move:Finish()
end

-- The bolt with the right hand: open between the first two times, and shut between the others.
local function workBolt(move, weapon, openFrom, openTo, shutFrom, shutTo)
	local bolt, work = weapon.parts.Bolt, weapon.habit.work
	local up = around(bolt.pivot, 0, 0, LIFT)
	local far = CFrame.new(0, 0, bolt.stroke) * up
	local hand = move:On("Bolt", bolt.at + Vector3.new(PALM * 0.6, 0, 0))
	local function mix(from, to, share)
		return from + (to - from) * share
	end
	move:Group("Bolt", { "Bolt" })
	move:Right(openFrom, "Grip")
	move:Right(mix(openFrom, openTo, 0.4), hand)
	move:Right(openTo, hand)
	move:Move("Bolt", mix(openFrom, openTo, 0.4), CFrame.identity)
	move:Move("Bolt", mix(openFrom, openTo, 0.62), up)
	move:Move("Bolt", openTo, far)
	move:Sound(openTo, "Bolt")
	move:Show(mix(openFrom, openTo, 0.4), work)
	move:Show(openTo, { work[1] + 4, work[2] - 1, work[3] - 4 }, Vector3.new(0, 0, 0.07))
	move:Right(mix(openTo, shutFrom, 0.12), "Grip")
	move:Right(mix(openTo, shutFrom, 0.88), "Grip")
	move:Right(shutFrom, hand)
	move:Right(shutTo, hand)
	move:Move("Bolt", shutFrom, far)
	move:Move("Bolt", mix(shutFrom, shutTo, 0.6), up, HARD)
	move:Move("Bolt", shutTo, CFrame.identity)
	move:Sound(shutTo, "Bolt")
	move:Show(shutFrom, work)
	move:Show(mix(shutFrom, shutTo, 0.6), { work[1] - 2, work[2], work[3] - 3 }, Vector3.new(0, 0, -0.05), HARD)
	move:Show(shutTo, { work[1], work[2], work[3] + 4 })
	move:Right(1, "Grip")
end

function RoundReloads.Internal(weapon)
	local habit = weapon.habit
	local move = MoveBuilder.New(weapon)
	move:Group("Round", { "MagazineRound" })
	move:Rest(0)
	move:Left(0, "Support")
	workBolt(move, weapon, 0, 0.18, 0.78, 0.9)
	move:Show(0.24, habit.show)
	move:Move("Round", 0.19, CFrame.identity)
	local each = 0.52 / habit.rounds
	for i = 1, habit.rounds do
		pressRound(
			move,
			weapon,
			"Round",
			weapon.mag.top + Vector3.new(0, 0.08, 0),
			0.24 + (i - 1) * each,
			0.24 + i * each
		)
	end
	move:Left(0.84, "Support")
	move:Left(1, "Support")
	move:Rest(1)
	return move:Finish()
end

function RoundReloads.Breech(weapon)
	local habit, round = weapon.habit, weapon.parts.Round
	local show = habit.show
	local move = MoveBuilder.New(weapon)
	move:Group("Round", { "Round" })
	move:Rest(0)
	move:Left(0, "Support")
	workBolt(move, weapon, 0, 0.22, 0.7, 0.88)
	move:Show(0.3, show)
	local grab = round.at + Vector3.new(0, -PALM * 0.4, 0.08)
	local below = move:Belt()
	local hand = move:On("Round", grab)
	move:Gone("Round", 0, 0.3)
	move:Move("Round", 0.32, CFrame.new(below - grab) * around(grab, 34, 0, 0))
	move:Move("Round", 0.48, CFrame.new(0.06, 0.24, 0.24) * around(grab, -8, 6, 0))
	move:Move("Round", 0.56, CFrame.new(0.02, 0.03, 0.16))
	move:Move("Round", 0.64, CFrame.identity, HARD)
	move:Sound(0.64, "Shell")
	move:Left(0.31, below)
	move:Left(0.325, hand)
	move:Left(0.645, hand)
	move:Show(0.5, { show[1] - 1, show[2], show[3] + 2 })
	move:Show(0.64, { show[1] - 3, show[2], show[3] }, Vector3.new(0, 0, -0.06), HARD)
	move:Left(0.8, "Support")
	move:Left(1, "Support")
	move:Rest(1)
	return move:Finish()
end

function RoundReloads.Cylinder(weapon)
	local habit, parts = weapon.habit, weapon.parts
	local show = habit.show
	local move = MoveBuilder.New(weapon)
	move:Group("Drum", { "Cylinder", "Crane" })
	move:Group("Rod", { "EjectorRod" })
	move:Group("Rounds", { "Rounds" })
	local center = parts.Cylinder.at
	-- They swing out around a point under the cylinder, or over it (Mateba).
	local out = around(center + Vector3.new(0, habit.crane * weapon.scale, 0), 0, 0, habit.crane < 0 and 96 or -84)
	local groups = { "Drum", "Rod", "Rounds" }
	local function all(time, cframe, easing)
		for _, name in ipairs(groups) do
			move:Move(name, time, cframe, easing)
		end
	end
	-- The hand is under them once they are open, so that it does not hide them.
	local side =
		move:On("Drum", center + (habit.crane < 0 and Vector3.new(-0.17, 0.05, 0.02) or Vector3.new(0.15, -0.06, 0.02)))

	move:Rest(0)
	move:Left(0, "Support")
	move:Show(0.08, show)
	move:Left(0.1, side)
	all(0.1, CFrame.identity)
	all(0.16, out, QUICK)
	move:Sound(0.13, "Slide")
	move:Left(0.2, side)

	-- With the muzzle up, the rod throws the cases out.
	move:Show(0.26, { 58, show[2] - 4, show[3] * 0.4 }, Vector3.new(0.04, 0.05, 0.05))
	local front = move:On("Rod", parts.EjectorRod.at + Vector3.new(0, 0, -0.16))
	move:Left(0.27, front)
	move:Move("Rod", 0.29, out)
	move:Move("Rod", 0.32, out * CFrame.new(0, 0, 0.13), HARD)
	move:Move("Rod", 0.36, out)
	move:Left(0.35, front)
	move:Sound(0.32, "MagOut")
	move:Show(0.32, { 64, show[2] - 4, show[3] * 0.4 }, Vector3.new(0.04, 0.08, 0.08), HARD)
	move:Move("Rounds", 0.29, out)
	move:Move("Rounds", 0.32, out * CFrame.new(0, 0, 0.18), HARD)
	move:Move("Rounds", 0.4, out * CFrame.new(-0.05, -0.1, 1.3) * around(parts.Rounds.at, 50, 30, 0), HARD)

	-- Then down, and the new ones go in all together.
	move:Show(0.46, { habit.dip, show[2] + 6, show[3] * 0.7 }, Vector3.new(0.02, 0, -0.05))
	local grab = parts.Rounds.at + Vector3.new(0, 0, PALM * 1.4)
	local below = move:Belt()
	local held = move:On("Rounds", grab)
	local behind = out * CFrame.new(0, 0.02, 0.34)
	move:Gone("Rounds", 0.4, 0.48)
	move:Move("Rounds", 0.41, CFrame.new(below - grab))
	move:Move("Rounds", 0.52, CFrame.new(below - grab))
	move:Left(0.48, below)
	move:Left(0.522, held)
	move:Move("Rounds", 0.63, behind)
	move:Move("Rounds", 0.69, out, HARD)
	move:Sound(0.69, "MagIn")
	move:Left(0.7, held)
	move:Show(0.62, { habit.dip - 2, show[2] + 6, show[3] * 0.7 }, Vector3.new(0.02, 0, -0.05))
	move:Show(0.69, { habit.dip - 6, show[2] + 6, show[3] * 0.7 }, Vector3.new(0.02, -0.02, -0.1), HARD)
	move:Left(0.77, side)
	all(0.78, out)
	if habit.flick then
		-- Shut with a turn of the wrist.
		move:Show(0.79, { show[1], show[2] - 6, show[3] - 14 })
		move:Show(0.84, { show[1], show[2] + 4, show[3] + 16 }, nil, HARD)
	else
		move:Show(0.79, show)
		move:Show(0.84, { show[1], show[2], show[3] + 6 }, Vector3.new(0.03, 0, 0), HARD)
	end
	all(0.84, CFrame.identity, HARD)
	move:Left(0.85, side)
	move:Sound(0.84, "Slide")
	move:Left(1, "Support")
	move:Rest(1)
	return move:Finish()
end

return RoundReloads
