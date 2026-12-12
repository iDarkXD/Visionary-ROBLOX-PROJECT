-- Arma_Ametralladora_Disparar_Apuntando: what the parts of the weapon do (made with the M249). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 0.25,
	loop = false,
	weapon = "M249",
	pieces = {
		slide = { { 0, 0 }, { 0.017, 0 }, { 0.033, 0.55 }, { 0.05, 0.957 }, { 0.067, 0.438 }, { 0.083, 0.005 }, { 0.25, 0 } },
		trigger = { { 0, 0 }, { 0.017, 1 }, { 0.05, 1 }, { 0.067, 0.966 }, { 0.083, 0.664 }, { 0.1, 0.259 }, { 0.117, 0.009 }, { 0.25, 0 } },
	},
	moves = {
		slide = { { part = "Bolt", axis = { -1, 0, 0 }, studs = 0.4 } },
		trigger = { { part = "Trigger", axis = { 0, 0, 1 }, degrees = -18, pivot = { 0.728, -0.26, 0 } } },
	},
	left = { { 0, "Support" } },
	sounds = { { 0, "Rifle" } },
}
