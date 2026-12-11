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
		attack, use    the moves: { body, torso?, view, loop? }, tracks of Keyframes. After a shot,
		               `attack` is what is done before the next one (the bolt, the pump...)
		draw           a move, when it is taken in the hands
		inspect        another one, to look at it (see Weapons)
		reload         another one, to reload. Its times are not seconds: 1 is when it ends
		reloadEmpty    the same, when it was empty: the bolt or the slide has to be pulled too
		reloadOne      to put in just one shot, for the weapons that take them one by one
		kick           how much it jumps when it shoots, for those that shoot

	Any move may have besides:
		left           where the left hand goes, from the handle, or the name of a point of HeldItem,
		               or { name, offset }: that far from that point
		sounds         { when, a name of Effects }...
		soft           it may start from any position
		aimed          its body track is seen from where it aims, and not from half of it

	And the moves to reload:
		out            since when and until when the magazine is in that hand

	HoldPoses.MoveOf(hold, character, attackedAt, heldSince) -> the move being made with it, if
	any, and the seconds since it started. The last two are times of os.clock.
	HoldPoses.ReloadOf(itemId, isEmpty) -> the move to reload that item, and the seconds it takes;
	or nil. `isEmpty`: it had no shots left when it started.

	Attributes of the character that it follows:
		Reloading      since when, in time of the server (see Magazines)
		ReloadEmpty    whether that weapon was empty then
		Inspecting     since when it looks at what it holds, in time of the server (see Combat)
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CrateTiming = require(Shared:WaitForChild("CrateTiming"))
local HeldItem = require(Shared:WaitForChild("HeldItem"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Keyframes = require(script.Parent:WaitForChild("Keyframes"))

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
local MAGAZINE_SOUNDS = { { 0.2, "MagOut" }, { 0.63, "MagIn" } }
local RELOAD_SOUNDS = { { 0.2, "MagOut" }, { 0.63, "MagIn" }, { 0.84, "Bolt" } }

-- A copy of a hold, with other moves.
local function withMoves(hold, moves)
	local copy = table.clone(hold)
	for name, move in pairs(moves) do
		copy[name] = move
	end
	return copy
end

-- Where the bolt of the long ones is, forward and pulled back.
local BOLT, BOLT_BACK = Vector3.new(0.05, 0.36, -0.15), Vector3.new(0.05, 0.34, 0.2)

HoldPoses.Long = {
	twoHands = true,
	twist = -34,
	kick = 1,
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
	-- From the back, turning it over to the front, and the left hand reaching for it.
	draw = {
		body = {
			{ 0, at(0.55, -1.1, -0.35, -64, 46, -24) },
			{ 0.3, at(0.36, -0.44, -0.84, -14, 24, -6), QUICK },
			{ 0.45, at(0.34, -0.5, -0.8, -24, 20) },
		},
		view = {
			{ 0, at(0.6, -1.3, -0.9, -42, 34, -28) },
			{ 0.3, at(0.5, -0.69, -1.33, 6, 5, -4), QUICK },
			{ 0.45, at(0.5, -0.74, -1.35, 2, 3) },
		},
		left = { { 0, BELT }, { 0.12, BELT }, { 0.34, "Support", QUICK } },
	},
	-- Its left side, and then the right one.
	inspect = {
		soft = true,
		body = {
			{ 0, at(0.34, -0.5, -0.8, -24, 20) },
			{ 0.45, at(0.2, -0.24, -0.95, 10, 62, -48) },
			{ 1.1, at(0.2, -0.22, -0.95, 14, 66, -54) },
			{ 1.55, at(0.36, -0.26, -0.92, 18, 8, 38) },
			{ 2.15, at(0.36, -0.24, -0.92, 22, 6, 42) },
			{ 2.6, at(0.34, -0.5, -0.8, -24, 20) },
		},
		view = {
			{ 0, at(0.5, -0.74, -1.35, 2, 3) },
			{ 0.45, at(0.16, -0.46, -1.25, 10, 56, -44) },
			{ 1.1, at(0.16, -0.44, -1.25, 14, 60, -50) },
			{ 1.55, at(0.36, -0.5, -1.3, 18, -6, 34) },
			{ 2.15, at(0.36, -0.48, -1.3, 22, -9, 38) },
			{ 2.6, at(0.5, -0.74, -1.35, 2, 3) },
		},
	},
	-- With shots left in it: no bolt to pull.
	reload = {
		soft = true,
		body = {
			{ 0, at(0.34, -0.5, -0.8, -24, 20) },
			{ 0.14, at(0.4, -0.3, -0.85, 14, 26, -22) },
			{ 0.6, at(0.4, -0.34, -0.85, 10, 26, -26) },
			{ 0.66, at(0.4, -0.24, -0.85, 18, 26, -20), HARD },
			{ 0.8, at(0.38, -0.34, -0.82, 6, 22, -10) },
			{ 1, at(0.34, -0.5, -0.8, -24, 20) },
		},
		view = {
			{ 0, at(0.5, -0.74, -1.35, 2, 3) },
			{ 0.14, at(0.36, -0.44, -1.35, 16, 12, -28) },
			{ 0.3, at(0.38, -0.47, -1.35, 13, 13, -33) },
			{ 0.58, at(0.38, -0.47, -1.35, 13, 13, -31) },
			{ 0.65, at(0.36, -0.38, -1.35, 18, 11, -26), HARD },
			{ 0.8, at(0.44, -0.6, -1.3, 6, 6, -8) },
			{ 1, at(0.5, -0.74, -1.35, 2, 3) },
		},
		left = changeMagazine(Vector3.new(-0.1, -0.4, -0.45), { 0.85, "Support" }),
		out = RELOAD_OUT,
		sounds = MAGAZINE_SOUNDS,
	},
	reloadEmpty = {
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
			{ 0.78, BOLT },
			{ 0.84, BOLT_BACK, HARD },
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

-- Bolt action: after each shot, the left hand works the bolt. In seconds, shorter than the
-- time between shots of the Sniper Rifle (see ItemCatalog).
HoldPoses.Sniper = withMoves(HoldPoses.Long, {
	kick = 1.6,
	attack = {
		soft = true,
		aimed = true,
		body = {
			{ 0, at(0.3, -0.02, -0.95) },
			{ 0.08, at(0.3, 0.06, -0.8, 9), QUICK },
			{ 0.3, at(0.32, -0.08, -0.9, 2, 6, -12) },
			{ 0.39, at(0.32, -0.07, -0.9, 3, 6, -14) },
			{ 0.48, at(0.32, -0.06, -0.86, 3, 6, -12), HARD },
			{ 0.73, at(0.32, -0.08, -0.92, 2, 6, -12), HARD },
			{ 1.05, at(0.3, -0.02, -0.95) },
		},
		view = {
			{ 0, at(0.5, -0.74, -1.35, 2, 3) },
			{ 0.08, at(0.5, -0.68, -1.22, 8, 3), QUICK },
			{ 0.3, at(0.42, -0.62, -1.3, 6, 10, -18) },
			{ 0.39, at(0.42, -0.61, -1.3, 7, 10, -20) },
			{ 0.48, at(0.42, -0.6, -1.25, 8, 10, -18), HARD },
			{ 0.73, at(0.42, -0.62, -1.32, 6, 10, -18), HARD },
			{ 1.05, at(0.5, -0.74, -1.35, 2, 3) },
		},
		left = {
			{ 0, "Support" },
			{ 0.25, "Support" },
			{ 0.39, BOLT },
			{ 0.48, BOLT_BACK, HARD },
			{ 0.73, BOLT, HARD },
			{ 0.95, "Support" },
		},
		-- Up at 0.39, back at 0.48, forward at 0.73, down at 0.9: where the sound has them.
		sounds = { { 0.36, "SniperBolt" } },
	},
})

-- After each shot, the left hand pumps the slide under the barrel. In seconds, shorter than the
-- time between shots of the Pump Shotgun.
HoldPoses.Shotgun = withMoves(HoldPoses.Long, {
	kick = 2,
	attack = {
		soft = true,
		aimed = true,
		body = {
			{ 0, at(0.3, -0.02, -0.95) },
			{ 0.07, at(0.3, 0.08, -0.78, 12), QUICK },
			{ 0.22, at(0.3, 0, -0.92, 4, 4, -6) },
			{ 0.34, at(0.3, -0.02, -0.88, 2, 4, -8), HARD },
			{ 0.5, at(0.3, -0.02, -0.95, 2, 2, -4), HARD },
			{ 0.8, at(0.3, -0.02, -0.95) },
		},
		view = {
			{ 0, at(0.5, -0.74, -1.35, 2, 3) },
			{ 0.07, at(0.5, -0.66, -1.2, 12, 3), QUICK },
			{ 0.22, at(0.48, -0.7, -1.32, 5, 5, -8) },
			{ 0.34, at(0.48, -0.71, -1.28, 4, 5, -10), HARD },
			{ 0.5, at(0.49, -0.72, -1.35, 3, 4, -5), HARD },
			{ 0.8, at(0.5, -0.74, -1.35, 2, 3) },
		},
		left = {
			{ 0, "Support" },
			{ 0.22, "Support" },
			{ 0.34, { "Support", Vector3.new(0, 0, 0.4) }, HARD },
			{ 0.5, "Support", HARD },
		},
		-- Back at 0.33 and forward at 0.5: where the sound has them.
		sounds = { { 0.3, "ShotgunPump" } },
	},
})

-- In two hands, the left one under the right.
local PISTOL_PULLED = Vector3.new(-0.05, -0.75, 0.1)
-- The slide, forward and pulled back.
local SLIDE, SLIDE_BACK = Vector3.new(0.02, 0.28, -0.25), Vector3.new(0.02, 0.28, 0.05)

HoldPoses.Pistol = {
	twoHands = true,
	twist = -10,
	kick = 1.5,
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
	-- Out of the holster at the hip.
	draw = {
		body = {
			{ 0, at(0.65, -1.3, 0.05, -84, 10) },
			{ 0.25, at(0.22, -0.46, -1, -26, 8), QUICK },
			{ 0.35, at(0.2, -0.55, -1, -38, 8) },
		},
		view = {
			{ 0, at(0.42, -1.2, -0.9, -52, 10, -10) },
			{ 0.25, at(0.34, -0.47, -1.33, 4, 2), QUICK },
			{ 0.35, at(0.34, -0.5, -1.35, 1, 2) },
		},
		left = { { 0, BELT }, { 0.25, "Support", QUICK } },
	},
	-- One hand turns it over, the other one ready.
	inspect = {
		soft = true,
		body = {
			{ 0, at(0.2, -0.55, -1, -38, 8) },
			{ 0.35, at(0.05, -0.2, -1.05, 6, 62, -20) },
			{ 0.9, at(0.05, -0.18, -1.05, 9, 66, -24) },
			{ 1.25, at(0.15, -0.2, -1.05, 6, -40, 30) },
			{ 1.8, at(0.15, -0.18, -1.05, 9, -44, 34) },
			{ 2.2, at(0.2, -0.55, -1, -38, 8) },
		},
		view = {
			{ 0, at(0.34, -0.5, -1.35, 1, 2) },
			{ 0.35, at(0.1, -0.36, -1.1, 8, 58, -18) },
			{ 0.9, at(0.1, -0.34, -1.1, 11, 62, -22) },
			{ 1.25, at(0.22, -0.38, -1.15, 8, -36, 26) },
			{ 1.8, at(0.22, -0.36, -1.15, 11, -40, 30) },
			{ 2.2, at(0.34, -0.5, -1.35, 1, 2) },
		},
		left = { { 0, "Support" }, { 0.3, PISTOL_PULLED }, { 1.9, PISTOL_PULLED }, { 2.2, "Support" } },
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
		left = changeMagazine(PISTOL_PULLED, { 0.84, "Support" }),
		out = RELOAD_OUT,
		sounds = MAGAZINE_SOUNDS,
	},
	-- Empty, the slide stayed back: it is pulled to let it go.
	reloadEmpty = {
		soft = true,
		body = {
			{ 0, at(0.2, -0.55, -1, -38, 8) },
			{ 0.14, at(0.3, -0.1, -1.05, 20, 16, -24) },
			{ 0.6, at(0.3, -0.14, -1.05, 16, 16, -28) },
			{ 0.66, at(0.3, -0.04, -1.05, 24, 16, -22), HARD },
			{ 0.76, at(0.28, -0.1, -1.05, 14, 14, -14) },
			{ 0.84, at(0.28, -0.07, -1, 18, 14, -12), HARD },
			{ 0.92, at(0.26, -0.16, -1.02, 4, 10, -6) },
			{ 1, at(0.2, -0.55, -1, -38, 8) },
		},
		view = {
			{ 0, at(0.34, -0.5, -1.35, 1, 2) },
			{ 0.14, at(0.28, -0.42, -1.15, 24, 16, -30) },
			{ 0.6, at(0.3, -0.45, -1.15, 20, 18, -34) },
			{ 0.66, at(0.28, -0.37, -1.15, 28, 14, -28), HARD },
			{ 0.76, at(0.3, -0.42, -1.18, 16, 12, -16) },
			{ 0.84, at(0.3, -0.39, -1.12, 20, 12, -14), HARD },
			{ 0.92, at(0.31, -0.47, -1.15, 4, 6, -6) },
			{ 1, at(0.34, -0.5, -1.35, 1, 2) },
		},
		left = changeMagazine(PISTOL_PULLED,
			{ 0.76, SLIDE },
			{ 0.84, SLIDE_BACK, HARD },
			{ 0.94, "Support" }
		),
		out = RELOAD_OUT,
		sounds = RELOAD_SOUNDS,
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
	-- From the belt, with a turn of the wrist.
	draw = {
		body = {
			{ 0, at(1.1, -1.35, 0.2, -30, 0, -10) },
			{ 0.2, at(1.3, -0.25, -0.6, 92, 0, -24), QUICK },
			{ 0.4, at(1.2, -1.05, -0.75, 42, 6, -8) },
		},
		view = {
			{ 0, at(0.7, -1.25, -0.8, -10, 16, -10) },
			{ 0.2, at(0.7, -0.35, -1.1, 84, 16, -24), QUICK },
			{ 0.4, at(0.66, -0.6, -1.15, 48, 16, -10) },
		},
	},
	-- The blade up, one side of it and then the edge.
	inspect = {
		soft = true,
		body = {
			{ 0, at(1.2, -1.05, -0.75, 42, 6, -8) },
			{ 0.4, at(0.6, -0.2, -1.1, 80, 60, -10) },
			{ 1, at(0.6, -0.18, -1.1, 84, 64, -12) },
			{ 1.4, at(0.65, -0.2, -1.1, 74, -30, 24) },
			{ 2, at(0.65, -0.18, -1.1, 78, -34, 28) },
			{ 2.4, at(1.2, -1.05, -0.75, 42, 6, -8) },
		},
		view = {
			{ 0, at(0.66, -0.6, -1.15, 48, 16, -10) },
			{ 0.4, at(0.3, -0.3, -1.1, 80, 60, -10) },
			{ 1, at(0.3, -0.28, -1.1, 84, 64, -12) },
			{ 1.4, at(0.35, -0.3, -1.1, 72, -30, 22) },
			{ 2, at(0.35, -0.28, -1.1, 76, -34, 26) },
			{ 2.4, at(0.66, -0.6, -1.15, 48, 16, -10) },
		},
	},
	attack = {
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

function HoldPoses.ReloadOf(itemId, isEmpty)
	local item = ItemCatalog.ITEMS[itemId]
	local hold, attack = item and HoldPoses[item.hold], item and item.attack
	if not hold or not attack or not attack.reload then
		return nil
	elseif attack.oneByOne then
		return hold.reloadOne, attack.reload
	elseif isEmpty and hold.reloadEmpty then
		return hold.reloadEmpty, attack.emptyReload or attack.reload
	end
	return hold.reload, attack.reload
end

local function reloading(character, attackedAt)
	local since, held = character:GetAttribute("Reloading"), HeldItem.Of(character)
	if not since or not held then
		return nil
	end
	local move, length = HoldPoses.ReloadOf(held:GetAttribute("ItemId"), character:GetAttribute("ReloadEmpty"))
	local seconds = workspace:GetServerTimeNow() - since
	if not move or os.clock() - attackedAt < seconds then
		return nil -- It has shot since then.
	end
	return move, math.clamp(seconds / length, 0, 1)
end

-- Until it ends, or it attacks, or takes something else in the hands.
local function inspecting(hold, character, attackedAt, heldSince)
	local since = character:GetAttribute("Inspecting")
	if not since or not hold.inspect then
		return nil
	end
	local now, seconds = os.clock(), workspace:GetServerTimeNow() - since
	if seconds >= Keyframes.Length(hold.inspect.body) or now - attackedAt < seconds or now - heldSince < seconds then
		return nil
	end
	return hold.inspect, math.max(0, seconds)
end

-- Where the left hand goes, seen from the handle of what they hold.
function HoldPoses.LeftHand(held, move, seconds)
	local support = held:GetAttribute("Support") or SUPPORT
	if not (move and move.left) then
		return support
	end
	local function pointOf(place)
		if typeof(place) == "Vector3" then
			return place
		elseif type(place) == "table" then
			return (held:GetAttribute(place[1]) or support) + place[2]
		end
		return held:GetAttribute(place) or support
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
	end
	local inspect, looked = inspecting(hold, character, attackedAt, heldSince)
	if inspect then
		return inspect, looked
	elseif hold.draw and now - heldSince < Keyframes.Length(hold.draw.body) then
		return hold.draw, now - heldSince
	elseif not hold.use then
		return nil
	elseif prying then
		return hold.use, workspace:GetServerTimeNow() - prying
	end
	local seconds = now - heldSince
	return hold.use, hold.use.loop and seconds % Keyframes.Length(hold.use.body) or seconds
end

return HoldPoses
