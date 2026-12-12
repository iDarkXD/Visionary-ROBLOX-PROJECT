-- Arma_Lanzacohetes_Disparar_Apuntando: what the parts of the weapon do (made with the RPG7V2). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 1,
	loop = false,
	weapon = "RPG7V2",
	pieces = {
		magazine = { { 0, 0 }, { 0.017, 0 }, { 0.033, 0.263 }, { 0.05, 1.279 }, { 0.067, 2.963 }, { 0.083, 5.214 }, { 0.1, 7.93 }, { 0.117, 11.011 }, { 0.133, 14.355 }, { 0.15, 17.861 }, { 0.167, 21.427 }, { 0.183, 24.954 }, { 0.2, 28.338 }, { 0.217, 31.48 }, { 0.233, 34.277 }, { 0.25, 36.629 }, { 0.267, 38.434 }, { 0.283, 39.592 }, { 0.3, 40 }, { 1, 40 } },
		trigger = { { 0, 0 }, { 0.017, 1 }, { 0.05, 1 }, { 0.067, 0.966 }, { 0.083, 0.664 }, { 0.1, 0.259 }, { 0.117, 0.009 }, { 1, 0 } },
	},
	moves = {
		magazine = { { part = "Magazine", axis = { 1, 0, 0 }, studs = 1.2 } },
		trigger = { { part = "Trigger", axis = { 0, 0, 1 }, degrees = -18, pivot = { 3.965, -0.234, 0 } } },
	},
	left = { { 0, "Support" } },
	sounds = { { 0, "Launcher" } },
}
