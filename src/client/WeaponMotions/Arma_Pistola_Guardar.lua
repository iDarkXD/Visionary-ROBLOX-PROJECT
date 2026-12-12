-- Arma_Pistola_Guardar: what the parts of the weapon do (made with the Glock17). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 0.55,
	loop = false,
	weapon = "Glock17",
	pieces = {
	},
	moves = {
	},
	left = { { 0, "Support" }, { 0.183, "Free" } },
}
