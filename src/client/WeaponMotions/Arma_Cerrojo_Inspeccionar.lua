-- Arma_Cerrojo_Inspeccionar: what the parts of the weapon do (made with the AWM). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 3.6,
	loop = false,
	weapon = "AWM",
	pieces = {
		slide = { { 0, 0 }, { 2.417, 0.004 }, { 2.483, 0.075 }, { 2.633, 0.35 }, { 2.683, 0.396 }, { 2.95, 0.4 }, { 2.967, 0.355 }, { 3, 0.127 }, { 3.017, 0.03 }, { 3.033, 0 }, { 3.6, 0 } },
		turn = { { 0, 0 }, { 2.4, 0 }, { 2.417, 0.03 }, { 2.433, 0.112 }, { 2.45, 0.232 }, { 2.5, 0.684 }, { 2.517, 0.82 }, { 2.533, 0.926 }, { 2.55, 0.989 }, { 2.7, 1 }, { 3.083, 0.991 }, { 3.1, 0.741 }, { 3.117, 0.336 }, { 3.133, 0.034 }, { 3.15, 0 }, { 3.6, 0 } },
	},
	moves = {
		slide = { { part = "Bolt", axis = { -1, 0, 0 }, studs = 0.73 } },
		turn = { { part = "Bolt", axis = { 1, 0, 0 }, degrees = -62, pivot = { 0, 0, 0 } } },
	},
	left = { { 0, "Support" } },
	sounds = { { 2.56, "Bolt" }, { 3.03, "Bolt" } },
}
