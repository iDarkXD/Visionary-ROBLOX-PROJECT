--[[
	The ground of the town (see TownBuilder): what its terrain is like, which is drawn with that of
	the rest of the map (see map.MapGround), and the flagstones of the square. Studio tool: the game
	does not run it.

	In town space, the square is around the origin at Y = 0, X goes to the east and Z to the south.
	Directions are degrees from the north, clockwise.
]]

local Kit = require(script.Parent.TownKit)

local Ground = {}

local C, M = Kit.Colors, Enum.Material
local rgb, v3 = Color3.fromRGB, Vector3.new

-- The ways out of the town.
Ground.GATES = { North = 24, East = 91, South = 180, West = 268 }

-- Beyond is the rest of the map (see tools/map).
Ground.RADIUS = 420

-- The square, up to the fronts of the buildings.
Ground.PAVED = 225
Ground.PAVED_HEIGHT = 0.35
Ground.HOLLOW = 213 -- Up to here there is no terrain under it: nobody would see it.

-- The floor of the town ends there, and from there the wild begins.
local YARD, WILD = 279, 345
local CELL = 4 -- The size of those of the terrain.

local function smoothstep(a, b, v)
	local t = math.clamp((v - a) / (b - a), 0, 1)
	return t * t * (3 - 2 * t)
end

-- Where something is, from the middle of the town: how far, and in which direction.
local function polar(x, z)
	return math.sqrt(x * x + z * z), math.deg(math.atan2(x, -z)) % 360
end

-- How far apart two directions are.
local function apart(a, b)
	return math.abs((a - b + 180) % 360 - 180)
end

-- How deep into each kind of land a point is: positive inside it.
local function forestAmount(x, z)
	local distance, direction = polar(x, z)
	local edge = math.noise(x / 34, z / 34, 2.2) * 26
	return math.min(distance - 303, (52 - apart(direction, 346)) * 2.6) + edge
end

local function jungleAmount(x, z)
	local distance, direction = polar(x, z)
	return math.min(distance - 317, (19 - apart(direction, 233)) * 4) + math.noise(x / 30, z / 30, 6.1) * 24
end

local function snowAmount(x, z)
	local distance, direction = polar(x, z)
	return math.min(distance - 333, (17 - apart(direction, 62)) * 4) + math.noise(x / 26, z / 26, 9.4) * 26
end

-- "Forest", "Jungle", "Snow" or "Meadow".
function Ground.LandAt(x, z)
	if snowAmount(x, z) > 0 then
		return "Snow"
	elseif forestAmount(x, z) > 0 then
		return "Forest"
	elseif jungleAmount(x, z) > 0 then
		return "Jungle"
	end
	return "Meadow"
end

-- Whether that is in front of a gate of the town, where people go by.
function Ground.IsWay(x, z)
	local distance, direction = polar(x, z)
	for _, gate in pairs(Ground.GATES) do
		if apart(direction, gate) < math.deg(16 / math.max(distance, 1)) then
			return true
		end
	end
	return false
end

function Ground.HeightAt(x, z)
	local distance = polar(x, z)
	local hills = math.noise(x / 52, z / 52, 3.1) * 5 + math.noise(x / 19, z / 19, 7.7) * 1.3 + 0.8
	return smoothstep(YARD + 14, WILD, distance) * hills
end

-- Enum.Material, or a name of those of the map (see map.MapGround).
function Ground.MaterialAt(x, z, height)
	local distance = polar(x, z)
	local slope = math.max(
		math.abs(Ground.HeightAt(x + CELL, z) - height),
		math.abs(Ground.HeightAt(x, z + CELL) - height)
	) / CELL
	if slope > 0.72 then
		return M.Rock
	end
	local grain = math.noise(x / 9, z / 9, 2.5)
	if distance + grain * 24 < YARD then
		return grain > 0.1 and M.Mud or M.Ground
	end
	local land = Ground.LandAt(x, z)
	if land == "Snow" then
		return M.Snow
	elseif land == "Meadow" then
		-- No blades within the walls: they would come up through the floors.
		return grain > 0.2 and distance > YARD and "MeadowBlades" or grain > -0.4 and "MeadowGrass" or M.Ground
	end
	-- Only some of it has blades of grass, which are expensive.
	return grain > 0.2 and M.Grass or grain > -0.3 and M.LeafyGrass or M.Ground
end

------------------------------------------------------------------------------- Flagstones

local STONE_SIZE = 25 -- They are at least this big.
local JOINT = 0.75 -- Between two of them.
local STONES = { rgb(170, 149, 115), rgb(157, 137, 106), rgb(180, 160, 126), rgb(146, 129, 102) }

-- What is left of a polygon on one side of a line; the normal goes to the side that is lost.
local function clip(polygon, point, normal)
	local result = {}
	for i, a in ipairs(polygon) do
		local b = polygon[i % #polygon + 1]
		local da, db = (a - point):Dot(normal), (b - point):Dot(normal)
		if da <= 0 then
			table.insert(result, a)
		end
		if da * db < 0 then
			table.insert(result, a:Lerp(b, da / (da - db)))
		end
	end
	return result
end

local function areaOf(polygon)
	local area = 0
	for i, a in ipairs(polygon) do
		local b = polygon[i % #polygon + 1]
		area += a.X * b.Y - a.Y * b.X
	end
	return math.abs(area) / 2
end

-- The two wedges of a triangle that lies flat. y: of its top.
local function triangle(list, origin, a, b, c, y, thickness)
	local function flat(point)
		return v3(point.X, y - thickness / 2, point.Y)
	end
	a, b, c = flat(a), flat(b), flat(c)
	-- Split from the corner that faces the longest side.
	local ab, ac, bc = (b - a).Magnitude, (c - a).Magnitude, (c - b).Magnitude
	if ab > ac and ab > bc then
		a, c = c, a
	elseif ac > bc and ac > ab then
		a, b = b, a
	end
	local right = (c - a):Cross(b - a).Unit
	local up = (c - b):Cross(right).Unit
	local back = (c - b).Unit
	local height = math.abs((b - a):Dot(up))
	for _, half in ipairs({ { b, right, back }, { c, -right, -back } }) do
		local length = math.abs((half[1] - a):Dot(back))
		if height > 0.06 and length > 0.06 then
			local wedge = Instance.new("WedgePart")
			wedge.Anchored = true
			wedge.Size = v3(thickness, height, length)
			wedge.CFrame = origin * CFrame.fromMatrix((a + half[1]) / 2, half[2], up, half[3])
			table.insert(list, wedge)
		end
	end
end

-- Broken flagstones, like those of the drawing of the map. Returns where several of them meet, as
-- points of the town (X and Z). Yields.
function Ground.Pave(parent, origin)
	Kit.Seed(7)
	local sites = {}
	for _ = 1, 9000 do
		local angle, distance = Kit.Random(0, 2 * math.pi), (Ground.PAVED + 8) * math.sqrt(Kit.Random(0, 1))
		local site = Vector2.new(math.cos(angle), math.sin(angle)) * distance
		local free = true
		for _, other in ipairs(sites) do
			if (other - site).Magnitude < STONE_SIZE then
				free = false
				break
			end
		end
		if free then
			table.insert(sites, site)
		end
	end

	local outline = {}
	for i = 0, 89 do
		local angle = i / 90 * 2 * math.pi
		table.insert(outline, Vector2.new(math.cos(angle), math.sin(angle)) * (Ground.PAVED + Kit.Random(-1.6, 1.6)))
	end

	local wedges, meetings = {}, {}
	for i in ipairs(STONES) do
		wedges[i] = {}
	end
	local function lay(polygon)
		if #polygon < 3 or areaOf(polygon) < 10 then
			return
		end
		local list = Kit.Pick(wedges)
		local y = Ground.PAVED_HEIGHT + Kit.Random(-0.1, 0.06)
		for i = 2, #polygon - 1 do
			triangle(list, origin, polygon[1], polygon[i], polygon[i + 1], y, 1.2)
		end
	end
	for _, site in ipairs(sites) do
		local stone = outline
		for _, other in ipairs(sites) do
			if other ~= site then
				local normal = (other - site).Unit
				stone = clip(stone, (site + other) / 2 - normal * JOINT * Kit.Random(0.3, 0.7), normal)
			end
		end
		if #stone >= 3 then
			table.insert(meetings, stone[1])
		end
		if #stone >= 3 and areaOf(stone) > 570 and Kit.Random(0, 1) < 0.55 then -- Cracked in two.
			local angle = Kit.Random(0, 2 * math.pi)
			local normal = Vector2.new(math.cos(angle), math.sin(angle))
			local point = site + normal * Kit.Random(-3, 3)
			lay(clip(stone, point - normal * 0.16, normal))
			lay(clip(stone, point + normal * 0.16, -normal))
		else
			lay(stone)
		end
	end

	for i, list in ipairs(wedges) do
		local model = Instance.new("Model")
		for _, wedge in ipairs(list) do
			wedge.Color = STONES[i]
			wedge.Material = M.Slate
			wedge.Parent = model
		end
		local stones = Kit.Join(model, "Flagstones", Enum.RenderFidelity.Precise)
		stones.CastShadow = false
		stones.Parent = parent
		task.wait()
	end

	local function disc(name, radius, top, color, material)
		local part = Instance.new("Part")
		part.Name = name
		part.Shape = Enum.PartType.Cylinder
		part.Anchored = true
		part.CastShadow = false
		part.CanTouch = false
		part.Size = v3(4, radius * 2, radius * 2)
		part.CFrame = origin * CFrame.new(0, top - 2, 0) * CFrame.Angles(0, 0, math.pi / 2)
		part.Color = color
		part.Material = material
		part.Parent = parent
		return part
	end
	-- What is seen in the joints.
	disc("Bed", Ground.HOLLOW + 10, 0.03, rgb(102, 82, 62), M.Ground)
	-- What players walk on: without the joints, where they would stumble.
	disc("Floor", Ground.PAVED, Ground.PAVED_HEIGHT, C.Stone, M.Slate).Transparency = 1
	return meetings
end

return Ground
