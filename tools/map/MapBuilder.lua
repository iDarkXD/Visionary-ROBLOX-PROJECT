--[[
	Builds the map around the town: its terrain, and Workspace.Map. Studio tool: the game does not run
	it, and running it again discards hand edits to that model and to the terrain.

	To use (Studio, edit mode): put the folder "tools" in ModuleScripts and run
	require(map.MapBuilder).Install(). It takes some minutes. What there is and where is in MapPlan.

	TODO: decision pending. The places are only sketches, to see how big and how far they are: each of
	them is to be built in detail.
]]

local Town = script.Parent.Parent.town
local Kit = require(Town.TownKit)
local TownBuilder = require(Town.TownBuilder)
local Ground = require(script.Parent.MapGround)
local Places = require(script.Parent.MapPlaces)
local Plan = require(script.Parent.MapPlan)
local Wilds = require(script.Parent.MapWilds)

local Builder = {}

local ORIGIN = TownBuilder.ORIGIN
local LANDS_STEP = 64
local WALL_LENGTH, WALL_HEIGHT = 1024, 1200 -- A part cannot be longer than 2048.

-- Nobody falls off the edge of the world.
local function addEdge(parent)
	local middle, half = (Plan.LOW + Plan.HIGH) / 2, (Plan.HIGH - Plan.LOW) / 2
	local function wall(x, z, sizeX, sizeZ)
		local part = Instance.new("Part")
		part.Name = "Edge"
		part.Anchored = true
		part.Transparency = 1
		part.CastShadow, part.CanTouch, part.CanQuery = false, false, false
		part.Size = Vector3.new(sizeX, WALL_HEIGHT, sizeZ)
		part.CFrame = ORIGIN * CFrame.new(x, WALL_HEIGHT / 2 - 150, z)
		part.Parent = parent
	end
	for _, side in ipairs({ -1, 1 }) do
		local reach = half - Vector2.one * Ground.EDGE
		for x = -half.X, half.X, WALL_LENGTH do
			wall(middle.X + x, middle.Y + side * reach.Y, WALL_LENGTH, 8)
		end
		for z = -half.Y, half.Y, WALL_LENGTH do
			wall(middle.X + side * reach.X, middle.Y + z, 8, WALL_LENGTH)
		end
	end
end

-- What the game has to know of the map: which land is where (see src/client/Climate.lua).
local function addLands(parent)
	local lands = Instance.new("StringValue")
	lands.Name = "Lands"
	lands.Value = Ground.Lands(LANDS_STEP)
	lands:SetAttribute("Names", table.concat(Plan.LANDS, ","))
	lands:SetAttribute("Step", LANDS_STEP)
	lands:SetAttribute("Rows", math.floor((Plan.HIGH.Y - Plan.LOW.Y) / LANDS_STEP + 0.5))
	lands:SetAttribute("Origin", ORIGIN * CFrame.new(Plan.LOW.X, 0, Plan.LOW.Y))
	lands.Parent = parent
end

-- The terrain. Yields.
function Builder.Land(onProgress)
	Ground.Prepare()
	workspace.Terrain:Clear()
	Ground.Draw(ORIGIN, onProgress)
	task.wait(5) -- Studio would not show what is dug in a ground that it has not drawn yet.
	Places.Dig(ORIGIN)
end

-- What stands on it. Yields.
function Builder.Things()
	Ground.Prepare()
	Kit.Prepare()
	local old = workspace:FindFirstChild("Map")
	if old then
		old:Destroy()
	end
	local map = Instance.new("Model")
	map.Name = "Map"
	map.Parent = workspace -- Empty: one large model at once would freeze Studio.
	addEdge(Kit.Group(map, "Edge"))
	addLands(map)
	Places.Draw(map, ORIGIN)
	local counts = Wilds.Draw(Kit.Group(map, "Wilds"), ORIGIN)
	require(script.Parent.MinimapSurvey).Install(map)
	return map, counts
end

function Builder.Install(onProgress)
	Builder.Land(onProgress)
	return Builder.Things()
end

return Builder
