--[[
	WeaponHandling (ModuleScript, client only)

	How each weapon is reloaded and aimed with, each one its own way: its own habits (WeaponHabits) on
	its own measures (WeaponShapes), so that the hands go to where its magazine, its bolt and its stock
	are. HoldPoses hands these moves out, and ViewModel and BodyAnimator play them.

		WeaponHandling.Hold(itemId, base) -> `base` (one of HoldPoses) as it is for that weapon, or as
			it was if this knows nothing of it
		WeaponHandling.Reload(itemId, base, isEmpty) -> its move to reload it (see MoveBuilder), or nil
		WeaponHandling.Fade(held, name, aim) -> how much that piece fades away while aiming, from 0 to 1
		WeaponHandling.Has(itemId) -> whether it knows how to handle that weapon
		WeaponHandling.Support(held) -> where the left hand holds it, from its handle; nil if it is not known

		local state = WeaponHandling.New()  -- For whoever shows it. Every frame:
		local pose = WeaponHandling.Step(state, held, move, seconds, deltaTime)
			pose.moved[part name] = CFrame, from the handle, to put before where the part is in it
			pose.gone[part name]  = whether it is out of sight
			The moves to use up food or medicine (see SupplyUses) are played like this too.
			pose.left, pose.right = where the hands are, from the handle, while there is a move
		WeaponHandling.Raise(state, held, aim, deltaTime) -> what to put after the pose of the weapon on
			its way to the eye and back. aim: from 0 to 1
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local HeldItem = require(Shared:WaitForChild("HeldItem"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Keyframes = require(script.Parent.Parent:WaitForChild("Keyframes"))
local BeltReloads = require(script.Parent:WaitForChild("BeltReloads"))
local LauncherReloads = require(script.Parent:WaitForChild("LauncherReloads"))
local MagazineReloads = require(script.Parent:WaitForChild("MagazineReloads"))
local RoundReloads = require(script.Parent:WaitForChild("RoundReloads"))
local WeaponHabits = require(script.Parent:WaitForChild("WeaponHabits"))
local WeaponShapes = require(script.Parent:WaitForChild("WeaponShapes"))

local WeaponHandling = {}

local AIM = HeldItem.AIM
local EYE_ROOM, FARTHEST = 0.16, 1.9 -- Studs, over what the weapon asks for from the eye to its sight.
local STOCKS = { "^Stock", "^Cheek", "^Butt", "^Shoulder" } -- What is in front of the eye if it is as high as the sight.
local SHOULDER = Vector3.new(0.5, 0.3, -0.19) -- Where the end of the stock goes, from the chest.
local PISTOL_SIGHT = 0.16 -- How high the sight of what has no stock is, from the chest.
local TURN_OUTSIDE = 12 -- Degrees more to the left, seen from outside, for the left hand to get there.
local ENTER, LEAVE = 30, 20 -- How fast the pieces go to where a move wants them, and back.
local ENTER_SECONDS = 0.15
local AIMED = 0.985 -- It has got to the eye.
local SETTLE_RATE, SETTLE_SPEED = 9, 19

local weapons = {} -- [itemId] = what the moves are made from, or false

local function pointOf(weapon, place)
	return AIM * (place * weapon.scale - weapon.grip)
end

local function partOf(weapon, part)
	return { at = pointOf(weapon, part.at), pivot = pointOf(weapon, part.pivot), stroke = part.stroke * weapon.scale }
end

local function weaponOf(itemId)
	if weapons[itemId] ~= nil then
		return weapons[itemId] or nil
	end
	local item = ItemCatalog.ITEMS[itemId]
	local shape, own = WeaponShapes[itemId], WeaponHabits.WEAPONS[itemId]
	local class = item and item.class and WeaponHabits.CLASSES[item.class]
	if not (shape and own and class and item.grip) then
		weapons[itemId] = false
		return nil
	end
	local habit = table.clone(class)
	for name, value in pairs(own) do
		habit[name] = value
	end
	local weapon = { habit = habit, scale = HeldItem.WEAPON_SCALE * (item.scale or 1) }
	weapon.grip = item.grip * weapon.scale
	weapon.support = pointOf(weapon, habit.support or item.support or item.grip)
	weapon.sight = pointOf(weapon, item.sight)
	weapon.butt = pointOf(weapon, shape.butt)
	weapon.eye, weapon.stock, weapon.over = shape.eye, shape.stock or math.huge, shape.over or 0
	weapon.parts = {}
	for name, part in pairs(shape.parts or {}) do
		weapon.parts[name] = partOf(weapon, part)
	end
	local mag = shape.mag
	if mag then
		weapon.mag = {
			axis = AIM * mag.axis,
			grab = pointOf(weapon, mag.grab),
			top = pointOf(weapon, mag.top),
			front = pointOf(weapon, mag.front),
			size = mag.size * weapon.scale,
		}
	end
	weapon.focus = pointOf(weapon, item.feed)
	weapon.target, weapon.outside, weapon.turnOutside = habit.target, habit.outside, TURN_OUTSIDE
	weapons[itemId] = weapon
	return weapon
end

------------------------------------------------------------------------------- The moves of each one

-- How far its sight is from the eye: enough for its rear not to cover the view.
local function eyeOf(weapon)
	local habit = weapon.habit
	local distance = math.clamp(weapon.eye + EYE_ROOM, habit.eye, math.max(FARTHEST, habit.eye))
	return habit.near or distance
end

function WeaponHandling.Hold(itemId, base)
	local weapon = weaponOf(itemId)
	if not weapon or not base then
		return base
	end
	weapon.holds = weapon.holds or {}
	local hold = weapon.holds[base]
	if not hold then
		hold = table.clone(base)
		hold.sightAt = base.sightAt and eyeOf(weapon)
		hold.body = table.clone(base.body)
		local aim = base.body.aim
		if base.points or not aim then
			hold.body = base.body
		elseif weapon.butt.Z > 0.35 then
			hold.body.aim = CFrame.new(SHOULDER.X, SHOULDER.Y - weapon.butt.Y, SHOULDER.Z - weapon.butt.Z)
		else
			hold.body.aim = CFrame.new(aim.X, PISTOL_SIGHT - weapon.sight.Y, aim.Z)
		end
		weapon.holds[base] = hold
	end
	return hold
end

-- The eye may be inside a stock that is as high as the sight: it fades away while aiming.
function WeaponHandling.Fade(held, name, aim)
	local weapon = aim > 0 and weaponOf(held:GetAttribute("ItemId"))
	if weapon and weapon.stock < eyeOf(weapon) then
		for _, stock in ipairs(STOCKS) do
			if name:find(stock) then
				return math.clamp(aim * 2 - 0.8, 0, 1)
			end
		end
	end
	return 0
end

function WeaponHandling.Reload(itemId, base, isEmpty)
	local weapon = weaponOf(itemId)
	if not weapon then
		return nil
	end
	weapon.hold = base
	local habit = weapon.habit
	local kind = habit.reload or "Magazine"
	isEmpty = kind == "Magazine" and isEmpty and habit.act ~= nil
	local name = isEmpty and "whenEmpty" or "whenNot"
	if weapon[name] == nil then
		if kind == "Magazine" then
			weapon[name] = MagazineReloads.Build(weapon, isEmpty)
		elseif kind == "Belt" then
			weapon[name] = BeltReloads.Build(weapon)
		else
			weapon[name] = (RoundReloads[kind] or LauncherReloads[kind])(weapon)
		end
	end
	return weapon[name]
end

function WeaponHandling.Has(itemId)
	return weaponOf(itemId) ~= nil
end

function WeaponHandling.Support(held)
	local weapon = weaponOf(held:GetAttribute("ItemId"))
	local habit = weapon and weapon.habit
	return habit and habit.support and weapon.support or held:GetAttribute("Support")
end

------------------------------------------------------------------------------- Showing them

function WeaponHandling.New()
	return { moved = {}, gone = {}, sure = 0, aim = 0, settled = math.huge }
end

local function handAt(track, frames, support, seconds)
	local from, to, progress = Keyframes.Between(track, seconds)
	local function placeOf(place)
		if typeof(place) == "Vector3" then
			return place
		elseif place == "Support" then
			return support
		elseif place == "Grip" then
			return Vector3.zero
		end
		return (frames[place.group] or CFrame.identity) * place.point
	end
	return placeOf(from):Lerp(placeOf(to), progress)
end

function WeaponHandling.Step(state, held, move, seconds, deltaTime)
	local pose = { moved = state.moved, inHand = {}, gone = {} }
	if not (move and move.groups) then
		-- Whatever it was doing, everything goes back to its place.
		state.sure = 0
		local amount = 1 - math.exp(-LEAVE * deltaTime)
		for name, frame in pairs(state.moved) do
			frame = frame:Lerp(CFrame.identity, amount)
			local _, angle = frame:ToAxisAngle()
			state.moved[name] = (frame.Position.Magnitude > 0.004 or math.abs(angle) > 0.01) and frame or nil
		end
		return pose
	end
	state.sure += deltaTime / ENTER_SECONDS
	local amount = state.sure >= 1 and 1 or 1 - math.exp(-ENTER * deltaTime)
	local frames = {}
	for groupName, group in pairs(move.groups) do
		local frame = Keyframes.At(group.track, seconds)
		frames[groupName] = frame
		local isGone = false
		for _, span in ipairs(group.gone) do
			isGone = isGone or seconds >= span[1] and seconds < span[2]
		end
		for _, name in ipairs(group.pieces) do
			state.moved[name] = (state.moved[name] or CFrame.identity):Lerp(frame, amount)
			pose.gone[name] = isGone or nil
		end
	end
	pose.left = move.left and handAt(move.left, frames, WeaponHandling.Support(held) or Vector3.zero, seconds)
	pose.right = move.right and handAt(move.right, frames, Vector3.zero, seconds)
	pose.sure = amount
	return pose
end

local function offset(values, amount)
	return CFrame.new(values[1] * amount, values[2] * amount, values[3] * amount)
		* CFrame.fromOrientation(
			math.rad(values[4] * amount),
			math.rad(values[5] * amount),
			math.rad(values[6] * amount)
		)
end

function WeaponHandling.Raise(state, held, aim, deltaTime)
	local weapon = weaponOf(held:GetAttribute("ItemId"))
	if not weapon then
		return CFrame.identity
	end
	if math.abs(aim - state.aim) > 1e-4 then
		state.rising = aim > state.aim
	end
	if aim >= AIMED and state.aim < AIMED then
		state.settled = 0
	end
	state.aim = aim
	state.settled += deltaTime
	local habit = weapon.habit
	-- One way and the other meet at both ends, so it can turn around at any moment.
	state.way = (state.way or 0) + ((state.rising and 1 or 0) - (state.way or 0)) * (1 - math.exp(-18 * deltaTime))
	local amount = math.sin(math.clamp(aim, 0, 1) * math.pi)
	local frame = offset(habit.lower, amount):Lerp(offset(habit.raise, amount), state.way)
	if aim >= AIMED and state.settled < 0.6 then
		local swing = math.exp(-SETTLE_RATE * state.settled) * math.sin(SETTLE_SPEED * state.settled)
		frame *= CFrame.Angles(math.rad(-habit.settle * swing), 0, math.rad(habit.settle * 0.6 * swing))
	end
	-- Its own sights would cover what it aims at; the glass of an accessory does not.
	local over = held:GetAttribute("Window") and 0 or weapon.over
	return CFrame.new(0, -over * math.clamp(aim, 0, 1), 0) * frame
end

return WeaponHandling
