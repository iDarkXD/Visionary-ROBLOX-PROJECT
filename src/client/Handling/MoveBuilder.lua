--[[
	MoveBuilder (ModuleScript, client only)

	Writes down the move to reload one weapon, for WeaponHandling to play it: where the weapon is,
	where each hand is and what the pieces of the weapon do, all of it from the measures of that weapon
	(see WeaponShapes). Times go from 0 to 1, when it ends.

		local move = MoveBuilder.New(weapon)
		move:Group("Magazine", { "Magazine", "MagazineRound" })  -- Pieces that move together.
		move:Rest(0)                                   -- As it is held.
		move:Show(0.2, { 16, 12, -28 })                -- Turned (pitch, yaw, roll), with its focus in sight.
		move:Left(0.2, move:On("Magazine", point))     -- That hand is there, and goes with that group.
		move:Move("Magazine", 0.3, cframe, Keyframes.HARD)
		move:Gone("Magazine", 0.4, 0.5)                -- Out of sight in between.
		move:Sound(0.3, "MagOut")
		move:Finish() -> { soft, view, body, left, right?, groups, sounds }

	Everything about the weapon is seen from its handle: X to the right, Y up, -Z to the muzzle.
]]

local Keyframes = require(script.Parent.Parent:WaitForChild("Keyframes"))

local MoveBuilder = {}
MoveBuilder.__index = MoveBuilder

local RIGHT_SHOULDER = Vector3.new(0.72, -1.1, 0.1) -- In first person (see ViewModel).
local RIGHT_REACH = 2.3
local BELT = Vector3.new(-0.62, -1.42, -0.62) -- Where the left hand goes for more, seen from the eyes.
local NEAREST_HAND = 1.2 -- Studs from the eyes to a hand that pulls something (see Clear).
local NEAREST_GRIP = 1 -- And to the one that holds the weapon.
local NEARER = 0.75 -- Seen from outside, how much of each turn there is.

local function turned(angles)
	return CFrame.fromOrientation(math.rad(angles[1]), math.rad(angles[2]), math.rad(angles[3]))
end

-- weapon: see WeaponHandling. Its `focus` is the point of it to be seen, `target` where that is from
-- the eyes and `outside` where it is from the chest.
function MoveBuilder.New(weapon)
	return setmetatable({
		weapon = weapon,
		view = {},
		body = {},
		left = {},
		right = {},
		groups = {},
		sounds = {},
		shown = nil, -- The last way it was shown, seen from the eyes.
	}, MoveBuilder)
end

function MoveBuilder:Group(name, pieces)
	self.groups[name] = { pieces = pieces, track = {}, gone = {} }
end

function MoveBuilder:Has(name)
	return self.groups[name] ~= nil
end

function MoveBuilder:On(group, point)
	return { group = group, point = point }
end

function MoveBuilder:Rest(time)
	local hold = self.weapon.hold
	table.insert(self.view, { time, hold.view.rest })
	table.insert(self.body, { time, hold.body.rest })
end

-- How much farther it has to be shown, turned that way, for that point of it not to be too near the
-- eyes: a hand there would cover the screen.
function MoveBuilder:Clear(angles, point)
	local weapon = self.weapon
	local place = weapon.target + turned(angles) * (point - weapon.focus)
	return Vector3.new(0, 0, math.min(0, -NEAREST_HAND - place.Z))
end

-- angles: { pitch, yaw, roll } in degrees. push: how far from there it is, a Vector3 or nil.
function MoveBuilder:Show(time, angles, push, easing)
	local weapon = self.weapon
	local rotation = turned(angles)
	push = push or Vector3.zero
	local place = weapon.target + push - rotation * weapon.focus
	place += Vector3.new(0, 0, math.min(0, -NEAREST_GRIP - place.Z))
	-- Not so far that the right hand does not get to it.
	local offset = place - RIGHT_SHOULDER
	if offset.Magnitude > RIGHT_REACH then
		place = RIGHT_SHOULDER + offset.Unit * RIGHT_REACH
	end
	self.shown = CFrame.new(place) * rotation
	table.insert(self.view, { time, self.shown, easing })
	local outside = turned({ angles[1] * NEARER, angles[2] * NEARER + weapon.turnOutside, angles[3] * NEARER })
	table.insert(self.body, { time, CFrame.new(weapon.outside + push - outside * weapon.focus) * outside, easing })
end

-- Where the left hand takes more ammo from, the way that the weapon was last shown.
function MoveBuilder:Belt()
	return self.shown:PointToObjectSpace(BELT)
end

-- Down, and any other direction seen from the eyes, the way that the weapon was last shown.
function MoveBuilder:Seen(direction)
	return self.shown:VectorToObjectSpace(direction)
end

function MoveBuilder:Left(time, place, easing)
	table.insert(self.left, { time, place, easing })
end

function MoveBuilder:Right(time, place, easing)
	if #self.right == 0 and time > 0 then
		self.right[1] = { 0, "Grip" }
	end
	table.insert(self.right, { time, place, easing })
end

function MoveBuilder:Move(group, time, cframe, easing)
	table.insert(self.groups[group].track, { time, cframe, easing })
end

function MoveBuilder:Gone(group, from, to)
	table.insert(self.groups[group].gone, { from, to })
end

function MoveBuilder:Sound(time, name)
	table.insert(self.sounds, { time, name })
end

-- By time, and those of the same time as they were written down.
local function sorted(track)
	local order = {}
	for i, key in ipairs(track) do
		order[key] = i
	end
	table.sort(track, function(a, b)
		return a[1] < b[1] or a[1] == b[1] and order[a] < order[b]
	end)
	return track
end

function MoveBuilder:Finish()
	local groups = {}
	for name, group in pairs(self.groups) do
		if #group.track > 0 or #group.gone > 0 then
			if #group.track == 0 then
				group.track[1] = { 0, CFrame.identity }
			end
			sorted(group.track)
			groups[name] = group
		end
	end
	return {
		soft = true,
		view = sorted(self.view),
		body = sorted(self.body),
		left = sorted(self.left),
		right = #self.right > 0 and sorted(self.right) or nil,
		groups = groups,
		sounds = sorted(self.sounds),
	}
end

-- A turn around a point.
function MoveBuilder.Around(point, x, y, z)
	return CFrame.new(point)
		* CFrame.fromOrientation(math.rad(x or 0), math.rad(y or 0), math.rad(z or 0))
		* CFrame.new(-point)
end

MoveBuilder.HARD, MoveBuilder.QUICK = Keyframes.HARD, Keyframes.QUICK

return MoveBuilder
