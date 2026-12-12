-- Arma_Revolver_Recargar: what the parts of the weapon do (made with the ColtPython). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 2.8,
	loop = false,
	weapon = "ColtPython",
	pieces = {
		cylinderOut = { { 0, 0 }, { 0.4, 0 }, { 0.417, 0.034 }, { 0.433, 0.126 }, { 0.45, 0.259 }, { 0.5, 0.741 }, { 0.517, 0.874 }, { 0.533, 0.966 }, { 0.55, 1 }, { 2.117, 1 }, { 2.133, 0.984 }, { 2.15, 0.926 }, { 2.167, 0.833 }, { 2.2, 0.583 }, { 2.233, 0.31 }, { 2.25, 0.189 }, { 2.267, 0.09 }, { 2.283, 0.024 }, { 2.3, 0 }, { 2.8, 0 } },
		ejector = { { 0, 0 }, { 0.8, 0 }, { 0.817, 0.053 }, { 0.833, 0.189 }, { 0.883, 0.777 }, { 0.9, 0.926 }, { 0.917, 0.998 }, { 1.05, 1 }, { 1.067, 0.741 }, { 1.083, 0.259 }, { 1.1, 0 }, { 2.8, 0 } },
		latch = { { 0, 0 }, { 0.3, 0 }, { 0.317, 0.189 }, { 0.333, 0.583 }, { 0.35, 0.926 }, { 0.367, 1 }, { 0.55, 1 }, { 0.567, 0.741 }, { 0.583, 0.259 }, { 0.6, 0 }, { 2.8, 0 } },
	},
	moves = {
		cylinderOut = { { part = "Crane", axis = { 1, 0, 0 }, degrees = -95, pivot = { 0.351, -0.175, 0 } }, { part = "Cylinder", axis = { 1, 0, 0 }, degrees = -95, pivot = { 0.351, -0.175, 0 } }, { part = "Rounds", axis = { 1, 0, 0 }, degrees = -95, pivot = { 0.351, -0.175, 0 } }, { part = "EjectorRod", axis = { 1, 0, 0 }, degrees = -95, pivot = { 0.351, -0.175, 0 } } },
		ejector = { { part = "Rounds", axis = { -1, 0, 0 }, studs = 0.32 }, { part = "EjectorRod", axis = { -1, 0, 0 }, studs = 0.24 } },
		latch = { { part = "CylinderLatch", axis = { 1, 0, 0 }, studs = 0.05 } },
	},
	left = { { 0, "Support" }, { 0.4, "Cylinder" }, { 0.667, "Free" }, { 0.8, "EjectorRod" }, { 1.2, "Feed" }, { 1.333, "Free" }, { 1.683, "Rounds" }, { 2.133, "Cylinder" }, { 2.383, "Support" } },
	held = { { part = "Rounds", from = 1.567, to = 2.05, hand = "Left" } },
	laid = {
		Rounds = { track = { { 0, 0 }, { 0.917, 0 }, { 0.933, 0.029 }, { 0.95, 0.135 }, { 0.967, 0.294 }, { 1, 0.67 }, { 1.017, 0.836 }, { 1.033, 0.955 }, { 1.05, 1 }, { 1.55, 1 }, { 1.567, 0 }, { 2.8, 0 } }, layAt = { position = { -1.6, -2.2, 0 }, rotation = { 0, 0, 70 } } },
	},
	sounds = { { 0.5, "Bolt" }, { 0.9, "Shell" }, { 2.04, "MagIn" }, { 2.3, "Bolt" } },
}
