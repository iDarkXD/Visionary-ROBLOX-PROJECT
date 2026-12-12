-- Arma_Cerrojo_Recargar: what the parts of the weapon do (made with the AWM). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 2.8,
	loop = false,
	weapon = "AWM",
	pieces = {
		slide = { { 0, 0 }, { 2.383, 0.003 }, { 2.4, 0.084 }, { 2.417, 0.251 }, { 2.45, 0.684 }, { 2.467, 0.87 }, { 2.483, 0.983 }, { 2.517, 1 }, { 2.55, 0.998 }, { 2.567, 0.874 }, { 2.583, 0.618 }, { 2.6, 0.325 }, { 2.617, 0.088 }, { 2.633, 0 }, { 2.8, 0 } },
		magazine = { { 0, 0 }, { 0.617, 0.007 }, { 0.767, 0.086 }, { 0.95, 0.268 }, { 1.383, 0.805 }, { 1.55, 0.948 }, { 1.683, 0.999 }, { 1.767, 0.999 }, { 1.783, 0.948 }, { 1.8, 0.836 }, { 1.817, 0.682 }, { 1.85, 0.332 }, { 1.867, 0.175 }, { 1.883, 0.059 }, { 1.9, 0.002 }, { 2.8, 0 } },
		turn = { { 0, 0 }, { 2.233, 0 }, { 2.25, 0.039 }, { 2.267, 0.238 }, { 2.3, 0.802 }, { 2.317, 0.978 }, { 2.333, 1 }, { 2.667, 1 }, { 2.683, 0.874 }, { 2.7, 0.325 }, { 2.717, 0 }, { 2.8, 0 } },
	},
	moves = {
		slide = { { part = "Bolt", axis = { -1, 0, 0 }, studs = 0.73 } },
		magazine = { { part = "Magazine", axis = { 0, -1, 0 }, studs = 0.32 }, { part = "MagazineRound", axis = { 0, -1, 0 }, studs = 0.32 } },
		turn = { { part = "Bolt", axis = { 1, 0, 0 }, degrees = -62, pivot = { 0, 0, 0 } } },
	},
	left = { { 0, "Support" }, { 0.583, "Magazine" }, { 0.933, "Free" }, { 1.467, "Magazine" }, { 2.083, "Support" } },
	held = { { part = "Magazine", from = 0.583, to = 1.7, hand = "Left" } },
	sounds = { { 0.56, "MagOut" }, { 1.9, "MagIn" }, { 2.3, "Bolt" }, { 2.62, "Bolt" } },
}
