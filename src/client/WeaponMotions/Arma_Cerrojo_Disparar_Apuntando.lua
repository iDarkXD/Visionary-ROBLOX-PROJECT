-- Arma_Cerrojo_Disparar_Apuntando: what the parts of the weapon do (made with the AWM). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 1.35,
	loop = false,
	weapon = "AWM",
	pieces = {
		slide = { { 0, 0 }, { 0.617, 0 }, { 0.633, 0.034 }, { 0.65, 0.156 }, { 0.667, 0.336 }, { 0.7, 0.741 }, { 0.717, 0.901 }, { 0.733, 0.991 }, { 0.8, 1 }, { 0.817, 0.947 }, { 0.833, 0.811 }, { 0.883, 0.223 }, { 0.9, 0.074 }, { 0.917, 0.002 }, { 1.35, 0 } },
		trigger = { { 0, 0 }, { 0.017, 1 }, { 0.05, 1 }, { 0.067, 0.966 }, { 0.083, 0.664 }, { 0.1, 0.259 }, { 0.117, 0.009 }, { 1.35, 0 } },
		turn = { { 0, 0 }, { 0.483, 0.005 }, { 0.5, 0.156 }, { 0.517, 0.438 }, { 0.533, 0.741 }, { 0.55, 0.957 }, { 0.567, 1 }, { 0.95, 1 }, { 0.967, 0.975 }, { 0.983, 0.741 }, { 1, 0.394 }, { 1.017, 0.095 }, { 1.033, 0 }, { 1.35, 0 } },
	},
	moves = {
		slide = { { part = "Bolt", axis = { -1, 0, 0 }, studs = 0.73 } },
		trigger = { { part = "Trigger", axis = { 0, 0, 1 }, degrees = -18, pivot = { 0.312, -0.416, 0 } } },
		turn = { { part = "Bolt", axis = { 1, 0, 0 }, degrees = -62, pivot = { 0, 0, 0 } } },
	},
	left = { { 0, "Support" } },
	sounds = { { 0, "Sniper" }, { 0.55, "Bolt" }, { 0.74, "Bolt" }, { 0.92, "Bolt" } },
}
