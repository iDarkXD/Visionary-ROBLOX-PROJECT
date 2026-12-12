-- Taller_Mejora_Equipo: what the parts of the weapon do (made with the PlateCarrier). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 7.5,
	loop = false,
	weapon = "PlateCarrier",
	pieces = {
		plate = { { 0, 0 }, { 0.433, 0.042 }, { 0.95, 0.179 }, { 1.8, 0.517 }, { 2.6, 0.831 }, { 3.1, 0.961 }, { 3.517, 1 }, { 3.667, 0.987 }, { 3.8, 0.896 }, { 3.967, 0.695 }, { 4.317, 0.195 }, { 4.467, 0.049 }, { 4.583, 0.001 }, { 7.5, 0 } },
		pouch = { { 0, 0 }, { 0.117, 0.036 }, { 0.25, 0.151 }, { 0.45, 0.412 }, { 0.733, 0.807 }, { 0.883, 0.951 }, { 1, 0.999 }, { 1.117, 0.995 }, { 1.167, 0.926 }, { 1.217, 0.794 }, { 1.383, 0.206 }, { 1.433, 0.074 }, { 1.483, 0.005 }, { 7.5, 0 } },
	},
	moves = {
		plate = { { part = "Plate", axis = { 0, -1, 0 }, studs = 1 } },
		pouch = { { part = "Pouch", axis = { 0, 0, -1 }, studs = 0.25 } },
	},
	left = { { 0, "Free" }, { 2.917, "Plate" }, { 4.617, "Free" } },
	held = { { part = "Pouch", from = 0.367, to = 1.017, hand = "Right" }, { part = "Plate", from = 2.917, to = 3.517, hand = "Left" } },
	laid = {
		Pouch = { track = { { 0, 1 }, { 0.35, 1 }, { 0.367, 0.189 }, { 0.383, 0 }, { 7.5, 0 } }, layAt = { position = { -1.5, -0.04, 0.48 }, rotation = { 0, 0, 0 } } },
		Plate = { track = { { 0, 1 }, { 2.9, 1 }, { 2.917, 0.189 }, { 2.933, 0 }, { 7.5, 0 } }, layAt = { position = { 1.6, -0.04, 0.4 }, rotation = { 0, 0, 0 } } },
	},
	sounds = { { 1.5, "Click" }, { 1.85, "Cloth" }, { 2.45, "Cloth" }, { 4.6, "Click" }, { 5, "Cloth" } },
}
