-- Arma_Ametralladora_Inspeccionar: what the parts of the weapon do (made with the M249). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 3.6,
	loop = false,
	weapon = "M249",
	pieces = {
		cover = { { 0, 0 }, { 2.5, 0 }, { 2.533, 0.041 }, { 2.567, 0.143 }, { 2.65, 0.464 }, { 2.683, 0.539 }, { 2.9, 0.55 }, { 2.95, 0.55 }, { 2.967, 0.509 }, { 2.983, 0.407 }, { 3.017, 0.143 }, { 3.033, 0.041 }, { 3.05, 0 }, { 3.6, 0 } },
	},
	moves = {
		cover = { { part = "FeedCover", axis = { 0, 0, 1 }, degrees = -78, pivot = { 2.08, 0.195, 0 } } },
	},
	left = { { 0, "Support" }, { 0.783, "ChargingHandle" }, { 1.333, "Free" }, { 2.433, "FeedCover" }, { 3.083, "Support" } },
	sounds = { { 3.05, "Bolt" } },
}
