--[[
	SkillWheel (ModuleScript, client only)

	The drawing of the skills (see SkillCatalog): a wheel in the sky, with a branch for each class and its
	constellation at the end. It is seen whole, or near one of the branches: then it turns until
	that branch points to the right.

		local wheel = SkillWheel.New(parent, {
			whole, near,        -- { center (Vector2), scale }: where the middle goes, and how big it is.
			onBranch(index),    -- They want to see that branch...
			onHover(index?),    -- ...or the pointer is over it, or over none.
			onNode(node),       -- They choose a skill: { branch (a number), skill, button }.
			onOutside(),        -- They press where there is nothing, near a branch.
		})
		wheel.frame
		wheel.nodes             -- A list.
		wheel:LookAt(index?)    -- Near that branch, or the whole of it.
		wheel:Highlight(index?) -- The rest go dark.
		wheel:Select(node)
		wheel:SetState(state)   -- The one of the player: see SkillCatalog.
		wheel:Destroy()

	Everything is placed on a flat map, in the units of the team's drawing: the middle is at the origin,
	and the last ring is RADIUS away from it. `_place` takes it from there to the screen.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local SkillCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("SkillCatalog"))
local StarrySky = require(script.Parent:WaitForChild("StarrySky"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local SkillWheel = {}
SkillWheel.__index = SkillWheel

SkillWheel.RADIUS = 667
SkillWheel.BRANCH = NumberRange.new(100, 520) -- Where it starts, and where its last skill ends.
SkillWheel.BRANCH_WIDTH = 280

local FIRST_ANGLE = -math.pi / 2 -- Upwards.
local ZOOM_SECONDS = 0.8
local FADE_SPEED = 9
local DARK, DARKER = 0.45, 0.8 -- How much the rest fade: with one highlighted, and near one.
local LOCKED = 0.65 -- What is left of the skills that cannot be learnt yet.
local FILL = Color3.fromRGB(8, 14, 22)
local RING_COLOR = Color3.fromRGB(120, 152, 178)
local MIDDLE_GLOW = Color3.fromRGB(46, 130, 235)
local SILVER = Color3.fromRGB(236, 240, 246)
local NAME_SIZE = 11

-- How wide things are.
local NODE, CROWN, HUB, DOT = 23, 40, 60, 7
local NODE_GROWTH = 0.35 -- What nodes grow besides, near them, to be easy to press.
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

local function lerp(a, b, amount)
	return a + (b - a) * amount
end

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

------------------------------------------------------------------------------- Pieces of it

-- On the map, `size` wide (at least that many pixels).
function SkillWheel:_put(object, place, size, least)
	object.AnchorPoint = Vector2.new(0.5, 0.5)
	table.insert(self.points, { object = object, place = place, size = size, least = least or 0 })
	return object
end

local function newCircle(className, parent, color)
	local circle = create(className, parent, { BackgroundColor3 = FILL, BorderSizePixel = 0 })
	create("UICorner", circle, { CornerRadius = UDim.new(0.5, 0) })
	return circle, UiKit.outline(circle, color, 0)
end

-- Something of a branch that fades with it.
local function fading(branch, object, property, transparency)
	table.insert(branch.fading, { object = object, property = property, transparency = transparency })
	object[property] = transparency
end

function SkillWheel:_newLine(parent, from, to, color, width)
	local line = create("Frame", parent, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundColor3 = color,
		BorderSizePixel = 0,
	})
	table.insert(self.lines, { object = line, from = from, to = to, width = width })
	return line
end

function SkillWheel:_newGlow(parent, place, size, color)
	return self:_put(create("ImageLabel", parent, {
		BackgroundTransparency = 1,
		Image = StarrySky.GLOW,
		ImageColor3 = color,
	}), place, size)
end

function SkillWheel:_buildRings(parent)
	for _, ring in ipairs(RINGS) do
		local circle, stroke = newCircle("Frame", parent, RING_COLOR)
		circle.BackgroundTransparency = 1
		stroke.Transparency = ring[2]
		self:_put(circle, Vector2.zero, ring[1] * 2)
	end
	for index = 1, #SkillCatalog.CLASSES do
		local angle = angleOf(index + 0.5)
		local direction = Vector2.new(math.cos(angle), math.sin(angle))
		self:_newLine(parent, direction * SPOKE_FROM, direction * SkillWheel.RADIUS, RING_COLOR, 1).BackgroundTransparency = 0.75
		for _, distance in ipairs(SPOKE_KNOTS) do
			local knot, stroke = newCircle("Frame", parent, RING_COLOR)
			stroke.Transparency = 0.45
			self:_put(knot, direction * distance, 14, 4)
		end
	end
end

-- The medal in the middle.
function SkillWheel:_buildMiddle(parent)
	local function diamond(size, light, dark, rotation)
		local square = self:_put(create("Frame", parent, {
			Rotation = 45,
			BackgroundColor3 = Color3.new(1, 1, 1),
			BorderSizePixel = 0,
		}), Vector2.zero, size)
		create("UIGradient", square, { Rotation = rotation, Color = ColorSequence.new(light, dark) })
		return square
	end
	local silver, iron = SILVER, Color3.fromRGB(86, 92, 104)
	UiKit.outline(diamond(148, silver, iron, 60), Color3.fromRGB(20, 24, 32), 0)
	diamond(136, Color3.fromRGB(52, 57, 66), Color3.fromRGB(24, 27, 33), 45)
	diamond(128, iron, silver, 45)
	diamond(118, Color3.fromRGB(150, 156, 166), Color3.fromRGB(58, 63, 72), 30)
	local inlay = diamond(96, Color3.fromRGB(190, 196, 206), Color3.fromRGB(78, 84, 94), 80)
	self.inlay = UiKit.outline(inlay, SILVER, 0.35)

	local rank = label(parent, "", 10, Enum.Font.Merriweather)
	rank.TextXAlignment = Enum.TextXAlignment.Center
	rank.FontFace = Font.new("rbxasset://fonts/families/Merriweather.json", Enum.FontWeight.Bold)
	rank.TextStrokeColor3 = Color3.fromRGB(16, 18, 22)
	rank.TextStrokeTransparency = 0.1
	self:_put(rank, Vector2.zero, 150)
	self.rank = rank
end

-- The shape in the hub of a branch. It does not turn with the wheel.
function SkillWheel:_buildEmblem(branch, parent, middle, emblem, color)
	local RADIUS = 14
	local sides = emblem.sides
	if sides == 0 then
		local circle, stroke = newCircle("Frame", parent, color)
		circle.BackgroundTransparency = 1
		stroke.Thickness = 2
		fading(branch, stroke, "Transparency", 0)
		self:_put(circle, middle, RADIUS * 2)
		return
	end
	local function corner(number)
		local angle = -math.pi / 2 + math.rad(emblem.turn) + number * 2 * math.pi / sides
		return Vector2.new(math.cos(angle), math.sin(angle)) * RADIUS
	end
	for number = 1, sides do
		local line = self:_newLine(parent, corner(number - 1), corner(number), color, 1.5)
		fading(branch, line, "BackgroundTransparency", 0)
		self.lines[#self.lines].around = middle
	end
end

function SkillWheel:_buildConstellation(branch, index, parent, color)
	local constellation = CONSTELLATIONS[index]
	local stars = starsOf(constellation)
	for i = 1, #constellation.lines, 2 do
		local line = self:_newLine(parent, stars[constellation.lines[i]], stars[constellation.lines[i + 1]], color, 1)
		fading(branch, line, "BackgroundTransparency", 0.25)
	end
	for _, place in ipairs(stars) do
		fading(branch, self:_newGlow(parent, place, 34, color), "ImageTransparency", 0)
		local star = create("Frame", parent, { BackgroundColor3 = color:Lerp(Color3.new(1, 1, 1), 0.6), BorderSizePixel = 0 })
		create("UICorner", star, { CornerRadius = UDim.new(0.5, 0) })
		fading(branch, star, "BackgroundTransparency", 0)
		self:_put(star, place, 7, 2)
	end
end

function SkillWheel:_buildNode(branch, index, skill, parent, color)
	local isCrown = skill.place == "Crown"
	local button, stroke = newCircle("TextButton", parent, color)
	button.Name = skill.name
	button.AutoButtonColor = false
	button.Text = skill.icon
	button.TextColor3 = UiKit.TEXT
	button.Font = Enum.Font.GothamBold
	local node = { branch = index, skill = skill, button = button, stroke = stroke, color = color, size = isCrown and CROWN or NODE }
	node.halo = UiKit.outline(button, color, 1)
	node.halo.Thickness = 7
	node.name = label(button, skill.name, NAME_SIZE, Enum.Font.GothamMedium)
	node.name.AnchorPoint = Vector2.new(0.5, 0)
	node.name.Position = UDim2.new(0.5, 0, 1, 4)
	node.name.Size = UDim2.fromOffset(110, 12)
	node.name.TextXAlignment = Enum.TextXAlignment.Center
	node.name.TextStrokeColor3 = FILL
	self:_put(button, onBranch(index, PLACES[skill.place]), node.size, 5)
	if not isCrown then
		self.points[#self.points].growth = NODE_GROWTH
	end

	local function choose()
		if self.near == index then
			self.info.onNode(node)
		end
	end
	button.Activated:Connect(choose)
	button.SelectionGained:Connect(choose)
	button.MouseEnter:Connect(function()
		self.hovered = node
		self:_paintNode(node)
	end)
	button.MouseLeave:Connect(function()
		if self.hovered == node then
			self.hovered = nil
		end
		self:_paintNode(node)
	end)
	table.insert(branch.nodes, node)
	table.insert(self.nodes, node)
end

function SkillWheel:_buildBranch(index, info)
	local color = info.color
	local frame = create("Frame", self.frame, { Name = info.name, Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
	local branch = { frame = frame, class = info, fading = {}, links = {}, nodes = {}, fade = 0, zoom = 0 }
	self.branches[index] = branch
	local function at(place)
		return onBranch(index, place)
	end

	self:_buildConstellation(branch, index, frame, color)
	for _, place in ipairs({ HUB_PLACE, PLACES.Crown }) do
		fading(branch, self:_newGlow(frame, at(place), 150, color), "ImageTransparency", 0.35)
	end
	local stars = CONSTELLATIONS[index].stars
	local start, finish = at(START), Vector2.new(stars[1], stars[2])
	fading(branch, self:_newLine(frame, start, finish, color, 5), "BackgroundTransparency", 0.86)
	fading(branch, self:_newLine(frame, start, finish, color, 1.2), "BackgroundTransparency", 0.35)
	for _, line in ipairs(LINES) do
		local from = line.from and PLACES[line.from] or HUB_PLACE
		local object = self:_newLine(frame, at(from), at(PLACES[line.to]), color, 1.2)
		-- It lights up with the skill it goes to; to the last one, with the one it comes from.
		branch.links[object] = line.to == "Crown" and line.from or line.to
		fading(branch, object, "BackgroundTransparency", 0.4)
	end
	for _, place in ipairs(DOTS) do
		local dot, stroke = newCircle("Frame", frame, color)
		dot.BackgroundColor3 = color
		fading(branch, dot, "BackgroundTransparency", 0.35)
		fading(branch, stroke, "Transparency", 0.2)
		self:_put(dot, at(place), DOT, 2)
	end
	local halo, haloStroke = newCircle("Frame", frame, color)
	fading(branch, halo, "BackgroundTransparency", 0.4)
	fading(branch, haloStroke, "Transparency", 0.45)
	self:_put(halo, at(PLACES.Crown), CROWN + 18)
	for _, size in ipairs({ HUB, HUB - 12 }) do
		local circle, stroke = newCircle("Frame", frame, color)
		fading(branch, circle, "BackgroundTransparency", 0)
		fading(branch, stroke, "Transparency", size == HUB and 0 or 0.5)
		self:_put(circle, at(HUB_PLACE), size)
	end
	self:_buildEmblem(branch, frame, at(HUB_PLACE), info.emblem, color)
	for _, skill in ipairs(info.skills) do
		self:_buildNode(branch, index, skill, frame, color)
	end
end

-- What is pressed to go to a branch.
function SkillWheel:_buildHits()
	self.hits = create("Frame", self.frame, { Name = "Hits", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
	for index, info in ipairs(SkillCatalog.CLASSES) do
		local hit = create("TextButton", self.hits, {
			Name = info.name,
			BackgroundTransparency = 1,
			Text = "",
			Selectable = false, -- There is a list for that.
		})
		self:_put(hit, onBranch(index, Vector2.new(310, 0)), 236)
		hit.Activated:Connect(function()
			self.info.onBranch(index)
		end)
		hit.MouseEnter:Connect(function()
			self.hoveredBranch = index
			self.info.onHover(index)
		end)
		hit.MouseLeave:Connect(function()
			if self.hoveredBranch == index then
				self.hoveredBranch = nil
				self.info.onHover(nil)
			end
		end)
	end
end

------------------------------------------------------------------------------- Where things are

-- From the map to the screen.
function SkillWheel:_place()
	local view = self.view
	local scale, middle = view.scale, view.center
	local cos, sin = math.cos(view.turn) * scale, math.sin(view.turn) * scale
	local function project(place)
		return middle.X + place.X * cos - place.Y * sin, middle.Y + place.X * sin + place.Y * cos
	end
	local whole, near = self.info.whole.scale, self.info.near.scale
	local nearness = math.clamp((scale - whole) / (near - whole), 0, 1)
	for _, point in ipairs(self.points) do
		local x, y = project(point.place)
		local size = math.max(point.size * scale * (1 + (point.growth or 0) * nearness), point.least)
		point.object.Position = UDim2.fromOffset(x, y)
		point.object.Size = UDim2.fromOffset(size, size)
	end
	for _, line in ipairs(self.lines) do
		local x, y, toX, toY
		if line.around then
			x, y = project(line.around)
			toX, toY = x + line.to.X * scale, y + line.to.Y * scale
			x, y = x + line.from.X * scale, y + line.from.Y * scale
		else
			x, y = project(line.from)
			toX, toY = project(line.to)
		end
		local length = math.sqrt((toX - x) ^ 2 + (toY - y) ^ 2)
		line.object.Position = UDim2.fromOffset((x + toX) / 2, (y + toY) / 2)
		line.object.Size = UDim2.fromOffset(length, line.width * (1 + nearness))
		line.object.Rotation = math.deg(math.atan2(toY - y, toX - x))
	end
	self.rank.TextSize = math.max(8, 19 * scale)
end

-- What they have learnt of that class.
function SkillWheel:_learnedOf(class)
	return self.state.class == class.name and self.state.learned or {}
end

function SkillWheel:_paintNode(node)
	local branch = self.branches[node.branch]
	local shown, zoom = 1 - branch.fade, branch.zoom
	local isLearned = self:_learnedOf(branch.class)[node.skill.place] == true
	local canLearn = SkillCatalog.Problem(self.state, branch.class, node.skill) == nil
	local isSelected = node == self.selected and zoom > 0
	local isLit = isSelected or node == self.hovered and zoom > 0
	local strength = (isLearned or canLearn or isLit) and 1 or lerp(1, LOCKED, zoom)

	node.button.BackgroundColor3 = isLearned and FILL:Lerp(node.color, 0.5) or FILL
	node.button.BackgroundTransparency = branch.fade
	node.button.TextTransparency = 1 - zoom * strength
	node.button.TextSize = math.max(1, node.size * self.view.scale * 0.66)
	node.stroke.Color = isSelected and UiKit.TEXT or node.color
	node.stroke.Thickness = 1 + zoom
	node.stroke.Transparency = 1 - shown * strength
	node.halo.Transparency = isLit and 0.7 or canLearn and zoom > 0 and 0.85 or 1
	node.name.Visible = zoom > 0.1
	node.name.TextTransparency = 1 - zoom * strength
	node.name.TextStrokeTransparency = 1 - zoom * 0.6
end

function SkillWheel:_paint(branch)
	local shown = 1 - branch.fade
	local learned = self:_learnedOf(branch.class)
	for _, part in ipairs(branch.fading) do
		local link = branch.links[part.object]
		local transparency = part.transparency
		if link then
			local color = branch.class.color
			part.object.BackgroundColor3 = learned[link] and color:Lerp(Color3.new(1, 1, 1), 0.4) or color
			transparency = learned[link] and 0 or transparency
		end
		part.object[part.property] = 1 - (1 - transparency) * shown
	end
	for _, node in ipairs(branch.nodes) do
		self:_paintNode(node)
	end
end

-- The one they look at stands out; if there is none, the one of their class does.
function SkillWheel:_fadeOf(index)
	if self.near then
		return index == self.near and 0 or DARKER
	elseif self.highlighted then
		return index == self.highlighted and 0 or DARK
	end
	local class = self.state.class
	return class and class ~= self.branches[index].class.name and DARK or 0
end

-- Returns whether there is something left to move.
function SkillWheel:_step(deltaTime)
	local isMoving = false
	local motion = self.motion
	if motion then
		motion.time = math.min(motion.time + deltaTime, ZOOM_SECONDS)
		local from, to = motion.from, motion.to
		local amount = TweenService:GetValue(motion.time / ZOOM_SECONDS, Enum.EasingStyle.Cubic, Enum.EasingDirection.InOut)
		local scale = from.scale * (to.scale / from.scale) ^ amount
		-- What it moves goes with what it grows, for it to look like getting near.
		local moved = from.scale == to.scale and amount or (scale - from.scale) / (to.scale - from.scale)
		self.view = { scale = scale, center = from.center:Lerp(to.center, moved), turn = lerp(from.turn, to.turn, amount) }
		self:_place()
		if motion.time < ZOOM_SECONDS then
			isMoving = true
		else
			self.motion = nil
		end
	end
	local speed = math.min(1, deltaTime * FADE_SPEED)
	for index, branch in ipairs(self.branches) do
		local fade, zoom = self:_fadeOf(index), index == self.near and 1 or 0
		if branch.fade ~= fade or branch.zoom ~= zoom or (motion and branch.zoom > 0) then
			branch.fade = math.abs(fade - branch.fade) < 0.01 and fade or lerp(branch.fade, fade, speed)
			branch.zoom = math.abs(zoom - branch.zoom) < 0.01 and zoom or lerp(branch.zoom, zoom, speed)
			self:_paint(branch)
			isMoving = true
		end
	end
	return isMoving
end

function SkillWheel:_wake()
	if self.connection then
		return
	end
	self.connection = RunService.RenderStepped:Connect(function(deltaTime)
		if not self:_step(deltaTime) then
			self.connection:Disconnect()
			self.connection = nil
		end
	end)
end

-------------------------------------------------------------------------------

function SkillWheel:LookAt(index)
	self.near = index
	self.hovered = nil
	self.hits.Visible = index == nil
	self.outside.Visible = index ~= nil
	for _, node in ipairs(self.nodes) do
		node.button.Selectable = node.branch == index
		node.button.Active = node.branch == index
	end
	local view = index and self.info.near or self.info.whole
	local turn = index and -angleOf(index) or 0
	-- The short way around.
	local from = self.view.turn
	turn = from + (turn - from + math.pi) % (2 * math.pi) - math.pi
	self.motion = { time = 0, from = self.view, to = { scale = view.scale, center = view.center, turn = turn } }
	self:_wake()
end

function SkillWheel:Highlight(index)
	self.highlighted = index
	self:_wake()
end

function SkillWheel:Select(node)
	local previous = self.selected
	self.selected = node
	if previous then
		self:_paintNode(previous)
	end
	self:_paintNode(node)
end

function SkillWheel:SetState(state)
	self.state = state
	local class = state.class and SkillCatalog.ClassOf(state.class)
	self.rank.Text = (state.class or SkillCatalog.COMMONER):upper()
	self.inlay.Color = class and class.color or SILVER
	self.glow.ImageColor3 = class and class.color:Lerp(MIDDLE_GLOW, 0.4) or MIDDLE_GLOW
	for _, branch in ipairs(self.branches) do
		self:_paint(branch)
	end
	self:_wake()
end

function SkillWheel.New(parent, info)
	local self = setmetatable({
		frame = create("Frame", parent, { Name = "Wheel", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 }),
		info = info,
		view = { scale = info.whole.scale, center = info.whole.center, turn = 0 },
		state = { learned = {}, branchXp = {} },
		points = {},
		lines = {},
		branches = {},
		nodes = {},
	}, SkillWheel)
	self.outside = create("TextButton", self.frame, {
		Name = "Outside",
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		Text = "",
		Selectable = false,
		Visible = false,
	})
	self.outside.Activated:Connect(info.onOutside)

	local back = create("Frame", self.frame, { Name = "Rings", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
	self.glow = self:_newGlow(back, Vector2.zero, 720, MIDDLE_GLOW)
	self.glow.ImageTransparency = 0.1
	self:_buildRings(back)
	for index, branch in ipairs(SkillCatalog.CLASSES) do
		self:_buildBranch(index, branch)
	end
	self:_buildMiddle(create("Frame", self.frame, { Name = "Middle", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 }))
	self:_buildHits()
	self:SetState(self.state)
	self:_place()
	return self
end

function SkillWheel:Destroy()
	if self.connection then
		self.connection:Disconnect()
	end
	self.frame:Destroy()
end

return SkillWheel
