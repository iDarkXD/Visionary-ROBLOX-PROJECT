-- Taller_Reparar_Arma: what the parts of the weapon do (made with the M4A1). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 7,
	loop = false,
	weapon = "M4A1",
	pieces = {
	},
	moves = {
	},
	left = { { 0, "Free" } },
	sounds = { { 0.9, "Screw" }, { 1.5, "Screw" }, { 2.8, "Cloth" }, { 3.6, "Cloth" }, { 5.05, "Oil" }, { 5.4, "Oil" } },
}
