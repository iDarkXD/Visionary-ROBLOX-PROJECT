-- Arma_Fusil_Recargar: what the parts of the weapon do (made with the M4A1). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 2.2,
	loop = false,
	weapon = "M4A1",
	pieces = {
		magazine = { { 0, 0 }, { 0.483, 0.007 }, { 0.6, 0.083 }, { 0.75, 0.273 }, { 1.083, 0.8 }, { 1.217, 0.947 }, { 1.317, 0.998 }, { 1.383, 1 }, { 1.4, 0.956 }, { 1.417, 0.81 }, { 1.467, 0.175 }, { 1.483, 0.037 }, { 1.5, 0 }, { 2.2, 0 } },
	},
	moves = {
		magazine = { { part = "Magazine", axis = { 0.119, -0.993, 0 }, studs = 0.47 }, { part = "MagazineRounds", axis = { 0.119, -0.993, 0 }, studs = 0.47 } },
	},
	left = { { 0, "Support" }, { 0.467, "Magazine" }, { 0.733, "Free" }, { 1.15, "Magazine" }, { 1.717, "Support" } },
	held = { { part = "Magazine", from = 0.467, to = 1.333, hand = "Left" } },
	sounds = { { 0.44, "MagOut" }, { 1.5, "MagIn" } },
}
