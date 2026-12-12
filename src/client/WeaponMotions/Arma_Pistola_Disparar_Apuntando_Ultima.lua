-- Arma_Pistola_Disparar_Apuntando_Ultima: what the parts of the weapon do (made with the Glock17). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 0.3,
	loop = false,
	weapon = "Glock17",
	pieces = {
		slide = { { 0, 0 }, { 0.017, 0 }, { 0.033, 0.417 }, { 0.05, 1 }, { 0.3, 1 } },
		boltCatch = { { 0, 0 }, { 0.017, 0 }, { 0.033, 0.259 }, { 0.05, 0.844 }, { 0.067, 1 }, { 0.3, 1 } },
		trigger = { { 0, 0 }, { 0.017, 1 }, { 0.05, 1 }, { 0.067, 0.966 }, { 0.083, 0.664 }, { 0.1, 0.259 }, { 0.117, 0.009 }, { 0.3, 0 } },
	},
	moves = {
		slide = { { part = "Slide", axis = { -1, 0, 0 }, studs = 0.2 }, { part = "Barrel", axis = { 0, 0, 1 }, degrees = -3, pivot = { 0.95, 0.03, 0 } }, { part = "Barrel", axis = { -1, 0, 0 }, studs = 0.2 } },
		boltCatch = { { part = "SlideStop", axis = { 0, 0, 1 }, degrees = 9, pivot = { 0.455, -0.097, -0.072 } } },
		trigger = { { part = "Trigger", axis = { 0, 0, 1 }, degrees = -18, pivot = { 0.52, -0.149, 0 } } },
	},
	left = { { 0, "Support" } },
	sounds = { { 0, "Pistol" } },
}
