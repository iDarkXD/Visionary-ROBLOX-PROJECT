-- Arma_Pistola_Recargar_Vacia: what the parts of the weapon do (made with the Glock17). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 1.75,
	loop = false,
	weapon = "Glock17",
	pieces = {
		slide = { { 0, 1 }, { 1.4, 1 }, { 1.417, 0.536 }, { 1.433, 0.007 }, { 1.45, 0.007 }, { 1.483, 0.063 }, { 1.533, 0.232 }, { 1.65, 0.762 }, { 1.7, 0.932 }, { 1.733, 0.992 }, { 1.75, 1 } },
		magazine = { { 0, 0 }, { 0.383, 0.006 }, { 0.467, 0.071 }, { 0.567, 0.218 }, { 0.867, 0.809 }, { 0.967, 0.946 }, { 1.05, 0.998 }, { 1.1, 1 }, { 1.117, 0.93 }, { 1.133, 0.715 }, { 1.167, 0.175 }, { 1.183, 0.017 }, { 1.217, 0 }, { 1.75, 0 } },
		boltCatch = { { 0, 1 }, { 1.317, 1 }, { 1.333, 0.988 }, { 1.35, 0.675 }, { 1.367, 0.218 }, { 1.383, 0 }, { 1.417, 0.024 }, { 1.467, 0.133 }, { 1.533, 0.367 }, { 1.633, 0.762 }, { 1.683, 0.913 }, { 1.733, 0.994 }, { 1.75, 1 } },
	},
	moves = {
		slide = { { part = "Slide", axis = { -1, 0, 0 }, studs = 0.2 }, { part = "Barrel", axis = { 0, 0, 1 }, degrees = -3, pivot = { 0.95, 0.03, 0 } }, { part = "Barrel", axis = { -1, 0, 0 }, studs = 0.2 } },
		magazine = { { part = "Magazine", axis = { -0.37, -0.929, 0 }, studs = 0.7 }, { part = "MagazineRound", axis = { -0.37, -0.929, 0 }, studs = 0.7 } },
		boltCatch = { { part = "SlideStop", axis = { 0, 0, 1 }, degrees = 9, pivot = { 0.455, -0.097, -0.072 } } },
	},
	left = { { 0, "Support" }, { 0.283, "Magazine" }, { 0.583, "Free" }, { 0.917, "Magazine" }, { 1.333, "Support" } },
	held = { { part = "Magazine", from = 0.367, to = 1.067, hand = "Left" } },
	sounds = { { 0.35, "MagOut" }, { 1.19, "MagIn" }, { 1.4, "Bolt" } },
}
