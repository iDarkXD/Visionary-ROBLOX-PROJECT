--[[
	HoldPoses (ModuleScript, client only)

	How each kind of thing is held in the hands, and the moves made with it. Positions are of its
	handle, where the right hand is, pointing to -Z; the arms follow on their own. Distances are
	in studs and angles in degrees. A pose has two versions:

		body   seen from outside, from the middle of the chest (BodyAnimator)
		view   seen from the eyes, from the camera (ViewModel)

	Fields of each hold:
		body, view     { rest, run, aim?, low? }: calm, running, after attacking, lying down
		twoHands       the left hand holds it too
		twist          how much the torso turns, so that the left hand gets there
		attack, use    the moves: { body, torso?, view, loop?, hit? }, tracks of Keyframes. `hit`:
		               when an attack hits, since it starts
		reload         another one, to reload. Its times are not seconds: 1 is when it ends
		reloadOne      to put in just one shot, for the weapons that take them one by one
		kick           how much it jumps when it shoots, for those that shoot
		sightAt        how far from the eye its sight is while aiming with it, for those too
		points         it always points where they look, seen from outside
		under          how far below it the hands are, seen from outside, for it to be seen

	The moves to reload have besides:
		left           where the left hand goes, from the handle, or the name of a point of HeldItem
		out            since when and until when the magazine is in that hand
		sounds         { when, a name of Effects }...
		soft           it may start from any position
	And those of SupplyUses:
		head           how the neck turns, a track
		wide           times farther from the handle that the hands and the pieces are, seen from outside

	HoldPoses.MoveOf(hold, character, attackedAt, heldSince) -> the move being made with it, if
	any, and the seconds since it started. The last two are times of os.clock.
	HoldPoses.Of(held) -> the hold of that model: with what is its own, if it is a weapon (see WeaponHandling)
		or something that is used up (see SupplyUses)
	HoldPoses.ReloadOf(itemId, character) -> its move to reload that item, and the seconds it takes; or nil
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CrateTiming = require(Shared:WaitForChild("CrateTiming"))
local HeldItem = require(Shared:WaitForChild("HeldItem"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Perks = require(Shared:WaitForChild("Perks"))
local Keyframes = require(script.Parent:WaitForChild("Keyframes"))
local SupplyUses = require(script.Parent:WaitForChild("Handling"):WaitForChild("SupplyUses"))
local WeaponHandling = require(script.Parent:WaitForChild("Handling"):WaitForChild("WeaponHandling"))

local HARD, QUICK = Keyframes.HARD, Keyframes.QUICK

local HoldPoses = {}

local function at(x, y, z, pitch, yaw, roll)
	return CFrame.new(x, y, z) * CFrame.fromOrientation(math.rad(pitch or 0), math.rad(yaw or 0), math.rad(roll or 0))
end

-- Of the torso, around the hips.
local function lean(pitch, yaw, roll)
	return at(0, 0, 0, pitch, yaw, roll)
end

-- Breaking a crate open: some blows and then pulling with it.
local function crowbarTrack(ready, raised, struck, hooked, pulled)
	local track = { { 0, ready } }
	for _, blow in ipairs(CrateTiming.BLOWS) do
		table.insert(track, { blow - 0.15, raised })
		table.insert(track, { blow, struck, HARD })
		table.insert(track, { blow + 0.1, struck })
	end
	for _, pull in ipairs(CrateTiming.PULLS) do
		table.insert(track, { pull - 0.22, hooked })
		table.insert(track, { pull, pulled, QUICK })
	end
	return track
end

-- Where the left hand is if what it holds does not say.
local SUPPORT = Vector3.new(-0.1, -0.1, 0)

-- To reload: where that hand goes for more ammo...
local BELT = Vector3.new(-0.5, -1.5, 0.5)
-- ...and the way there with the magazine and back with another. `pulled`: right out of the weapon.
local function changeMagazine(pulled, ...)
	return {
		{ 0, "Support" },
		{ 0.15, "Feed" },
		{ 0.2, "Feed" },
		{ 0.28, pulled },
		{ 0.36, BELT },
		{ 0.46, BELT },
		{ 0.57, pulled },
		{ 0.63, "Feed", HARD },
		{ 0.7, "Feed" },
		...,
	}
end
local RELOAD_OUT = { 0.2, 0.66 }
local RELOAD_SOUNDS = { { 0.2, "MagOut" }, { 0.63, "MagIn" }, { 0.84, "Bolt" } }

HoldPoses.Long = {
	twoHands = true,
	twist = -40,
	under = 0.4,
	kick = 1,
	sightAt = 1.15,
	body = {
		rest = at(0.34, -0.5, -0.8, -24, 20),
		aim = at(0.3, -0.02, -0.95),
		run = at(0.45, -0.6, -0.65, 30, 56),
		low = at(0.55, -0.1, -1.35),
	},
	view = {
		rest = at(0.5, -0.74, -1.35, 2, 3),
		run = at(0.3, -0.8, -1.2, -8, 50, 12),
	},
	reload = {
		soft = true,
		body = {
			{ 0, at(0.34, -0.5, -0.8, -24, 20) },
			{ 0.14, at(0.4, -0.3, -0.85, 14, 26, -22) },
			{ 0.6, at(0.4, -0.34, -0.85, 10, 26, -26) },
			{ 0.66, at(0.4, -0.24, -0.85, 18, 26, -20), HARD },
			{ 0.78, at(0.38, -0.3, -0.85, 10, 22, -8) },
			{ 0.85, at(0.38, -0.34, -0.78, 4, 22, -8), HARD },
			{ 1, at(0.34, -0.5, -0.8, -24, 20) },
		},
		view = {
			{ 0, at(0.5, -0.74, -1.35, 2, 3) },
			{ 0.14, at(0.36, -0.44, -1.35, 16, 12, -28) },
			{ 0.3, at(0.38, -0.47, -1.35, 13, 13, -33) },
			{ 0.58, at(0.38, -0.47, -1.35, 13, 13, -31) },
			{ 0.65, at(0.36, -0.38, -1.35, 18, 11, -26), HARD },
			{ 0.78, at(0.42, -0.54, -1.3, 8, 7, -10) },
			{ 0.85, at(0.43, -0.58, -1.22, 5, 5, -8), HARD },
			{ 1, at(0.5, -0.74, -1.35, 2, 3) },
		},
		-- And at the end it pulls the bolt.
		left = changeMagazine(Vector3.new(-0.1, -0.4, -0.45),
			{ 0.78, Vector3.new(0.05, 0.36, -0.15) },
			{ 0.84, Vector3.new(0.05, 0.34, 0.2), HARD },
			{ 1, "Support" }
		),
		out = RELOAD_OUT,
		sounds = RELOAD_SOUNDS,
	},
	reloadOne = {
		soft = true,
		body = {
			{ 0, at(0.4, -0.3, -0.85, 14, 26, -22) },
			{ 0.55, at(0.4, -0.33, -0.85, 12, 26, -24) },
			{ 0.65, at(0.4, -0.25, -0.85, 17, 26, -22), HARD },
			{ 1, at(0.4, -0.3, -0.85, 14, 26, -22) },
		},
		view = {
			{ 0, at(0.4, -0.55, -1.3, 20, 14, -30) },
			{ 0.55, at(0.4, -0.57, -1.3, 18, 14, -31) },
			{ 0.65, at(0.4, -0.51, -1.3, 22, 13, -28), HARD },
			{ 1, at(0.4, -0.55, -1.3, 20, 14, -30) },
		},
		left = { { 0, BELT }, { 0.6, "Feed" }, { 0.7, "Feed" }, { 1, BELT } },
		sounds = { { 0.6, "Shell" } },
	},
}

HoldPoses.Pistol = {
	twoHands = true,
	twist = -10,
	under = 0.3,
	kick = 1.5,
	sightAt = 1.35,
	body = {
		rest = at(0.2, -0.55, -1, -38, 8),
		aim = at(0.16, 0.02, -1.35),
		run = at(0.75, -0.75, -0.6, -20, 12),
		low = at(0.4, -0.05, -1.5),
	},
	view = {
		rest = at(0.34, -0.5, -1.35, 1, 2),
		run = at(0.4, -0.72, -1.15, 24, 14, 6),
	},
	reload = {
		soft = true,
		body = {
			{ 0, at(0.2, -0.55, -1, -38, 8) },
			{ 0.14, at(0.3, -0.1, -1.05, 20, 16, -24) },
			{ 0.6, at(0.3, -0.14, -1.05, 16, 16, -28) },
			{ 0.66, at(0.3, -0.04, -1.05, 24, 16, -22), HARD },
			{ 0.78, at(0.26, -0.12, -1.1, 8, 10, -8) },
			{ 0.85, at(0.26, -0.16, -1, 4, 10, -8), HARD },
			{ 1, at(0.2, -0.55, -1, -38, 8) },
		},
		view = {
			{ 0, at(0.34, -0.5, -1.35, 1, 2) },
			{ 0.14, at(0.28, -0.42, -1.15, 24, 16, -30) },
			{ 0.6, at(0.3, -0.45, -1.15, 20, 18, -34) },
			{ 0.66, at(0.28, -0.37, -1.15, 28, 14, -28), HARD },
			{ 0.78, at(0.3, -0.44, -1.2, 8, 8, -8) },
			{ 0.85, at(0.31, -0.47, -1.1, 4, 6, -6), HARD },
			{ 1, at(0.34, -0.5, -1.35, 1, 2) },
		},
		left = changeMagazine(Vector3.new(-0.05, -0.75, 0.1), { 0.84, "Support" }),
		out = RELOAD_OUT,
		sounds = RELOAD_SOUNDS,
	},
}

-- Launchers, on the right shoulder: their tubes go behind the hand that holds them, so held like
-- a rifle they would go through the chest. To reload, a rocket from the belt into the muzzle.
HoldPoses.Shoulder = {
	twoHands = true,
	twist = -15,
	under = 0.15,
	kick = 2,
	sightAt = 1,
	body = {
		rest = at(0.95, 0.02, -0.5, -12, 6),
		aim = at(0.95, 0.12, -0.55),
		run = at(0.9, -0.05, -0.35, -28, 14),
		low = at(0.75, -0.05, -1),
	},
	view = {
		rest = at(0.75, -0.55, -0.35, 0, 2),
		run = at(0.7, -0.65, -0.3, -10, 10, 6),
	},
	reload = {
		soft = true,
		body = {
			{ 0, at(0.95, 0.02, -0.5, -12, 6) },
			{ 0.15, at(0.9, -0.1, -0.6, -8, 10, -10) },
			{ 0.62, at(0.9, -0.12, -0.6, -10, 10, -12) },
			{ 0.68, at(0.9, -0.06, -0.6, -4, 10, -8), HARD },
			{ 0.85, at(0.92, -0.04, -0.55, -8, 8, -4) },
			{ 1, at(0.95, 0.02, -0.5, -12, 6) },
		},
		view = {
			{ 0, at(0.75, -0.55, -0.35, 0, 2) },
			{ 0.15, at(0.7, -0.6, -0.45, -6, 8, -10) },
			{ 0.62, at(0.7, -0.62, -0.45, -8, 8, -12) },
			{ 0.68, at(0.7, -0.57, -0.45, -3, 8, -8), HARD },
			{ 0.85, at(0.73, -0.56, -0.4, -2, 4, -4) },
			{ 1, at(0.75, -0.55, -0.35, 0, 2) },
		},
		left = {
			{ 0, "Support" },
			{ 0.2, BELT },
			{ 0.36, BELT },
			{ 0.55, "Feed" },
			{ 0.66, "Feed", HARD },
			{ 0.85, "Support" },
			{ 1, "Support" },
		},
		out = { 0.3, 0.66 },
		sounds = { { 0.66, "MagIn" } },
	},
}

HoldPoses.Melee = {
	twist = 0,
	body = {
		rest = at(1.2, -1.05, -0.75, 42, 6, -8),
		run = at(1.15, -0.9, -0.5, 66, 10, -14),
		low = at(0.9, -0.1, -1.2, 10, 20),
	},
	view = {
		rest = at(0.66, -0.6, -1.15, 48, 16, -10),
		run = at(0.64, -0.7, -1, 66, 24, -20),
	},
	attack = {
		hit = 0.24,
		body = {
			{ 0, at(1.2, -1.05, -0.75, 42, 6, -8) },
			{ 0.15, at(1.35, 0.75, 0.1, 118, -30) },
			{ 0.27, at(0.2, -0.1, -1.5, 2, 30, 60), HARD },
			{ 0.36, at(-0.75, -0.75, -0.9, -30, 74, 90), QUICK },
			{ 0.62, at(1.2, -1.05, -0.75, 42, 6, -8) },
		},
		torso = {
			{ 0, lean(0, 0, 0) },
			{ 0.15, lean(6, -34, 0) },
			{ 0.27, lean(-12, 14, 0), HARD },
			{ 0.36, lean(-14, 34, 0), QUICK },
			{ 0.62, lean(0, 0, 0) },
		},
		view = {
			{ 0, at(0.66, -0.6, -1.15, 48, 16, -10) },
			{ 0.15, at(0.9, 0.05, -1, 96, -26, -30) },
			{ 0.27, at(0.1, -0.2, -1.45, 10, 30, 62), HARD },
			{ 0.36, at(-0.55, -0.6, -1.2, -24, 70, 84), QUICK },
			{ 0.62, at(0.66, -0.6, -1.15, 48, 16, -10) },
		},
	},
}

-- A stab.
HoldPoses.Knife = {
	twist = 0,
	under = 0.4,
	body = {
		rest = at(1.15, -0.95, -0.95, 40, 4, -8),
		run = HoldPoses.Melee.body.run,
		low = HoldPoses.Melee.body.low,
	},
	view = {
		rest = at(0.6, -0.56, -1.2, 26, 22, -14),
		run = HoldPoses.Melee.view.run,
	},
	attack = {
		hit = 0.14,
		body = {
			{ 0, at(1.15, -0.95, -0.95, 40, 4, -8) },
			{ 0.08, at(1.15, -0.25, -0.45, 12, 4, -10) },
			{ 0.15, at(0.3, -0.05, -1.75, 2, 6, 30), HARD },
			{ 0.2, at(0.28, -0.08, -1.7, 0, 6, 30) },
			{ 0.36, at(1.15, -0.95, -0.95, 40, 4, -8) },
		},
		torso = {
			{ 0, lean(0, 0, 0) },
			{ 0.08, lean(4, -24, 0) },
			{ 0.15, lean(-12, 22, 0), HARD },
			{ 0.2, lean(-12, 22, 0) },
			{ 0.36, lean(0, 0, 0) },
		},
		view = {
			{ 0, at(0.6, -0.56, -1.2, 26, 22, -14) },
			{ 0.08, at(0.72, -0.44, -0.85, 14, 10, -30) },
			{ 0.15, at(0.16, -0.26, -1.9, 4, 6, 24), HARD },
			{ 0.2, at(0.16, -0.28, -1.85, 2, 6, 26) },
			{ 0.36, at(0.6, -0.56, -1.2, 26, 22, -14) },
		},
	},
}

HoldPoses.Flashlight = {
	twist = 0,
	points = true,
	body = {
		rest = at(0.8, -0.35, -1.3),
		aim = at(0.8, -0.35, -1.3),
		run = at(1, -0.7, -0.9, 4, 8),
		low = at(0.6, 0, -1.45),
	},
	view = {
		rest = at(0.5, -0.5, -1.15, 3, 4),
		run = at(0.48, -0.62, -1, 14, 14, -6),
	},
}

-- What crates are broken open with.
HoldPoses.Crowbar = {
	twoHands = true,
	twist = -14,
	body = { rest = at(0.35, -0.45, -0.95, 35, 14), run = at(0.45, -0.6, -0.7, 50, 40), low = at(0.4, 0, -1.4, 20) },
	view = { rest = at(0.55, -0.6, -1.25, 26, 40), run = at(0.5, -0.7, -1.15, 40, 50) },
	use = {
		body = crowbarTrack(
			at(0.35, -0.45, -0.95, 35, 14),
			at(0.4, 1.05, -0.35, 112, 0),
			at(0.12, -0.75, -1.35, -34, 4),
			at(0.12, -0.8, -1.35, -20, 4),
			at(0.3, -0.2, -1.05, 30, -10)
		),
		torso = crowbarTrack(lean(-4), lean(12, -10), lean(-30, 8), lean(-32, 6), lean(-8, -14)),
		view = crowbarTrack(
			at(0.55, -0.6, -1.25, 26, 40),
			at(0.72, -0.2, -1.4, 72, 26),
			at(0.4, -0.44, -1.55, -4, 34),
			at(0.45, -0.44, -1.5, 0, 36),
			at(0.6, -0.4, -1.1, 28, 46)
		),
	},
}

-- What is used up: first aid, food and drinks.
HoldPoses.Medical = {
	twoHands = true,
	twist = 0,
	body = { rest = at(0.15, -0.6, -1.05), run = at(0.2, -0.6, -1), low = at(0.3, -0.1, -1.4) },
	view = { rest = at(0.12, -0.62, -1.5), run = at(0.12, -0.7, -1.45) },
	use = {
		loop = true,
		body = {
			{ 0, at(0.15, -0.6, -1.05) },
			{ 0.25, at(-0.15, -0.5, -1.15, 10, 20, 20) },
			{ 0.5, at(-0.05, -0.75, -1.05, -10) },
			{ 0.75, at(0.3, -0.7, -1, 0, -20, -20) },
			{ 1, at(0.15, -0.6, -1.05) },
		},
		view = {
			{ 0, at(0.12, -0.62, -1.5) },
			{ 0.25, at(-0.08, -0.56, -1.55, 14, 24, 24) },
			{ 0.5, at(0, -0.74, -1.45, -14) },
			{ 0.75, at(0.22, -0.68, -1.45, 0, -24, -24) },
			{ 1, at(0.12, -0.62, -1.5) },
		},
	},
}

HoldPoses.Food = {
	twist = 0,
	body = { rest = at(0.55, -0.6, -1.05), run = at(0.55, -0.6, -1), low = at(0.4, -0.1, -1.4) },
	view = { rest = at(0.36, -0.56, -1.2), run = at(0.36, -0.6, -1.2) },
	use = {
		loop = true,
		body = {
			{ 0, at(0.55, -0.6, -1.05) },
			{ 0.3, at(0.22, 0.75, -0.95, 24, 20) },
			{ 0.55, at(0.22, 0.7, -0.95, 34, 20) },
			{ 0.85, at(0.55, -0.6, -1.05) },
		},
		view = {
			{ 0, at(0.36, -0.56, -1.2) },
			{ 0.3, at(0.12, -0.42, -0.95, 34, 14) },
			{ 0.55, at(0.12, -0.46, -0.9, 44, 14) },
			{ 0.85, at(0.36, -0.56, -1.2) },
		},
	},
}

HoldPoses.Drink = {
	twist = 0,
	body = HoldPoses.Food.body,
	view = HoldPoses.Food.view,
	use = {
		body = {
			{ 0, at(0.55, -0.6, -1.05) },
			{ 0.35, at(0.22, 0.75, -0.95, 60, 20) },
			{ 1.2, at(0.22, 0.85, -0.9, 95, 20) },
			{ 1.5, at(0.55, -0.6, -1.05) },
		},
		view = {
			{ 0, at(0.36, -0.56, -1.2) },
			{ 0.35, at(0.1, -0.42, -0.95, 62, 10) },
			{ 1.2, at(0.1, -0.34, -0.9, 98, 10) },
			{ 1.5, at(0.36, -0.56, -1.2) },
		},
	},
}

function HoldPoses.Of(held)
	local hold = HoldPoses[held:GetAttribute("Hold")]
	if hold and SupplyUses.Has(held:GetAttribute("ItemId")) then
		return SupplyUses.Hold(held, hold)
	end
	return hold and WeaponHandling.Hold(held:GetAttribute("ItemId"), hold)
end

function HoldPoses.ReloadOf(itemId, character)
	local item = ItemCatalog.ITEMS[itemId]
	local hold, attack = item and HoldPoses[item.hold], item and item.attack
	if not hold or not attack or not attack.reload then
		return nil
	end
	local isEmpty = character and character:GetAttribute("ReloadEmpty")
	local seconds = Perks.ReloadSeconds(Players:GetPlayerFromCharacter(character), attack, isEmpty)
	local own = WeaponHandling.Reload(itemId, hold, isEmpty)
	return own or attack.oneByOne and hold.reloadOne or hold.reload, seconds
end

local function reloading(character, attackedAt)
	local since, held = character:GetAttribute("Reloading"), HeldItem.Of(character)
	if not since or not held then
		return nil
	end
	local move, length = HoldPoses.ReloadOf(held:GetAttribute("ItemId"), character)
	local seconds = workspace:GetServerTimeNow() - since
	if not move or os.clock() - attackedAt < seconds then
		return nil -- It has shot since then.
	end
	return move, math.clamp(seconds / length, 0, 1)
end

-- Where the left hand goes, seen from the handle of what they hold.
function HoldPoses.LeftHand(held, move, seconds)
	local support = WeaponHandling.Support(held) or SUPPORT
	if not (move and move.left) then
		return support
	end
	local function pointOf(place)
		return typeof(place) == "Vector3" and place or held:GetAttribute(place) or support
	end
	local from, to, progress = Keyframes.Between(move.left, seconds)
	return pointOf(from):Lerp(pointOf(to), progress)
end

-- Whether the magazine is in the left hand, out of the weapon.
function HoldPoses.IsMagazineOut(move, seconds)
	local out = move and move.out
	return out ~= nil and seconds >= out[1] and seconds < out[2]
end

function HoldPoses.MoveOf(hold, character, attackedAt, heldSince)
	local now = os.clock()
	local prying = character:GetAttribute("Prying")
	local reload, done = reloading(character, attackedAt)
	if reload then
		return reload, done
	elseif hold.attack and now - attackedAt < Keyframes.Length(hold.attack.body) then
		return hold.attack, now - attackedAt
	elseif not hold.use then
		return nil
	elseif prying then
		local seconds = workspace:GetServerTimeNow() - prying
		return hold.use, seconds / Perks.OpenSeconds(Players:GetPlayerFromCharacter(character), 1)
	end
	local seconds = now - heldSince
	local held = hold.supply and HeldItem.Of(character)
	if held then
		local player = Players:GetPlayerFromCharacter(character)
		local length = math.max(player and player:GetAttribute("UseSeconds") or 1, 0.1)
		return SupplyUses.Of(held, length), math.clamp(seconds / length, 0, 1)
	end
	return hold.use, hold.use.loop and seconds % Keyframes.Length(hold.use.body) or seconds
end

return HoldPoses
