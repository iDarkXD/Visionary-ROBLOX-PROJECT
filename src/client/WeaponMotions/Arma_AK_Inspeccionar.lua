-- Arma_AK_Inspeccionar: what the parts of the weapon do (made with the AK47). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 3.6,
	loop = false,
	weapon = "AK47",
	pieces = {
		slide = { { 0, 0 }, { 2.533, 0.01 }, { 2.55, 0.047 }, { 2.583, 0.173 }, { 2.633, 0.382 }, { 2.65, 0.428 }, { 2.667, 0.449 }, { 2.967, 0.45 }, { 2.983, 0.417 }, { 3, 0.308 }, { 3.033, 0.05 }, { 3.05, 0 }, { 3.6, 0 } },
	},
	moves = {
		slide = { { part = "BoltCarrier", axis = { -1, 0, 0 }, studs = 0.67 } },
	},
	left = { { 0, "Support" }, { 0.167, "Free" }, { 0.383, "Feed" }, { 2.5, "Support" } },
	sounds = { { 2.67, "Bolt" }, { 2.97, "Bolt" } },
}
