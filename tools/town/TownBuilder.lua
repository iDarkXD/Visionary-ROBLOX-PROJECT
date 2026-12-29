--[[
	Builds the town, the centre of the map: Workspace.Town and the light of the world.
	Studio tool: the game does not run it, and running it again discards hand edits to the model.

	To use (Studio, edit mode): put the folder "tools" in ModuleScripts and run
	require(town.TownBuilder).Install(). It takes some seconds. Its ground is drawn with that of the
	map (see map.MapBuilder).

	What the game looks for in it:
		SafeSpawn        where players appear (see TestWorld)
		tag "SafeZone"   volumes in which nobody gets hurt (see TestWorld)
		tag "Vault"      the vaults of the town hall (see Vault)
		tag "NightLight" what is lit at night (see NightLights)
		tags "Target", "ShootingRange"   those of the shooting range (see ShootingRange)
		where people stand (see Townsfolk): tags "Shop", "Armory", "Clinic" and "Canteen" (see Shop),
		"Missions" (see Missions), and those of Neighbors
]]

local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")

local Kit = require(script.Parent.TownKit)
local Buildings = require(script.Parent.TownBuildings)
local Ground = require(script.Parent.TownGround)
local Outside = require(script.Parent.TownOutside)
local Plaza = require(script.Parent.TownPlaza)
local Arrival = require(script.Parent.ArrivalPlaza)
local Paving = require(script.Parent.PlazaPaving)
local Urban = require(script.Parent.TownUrban)
local Architecture = require(script.Parent.TownArchitecture)
local Finishes = require(script.Parent.TownFinishes)
local Weathering = require(script.Parent.TownWeathering)
local EastDistrict = require(script.Parent.EastDistrict)
local Canopies = require(script.Parent.Canopies)
local Reclamation = require(script.Parent.Reclamation)
local TownMaterials = require(script.Parent.TownMaterials)
local Quarter = require(script.Parent.TownQuarter)
local Walls = require(script.Parent.TownWalls)

local Builder = {}

-- The middle of the map. In multiples of 4, the size of the cells of the terrain. The north of the map
-- is towards -X, which is where the camera of the menu looks (see MenuTerrain): whoever comes from it
-- finds the town hall in front.
local ORIGIN = CFrame.new(0, 24, 2500) * CFrame.Angles(0, math.pi / 2, 0)
Builder.ORIGIN = ORIGIN

-- TODO: decision pending (how far the safe zone reaches). Up to just outside the walls.
local SAFE_RADIUS = 279
local SAFE_LOW, SAFE_HIGH = -8, 90

local SPAWN = Vector3.new(0, 0, 122) -- It looks to the north, at the town hall.

-- What there is around the square: its direction (degrees from the north, clockwise) and how far it is.
local PLOTS = {
	{ Buildings, "TownHall", 0, 243 },
	{ Walls, "Containers", 15.5, 251 },
	{ Walls, "NorthGate", Ground.GATES.North, 251 },
	{ Buildings, "ShootingRange", 37, 250 },
	{ Buildings, "Workshop", 49, 247 },
	{ Quarter, "House", 57, 241, 3 },
	{ Buildings, "GeneralStore", 66.5, 251 },
	{ Quarter, "House", 76, 241, 1, true },
	{ Walls, "EastGate", Ground.GATES.East, 255 },
	{ Quarter, "Library", 104, 246 },
	{ Buildings, "Missions", 119, 256 },
	{ Buildings, "Armory", 132, 244 },
	{ Buildings, "Clinic", 143.5, 244 },
	{ Quarter, "Chapel", 155.5, 251 },
	{ Walls, "MainGate", Ground.GATES.South, 240 },
	{ Buildings, "Canteen", 200, 245 },
	{ Quarter, "House", 211, 241, 4 },
	{ Buildings, "Gym", 221, 244 },
	{ Buildings, "Arcade", 237, 253 },
	{ Quarter, "House", 250, 241, 2, true },
	{ Quarter, "House", 258, 241, 5 },
	{ Walls, "WestGate", Ground.GATES.West, 255 },
	{ Buildings, "Refuge", 290, 256 },
	{ Quarter, "Farm", 306, 252 },
	{ Buildings, "WorldMap", 328, 245 },
	{ Buildings, "WaterTower", 342, 272 },
	{ Walls, "Concrete", 328, 267, 8, 13.6 },
	{ Kit, "Watchtower", 13, 268, 20 },
	{ Kit, "Watchtower", 82.4, 252, 17 },
	{ Kit, "Watchtower", 164.4, 251, 17 },
	{ Kit, "Watchtower", 281.4, 253, 17, Kit.Colors.Purple },
}

-- What the palisades close between them: from one direction to another.
local GAPS = {
	{ 10, 13 }, { 18, 21.3 }, { 25.5, 30 }, { 44, 46 }, { 52, 53.8 }, { 60.2, 62.4 }, { 70.6, 72.8 }, { 79.2, 85.5 }, { 97.4, 99.1 },
	{ 108.9, 112 }, { 124.2, 127.4 }, { 136.6, 139.4 }, { 147.6, 150.5 }, { 160.5, 168.6 }, { 191.4, 194.7 }, { 205.3, 207.8 }, { 214.2, 216.4 },
	{ 225.6, 228.8 }, { 245.2, 246.8 }, { 253.2, 254.8 }, { 261.2, 264.4 }, { 279.5, 283.5 }, { 296.5, 299.9 }, { 312.1, 316.4 }, { 339.6, 350 },
}
local GAP_DISTANCE, GAP_PIECE = 262, 18

-- The light of the day. The other hours are DayNight's.
local LIGHT = {
	Lighting = {
		Brightness = 2.7,
		Ambient = Color3.fromRGB(88, 82, 76),
		OutdoorAmbient = Color3.fromRGB(138, 128, 116),
		ColorShift_Top = Color3.fromRGB(70, 46, 18),
		ExposureCompensation = 0.12,
		EnvironmentDiffuseScale = 0.6,
		EnvironmentSpecularScale = 0.6,
	},
	Atmosphere = {
		Density = 0.34,
		Offset = 0,
		Haze = 1.9,
		Glare = 0.25,
		Color = Color3.fromRGB(210, 190, 160),
		Decay = Color3.fromRGB(150, 126, 102),
	},
	SunRaysEffect = { Intensity = 0.05, Spread = 0.7 },
	Clouds = { Cover = 0.56, Density = 0.35, Color = Color3.fromRGB(255, 236, 212) },
}

local function spot(direction, distance)
	local angle = math.rad(direction)
	local out = Vector3.new(math.sin(angle), 0, -math.cos(angle))
	return ORIGIN * CFrame.lookAlong(out * distance, out)
end

local function newPart(className, parent, name, size, cframe)
	local part = Instance.new(className)
	part.Name = name
	part.Anchored = true
	part.Transparency = 1
	part.CastShadow = false
	part.CanTouch = false
	part.Size = size
	part.CFrame = cframe
	part.Parent = parent
	return part
end

local function addSpawn(parent)
	local top = Ground.PAVED_HEIGHT + 0.05
	local spawn = newPart("SpawnLocation", parent, "SafeSpawn", Vector3.new(14, 1, 14), ORIGIN * CFrame.new(SPAWN + Vector3.yAxis * (top - 0.5)))
	spawn.Neutral = true
	spawn.Duration = 0
end

-- Six boxes across the town: together they are a shape with twelve sides.
local function addSafeZone(parent)
	local size = Vector3.new(2 * SAFE_RADIUS, SAFE_HIGH - SAFE_LOW, 2 * SAFE_RADIUS * math.tan(math.pi / 12))
	for i = 0, 5 do
		local zone = newPart("Part", parent, "SafeZone", size, ORIGIN * CFrame.new(0, (SAFE_LOW + SAFE_HIGH) / 2, 0) * CFrame.Angles(0, i * math.pi / 6, 0))
		zone.CanCollide = false
		zone.CanQuery = false
		CollectionService:AddTag(zone, "SafeZone")
	end
end

local function apply(instance, properties)
	for name, value in pairs(properties) do
		instance[name] = value
	end
end

function Builder.Light()
	apply(Lighting, LIGHT.Lighting)
	for className, properties in pairs(LIGHT) do
		if className ~= "Lighting" then
			local parent = className == "Clouds" and workspace.Terrain or Lighting
			local effect = parent:FindFirstChildOfClass(className) or Instance.new(className)
			apply(effect, properties)
			effect.Parent = parent
		end
	end
end

-- Yields.
function Builder.Install()
	local old = workspace:FindFirstChild("Town")
	if old then
		old:Destroy()
	end
	Kit.Prepare()

	local town = Instance.new("Model")
	town.Name = "Town"
	local square = Kit.Group(town, "Square")
	local joints = Ground.Pave(square, ORIGIN)
	Kit.Seed(3)
	Plaza.Draw(Kit.Brush(square, ORIGIN * CFrame.new(0, Ground.PAVED_HEIGHT, 0)), joints)
	task.wait()

	for i, plot in ipairs(PLOTS) do
		local from, name, direction, distance = plot[1], plot[2], plot[3], plot[4]
		Kit.Seed(i)
		from[name](Kit.Brush(Kit.Group(town, name), spot(direction, distance)), table.unpack(plot, 5))
		task.wait()
	end
	Kit.Seed(40)
	for _, gap in ipairs(GAPS) do
		local length = math.rad(gap[2] - gap[1]) * GAP_DISTANCE
		local count = math.ceil(length / GAP_PIECE)
		for i = 1, count do
			local direction = gap[1] + (gap[2] - gap[1]) * (i - 0.5) / count
			Walls.Palisade(Kit.Brush(Kit.Group(town, "Palisade"), spot(direction, GAP_DISTANCE)), length / count)
		end
	end

	Kit.Seed(5)
	Outside.Draw(Kit.Brush(Kit.Group(town, "Outside"), ORIGIN))

	local rules = Kit.Group(town, "Rules")
	addSpawn(rules)
	Arrival.Install(town)
	Paving.Install(town)
	Urban.Install(town)
	Architecture.Install(town)
	Finishes.Install(town)
	Weathering.Install(town)
	EastDistrict.Install(town)
	Canopies.Install(town)
	TownMaterials.Install(town)
	Reclamation.Install(town)
	addSafeZone(rules)
	Builder.Light()
	town.Parent = workspace
	return town
end

return Builder
