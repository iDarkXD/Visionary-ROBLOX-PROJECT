-- Arma_Pistola_Recargar: what the parts of the weapon do (made with the Glock17). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 1.5,
	loop = false,
	weapon = "Glock17",
	pieces = {
		magazine = { { 0, 0 }, { 0.333, 0.008 }, { 0.4, 0.071 }, { 0.483, 0.214 }, { 0.733, 0.79 }, { 0.817, 0.931 }, { 0.883, 0.992 }, { 0.933, 1 }, { 0.95, 0.987 }, { 0.967, 0.798 }, { 1, 0.175 }, { 1.017, 0.006 }, { 1.5, 0 } },
	},
	moves = {
		magazine = { { part = "Magazine", axis = { -0.37, -0.929, 0 }, studs = 0.7 }, { part = "MagazineRound", axis = { -0.37, -0.929, 0 }, studs = 0.7 } },
	},
	left = { { 0, "Support" }, { 0.25, "Magazine" }, { 0.5, "Free" }, { 0.783, "Magazine" }, { 1.117, "Support" } },
	held = { { part = "Magazine", from = 0.317, to = 0.917, hand = "Left" } },
	sounds = { { 0.3, "MagOut" }, { 1.02, "MagIn" } },
}
