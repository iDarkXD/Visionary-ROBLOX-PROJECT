-- Arma_Revolver_Disparar_Apuntando: what the parts of the weapon do (made with the ColtPython). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 0.45,
	loop = false,
	weapon = "ColtPython",
	pieces = {
		trigger = { { 0, 0 }, { 0.017, 1 }, { 0.05, 1 }, { 0.067, 0.966 }, { 0.083, 0.664 }, { 0.1, 0.259 }, { 0.117, 0.009 }, { 0.45, 0 } },
		turn = { { 0, 0 }, { 0.017, 30.494 }, { 0.033, 53.601 }, { 0.05, 60 }, { 0.45, 60 } },
		hammer = { { 0, 0 }, { 0.017, 0.475 }, { 0.033, 0.883 }, { 0.05, 0.5 }, { 0.067, 0 }, { 0.45, 0 } },
	},
	moves = {
		trigger = { { part = "Trigger", axis = { 0, 0, 1 }, degrees = -18, pivot = { -0.039, -0.246, 0 } } },
		turn = { { part = "Cylinder", axis = { 1, 0, 0 }, degrees = 1, pivot = { 0, -0.061, 0 } }, { part = "Rounds", axis = { 1, 0, 0 }, degrees = 1, pivot = { 0, -0.061, 0 } } },
		hammer = { { part = "Hammer", axis = { 0, 0, 1 }, degrees = 40, pivot = { -0.091, -0.026, 0 } } },
	},
	left = { { 0, "Support" } },
	sounds = { { 0.05, "Magnum" } },
}
