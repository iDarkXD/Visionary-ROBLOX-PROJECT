-- Arma_Pistola_Inspeccionar: what the parts of the weapon do (made with the Glock17). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 3.6,
	loop = false,
	weapon = "Glock17",
	pieces = {
		slide = { { 0, 0 }, { 2.5, 0 }, { 2.517, 0.015 }, { 2.55, 0.117 }, { 2.617, 0.393 }, { 2.633, 0.435 }, { 2.667, 0.45 }, { 2.95, 0.45 }, { 2.967, 0.4 }, { 3, 0.142 }, { 3.017, 0.033 }, { 3.033, 0 }, { 3.6, 0 } },
	},
	moves = {
		slide = { { part = "Slide", axis = { -1, 0, 0 }, studs = 0.2 }, { part = "Barrel", axis = { 0, 0, 1 }, degrees = -3, pivot = { 0.95, 0.03, 0 } }, { part = "Barrel", axis = { -1, 0, 0 }, studs = 0.2 } },
	},
	left = { { 0, "Support" }, { 0.433, "Grip" }, { 1.35, "Barrel" }, { 1.633, "Sight" }, { 2.45, "Slide" }, { 3.017, "Support" } },
	sounds = { { 2.65, "Bolt" }, { 2.98, "Bolt" } },
}
