-- Arma_Fusil_Recargar_Vacio: what the parts of the weapon do (made with the M4A1). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 2.6,
	loop = false,
	weapon = "M4A1",
	pieces = {
		chargingHandle = { { 0, 0 }, { 2.033, 0.003 }, { 2.05, 0.054 }, { 2.067, 0.154 }, { 2.1, 0.442 }, { 2.133, 0.752 }, { 2.15, 0.878 }, { 2.167, 0.966 }, { 2.183, 1 }, { 2.25, 1 }, { 2.267, 0.977 }, { 2.283, 0.633 }, { 2.3, 0.178 }, { 2.317, 0 }, { 2.6, 0 } },
		magazine = { { 0, 0 }, { 0.583, 0.01 }, { 0.717, 0.09 }, { 0.883, 0.269 }, { 1.283, 0.804 }, { 1.433, 0.944 }, { 1.567, 0.999 }, { 1.633, 1 }, { 1.65, 0.976 }, { 1.667, 0.876 }, { 1.683, 0.72 }, { 1.717, 0.345 }, { 1.733, 0.175 }, { 1.75, 0.052 }, { 1.767, 0 }, { 2.6, 0 } },
	},
	moves = {
		chargingHandle = { { part = "Bolt", axis = { -1, 0, 0 }, studs = 0.5 }, { part = "ChargingHandle", axis = { -1, 0, 0 }, studs = 0.5 } },
		magazine = { { part = "Magazine", axis = { 0.119, -0.993, 0 }, studs = 0.47 }, { part = "MagazineRounds", axis = { 0.119, -0.993, 0 }, studs = 0.47 } },
	},
	left = { { 0, "Support" }, { 0.417, "Magazine" }, { 0.867, "Free" }, { 1.367, "Magazine" }, { 1.933, "ChargingHandle" }, { 2.317, "Support" } },
	held = { { part = "Magazine", from = 0.533, to = 1.583, hand = "Left" } },
	sounds = { { 0.52, "MagOut" }, { 1.77, "MagIn" }, { 2.18, "Bolt" } },
}
