-- Taller_Reparar_Equipo: what the parts of the weapon do (made with the PlateCarrier). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 8,
	loop = false,
	weapon = "PlateCarrier",
	pieces = {
		patch = { { 0, 0 }, { 0.5, 0.041 }, { 1.1, 0.176 }, { 2.083, 0.508 }, { 3.033, 0.828 }, { 3.633, 0.961 }, { 4.133, 1 }, { 4.2, 1 }, { 4.217, 0.987 }, { 4.25, 0.896 }, { 4.283, 0.741 }, { 4.367, 0.259 }, { 4.4, 0.104 }, { 4.433, 0.013 }, { 4.5, 0 }, { 8, 0 } },
	},
	moves = {
		patch = { { part = "Patch", axis = { 0, 0, -1 }, studs = 0.25 } },
	},
	left = { { 0, "Free" }, { 3.517, "Patch" }, { 4.683, "Free" } },
	held = { { part = "Patch", from = 3.517, to = 4.117, hand = "Left" } },
	laid = {
		Patch = { track = { { 0, 1 }, { 3.5, 1 }, { 3.517, 0.189 }, { 3.533, 0 }, { 8, 0 } }, layAt = { position = { 1.92, -0.68, 0.45 }, rotation = { 0, 0, 0 } } },
	},
	sounds = { { 1, "Cloth" }, { 1.5, "Cloth" }, { 2, "Cloth" }, { 2.5, "Cloth" }, { 4.4, "Cloth" }, { 5.4, "Cloth" }, { 5.9, "Cloth" }, { 6.4, "Cloth" } },
}
