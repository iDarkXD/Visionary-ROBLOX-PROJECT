--[[
	Builds the town, the centre of the map: Workspace.Town, its terrain and the light of the world.
	Studio tool: the game does not run it, and running it again discards hand edits to the model.

	To use (Studio, edit mode): put the files of this folder in ModuleScripts, all of them in the same
	place, and run require(TownBuilder).Install(). It takes some seconds.

	What the game looks for in it:
		SafeSpawn        where players appear (see TestWorld)
		tag "SafeZone"   volumes in which nobody gets hurt (see TestWorld)
		tag "Shop", "Missions"   where those whom the players talk to stand (see Townsfolk)
		tag "Vault"      the vault of the town hall (see Vault)
		tag "NightLight" what is lit at night (see NightLights)
]]

local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")

local Kit = require(script.Parent.TownKit)
local Buildings = require(script.Parent.TownBuildings)
local Ground = require(script.Parent.TownGround)
local Outside = require(script.Parent.TownOutside)
local Plaza = require(script.Parent.TownPlaza)
local Walls = require(script.Parent.TownWalls)

local Builder = {}

-- TODO: decision pending (where the town goes in the final map). In multiples of 4, the size of the
-- cells of the terrain. The north of the map is towards -X, which is where the camera of the menu
-- looks (see MenuTerrain): whoever comes from it finds the town hall in front.
local ORIGIN = CFrame.new(0, 24, 2500) * CFrame.Angles(0, math.pi / 2, 0)

-- TODO: decision pending (how far the safe zone reaches). Up to just outside the gates.
local SAFE_RADIUS = 158
local SAFE_LOW, SAFE_HIGH = -8, 76

local SPAWN = Vector3.new(14, 0, 56) -- It looks to the north, at the town hall.

-- What there is around the square: its direction (degrees from the north, clockwise) and how far it is.
local PLOTS = {
	{ Buildings, "TownHall", 0, 125 },
	{ Buildings, "ShootingRange", 51, 131 },
	{ Buildings, "GeneralStore", 74.6, 132 },
	{ Buildings, "Missions", 114, 138 },
	{ Buildings, "Arcade", 247, 135 },
	{ Buildings, "Refuge", 300, 120 },
	{ Buildings, "WaterTower", 317.6, 143 },
	{ Buildings, "Workshop", 329, 136 },
	{ Walls, "NorthGate", Ground.ROADS.North, 132 },
	{ Walls, "EastGate", Ground.ROADS.East, 136 },
	{ Walls, "MainGate", Ground.ROADS.South, 122 },
	{ Walls, "WestGate", Ground.ROADS.West, 136 },
	{ Walls, "Containers", 31, 131 },
	{ Walls, "Concrete", 317.6, 133, 2, 13.6 },
	{ Walls, "Concrete", 338, 134, 2, 8.6 },
	{ Walls, "Palisade", 65.4, 132, 9 },
	{ Walls, "Palisade", 130.4, 136, 16.4 }, { Walls, "Palisade", 137.2, 136, 16.4 }, { Walls, "Palisade", 144, 136, 16.4 },
	{ Walls, "Palisade", 150.8, 136, 16.4 }, { Walls, "Palisade", 157.6, 136, 16.4 },
	{ Walls, "Palisade", 202.4, 136, 15.8 }, { Walls, "Palisade", 208.9, 136, 15.8 }, { Walls, "Palisade", 215.4, 136, 15.8 },
	{ Walls, "Palisade", 221.9, 136, 15.8 }, { Walls, "Palisade", 228.5, 136, 15.8 },
	{ Kit, "Watchtower", 144, 125, 17 },
	{ Kit, "Watchtower", 215.4, 125, 17, Kit.Colors.Purple },
}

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

-- Nobody falls off the edge of the world.
local function addEdge(parent)
	local SIDES, HEIGHT = 24, 220
	local width = 2 * Ground.EDGE * math.tan(math.pi / SIDES) + 2
	for i = 0, SIDES - 1 do
		newPart("Part", parent, "Edge", Vector3.new(width, HEIGHT, 2), spot(i * 360 / SIDES, Ground.EDGE) * CFrame.new(0, HEIGHT / 2 - 30, 0))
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
	Ground.Clear(ORIGIN)
	Ground.Draw(ORIGIN)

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

	Kit.Seed(5)
	Outside.Draw(Kit.Brush(Kit.Group(town, "Outside"), ORIGIN))

	local rules = Kit.Group(town, "Rules")
	addSpawn(rules)
	addSafeZone(rules)
	addEdge(rules)
	Builder.Light()
	town.Parent = workspace
	return town
end

return Builder
