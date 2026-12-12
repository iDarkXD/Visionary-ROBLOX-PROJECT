-- Taller_Skin: what the parts of the weapon do (made with the M4A1). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 5.4,
	loop = false,
	weapon = "M4A1",
	pieces = {
		paint = { { 0, 0 }, { 1.8, 0.008 }, { 2.05, 0.089 }, { 2.367, 0.283 }, { 3.05, 0.797 }, { 3.333, 0.946 }, { 3.567, 0.999 }, { 5.4, 1 } },
	},
	moves = {
	},
	left = { { 0, "Free" } },
	sounds = { { 0.8, "Shake" }, { 1.7, "Spray" } },
}
