--[[
	BeltReloads (ModuleScript, client only)

	Reloading machine guns: the cover is opened, the box is changed, the belt is laid on the tray, the
	cover is slammed shut and the bolt is pulled. The box is taken with the hand of its side.

		BeltReloads.Build(weapon) -> its move (see MoveBuilder)
]]

local MoveBuilder = require(script.Parent:WaitForChild("MoveBuilder"))

local BeltReloads = {}

local HARD, QUICK = MoveBuilder.HARD, MoveBuilder.QUICK
local around = MoveBuilder.Around

local COVER = 72 -- Degrees that it opens.
local PALM = 0.07
local BELT_RIGHT = Vector3.new(0.75, -1.05, 0.55) -- Where the right hand goes for a box, from the handle.
local CHARGE_SECONDS = 0.14 -- Share of the time that it takes to pull the bolt.

local function charge(move, weapon, from)
	local part = weapon.parts.ChargingHandle
	local work = weapon.habit.work
	local grab = move:On("Handle", part.at + Vector3.new(PALM, 0, -0.02))
	local take, back = from + CHARGE_SECONDS * 0.35, from + CHARGE_SECONDS * 0.65
	local home = from + CHARGE_SECONDS * 0.9
	move:Show(take, work)
	move:Show(back, { work[1] + 3, work[2], work[3] + 2 }, Vector3.new(0, 0, 0.08))
	move:Show(home, { work[1] - 2, work[2], work[3] }, Vector3.new(0, 0, -0.04))
	move:Right(from, "Grip")
	move:Right(take, grab)
	move:Right(home, grab)
	move:Right(from + CHARGE_SECONDS * 1.25, "Grip")
	move:Move("Handle", take, CFrame.identity)
	move:Move("Handle", back, CFrame.new(0, 0, part.stroke))
	move:Move("Handle", home, CFrame.identity, HARD)
	if weapon.parts.Bolt then
		move:Move("Bolt", take, CFrame.identity)
		move:Move("Bolt", back, CFrame.new(0, 0, weapon.parts.Bolt.stroke))
		move:Move("Bolt", 1, CFrame.new(0, 0, weapon.parts.Bolt.stroke)) -- It shoots from an open bolt.
	end
	move:Sound(back, "Bolt")
	move:Left(from, "Support")
	move:Left(from + CHARGE_SECONDS, "Support")
end

function BeltReloads.Build(weapon)
	local habit, parts, mag = weapon.habit, weapon.parts, weapon.mag
	local show = habit.show
	local move = MoveBuilder.New(weapon)
	move:Group("Magazine", { "Magazine" })
	move:Group("Belt", { "Belt" })
	move:Group("Cover", { "FeedCover" })
	move:Group("Handle", { "ChargingHandle" })
	move:Group("Bolt", { "Bolt" })
	move:Rest(0)
	move:Left(0, "Support")

	-- What the bolt takes, at the beginning or at the end, leaves the rest of the time for the box.
	local start = habit.charge == "first" and 0.16 or 0.02
	local finish = habit.charge == "first" and 0.92 or 0.78
	if habit.charge == "first" then
		charge(move, weapon, 0.03)
	else
		charge(move, weapon, 0.79)
	end
	local function at(share)
		return start + (finish - start) * share
	end

	-- The cover, always with the left hand.
	local cover = parts.FeedCover
	local open = around(cover.pivot, cover.pivot.Z < cover.at.Z and -COVER or COVER)
	local latch = move:On("Cover", cover.at + Vector3.new(-0.02, PALM * 0.7, 0))
	move:Show(at(0.08), show)
	move:Left(at(0.09), latch)
	move:Move("Cover", at(0.1), CFrame.identity)
	move:Move("Cover", at(0.18), open)
	move:Show(at(0.18), { show[1] + 3, show[2], show[3] }, Vector3.new(0, -0.02, 0.02))
	move:Left(at(0.17), latch)

	-- The box.
	local isRight = habit.box == "Right"
	local put = isRight and move.Right or move.Left
	local grab = mag.grab
	local hand = move:On("Magazine", grab)
	local clear = CFrame.new(mag.axis * mag.size.Y * 0.85)
	move:Show(at(0.28), { show[1], show[2] + (isRight and -4 or 4), show[3] })
	local below = isRight and BELT_RIGHT or move:Belt()
	local carried = CFrame.new(below - grab) * around(grab, 14, 0, isRight and -10 or 10)
	if isRight then
		move:Left(at(0.26), "Support")
		move:Left(at(0.62), "Support")
		move:Right(at(0.18), "Grip")
	end
	put(move, at(0.28), hand)
	move:Move("Magazine", at(0.29), CFrame.identity)
	move:Move("Magazine", at(0.32), CFrame.new(mag.axis * 0.06), QUICK)
	move:Sound(at(0.32), "MagOut")
	move:Move("Magazine", at(0.38), clear)
	move:Move("Magazine", at(0.46), carried)
	move:Gone("Magazine", at(0.465), at(0.5))
	move:Move("Magazine", at(0.53), carried)
	move:Move("Magazine", at(0.61), clear)
	move:Move("Magazine", at(0.67), CFrame.identity, HARD)
	move:Sound(at(0.67), "MagIn")
	move:Show(at(0.38), { show[1] - 2, show[2], show[3] - 2 }, Vector3.new(0, 0.03, 0))
	move:Show(at(0.61), show)
	move:Show(at(0.67), { show[1] + 3, show[2], show[3] + 2 }, Vector3.new(0, 0.05, 0), HARD)
	put(move, at(0.68), hand)

	-- The belt goes with the old box, and that of the new one is laid on the tray.
	local aside = mag.grab.X > 0.05 and 0.16 or -0.16
	local hanging = CFrame.new(aside, -0.2, 0.02) * around(parts.Belt.at, 0, 0, aside > 0 and -50 or 50)
	local link = move:On("Belt", parts.Belt.at + Vector3.new(aside * 0.4, PALM * 0.6, 0))
	move:Move("Belt", at(0.32), CFrame.identity)
	move:Move("Belt", at(0.38), clear)
	move:Move("Belt", at(0.39), hanging)
	move:Gone("Belt", at(0.38), at(0.7))
	move:Move("Belt", at(0.74), hanging)
	move:Move("Belt", at(0.82), CFrame.identity)
	move:Left(at(0.74), link)
	move:Left(at(0.82), link)
	move:Sound(at(0.82), "Shell")
	move:Show(at(0.8), { show[1] + 2, show[2], show[3] })
	if isRight then
		put(move, at(0.76), "Grip")
	end

	-- And shut.
	move:Move("Cover", at(0.9), open)
	move:Move("Cover", at(0.95), CFrame.identity, HARD)
	move:Left(at(0.89), latch)
	move:Left(at(0.96), latch)
	move:Sound(at(0.95), "Slide")
	move:Show(at(0.89), show)
	move:Show(at(0.95), { show[1] - 4, show[2], show[3] }, Vector3.new(0, -0.06, 0), HARD)

	move:Left(1, "Support")
	move:Rest(1)
	return move:Finish()
end

return BeltReloads
