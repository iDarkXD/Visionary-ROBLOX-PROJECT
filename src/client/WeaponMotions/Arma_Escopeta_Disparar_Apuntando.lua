-- Arma_Escopeta_Disparar_Apuntando: what the parts of the weapon do (made with the Remington870). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 0.85,
	loop = false,
	weapon = "Remington870",
	pieces = {
		trigger = { { 0, 0 }, { 0.017, 1 }, { 0.05, 1 }, { 0.067, 0.966 }, { 0.083, 0.664 }, { 0.1, 0.259 }, { 0.117, 0.009 }, { 0.85, 0 } },
		pump = { { 0, 0 }, { 0.25, 0 }, { 0.267, 0.045 }, { 0.283, 0.164 }, { 0.3, 0.33 }, { 0.333, 0.706 }, { 0.35, 0.865 }, { 0.367, 0.971 }, { 0.383, 1 }, { 0.433, 1 }, { 0.45, 0.98 }, { 0.467, 0.874 }, { 0.483, 0.703 }, { 0.517, 0.297 }, { 0.533, 0.126 }, { 0.55, 0.02 }, { 0.583, 0 }, { 0.85, 0 } },
	},
	moves = {
		trigger = { { part = "Trigger", axis = { 0, 0, 1 }, degrees = -18, pivot = { 0.546, -0.299, 0 } } },
		pump = { { part = "Pump", axis = { -1, 0, 0 }, studs = 0.63 }, { part = "Bolt", axis = { -1, 0, 0 }, studs = 0.55 } },
	},
	left = { { 0, "Pump" } },
	sounds = { { 0, "Shotgun" }, { 0.32, "Bolt" }, { 0.52, "Bolt" } },
}
