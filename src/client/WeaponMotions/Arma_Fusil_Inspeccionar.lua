-- Arma_Fusil_Inspeccionar: what the parts of the weapon do (made with the M4A1). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 3.6,
	loop = false,
	weapon = "M4A1",
	pieces = {
		chargingHandle = { { 0, 0 }, { 2.5, 0 }, { 2.517, 0.014 }, { 2.55, 0.104 }, { 2.617, 0.35 }, { 2.633, 0.386 }, { 2.683, 0.4 }, { 2.95, 0.4 }, { 2.967, 0.355 }, { 3, 0.127 }, { 3.017, 0.03 }, { 3.033, 0 }, { 3.6, 0 } },
	},
	moves = {
		chargingHandle = { { part = "Bolt", axis = { -1, 0, 0 }, studs = 0.5 }, { part = "ChargingHandle", axis = { -1, 0, 0 }, studs = 0.5 } },
	},
	left = { { 0, "Support" }, { 0.567, "Free" }, { 0.967, "Magazine" }, { 1.35, "DustCover" }, { 1.567, "Trigger" }, { 1.833, "Sight" }, { 2.45, "ChargingHandle" }, { 3.017, "Support" } },
	sounds = { { 2.65, "Bolt" }, { 2.98, "Bolt" } },
}
