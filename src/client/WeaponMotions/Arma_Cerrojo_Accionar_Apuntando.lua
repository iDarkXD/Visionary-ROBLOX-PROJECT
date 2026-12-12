-- Arma_Cerrojo_Accionar_Apuntando: what the parts of the weapon do (made with the AWM). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 1.05,
	loop = false,
	weapon = "AWM",
	pieces = {
		slide = { { 0, 0 }, { 0.317, 0 }, { 0.333, 0.034 }, { 0.35, 0.156 }, { 0.367, 0.336 }, { 0.4, 0.741 }, { 0.417, 0.901 }, { 0.433, 0.991 }, { 0.5, 1 }, { 0.517, 0.947 }, { 0.533, 0.811 }, { 0.583, 0.223 }, { 0.6, 0.074 }, { 0.617, 0.002 }, { 1.05, 0 } },
		turn = { { 0, 0 }, { 0.183, 0.005 }, { 0.2, 0.156 }, { 0.217, 0.438 }, { 0.233, 0.741 }, { 0.25, 0.957 }, { 0.267, 1 }, { 0.65, 1 }, { 0.667, 0.975 }, { 0.683, 0.741 }, { 0.7, 0.394 }, { 0.717, 0.095 }, { 0.733, 0 }, { 1.05, 0 } },
	},
	moves = {
		slide = { { part = "Bolt", axis = { -1, 0, 0 }, studs = 0.73 } },
		turn = { { part = "Bolt", axis = { 1, 0, 0 }, degrees = -62, pivot = { 0, 0, 0 } } },
	},
	left = { { 0, "Support" } },
	sounds = { { 0.25, "Bolt" }, { 0.44, "Bolt" }, { 0.62, "Bolt" } },
}
