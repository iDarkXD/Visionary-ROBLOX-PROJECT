--[[
	MagazineReloads (ModuleScript, client only)

	Reloading what takes a magazine: how each kind of magazine comes out and goes in, and what is
	pulled afterwards if the weapon was empty. Which one each weapon does, see WeaponHabits.

		MagazineReloads.Build(weapon, isEmpty) -> its move (see MoveBuilder)
]]

local MoveBuilder = require(script.Parent:WaitForChild("MoveBuilder"))

local MagazineReloads = {}

local HARD, QUICK = MoveBuilder.HARD, MoveBuilder.QUICK
local around = MoveBuilder.Around

local MAGAZINE = { "Magazine", "MagazineRound", "MagazineRounds" }
local FALL = 1.9 -- Studs that a magazine is seen falling.
local PALM = 0.07 -- From the middle of a hand to what it touches.

-- How each kind of magazine comes out: `loose`, free of its catch, and `clear`, out of the weapon.
-- And where the hand holds it.
local KINDS = {
	-- Straight down its well.
	straight = function(weapon)
		local mag = weapon.mag
		return CFrame.new(mag.axis * 0.05), CFrame.new(mag.axis * mag.size.Y * 0.62), mag.grab
	end,
	-- Hooked at the front: its bottom swings forward, and then it comes down.
	rock = function(weapon)
		local mag = weapon.mag
		return around(mag.front, 20), CFrame.new(0, -0.32, -0.16) * around(mag.front, 34), mag.grab
	end,
	-- Inside the grip: the palm pushes its base.
	grip = function(weapon)
		local mag = weapon.mag
		local base = mag.grab + mag.axis * (mag.size.Y * 0.14 + PALM)
		return CFrame.new(mag.axis * 0.05), CFrame.new(mag.axis * mag.size.Y * 1.1), base
	end,
	-- Lying on top (P90): its rear end is lifted, and it goes back and up.
	top = function(weapon)
		local mag = weapon.mag
		local rear = Vector3.new(0, mag.top.Y + PALM, mag.front.Z + mag.size.X * 0.72)
		return around(mag.front, -9), CFrame.new(-0.12, 0.3, 0.28) * around(mag.front, -16), rear
	end,
	-- On the left side.
	side = function(weapon)
		local mag = weapon.mag
		return CFrame.new(-0.06, 0, 0),
			CFrame.new(-mag.size.Z * 0.9, 0, 0),
			mag.grab - Vector3.new(mag.size.Z * 0.32, 0, 0)
	end,
	-- A tube under the barrel (Bizon): its front goes down, and then it slides forward.
	tube = function(weapon)
		local mag = weapon.mag
		local rear = Vector3.new(0, mag.top.Y, mag.front.Z + mag.size.X)
		return around(rear, -9), CFrame.new(0, -0.3, -0.45) * around(rear, -20), mag.grab
	end,
}

local function mix(from, to, share)
	return from + (to - from) * share
end

-- Taking the magazine out and putting another one in, between those times. Returns when the left
-- hand lets go of it.
local function swap(move, weapon, from, to)
	local habit = weapon.habit
	local show = habit.show
	local loose, clear, grab = KINDS[habit.mag](weapon)
	local late = habit.pace or 0
	local function at(share)
		return mix(from, to, share)
	end
	local reach, free, out = at(0.17 + late / 2), at(0.25 + late), at(0.35 + late)
	local down, up = at(0.5 + late), at(0.6 + late)
	local meet, seat, leave = at(0.78 + late / 2), at(0.87), at(1)
	local hand = move:On("Magazine", grab)
	local pitch, yaw, roll = show[1], show[2], show[3]

	move:Show(reach, show)
	local below = move:Belt()
	local falling = move:Seen(Vector3.new(0, -1, 0))
	-- In the hand, on the way up from the belt.
	local carried = CFrame.new(below - grab) * around(grab, 24, 10, 14)

	move:Move("Magazine", reach, CFrame.identity)
	move:Move("Magazine", free, loose, QUICK)
	move:Sound(free, "MagOut")
	if habit.drop then
		-- It falls on its own while the hand is already on its way to the next one.
		move:Show(free, { pitch + 2, yaw, roll - (habit.fling or 4) }, Vector3.new(0, 0.03, 0), QUICK)
		local fallen = mix(free, down, 0.8)
		move:Left(at(0.1), mix(weapon.support, below, 0.35))
		move:Left(mix(free, down, 0.55), below)
		move:Left(up, below)
		move:Move("Magazine", mix(free, fallen, 0.3), clear)
		move:Move("Magazine", fallen, CFrame.new(falling * FALL) * clear * around(weapon.mag.top, 40, 0, 12), HARD)
		move:Move("Magazine", fallen + 0.002, carried)
		move:Gone("Magazine", fallen, mix(fallen, up, 0.7))
	else
		move:Left(reach, hand)
		move:Show(free, { pitch - 2, yaw + 1, roll - 2 }, Vector3.new(0, -0.03, 0), QUICK)
		move:Move("Magazine", out, clear)
		move:Move("Magazine", down, carried)
		move:Gone("Magazine", down + 0.004, mix(down, up, 0.5))
	end
	move:Move("Magazine", up, carried)
	move:Left(up + 0.004, hand)
	move:Show(up, { pitch - 1, yaw + 1, roll - 1 })
	move:Move("Magazine", meet, clear)
	if habit.mag == "rock" or habit.mag == "top" or habit.mag == "tube" then
		-- Its hook first, and then the rest.
		move:Move("Magazine", mix(meet, seat, 0.6), loose)
	end
	move:Move("Magazine", seat, CFrame.identity, HARD)
	move:Sound(seat, "MagIn")
	local jolt = Vector3.new(0, habit.mag == "top" and -0.05 or 0.05, 0)
	move:Show(meet, { pitch, yaw, roll })
	move:Show(seat, { pitch + (habit.mag == "top" and -4 or 4), yaw - 1, roll + 3 }, jolt, HARD)
	move:Show(mix(seat, leave, 0.6), { pitch + 1, yaw, roll + 2 })

	if habit.pat then
		-- One more blow on its base, to be sure.
		local away = move:On("Magazine", grab + weapon.mag.axis * 0.2)
		local again = mix(seat, leave, 0.85)
		move:Left(seat + 0.004, hand)
		move:Left(mix(seat, again, 0.55), away)
		move:Left(again, hand, HARD)
		move:Show(again, { pitch + 3, yaw, roll + 3 }, jolt * 0.6, HARD)
	elseif habit.tug then
		-- It is pulled, to see that it holds.
		move:Left(leave, hand)
		move:Show(leave, { pitch - 3, yaw + 1, roll + 1 }, Vector3.new(0, -0.05, 0))
	else
		move:Left(mix(seat, leave, 0.5), hand)
	end
	return leave
end

------------------------------------------------------------------------------- What is pulled if it was empty

-- The names of what is pulled, and whether the bolt goes with it.
local HANDLES = { "SideCharger", "ChargingHandle", "BoltCarrier", "OpRod", "Slide" }

local function handleOf(weapon)
	local name = weapon.habit.handle
	for _, other in ipairs(HANDLES) do
		name = name or weapon.parts[other] and other
	end
	return weapon.parts[name or "Bolt"], name or "Bolt"
end

local function bolts(move, weapon, name)
	move:Group("Handle", name == "Slide" and { "Slide", "SightDots", "Sights", "RearSight", "FrontSight" } or { name })
	if name ~= "Bolt" and weapon.parts.Bolt then
		move:Group("Bolt", { "Bolt" })
	end
end

-- Pulling something back and letting go of it. hand: "Left" or "Right". lift: where the hand
-- comes from and goes to, from where it takes it.
local function rack(move, weapon, from, to, hand, lift)
	local habit = weapon.habit
	local part, name = handleOf(weapon)
	local work = habit.work
	bolts(move, weapon, name)
	local side = part.at.X > 0.04 and 1 or part.at.X < -0.04 and -1 or 0
	local grab = part.at + (side == 0 and Vector3.new(0, PALM, 0.03) or Vector3.new(side * PALM, 0.02, -0.02))
	local on = move:On("Handle", grab)
	local put = move[hand]
	local back = CFrame.new(0, 0, part.stroke)
	local take, pulled, freed = mix(from, to, 0.34), mix(from, to, 0.58), mix(from, to, 0.68)

	local clear = move:Clear(work, grab + Vector3.new(0, 0, part.stroke))
	move:Show(take, work, clear)
	move:Show(pulled, { work[1] + 4, work[2], work[3] + 2 }, clear + Vector3.new(0, 0, 0.07))
	put(move, mix(from, take, 0.6), grab + (lift or Vector3.new(side * 0.16, 0.1, -0.05)))
	put(move, take, on)
	move:Move("Handle", take, CFrame.identity)
	move:Move("Handle", pulled, back)
	move:Sound(pulled, "Bolt")
	if move:Has("Bolt") then
		local bolt = weapon.parts.Bolt
		local far = CFrame.new(0, 0, math.min(bolt.stroke, part.stroke))
		-- What stays open after the last shot is already back.
		move:Move("Bolt", habit.open and 0 or take, habit.open and far or CFrame.identity)
		move:Move("Bolt", pulled, far)
		if not habit.stays then
			move:Move("Bolt", freed, far)
			move:Move("Bolt", freed + 0.025, CFrame.identity, HARD)
		else
			move:Move("Bolt", 1, far)
		end
	end
	if habit.follow then
		-- The hand takes it back to its place.
		local home = mix(from, to, 0.86)
		move:Move("Handle", home, CFrame.identity)
		put(move, home, on)
		move:Show(home, work, clear)
	else
		move:Move("Handle", freed, back)
		move:Move("Handle", freed + 0.025, CFrame.identity, HARD)
		put(move, freed, grab + Vector3.new(0, 0, part.stroke))
		put(move, mix(freed, to, 0.45), grab + Vector3.new(side * 0.14, 0.06, part.stroke + 0.12))
		move:Show(freed + 0.03, { work[1] - 3, work[2], work[3] }, clear + Vector3.new(0, 0, -0.05), HARD)
	end
	if hand == "Right" then
		move:Left(from, "Support")
		move:Left(to, "Support")
		move:Right(mix(from, take, 0.1), "Grip")
		move:Right(to, "Grip")
	end
end

local ACTIONS = {
	-- With the left hand, or with the right one.
	left = function(move, weapon, from, to)
		rack(move, weapon, from, to, "Left")
	end,
	right = function(move, weapon, from, to)
		rack(move, weapon, from, to, "Right")
	end,
	-- The left hand goes over the top to a handle on the right side.
	over = function(move, weapon, from, to)
		rack(move, weapon, from, to, "Left", Vector3.new(-0.12, 0.28, -0.05))
	end,
	-- Or under the weapon, turned over.
	under = function(move, weapon, from, to)
		rack(move, weapon, from, to, "Left", Vector3.new(-0.05, -0.42, -0.1))
	end,
	-- The bolt stayed open: a slap on its catch, on the left side.
	catch = function(move, weapon, from, to)
		local work = weapon.habit.work
		local catch, bolt = weapon.parts.BoltCatch, weapon.parts.Bolt
		local point = catch.at + Vector3.new(-PALM, 0, 0)
		local ready, hit = mix(from, to, 0.42), mix(from, to, 0.6)
		local far = CFrame.new(0, 0, bolt.stroke)
		move:Group("Bolt", { "Bolt" })
		move:Move("Bolt", 0, far)
		move:Move("Bolt", hit, far)
		move:Move("Bolt", hit + 0.02, CFrame.identity, HARD)
		move:Sound(hit, "Bolt")
		move:Show(ready, work)
		move:Show(hit, { work[1] - 1, work[2] - 3, work[3] + 5 }, Vector3.new(0.03, 0, 0), HARD)
		move:Show(mix(hit, to, 0.5), { work[1] + 1, work[2], work[3] })
		move:Left(ready, point + Vector3.new(-0.3, 0.04, 0.08))
		move:Left(hit, point, HARD)
		move:Left(hit + 0.02, point)
	end,
	-- The slide stayed back: the right thumb lets it go.
	stop = function(move, weapon, from, to)
		local work = weapon.habit.work
		local slide = weapon.parts.Slide
		local hit = mix(from, to, 0.35)
		bolts(move, weapon, "Slide")
		local far = CFrame.new(0, 0, slide.stroke)
		move:Move("Handle", 0, far)
		move:Move("Handle", hit, far)
		move:Move("Handle", hit + 0.025, CFrame.identity, HARD)
		move:Sound(hit, "Slide")
		move:Show(mix(from, hit, 0.7), work)
		move:Show(hit + 0.03, { work[1] - 5, work[2], work[3] }, Vector3.new(0, -0.02, -0.05), HARD)
		move:Left(hit, "Support")
		move:Left(to, "Support")
	end,
	-- Or the left hand takes it from above and pulls it a little more.
	slide = function(move, weapon, from, to)
		-- Turned to the left, so that the arm does not cover it.
		local work = weapon.habit.work
		work = { work[1] + 10, work[2] + 30, work[3] - 6 }
		local slide = weapon.parts.Slide
		local take, pulled = mix(from, to, 0.4), mix(from, to, 0.58)
		bolts(move, weapon, "Slide")
		local held = weapon.habit.shut and CFrame.identity or CFrame.new(0, 0, slide.stroke)
		local far = CFrame.new(0, 0, slide.stroke + 0.03)
		local grab = slide.at + Vector3.new(-0.02, PALM * 0.6, 0)
		move:Move("Handle", 0, held)
		move:Move("Handle", take, held)
		move:Move("Handle", pulled, far)
		move:Move("Handle", pulled + 0.025, CFrame.identity, HARD)
		move:Sound(pulled, "Slide")
		local clear = move:Clear(work, grab + Vector3.new(0, 0, slide.stroke))
		move:Show(take, work, clear)
		move:Show(pulled, { work[1] + 3, work[2], work[3] }, clear + Vector3.new(0, 0, -0.05))
		move:Show(pulled + 0.04, { work[1] - 4, work[2], work[3] }, clear + Vector3.new(0, 0, -0.08), HARD)
		move:Left(mix(from, take, 0.6), grab + Vector3.new(-0.2, 0.12, 0.08))
		move:Left(take, move:On("Handle", grab))
		move:Left(pulled, grab + Vector3.new(0, 0, slide.stroke + 0.03))
		move:Left(mix(pulled, to, 0.4), grab + Vector3.new(-0.08, 0.1, slide.stroke + 0.28), QUICK)
	end,
	-- A bolt with a knob: up, back, forward and down, with the right hand.
	bolt = function(move, weapon, from, to)
		local work = weapon.habit.work
		local bolt = weapon.parts.Bolt
		local up = around(bolt.pivot, 0, 0, 58)
		local far = CFrame.new(0, 0, bolt.stroke) * up
		local take, lifted, back = mix(from, to, 0.2), mix(from, to, 0.32), mix(from, to, 0.5)
		local forward, down = mix(from, to, 0.7), mix(from, to, 0.82)
		move:Group("Handle", { "Bolt" })
		move:Move("Handle", take, CFrame.identity)
		move:Move("Handle", lifted, up)
		move:Move("Handle", back, far)
		move:Move("Handle", mix(back, forward, 0.2), far)
		move:Move("Handle", forward, up, HARD)
		move:Move("Handle", down, CFrame.identity)
		move:Sound(back, "Bolt")
		move:Sound(down, "Bolt")
		move:Show(take, work)
		move:Show(lifted, { work[1], work[2], work[3] - 6 })
		move:Show(back, { work[1] + 4, work[2] - 1, work[3] - 3 }, Vector3.new(0, 0.01, 0.07))
		move:Show(forward, { work[1] - 2, work[2], work[3] - 3 }, Vector3.new(0, 0, -0.05), HARD)
		move:Show(down, { work[1], work[2], work[3] + 5 })
		move:Right(mix(from, take, 0.1), "Grip")
		move:Right(take, move:On("Handle", bolt.at + Vector3.new(PALM * 0.6, 0, 0)))
		move:Right(down, move:On("Handle", bolt.at + Vector3.new(PALM * 0.6, 0, 0)))
		move:Right(to, "Grip")
		move:Left(from, "Support")
		move:Left(to, "Support")
	end,
}

-- The bolt is locked open before the magazine is changed, and let go with a slap afterwards.
local function lockOpen(move, weapon, from, to)
	local part, name = handleOf(weapon)
	local work = weapon.habit.work
	bolts(move, weapon, name)
	local grab = part.at + Vector3.new(-PALM, 0.02, -0.02)
	local back = CFrame.new(0, 0, part.stroke) * around(part.pivot, 0, 0, -26)
	local take, pulled = mix(from, to, 0.5), mix(from, to, 0.85)
	move:Show(take, work)
	move:Show(pulled, { work[1] + 4, work[2], work[3] - 3 }, Vector3.new(0, 0, 0.06))
	move:Left(take, move:On("Handle", grab))
	move:Left(to, move:On("Handle", grab))
	move:Move("Handle", take, CFrame.identity)
	move:Move("Handle", mix(take, pulled, 0.8), CFrame.new(0, 0, part.stroke))
	move:Move("Handle", pulled, back)
	move:Sound(pulled, "Bolt")
	if move:Has("Bolt") then
		move:Move("Bolt", take, CFrame.identity)
		move:Move("Bolt", mix(take, pulled, 0.8), CFrame.new(0, 0, part.stroke))
	end
	return back, grab
end

local function slap(move, weapon, from, to, back, grab)
	local part = handleOf(weapon)
	local work = weapon.habit.work
	local ready, hit = mix(from, to, 0.45), mix(from, to, 0.62)
	local point = back * grab
	move:Move("Handle", hit, back)
	move:Move("Handle", hit + 0.025, CFrame.identity, HARD)
	if move:Has("Bolt") then
		move:Move("Bolt", hit, CFrame.new(0, 0, part.stroke))
		move:Move("Bolt", hit + 0.025, CFrame.identity, HARD)
	end
	move:Sound(hit, "Bolt")
	move:Show(ready, work)
	move:Show(hit + 0.01, { work[1] - 5, work[2] - 1, work[3] + 3 }, Vector3.new(0, -0.04, -0.03), HARD)
	move:Left(ready, point + Vector3.new(-0.12, 0.42, 0.05))
	move:Left(hit, point + Vector3.new(0, 0.05, 0), HARD)
	move:Left(mix(hit, to, 0.35), point + Vector3.new(-0.05, -0.12, -0.05), QUICK)
end

function MagazineReloads.Build(weapon, isEmpty)
	local habit = weapon.habit
	local move = MoveBuilder.New(weapon)
	move:Group("Magazine", MAGAZINE)
	move:Rest(0)
	move:Left(0, "Support")
	if not isEmpty or not habit.act then
		swap(move, weapon, 0, 0.8)
	elseif habit.act == "slap" then
		local back, grab = lockOpen(move, weapon, 0, 0.2)
		swap(move, weapon, 0.18, 0.72)
		slap(move, weapon, 0.72, 0.9, back, grab)
	else
		local quick = habit.act == "stop" or habit.act == "catch"
		local done = habit.act == "bolt" and 0.58 or quick and 0.7 or 0.62
		swap(move, weapon, 0, done)
		ACTIONS[habit.act](move, weapon, done, quick and 0.88 or 0.92)
	end
	move:Left(1, "Support")
	move:Rest(1)
	return move:Finish()
end

return MagazineReloads
