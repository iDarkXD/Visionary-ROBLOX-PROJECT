local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SkillCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("SkillCatalog"))
local FIRST_ANGLE = -math.pi / 2 -- Upwards.
-- { along the branch, to its right } of each skill.
local PLACES = {
	Left = Vector2.new(244, -48),
	Right = Vector2.new(244, 48),
	Core1 = Vector2.new(301, 0),
	Core2 = Vector2.new(373, 0),
	LeftOuter1 = Vector2.new(282, -94),
	LeftOuter2 = Vector2.new(352, -115),
	LeftInner1 = Vector2.new(318, -48),
	LeftInner2 = Vector2.new(376, -58),
	RightOuter1 = Vector2.new(282, 94),
	RightOuter2 = Vector2.new(352, 115),
	RightInner1 = Vector2.new(318, 48),
	RightInner2 = Vector2.new(376, 58),
	Crown = Vector2.new(490, 0),
}
local HUB_PLACE = Vector2.new(191, 0)
local START = Vector2.new(60, 0) -- Of the line along the middle of the branch: it ends in the constellation.
-- The lines between skills, or from the hub to them. All the branches lead to the last one.
local LINES = {
	{ to = "Left" },
	{ from = "Left", to = "LeftOuter1" },
	{ from = "LeftOuter1", to = "LeftOuter2" },
	{ from = "LeftOuter2", to = "Crown" },
	{ from = "Left", to = "LeftInner1" },
	{ from = "LeftInner1", to = "LeftInner2" },
	{ from = "LeftInner2", to = "Crown" },
	{ to = "Core1" },
	{ from = "Core1", to = "Core2" },
	{ from = "Core2", to = "Crown" },
	{ to = "Right" },
	{ from = "Right", to = "RightInner1" },
	{ from = "RightInner1", to = "RightInner2" },
	{ from = "RightInner2", to = "Crown" },
	{ from = "Right", to = "RightOuter1" },
	{ from = "RightOuter1", to = "RightOuter2" },
	{ from = "RightOuter2", to = "Crown" },
}
-- Just for the looks, on the lines.
local DOTS = {
	Vector2.new(130, 0),
	Vector2.new(248, 0),
	Vector2.new(337, 0),
	Vector2.new(281, -48),
	Vector2.new(281, 48),
	Vector2.new(317, -104.5),
	Vector2.new(317, 104.5),
	Vector2.new(421, -57.5),
	Vector2.new(421, 57.5),
	Vector2.new(424, -33.6),
	Vector2.new(424, 33.6),
}

-- The circles around the middle (how far, transparency), and the lines between the branches.
local RINGS = { { 191, 0.55 }, { 378, 0.72 }, { 400, 0.6 }, { 408, 0.8 }, { 480, 0.8 }, { 545, 0.7 }, { 610, 0.82 }, { 667, 0.5 } }
local SPOKE_FROM, SPOKE_KNOTS = 378, { 400, 667 }

-- The constellation of each branch: its stars, one after another as x, y, and the lines that join them,
-- as numbers of stars. They are in the same order as the branches.
local CONSTELLATIONS = {
	{
		stars = { 0, -560, -52, -585, -88, -560, -120, -600, -70, -640, -10, -622, 46, -590, 95, -615, 130, -580, 70, -650, 20, -664 },
		lines = { 1, 2, 2, 3, 3, 4, 2, 5, 5, 6, 1, 6, 1, 7, 7, 8, 8, 9, 8, 10, 10, 11, 11, 6 },
	},
	{
		stars = { 405, -393, 448, -437, 486, -480, 469, -390, 506, -387, 463, -357, 493, -327, 505, -295, 449, -326, 424, -301,
			391, -432, 373, -485, 356, -485, 361, -411, 337, -403, 310, -397 },
		lines = { 1, 2, 2, 3, 1, 4, 4, 5, 1, 6, 6, 7, 7, 8, 6, 9, 9, 10, 1, 11, 11, 12, 12, 13, 1, 14, 14, 15, 15, 16 },
	},
	{
		stars = { 606, 0, 661, -35, 707, -70, 740, -49, 725, -35, 691, -2, 699, 23, 715, 47, 725, 65, 662, 23, 675, 75,
			555, 30, 541, 75, 593, 55, 615, 75, 583, -20, 520, -17, 553, -65, 538, -80 },
		lines = { 1, 2, 2, 3, 3, 4, 4, 5, 1, 6, 6, 7, 7, 8, 8, 9, 1, 10, 10, 11, 1, 12, 12, 13, 1, 14, 14, 15, 1, 16, 16, 17, 17, 18, 18, 19 },
	},
	{
		stars = { 403, 395, 374, 417, 328, 454, 350, 490, 393, 496, 414, 522, 485, 515, 458, 478, 508, 442, 523, 371, 503, 347, 468, 332, 538, 378, 556, 360 },
		lines = { 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 1, 10, 13, 13, 14 },
	},
	{
		stars = { 0, 557, -44, 565, -54, 596, -78, 630, -87, 669, 51, 547, 41, 596, 83, 627, 53, 658, 93, 505, 68, 475, 113, 465, 121, 521 },
		lines = { 1, 2, 2, 3, 3, 4, 4, 5, 1, 6, 6, 7, 7, 8, 8, 9, 3, 7, 6, 10, 10, 11, 10, 12, 10, 13 },
	},
	{
		stars = { -404, 395, -427, 438, -478, 403, -499, 343, -472, 310, -442, 320, -399, 453, -344, 432, -325, 440, -302, 470, -397, 516, -352, 533, -502, 457 },
		lines = { 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 2, 7, 7, 8, 8, 9, 9, 10, 7, 11, 11, 12, 3, 13 },
	},
	{
		stars = { -574, 0, -607, -19, -679, -51, -727, -84, -749, -96, -546, -45, -516, -61, -503, -84, -626, 3, -587, 20, -601, 55, -625, 46, -590, 65 },
		lines = { 1, 2, 2, 3, 3, 4, 4, 5, 2, 6, 6, 7, 7, 8, 2, 9, 9, 3, 1, 10, 10, 11, 11, 13, 9, 12, 12, 11 },
	},
	{
		stars = { -410, -394, -490, -450, -511, -387, -536, -358, -473, -347, -436, -321, -410, -351, -400, -467, -429, -488, -407, -534, -381, -423, -322, -453, -301, -435 },
		lines = { 1, 2, 1, 3, 3, 4, 1, 5, 5, 6, 1, 7, 1, 8, 8, 9, 9, 10, 1, 11, 11, 12, 12, 13 },
	},
}

local function angleOf(index)
	return FIRST_ANGLE + (index - 1) * 2 * math.pi / #SkillCatalog.CLASSES
end

-- From { along it, to its right } to the map.
local function onBranch(index, place)
	local cos, sin = math.cos(angleOf(index)), math.sin(angleOf(index))
	return Vector2.new(place.X * cos - place.Y * sin, place.X * sin + place.Y * cos)
end

local function starsOf(constellation)
	local stars = {}
	for i = 1, #constellation.stars, 2 do
		table.insert(stars, Vector2.new(constellation.stars[i], constellation.stars[i + 1]))
	end
	return stars
end

return {
	PLACES = PLACES,
	HUB_PLACE = HUB_PLACE,
	START = START,
	LINES = LINES,
	DOTS = DOTS,
	RINGS = RINGS,
	SPOKE_FROM = SPOKE_FROM,
	SPOKE_KNOTS = SPOKE_KNOTS,
	CONSTELLATIONS = CONSTELLATIONS,
	angleOf = angleOf,
	onBranch = onBranch,
	starsOf = starsOf,
}
