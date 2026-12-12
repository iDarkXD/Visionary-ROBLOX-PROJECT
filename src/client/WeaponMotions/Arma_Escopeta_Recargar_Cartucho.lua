-- Arma_Escopeta_Recargar_Cartucho: what the parts of the weapon do (made with the Remington870). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 0.55,
	loop = false,
	weapon = "Remington870",
	pieces = {
		shell = { { 0, 0 }, { 0.333, 0.004 }, { 0.35, 0.126 }, { 0.367, 0.363 }, { 0.383, 0.637 }, { 0.4, 0.874 }, { 0.417, 0.996 }, { 0.433, 0.971 }, { 0.45, 0.865 }, { 0.467, 0.706 }, { 0.5, 0.33 }, { 0.517, 0.164 }, { 0.533, 0.045 }, { 0.55, 0 } },
	},
	moves = {
		shell = { { part = "Shell", axis = { 0.984, 0.177, 0 }, studs = 0.6 } },
	},
	left = { { 0, "Free" } },
	held = { { part = "Shell", from = 0, to = 0.3, hand = "Left" }, { part = "Shell", from = 0.517, to = 0.55, hand = "Left" } },
	sounds = { { 0.36, "Shell" } },
}
