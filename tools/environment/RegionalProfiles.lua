-- Keys match Map.Places. Forest, Snow and Desert are biome templates.
local library = require(script.Parent.MaterialLibrary)
local profiles = {}
local function region(id, wood, boards, steel, concrete, wall, road, cloth, trees)
	local roles = {
		Beam = wood, Panel = boards, Metal = steel, Structure = concrete,
		Wall = wall, Road = road, Textile = cloth,
	}
	profiles[id] = { roles = roles, trees = trees }
end
region("Town","Oak","OiledOak","Gunmetal","Patched","Lime","UrbanRoad","Canvas",{"Oak","Pine"})
region("City","Charred","DarkWalnut","SunBleached","Ash","Smoke","UrbanRoad","FadedBlue",{"Palm","DeadTree"})
region("PowerPlant","Charred","OldPine","PaintedTeal","Soot","Smoke","UrbanRoad","Khaki",{"DeadTree","Pine"})
region("ToxicLake","Driftwood","OldPine","Galvanized","Damp","Smoke","UrbanRoad","Khaki",{"DeadTree"})
region("Airfield","Pine","ArmyCrate","OliveSteel","Apron","Aged","Runway","Khaki",{"Pine"})
region("Bunker","Walnut","DarkWalnut","ReinforcedSteel","Reinforced","Clinic","Runway","FadedBlue",{})
region("Junkyard","Driftwood","OldPine","Gunmetal","Soot","Smoke","UrbanRoad","Canvas",{"DeadTree"})
region("Forest","Cedar","OiledOak","Galvanized","Damp","Aged","UrbanRoad","Canvas",{"Pine","Oak","DeadTree"})
region("Camp","Cedar","ArmyCrate","Gunmetal","Patched","Aged","UrbanRoad","Khaki",{"Pine","Oak"})
region("Snow","Pine","OldPine","Galvanized","Frost","Lime","UrbanRoad","FadedBlue",{"FrozenPine","DeadTree"})
region("RadioTower","Pine","ArmyCrate","OliveSteel","Frost","Clinic","Runway","Khaki",{"FrozenPine"})
region("Desert","SaltWood","OldPine","SunBleached","SandstoneTint","Aged","DesertRoad","FadedBlue",{"Palm","DeadTree"})
region("Quarry","Driftwood","OldPine","Galvanized","Ash","Smoke","UrbanRoad","Canvas",{"DeadTree"})
region("Ruins","Driftwood","OldPine","PaintedTeal","Damp","Aged","UrbanRoad","Linen",{"Oak","Palm"})
region("Pyramid","SaltWood","OldPine","SunBleached","SandstoneTint","Aged","DesertRoad","Canvas",{"Palm"})
region("Coliseum","Oak","OiledOak","Gunmetal","Ash","Lime","UrbanRoad","Linen",{"Oak"})
region("Cave","Charred","OldPine","Galvanized","Damp","Smoke","UrbanRoad","Canvas",{})
region("Outpost","Cedar","ArmyCrate","OliveSteel","Patched","Aged","Runway","Khaki",{"Pine"})

local trees = {
	Oak = { Trunk="OakBark", Branches="OakBark", Leaves="OakLeaf" },
	Pine = { Trunk="PineBark", Branches="PineBark", Leaves="PineNeedle" },
	FrozenPine = { Trunk="FrozenBark", Branches="FrozenBark", Leaves="FrostNeedle" },
	Palm = { Trunk="PalmBark", Leaves="PalmLeaf" },
	DeadTree = { Trunk="DeadBark", Branches="DeadBark", Branch="DeadBark" },
}
profiles.Bunker.roles.Plate = "BlastDoor"
profiles.Bunker.roles.Corrosion = "SteelJoint"
profiles.Airfield.roles.Plate = "FieldPlate"
profiles.Airfield.roles.Corrosion = "HangarCladding"
profiles.Junkyard.roles.Corrosion = "Oxide"
profiles.PowerPlant.roles.Corrosion = "OldIron"
for _, profile in profiles do
	for _, name in profile.trees do assert(trees[name], name) end
	for _, id in profile.roles do assert(library[id], id) end
end
return { regions = profiles, trees = trees }
