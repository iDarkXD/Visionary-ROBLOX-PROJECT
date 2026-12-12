-- Arma_Lanzacohetes_Recargar: what the parts of the weapon do (made with the RPG7V2). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 3.5,
	loop = false,
	weapon = "RPG7V2",
	pieces = {
		magazine = { { 0, 40 }, { 1.8, 40 }, { 1.817, 1 }, { 1.867, 0.993 }, { 1.9, 0.945 }, { 1.95, 0.802 }, { 2.1, 0.198 }, { 2.15, 0.055 }, { 2.183, 0.007 }, { 3.5, 0 } },
	},
	moves = {
		magazine = { { part = "Magazine", axis = { 1, 0, 0 }, studs = 1.2 } },
	},
	left = { { 0, "Support" }, { 0.167, "Free" }, { 1.583, "Magazine" }, { 2.117, "Free" }, { 2.817, "Support" } },
	held = { { part = "Magazine", from = 0.967, to = 1.817, hand = "Left" } },
	sounds = { { 2.15, "MagIn" } },
}
