-- Arma_AK_Recargar: what the parts of the weapon do (made with the AK47). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 2.5,
	loop = false,
	weapon = "AK47",
	pieces = {
		slide = { { 0, 0 }, { 2, 0 }, { 2.017, 0.034 }, { 2.033, 0.126 }, { 2.05, 0.259 }, { 2.1, 0.741 }, { 2.117, 0.874 }, { 2.133, 0.966 }, { 2.15, 1 }, { 2.167, 0.741 }, { 2.183, 0.259 }, { 2.2, 0 }, { 2.5, 0 } },
		magazine = { { 0, 0 }, { 0.45, 0 }, { 0.467, 0.034 }, { 0.483, 0.126 }, { 0.5, 0.259 }, { 0.55, 0.741 }, { 0.567, 0.874 }, { 0.583, 0.966 }, { 0.6, 1 }, { 1.317, 1 }, { 1.333, 0.985 }, { 1.35, 0.882 }, { 1.383, 0.564 }, { 1.4, 0.45 }, { 1.467, 0.17 }, { 1.5, 0.067 }, { 1.533, 0.008 }, { 2.5, 0 } },
	},
	moves = {
		slide = { { part = "BoltCarrier", axis = { -1, 0, 0 }, studs = 0.67 } },
		magazine = { { part = "Magazine", axis = { 0, 0, 1 }, degrees = 17, pivot = { 1.261, -0.156, 0 }, range = { 0, 0.45 } }, { part = "Magazine", axis = { 0.196, -0.981, 0 }, studs = 0.5, range = { 0.45, 1 } }, { part = "MagazineRound", axis = { 0, 0, 1 }, degrees = 17, pivot = { 1.261, -0.156, 0 }, range = { 0, 0.45 } }, { part = "MagazineRound", axis = { 0.196, -0.981, 0 }, studs = 0.5, range = { 0.45, 1 } } },
	},
	left = { { 0, "Support" }, { 0.417, "Free" }, { 1.167, "Magazine" }, { 1.7, "Feed" } },
	held = { { part = "Magazine", from = 0.55, to = 1.317, hand = "Left" } },
	sounds = { { 0.5, "MagOut" }, { 1.4, "MagIn" }, { 2.12, "Bolt" } },
}
