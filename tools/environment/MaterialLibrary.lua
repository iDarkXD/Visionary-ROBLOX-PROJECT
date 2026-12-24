-- Studio-only recipes. Tint is a target, mixed with the original color.
-- Never change a part's base material (friction, weight and footstep sounds).
local library = {}
local function add(family, material, mix, variant, colors)
	for id, hex in colors do
		assert(not library[id], id)
		library[id] = table.freeze({
			family = family, material = Enum.Material[material],
			tint = Color3.fromHex(hex), mix = mix, variant = variant,
		})
	end
end

add("Timber", "Wood", .56, nil, {
	Oak = "91623F", Pine = "B18A5A", Walnut = "603F30", Cedar = "93533A",
	Driftwood = "827868", Charred = "423B33", SaltWood = "918675",
})
add("Boards", "WoodPlanks", .55, nil, {
	OiledOak = "805237", OldPine = "938163", DarkWalnut = "53382C", ArmyCrate = "69694A",
})
add("Metal", "Metal", .72, nil, {
	ReinforcedSteel = "455564", Stainless = "A5B2B4", Galvanized = "828E90",
	OliveSteel = "545D48", Gunmetal = "3C4144", PaintedTeal = "417070", SunBleached = "A28F78",
})
add("Plate", "DiamondPlate", .8, nil, { BlastDoor = "354756", FieldPlate = "535C49" })
add("Weathered", "CorrodedMetal", .68, nil, {
	Oxide = "915235", OldIron = "564539", HangarCladding = "626957", SteelJoint = "4B5051",
})
add("Masonry", "Concrete", .60, "Town_Concrete", {
	Reinforced = "819098", Apron = "908F83", Soot = "5D5953", SandstoneTint = "B99B77",
	Patched = "948D80", Frost = "A1A9AA", Damp = "747768", Ash = "787471",
})
add("Road", "Asphalt", .58, "Town_Asphalt", {
	Runway = "454B4C", UrbanRoad = "5D5957", DesertRoad = "806F5E",
})
add("Render", "Plaster", .38, "Town_Plaster", {
	Lime = "D1C2A8", Aged = "AC9C83", Clinic = "B8C6B9", Smoke = "857B6F",
})
add("Brick", "Brick", .53, "Town_Brick", { Kiln = "975C42", Chimney = "704C3B" })
add("Cloth", "Fabric", .57, nil, {
	Canvas = "93805F", Linen = "D7CBB2", Medical = "88AEA8", Khaki = "747350", FadedBlue = "526F79",
})
add("Bark", "Wood", .48, nil, {
	OakBark = "574335", PineBark = "694737", PalmBark = "8D714C", DeadBark = "514942", FrozenBark = "655953",
})
add("Canopy", "Grass", .48, nil, {
	OakLeaf = "486137", PineNeedle = "294D3E", PalmLeaf = "627039", FrostNeedle = "829892",
})
return table.freeze(library)
