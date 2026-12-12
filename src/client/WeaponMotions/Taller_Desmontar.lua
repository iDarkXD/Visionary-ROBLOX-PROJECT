-- Taller_Desmontar: what the parts of the weapon do (made with the M4A1). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 7,
	loop = false,
	weapon = "M4A1",
	pieces = {
		chargingHandle = { { 0, 0 }, { 1.667, 0.009 }, { 1.7, 0.074 }, { 1.75, 0.259 }, { 1.85, 0.741 }, { 1.9, 0.926 }, { 1.933, 0.991 }, { 7, 1 } },
		magazine = { { 0, 0 }, { 0.633, 0.01 }, { 0.65, 0.047 }, { 0.683, 0.186 }, { 0.733, 0.489 }, { 0.783, 0.797 }, { 0.817, 0.943 }, { 0.833, 0.985 }, { 0.883, 1 }, { 7, 1 } },
		muzzleTurn = { { 0, 0 }, { 3, 0 }, { 3.017, -1.051 }, { 3.033, -4.14 }, { 3.05, -9.173 }, { 3.067, -16.055 }, { 3.083, -24.691 }, { 3.1, -34.987 }, { 3.117, -46.846 }, { 3.133, -60.176 }, { 3.15, -74.88 }, { 3.167, -90.864 }, { 3.183, -108.034 }, { 3.2, -126.293 }, { 3.217, -145.549 }, { 3.233, -165.705 }, { 3.25, -186.667 }, { 3.267, -208.34 }, { 3.283, -230.629 }, { 3.3, -253.44 }, { 3.317, -276.678 }, { 3.333, -300.247 }, { 3.35, -324.053 }, { 3.367, -348.002 }, { 3.383, -371.998 }, { 3.4, -395.947 }, { 3.417, -419.753 }, { 3.433, -443.322 }, { 3.45, -466.56 }, { 3.467, -489.371 }, { 3.483, -511.66 }, { 3.5, -533.333 }, { 3.517, -554.295 }, { 3.533, -574.451 }, { 3.55, -593.707 }, { 3.567, -611.966 }, { 3.583, -629.136 }, { 3.6, -645.12 }, { 3.617, -659.824 }, { 3.633, -673.154 }, { 3.65, -685.013 }, { 3.667, -695.309 }, { 3.683, -703.945 }, { 3.7, -710.827 }, { 3.717, -715.86 }, { 3.733, -718.949 }, { 3.75, -720 }, { 7, -720 } },
		muzzleOut = { { 0, 0 }, { 3.8, 0 }, { 3.817, 0.02 }, { 3.833, 0.074 }, { 3.85, 0.156 }, { 3.883, 0.376 }, { 3.933, 0.741 }, { 3.95, 0.844 }, { 3.967, 0.926 }, { 3.983, 0.98 }, { 4.017, 1 }, { 7, 1 } },
		handguard = { { 0, 0 }, { 4.95, 0 }, { 4.967, 0.013 }, { 5, 0.104 }, { 5.033, 0.259 }, { 5.117, 0.741 }, { 5.15, 0.896 }, { 5.183, 0.987 }, { 5.25, 1 }, { 7, 1 } },
	},
	moves = {
		chargingHandle = { { part = "Bolt", axis = { -1, 0, 0 }, studs = 0.5 }, { part = "ChargingHandle", axis = { -1, 0, 0 }, studs = 0.5 } },
		magazine = { { part = "Magazine", axis = { 0.119, -0.993, 0 }, studs = 0.47 }, { part = "MagazineRounds", axis = { 0.119, -0.993, 0 }, studs = 0.47 } },
		muzzleTurn = { { part = "FlashHider", axis = { 1, 0, 0 }, degrees = 1, pivot = { 0, 0, 0 } } },
		muzzleOut = { { part = "FlashHider", axis = { 1, 0, 0 }, studs = 0.25 } },
		handguard = { { part = "Handguard", axis = { 0, 0, 1 }, studs = 0.35 } },
	},
	left = { { 0, "Free" }, { 0.633, "Magazine" }, { 1.267, "Free" }, { 3.817, "Suppressor" }, { 4.017, "FlashHider" }, { 4.567, "Free" }, { 4.95, "Handguard" }, { 5.667, "Free" } },
	held = { { part = "Magazine", from = 0.867, to = 1.267, hand = "Left" }, { part = "MagazineRounds", from = 0.867, to = 1.267, hand = "Left" }, { part = "Bolt", from = 1.967, to = 2.467, hand = "Right" }, { part = "ChargingHandle", from = 1.967, to = 2.467, hand = "Right" }, { part = "FlashHider", from = 4.017, to = 4.567, hand = "Left" }, { part = "Handguard", from = 5.217, to = 5.667, hand = "Left" } },
	laid = {
		Magazine = { track = { { 0, 0 }, { 1.25, 0 }, { 1.267, 0.811 }, { 1.283, 1 }, { 7, 1 } }, layAt = { position = { 1, -0.35, -0.115 }, rotation = { 0, 0, 0 } } },
		MagazineRounds = { track = { { 0, 0 }, { 1.25, 0 }, { 1.267, 0.811 }, { 1.283, 1 }, { 7, 1 } }, layAt = { position = { 1, -0.35, -0.115 }, rotation = { 0, 0, 0 } } },
		Bolt = { track = { { 0, 0 }, { 2.45, 0 }, { 2.467, 0.811 }, { 2.483, 1 }, { 7, 1 } }, layAt = { position = { -2.2, -0.75, -0.02 }, rotation = { 0, 0, 0 } } },
		ChargingHandle = { track = { { 0, 0 }, { 2.45, 0 }, { 2.467, 0.811 }, { 2.483, 1 }, { 7, 1 } }, layAt = { position = { -2.2, -0.75, -0.02 }, rotation = { 0, 0, 0 } } },
		FlashHider = { track = { { 0, 0 }, { 4.55, 0 }, { 4.567, 0.811 }, { 4.583, 1 }, { 7, 1 } }, layAt = { position = { -0.3, -0.6, -0.13 }, rotation = { 0, 0, 0 } } },
		Handguard = { track = { { 0, 0 }, { 5.65, 0 }, { 5.667, 0.811 }, { 5.683, 1 }, { 7, 1 } }, layAt = { position = { 1.2, -0.95, -0.38 }, rotation = { 0, 0, 0 } } },
	},
	sounds = { { 0.6, "MagOut" }, { 1.27, "Drop" }, { 1.95, "Bolt" }, { 2.47, "Drop" }, { 3.1, "Screw" }, { 4.57, "Drop" }, { 5.2, "Click" }, { 5.67, "Drop" } },
}
