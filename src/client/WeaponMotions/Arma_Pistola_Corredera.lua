-- Arma_Pistola_Corredera: what the parts of the weapon do (made with the Glock17). 
-- pieces: { seconds, value } per channel. Each part named in moves goes value * studs along axis, or turns value * degrees
--   about axis through pivot (model studs, before HeldItem's scale; +X to the muzzle, +Y up, +Z to the right). 0 is at rest.
-- left: where the left hand is, a point of HeldItem (Support, Feed...), a part, or "Free" (off the weapon).
-- held: when a part leaves the weapon in a hand { from, to, hand }; laid: parts left off the weapon (on the bench, or dropped) { seconds, share } towards layAt.
return {
	length = 0.9,
	loop = false,
	weapon = "Glock17",
	pieces = {
		slide = { { 0, 0 }, { 0.217, 0 }, { 0.233, 0.034 }, { 0.25, 0.156 }, { 0.267, 0.336 }, { 0.3, 0.741 }, { 0.317, 0.901 }, { 0.333, 0.991 }, { 0.35, 1 }, { 0.367, 0.874 }, { 0.383, 0.126 }, { 0.4, 0 }, { 0.9, 0 } },
	},
	moves = {
		slide = { { part = "Slide", axis = { -1, 0, 0 }, studs = 0.2 }, { part = "Barrel", axis = { 0, 0, 1 }, degrees = -3, pivot = { 0.95, 0.03, 0 } }, { part = "Barrel", axis = { -1, 0, 0 }, studs = 0.2 } },
	},
	left = { { 0, "Support" }, { 0.233, "Slide" }, { 0.55, "Support" } },
	sounds = { { 0.3, "Bolt" }, { 0.39, "Bolt" } },
}
