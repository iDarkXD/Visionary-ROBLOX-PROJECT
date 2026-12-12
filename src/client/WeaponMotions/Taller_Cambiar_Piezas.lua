-- Taller_Cambiar_Piezas: what the parts of the weapon do (made with the M4A1). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 8,
	loop = false,
	weapon = "M4A1",
	pieces = {
		handguard = { { 0, 0 }, { 3.15, 0 }, { 3.167, 0.013 }, { 3.2, 0.104 }, { 3.233, 0.259 }, { 3.317, 0.741 }, { 3.35, 0.896 }, { 3.383, 0.987 }, { 3.45, 1 }, { 8, 1 } },
		newHandguard = { { 0, 0 }, { 0.55, 0.042 }, { 1.2, 0.178 }, { 2.267, 0.511 }, { 3.283, 0.826 }, { 3.933, 0.96 }, { 4.467, 1 }, { 4.55, 1 }, { 4.567, 0.987 }, { 4.6, 0.896 }, { 4.633, 0.741 }, { 4.717, 0.259 }, { 4.75, 0.104 }, { 4.783, 0.013 }, { 4.85, 0 }, { 8, 0 } },
	},
	moves = {
		handguard = { { part = "Handguard", axis = { 0, 0, 1 }, studs = 0.35 } },
		newHandguard = { { part = "HandguardNew", axis = { 0, 0, 1 }, studs = 0.35 } },
	},
	left = { { 0, "Free" }, { 3.15, "Handguard" }, { 3.417, "Free" }, { 3.75, "HandguardNew" }, { 4.817, "Free" } },
	held = { { part = "Handguard", from = 3.417, to = 3.967, hand = "Right" }, { part = "HandguardNew", from = 3.75, to = 4.467, hand = "Left" } },
	laid = {
		Handguard = { track = { { 0, 0 }, { 3.95, 0 }, { 3.967, 0.811 }, { 3.983, 1 }, { 8, 1 } }, layAt = { position = { -3.4, -0.95, -0.38 }, rotation = { 0, 0, 0 } } },
		HandguardNew = { track = { { 0, 1 }, { 3.733, 1 }, { 3.75, 0 }, { 8, 0 } }, layAt = { position = { 1.2, -0.95, -0.38 }, rotation = { 0, 0, 0 } } },
	},
	sounds = { { 1.28, "Hammer" }, { 1.73, "Hammer" }, { 2.18, "Hammer" }, { 3.4, "Click" }, { 3.97, "Drop" }, { 4.8, "Click" }, { 5.7, "Screw" }, { 6.2, "Screw" } },
}
