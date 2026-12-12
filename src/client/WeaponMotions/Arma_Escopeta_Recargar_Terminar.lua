-- Arma_Escopeta_Recargar_Terminar: what the parts of the weapon do (made with the Remington870). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 0.75,
	loop = false,
	weapon = "Remington870",
	pieces = {
		pump = { { 0, 0 }, { 0.283, 0.003 }, { 0.3, 0.104 }, { 0.317, 0.305 }, { 0.35, 0.784 }, { 0.367, 0.951 }, { 0.383, 1 }, { 0.417, 1 }, { 0.433, 0.926 }, { 0.45, 0.684 }, { 0.467, 0.376 }, { 0.483, 0.112 }, { 0.5, 0 }, { 0.75, 0 } },
		shell = { { 0, 1 }, { 0.75, 1 } },
	},
	moves = {
		pump = { { part = "Pump", axis = { -1, 0, 0 }, studs = 0.63 }, { part = "Bolt", axis = { -1, 0, 0 }, studs = 0.55 } },
		shell = { { part = "Shell", axis = { 0.984, 0.177, 0 }, studs = 0.6 } },
	},
	left = { { 0, "Free" }, { 0.167, "Pump" }, { 0.467, "Free" } },
	sounds = { { 0.32, "Bolt" }, { 0.48, "Bolt" } },
}
