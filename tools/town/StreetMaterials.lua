-- Paired finishes for outdoor furniture. Keep sign ink independent of the backing.
local M = Enum.Material
local function finish(material, hex)
	return { material, Color3.fromHex(hex) }
end

return {
	timber = finish(M.Wood, "765841"),
	faded = finish(M.Wood, "937453"),
	oak = finish(M.WoodPlanks, "503C2C"),
	steel = finish(M.Metal, "40443D"),
	iron = finish(M.CorrodedMetal, "78513A"),
	zinc = finish(M.DiamondPlate, "77796B"),
	rubber = finish(M.SmoothPlastic, "242623"),
	canvas = finish(M.Fabric, "565D3C"),
	hem = finish(M.Fabric, "747452"),
	patch = finish(M.Fabric, "41492E"),
	olive = finish(M.Metal, "4B5233"),
	enamel = finish(M.Metal, "2E322A"),
	amber = finish(M.SmoothPlastic, "F2A93B"),
	bone = finish(M.SmoothPlastic, "E8E2D0"),
	paper = finish(M.SmoothPlastic, "CBB993"),
	ink = finish(M.SmoothPlastic, "141612"),
	concrete = finish(M.Concrete, "827D70"),
	leaf = finish(M.Grass, "606934"),
	grout = finish(M.Concrete, "6A5F4C"),
	mortar = finish(M.Concrete, "998C75"),
	silt = finish(M.Ground, "544631"),
	damp = finish(M.Slate, "564E40"),
	moss = finish(M.Grass, "666035"),
	straw = finish(M.Grass, "94804D"),
	ochre = finish(M.Concrete, "DFAD58"),
	castIron = finish(M.Metal, "49463D"),
	wet = finish(M.SmoothPlastic, "626559"),
	bark = finish(M.Wood, "503B2B"),
	ridge = finish(M.Wood, "6E5438"),
	shade = finish(M.Grass, "35432C"),
	sage = finish(M.Grass, "788447"),
	russet = finish(M.Grass, "A07740"),
	lichen = finish(M.Grass, "626644"),
	patina = finish(M.Metal, "556757"),
	brick = finish(M.Brick, "874F39"),
}
