-- Arma_Ametralladora_Recargar: what the parts of the weapon do (made with the M249). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 4.5,
	loop = false,
	weapon = "M249",
	pieces = {
		chargingHandle = { { 0, 0 }, { 3.9, 0 }, { 3.917, 0.074 }, { 3.933, 0.259 }, { 3.967, 0.741 }, { 3.983, 0.926 }, { 4, 1 }, { 4.017, 0.741 }, { 4.033, 0.259 }, { 4.05, 0 }, { 4.5, 0 } },
		magazine = { { 0, 0 }, { 1.5, 0.01 }, { 1.667, 0.086 }, { 1.883, 0.266 }, { 2.4, 0.803 }, { 2.6, 0.948 }, { 2.767, 0.999 }, { 2.817, 1 }, { 2.833, 0.971 }, { 2.85, 0.865 }, { 2.867, 0.706 }, { 2.9, 0.33 }, { 2.917, 0.164 }, { 2.933, 0.045 }, { 2.95, 0 }, { 4.5, 0 } },
		cover = { { 0, 0 }, { 0.433, 0.004 }, { 0.467, 0.046 }, { 0.517, 0.176 }, { 0.65, 0.663 }, { 0.7, 0.797 }, { 0.733, 0.844 }, { 3.55, 0.85 }, { 3.567, 0.821 }, { 3.583, 0.743 }, { 3.6, 0.63 }, { 3.65, 0.22 }, { 3.667, 0.107 }, { 3.683, 0.029 }, { 3.7, 0 }, { 4.5, 0 } },
		belt = { { 0, 0 }, { 0.95, 0 }, { 0.967, 0.02 }, { 0.983, 0.074 }, { 1, 0.156 }, { 1.033, 0.376 }, { 1.083, 0.741 }, { 1.1, 0.844 }, { 1.117, 0.926 }, { 1.133, 0.98 }, { 1.167, 1 }, { 3.15, 1 }, { 3.167, 0.987 }, { 3.2, 0.896 }, { 3.233, 0.741 }, { 3.317, 0.259 }, { 3.35, 0.104 }, { 3.383, 0.013 }, { 3.45, 0 }, { 4.5, 0 } },
	},
	moves = {
		chargingHandle = { { part = "ChargingHandle", axis = { -1, 0, 0 }, studs = 0.9 }, { part = "Bolt", axis = { -1, 0, 0 }, studs = 0.85 } },
		magazine = { { part = "Magazine", axis = { 0, -0.989, -0.148 }, studs = 0.5 } },
		cover = { { part = "FeedCover", axis = { 0, 0, 1 }, degrees = -78, pivot = { 2.08, 0.195, 0 } } },
		belt = { { part = "Belt", axis = { 0, 0.447, -0.894 }, studs = 0.3 } },
	},
	left = { { 0, "Support" }, { 0.233, "Free" }, { 0.433, "FeedCover" }, { 0.85, "Belt" }, { 1.217, "Free" }, { 1.45, "Magazine" }, { 1.8, "Free" }, { 2.533, "Magazine" }, { 3.1, "Belt" }, { 3.5, "FeedCover" }, { 3.967, "Support" } },
	held = { { part = "Magazine", from = 1.45, to = 2.8, hand = "Left" } },
	sounds = { { 0.75, "Bolt" }, { 1.45, "MagOut" }, { 2.95, "MagIn" }, { 3.7, "Bolt" }, { 4, "Bolt" } },
}
