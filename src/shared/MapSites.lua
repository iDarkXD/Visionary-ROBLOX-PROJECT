--[[
	MapSites (ModuleScript, shared)

	The picture of the map and the places on it, for whatever shows it (see Minimap and
	AirdropMenu). In map space: studs from the north-west corner of the map, X to the east and Z
	to the south, as Lands.Origin.

		MapSites.IMAGES, MapSites.SIZE    -- The picture, in four (north-west, north-east...), and the studs it covers.
		MapSites.LIST                     -- { name, x, z, radius, isInTown }
		MapSites.Origin() -> the CFrame of that corner, or nil without a map
		MapSites.NameAt(x, z) -> the name of the place there, or nil
]]

local MapSites = {}

MapSites.IMAGES = { "rbxassetid://73582601141889", "rbxassetid://134171929531828", "rbxassetid://101369056354079", "rbxassetid://139954122809706" }
MapSites.SIZE = Vector2.new(12000, 9008) -- Plan.HIGH - Plan.LOW, in MapPlan.
MapSites.LIST = {
	{"TOWN",6032,4544,290},{"AIRFIELD",1537,1509,530},{"POWER PLANT",3721,1573,230},
	{"TOXIC LAKE",3796,2260,255},{"CAMP",7174,1571,200},{"RADIO",8838,1232,90},
	{"BUNKER",10807,1091,155},{"DEAD CITY",3017,4388,560},{"QUARRY",1408,7523,260},
	{"RUINS",3913,6997,190},{"PYRAMID",6149,7378,230},{"COLISEUM",9434,4481,260},
	{"JUNKYARD",8376,7076,250},{"CAVE",11120,7134,80},{"OUTPOST",10289,8017,98},
	{"REFUGE",5789,4458,32,true},{"CLINIC",6175,4739,24,true},{"HALL",6032,4304,39,true},
	{"STORE",6264,4443,26,true},{"MISSIONS",6257,4668,32,true},{"EAST AVE",6408,4544,85,true},
}

local NEAR = 1.6 -- Up to this many times its radius, a point is still said to be in a place.

local lands

function MapSites.Origin()
	if not lands or not lands.Parent then
		local map = workspace:FindFirstChild("Map")
		lands = map and map:FindFirstChild("Lands")
	end
	return lands and lands:GetAttribute("Origin")
end

function MapSites.NameAt(x, z)
	local best, name = NEAR, nil
	for _, site in ipairs(MapSites.LIST) do
		local share = math.sqrt((site[2] - x) ^ 2 + (site[3] - z) ^ 2) / site[4]
		if not site[5] and share < best then
			best, name = share, site[1]
		end
	end
	return name
end

return MapSites
