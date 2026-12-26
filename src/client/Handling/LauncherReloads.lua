--[[
	LauncherReloads (ModuleScript, client only)

	Reloading grenade and rocket launchers, each one its own way.

		LauncherReloads.Break(weapon)  -- The barrel breaks open, like that of a hunting shotgun (M79).
		LauncherReloads.Drum(weapon)   -- One grenade into the open drum: repeated for each one (MGL).
		LauncherReloads.Tube(weapon)   -- The used tube is dropped, and a new one is armed (AT4).
		LauncherReloads.Rocket(weapon) -- A rocket into the muzzle (RPG-7).
	All of them return the move (see MoveBuilder).
]]

local MoveBuilder = require(script.Parent:WaitForChild("MoveBuilder"))

local LauncherReloads = {}

local HARD, QUICK = MoveBuilder.HARD, MoveBuilder.QUICK
local around = MoveBuilder.Around

local PALM = 0.07

function LauncherReloads.Break(weapon)
	local habit, parts = weapon.habit, weapon.parts
	local show = habit.show
	local move = MoveBuilder.New(weapon)
	move:Group("Barrel", { "Barrel", "Forend", "LeafSight", "FrontSight" })
	move:Group("Round", { "Magazine", "MagazineRound" })
	local open = around(parts.Barrel.pivot, -40)
	local hold = move:On("Barrel", weapon.support)
	local grab = weapon.mag.grab + Vector3.new(0, 0.02, weapon.mag.size.X * 0.4)
	local held = move:On("Round", grab)

	move:Rest(0)
	move:Left(0, "Support")
	move:Show(0.1, show)
	move:Left(0.11, hold)
	move:Move("Barrel", 0.12, CFrame.identity)
	move:Move("Round", 0.12, CFrame.identity)
	move:Move("Barrel", 0.22, open, QUICK)
	move:Move("Round", 0.22, open, QUICK)
	move:Left(0.23, hold)
	move:Sound(0.14, "Slide")
	move:Show(0.22, { show[1] + 4, show[2], show[3] }, Vector3.new(0, -0.03, 0))

	-- The case comes out and falls behind.
	move:Left(0.3, held)
	move:Move("Round", 0.31, open)
	move:Move("Round", 0.37, open * CFrame.new(0, 0, 0.3))
	move:Left(0.375, held)
	move:Sound(0.35, "MagOut")
	local down = move:Seen(Vector3.new(-0.5, -1.6, 0.2))
	move:Move("Round", 0.48, CFrame.new(down) * open * around(grab, 70, 20, 0), HARD)
	move:Gone("Round", 0.48, 0.52)
	move:Show(0.4, { show[1] + 2, show[2] + 3, show[3] - 6 })
	local below = move:Belt()
	move:Left(0.5, below)
	move:Move("Round", 0.482, CFrame.new(below - grab))
	move:Move("Round", 0.54, CFrame.new(below - grab))
	move:Left(0.542, held)
	move:Move("Round", 0.66, open * CFrame.new(-0.02, 0.05, 0.4))
	move:Move("Round", 0.73, open, HARD)
	move:Sound(0.73, "MagIn")
	move:Left(0.735, held)
	move:Show(0.66, show)
	move:Show(0.73, { show[1] - 3, show[2], show[3] }, Vector3.new(0, 0, -0.05), HARD)

	move:Left(0.81, hold)
	move:Move("Barrel", 0.82, open)
	move:Move("Round", 0.82, open)
	move:Move("Barrel", 0.88, CFrame.identity, HARD)
	move:Move("Round", 0.88, CFrame.identity, HARD)
	move:Sound(0.88, "Bolt")
	move:Show(0.88, { show[1] + 6, show[2], show[3] + 4 }, Vector3.new(0, 0.05, 0), HARD)
	move:Left(0.9, hold)
	move:Left(1, "Support")
	move:Rest(1)
	return move:Finish()
end

function LauncherReloads.Drum(weapon)
	local habit, parts = weapon.habit, weapon.parts
	local show = habit.show
	local move = MoveBuilder.New(weapon)
	move:Group("Barrel", { "Barrel", "Foregrip" })
	move:Group("Drum", { "Cylinder", "Magazine" })
	local open = around(parts.Barrel.pivot, 0, 52, 0)
	move:Move("Barrel", 0, open)
	move:Move("Barrel", 1, open)
	-- The next hole comes to where the hand goes: all six look the same.
	local axis = Vector3.new(0, 0, 0) + parts.Cylinder.at
	move:Move("Drum", 0.62, CFrame.identity)
	move:Move("Drum", 0.86, around(axis, 0, 0, 60), QUICK)
	move:Move("Drum", 1, around(axis, 0, 0, 60))
	move:Show(0, show)
	local below = move:Belt()
	local hole = axis + Vector3.new(-0.12, -0.1, -0.42)
	move:Left(0, below)
	move:Left(0.4, hole + Vector3.new(-0.06, -0.05, -0.3))
	move:Left(0.56, hole, HARD)
	move:Left(0.64, hole)
	move:Left(1, below)
	move:Sound(0.56, "Shell")
	move:Show(0.4, { show[1] - 1, show[2], show[3] })
	move:Show(0.56, { show[1] + 2, show[2] - 1, show[3] + 1 }, Vector3.new(0, 0, 0.06), HARD)
	move:Show(1, show)
	return move:Finish()
end

function LauncherReloads.Tube(weapon)
	local habit, parts = weapon.habit, weapon.parts
	local show = habit.show
	local move = MoveBuilder.New(weapon)
	local lever = parts.CockingLever
	move:Group("Handle", { "CockingLever" })
	local safe = around(lever.pivot, 74)
	move:Rest(0)
	move:Left(0, "Support")
	move:Left(0.2, "Support")
	-- Down from the shoulder and out of sight, and the new one comes up from the left.
	move:Show(0.14, { show[1] - 6, show[2], show[3] }, Vector3.new(0.05, -0.2, 0.1))
	move:Show(0.32, { show[1] - 34, show[2] + 12, show[3] - 20 }, Vector3.new(0.3, -1.9, 0.3), HARD)
	move:Sound(0.3, "MagOut")
	move:Show(0.42, { show[1] + 24, show[2] + 34, show[3] + 10 }, Vector3.new(-0.5, -1.9, 0.2))
	move:Show(0.62, show)
	move:Left(0.4, "Support")
	move:Left(0.64, "Support")
	move:Sound(0.6, "MagIn")
	local knob = move:On("Handle", lever.at + Vector3.new(-PALM * 0.7, 0.03, 0))
	move:Move("Handle", 0, CFrame.identity)
	move:Move("Handle", 0.33, CFrame.identity)
	move:Move("Handle", 0.4, safe)
	move:Move("Handle", 0.74, safe)
	move:Move("Handle", 0.8, CFrame.identity, HARD)
	move:Left(0.72, knob)
	move:Left(0.82, knob)
	move:Sound(0.8, "Bolt")
	move:Show(0.74, { show[1], show[2] + 2, show[3] + 4 })
	move:Show(0.8, { show[1] - 2, show[2], show[3] }, Vector3.new(0, -0.03, -0.04), HARD)
	move:Left(1, "Support")
	move:Rest(1)
	return move:Finish()
end

function LauncherReloads.Rocket(weapon)
	local habit, mag = weapon.habit, weapon.mag
	local show = habit.show
	local move = MoveBuilder.New(weapon)
	move:Group("Rocket", { "Magazine" })
	-- It is held where its cone begins.
	local grab = mag.grab + Vector3.new(0, 0.04, 0.1)
	local hand = move:On("Rocket", grab)
	local inside = mag.size.X * 0.42
	move:Rest(0)
	move:Left(0, "Support")
	move:Show(0.14, show)
	local below = move:Belt() + Vector3.new(-0.3, -0.5, 0)
	local ahead = CFrame.new(0, 0, -inside)
	move:Gone("Rocket", 0, 0.28)
	move:Move("Rocket", 0.27, CFrame.new(below - grab) * around(grab, 50, 24, 0))
	move:Move("Rocket", 0.32, CFrame.new(below - grab) * around(grab, 50, 24, 0))
	move:Left(0.26, below)
	move:Left(0.322, hand)
	move:Move("Rocket", 0.5, CFrame.new(-0.05, -0.12, -0.08) * ahead * around(grab, 10, 8, 0))
	move:Move("Rocket", 0.57, ahead)
	move:Move("Rocket", 0.7, CFrame.new(0, 0, -0.06))
	move:Move("Rocket", 0.76, CFrame.identity, HARD)
	move:Sound(0.6, "Shell")
	move:Sound(0.76, "MagIn")
	move:Show(0.36, { show[1] - 2, show[2] + 1, show[3] })
	move:Show(0.57, show)
	move:Show(0.76, { show[1] + 2, show[2] - 1, show[3] + 2 }, Vector3.new(0, 0.02, 0.07), HARD)
	move:Left(0.78, hand)
	move:Left(1, "Support")
	move:Rest(1)
	return move:Finish()
end

return LauncherReloads
