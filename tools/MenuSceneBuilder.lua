--[[
	Rebuilds the 3D scene shown behind the start menu. Studio tool: the game does not run it,
	and running it again discards hand edits made to the scene.

	To use (Studio, edit mode): put this file in a ModuleScript and run in the command bar
		require(module).Install(
			game.ServerStorage.MenuSceneModels,
			require(game.StarterPlayer.StarterPlayerScripts.Client.MenuTerrain)
		)
	It creates ReplicatedStorage.MenuScene, a plain Model that artists can edit. Its ground and
	hills are drawn by src/client/MenuTerrain.lua.

	Scene space: the camera sits near the origin and looks towards -Z; the yard is at Y = 0.
	Template models have their pivot at the bottom centre and their front facing -Z.
]]

local MenuTerrain -- The game's own module, so the scene stands on the ground it draws.
local heightAt

local Builder = {}

local WOOD = Color3.fromRGB(84, 66, 50)
local WOOD_DARK = Color3.fromRGB(62, 49, 38)
local ROOF_GREEN = Color3.fromRGB(84, 100, 64)
local LEAF = Color3.fromRGB(84, 104, 54)
local PINE = Color3.fromRGB(70, 92, 56)
local CONCRETE = Color3.fromRGB(128, 124, 116)

local random

local function part(parent, name, size, cframe, color, material, className)
	local item = Instance.new(className or "Part")
	item.Name = name
	item.Anchored = true
	item.CanCollide = false
	item.CanTouch = false
	item.CanQuery = false
	item.TopSurface = Enum.SurfaceType.Smooth
	item.BottomSurface = Enum.SurfaceType.Smooth
	item.Size = size
	item.CFrame = cframe
	item.Color = color
	item.Material = material
	item.Parent = parent
	return item
end

local function group(parent, name)
	local model = Instance.new("Model")
	model.Name = name
	model.Parent = parent
	return model
end

local function at(x, y, z, yawDegrees)
	return CFrame.new(x, y, z) * CFrame.Angles(0, math.rad(yawDegrees or 0), 0)
end

local function shade(color, amount)
	local k = 1 + (random:NextNumber() * 2 - 1) * amount
	return Color3.new(math.clamp(color.R * k, 0, 1), math.clamp(color.G * k, 0, 1), math.clamp(color.B * k, 0, 1))
end

-- A bar between two points of `base`.
local function bar(parent, name, base, from, to, thickness, color, material)
	local a, b = base:PointToWorldSpace(from), base:PointToWorldSpace(to)
	return part(parent, name, Vector3.new(thickness, thickness, (b - a).Magnitude),
		CFrame.lookAt((a + b) / 2, b), color, material)
end

-- Four corner wedges whose tips meet in the middle. `cframe` is the centre of the base.
local function pyramid(parent, name, width, height, cframe, color, material)
	for i = 0, 3 do
		part(parent, name, Vector3.new(width / 2, height, width / 2),
			cframe * CFrame.Angles(0, i * math.pi / 2, 0) * CFrame.new(-width / 4, height / 2, width / 4),
			color, material, "CornerWedgePart")
	end
end

-- Two wedges forming a triangle across Z.
local function gable(parent, name, thickness, height, width, cframe, color, material)
	part(parent, name, Vector3.new(thickness, height, width / 2), cframe * CFrame.new(0, height / 2, -width / 4), color, material, "WedgePart")
	part(parent, name, Vector3.new(thickness, height, width / 2), cframe * CFrame.new(0, height / 2, width / 4) * CFrame.Angles(0, math.pi, 0), color, material, "WedgePart")
end

local function gableRoof(parent, name, length, width, height, cframe, color, material)
	local slope = math.atan2(height, width / 2)
	local slab = math.sqrt(height * height + width * width / 4) + 2.2
	for _, side in ipairs({ -1, 1 }) do
		part(parent, name, Vector3.new(length, 0.7, slab),
			cframe * CFrame.new(0, height / 2, side * width / 4) * CFrame.Angles(side * slope, 0, 0) * CFrame.new(0, 0.3, side * 1.1),
			color, material)
	end
end

local function watchtower(parent, name, base, legHeight)
	local tower = group(parent, name)
	local wood, planks = Enum.Material.Wood, Enum.Material.WoodPlanks
	local r = 5.2
	local corners = { Vector3.new(-r, 0, -r), Vector3.new(r, 0, -r), Vector3.new(r, 0, r), Vector3.new(-r, 0, r) }
	local up = Vector3.yAxis
	for i, corner in ipairs(corners) do
		local nextCorner = corners[i % 4 + 1]
		bar(tower, "Leg", base, corner * 1.12, corner + up * legHeight, 1.1, WOOD_DARK, wood)
		bar(tower, "RoofPost", base, corner + up * legHeight, corner + up * (legHeight + 9.5), 0.8, WOOD_DARK, wood)
		local mid = legHeight / 2
		for _, span in ipairs({ { 1, mid }, { mid, legHeight - 0.5 } }) do
			bar(tower, "Brace", base, corner + up * span[1], nextCorner + up * span[2], 0.55, WOOD, wood)
			bar(tower, "Brace", base, nextCorner + up * span[1], corner + up * span[2], 0.55, WOOD, wood)
		end
		bar(tower, "Beam", base, corner + up * mid, nextCorner + up * mid, 0.7, WOOD, wood)
		-- Balcony railing.
		local a, b = corner * 1.5, nextCorner * 1.5
		for _, h in ipairs({ 1.5, 3.2 }) do
			bar(tower, "Rail", base, a + up * (legHeight + h), b + up * (legHeight + h), 0.35, WOOD, wood)
		end
		for step = 0, 3 do
			local p = a:Lerp(b, step / 4)
			bar(tower, "RailPost", base, p + up * legHeight, p + up * (legHeight + 3.3), 0.4, WOOD, wood)
		end
	end
	part(tower, "Deck", Vector3.new(r * 3, 0.8, r * 3), base * CFrame.new(0, legHeight, 0), WOOD, planks)
	part(tower, "Eave", Vector3.new(r * 2 + 5, 0.5, r * 2 + 5), base * CFrame.new(0, legHeight + 9.4, 0), WOOD_DARK, planks)
	pyramid(tower, "Roof", r * 2 + 6, 3.6, base * CFrame.new(0, legHeight + 9.6, 0), ROOF_GREEN, Enum.Material.Slate)
	-- Ladder.
	for _, x in ipairs({ -0.9, 0.9 }) do
		bar(tower, "Ladder", base, Vector3.new(x, 0, r + 1.6), Vector3.new(x, legHeight, r + 0.6), 0.3, WOOD_DARK, wood)
	end
	for h = 1, legHeight - 1, 1.6 do
		bar(tower, "Rung", base, Vector3.new(-0.9, h, r + 1.6 - h / legHeight), Vector3.new(0.9, h, r + 1.6 - h / legHeight), 0.22, WOOD_DARK, wood)
	end
	return tower
end

local function house(parent, base)
	local model = group(parent, "House")
	local wall = Color3.fromRGB(176, 156, 122)
	local l, w, h = 36, 24, 11
	part(model, "Walls", Vector3.new(l, h, w), base * CFrame.new(0, h / 2, 0), wall, Enum.Material.Plaster)
	part(model, "Plinth", Vector3.new(l + 0.6, 1.4, w + 0.6), base * CFrame.new(0, 0.7, 0), CONCRETE, Enum.Material.Concrete)
	for _, side in ipairs({ -1, 1 }) do
		gable(model, "Gable", 0.6, 7, w, base * CFrame.new(side * (l / 2 - 0.3), h, 0), wall, Enum.Material.Plaster)
		part(model, "Trim", Vector3.new(0.5, 0.8, w + 0.4), base * CFrame.new(side * l / 2, h, 0), WOOD_DARK, Enum.Material.Wood)
	end
	gableRoof(model, "Roof", l + 4, w, 7, base * CFrame.new(0, h, 0), ROOF_GREEN, Enum.Material.Slate)
	local dark = Color3.fromRGB(34, 30, 27)
	local function opening(name, x, y, sx, sy)
		part(model, name .. "Frame", Vector3.new(sx + 0.9, sy + 0.9, 0.4), base * CFrame.new(x, y, w / 2), WOOD_DARK, Enum.Material.Wood)
		part(model, name, Vector3.new(sx, sy, 0.5), base * CFrame.new(x, y, w / 2 + 0.05), dark, Enum.Material.SmoothPlastic)
	end
	opening("Window", -11, 6, 4, 4)
	opening("Door", 1, 3.9, 4, 7.6)
	opening("Window", 11, 6, 4, 4)
	local lamp = part(model, "WarmWindow", Vector3.new(3.2, 3.2, 0.5), base * CFrame.new(-11, 6, w / 2 + 0.1), Color3.fromRGB(196, 128, 62), Enum.Material.Neon)
	lamp.Transparency = 0.35
	part(model, "GableWindow", Vector3.new(0.5, 4, 3.4), base * CFrame.new(-l / 2 - 0.1, 5.5, 2), dark, Enum.Material.SmoothPlastic)
end

local function windmill(parent, base)
	local model = group(parent, "Windmill")
	local steel = Color3.fromRGB(104, 92, 78)
	local top = Vector3.new(0, 30, 0)
	for _, c in ipairs({ { -1, -1 }, { 1, -1 }, { 1, 1 }, { -1, 1 } }) do
		local foot = Vector3.new(c[1] * 4.5, 0, c[2] * 4.5)
		bar(model, "Leg", base, foot, top + foot * 0.12, 0.6, steel, Enum.Material.CorrodedMetal)
		local other = Vector3.new(-c[2] * 4.5, 0, c[1] * 4.5)
		for _, span in ipairs({ { 0.05, 0.35 }, { 0.35, 0.65 }, { 0.65, 0.92 } }) do
			bar(model, "Brace", base, foot:Lerp(top, span[1]), other:Lerp(top, span[2]), 0.3, steel, Enum.Material.CorrodedMetal)
			bar(model, "Brace", base, foot:Lerp(top, span[2]), other:Lerp(top, span[2]), 0.3, steel, Enum.Material.CorrodedMetal)
		end
	end
	local hubCFrame = base * CFrame.new(0, 31, 2.5)
	part(model, "Tail", Vector3.new(0.3, 4, 8), base * CFrame.new(0, 31, -6), Color3.fromRGB(122, 60, 48), Enum.Material.CorrodedMetal)
	bar(model, "Axle", base, Vector3.new(0, 31, -3), Vector3.new(0, 31, 3), 0.6, steel, Enum.Material.Metal)
	-- The menu script spins this model around its pivot (local Z axis).
	local rotor = group(model, "Rotor")
	local hub = part(rotor, "Hub", Vector3.new(1.6, 1.6, 1.6), hubCFrame, steel, Enum.Material.Metal)
	for i = 0, 11 do
		part(rotor, "Blade", Vector3.new(2.2, 5.4, 0.25),
			hubCFrame * CFrame.Angles(0, 0, i * math.pi / 6) * CFrame.new(0, 5.2, 0) * CFrame.Angles(0, math.rad(24), 0),
			Color3.fromRGB(150, 138, 120), Enum.Material.CorrodedMetal)
		part(rotor, "Spoke", Vector3.new(0.25, 3, 0.25), hubCFrame * CFrame.Angles(0, 0, i * math.pi / 6) * CFrame.new(0, 1.8, 0), steel, Enum.Material.Metal)
	end
	rotor.PrimaryPart = hub
	rotor.WorldPivot = hubCFrame
end

local function wall(parent, base, length, height)
	local model = group(parent, "ConcreteWall")
	local panels = math.floor(length / 9)
	for i = 0, panels - 1 do
		local x = (i - (panels - 1) / 2) * 9
		part(model, "Panel", Vector3.new(8.8, height, 1), base * CFrame.new(x, height / 2, 0), shade(CONCRETE, 0.06), Enum.Material.Concrete)
		part(model, "Post", Vector3.new(1, height + 0.6, 1.6), base * CFrame.new(x + 4.5, height / 2 + 0.3, 0), CONCRETE, Enum.Material.Concrete)
	end
end

local function fence(parent, base, length)
	local model = group(parent, "Fence")
	local steel = Color3.fromRGB(110, 106, 98)
	for x = 0, length, 10 do
		bar(model, "Post", base, Vector3.new(x, 0, 0), Vector3.new(x, 9, 0), 0.4, steel, Enum.Material.Metal)
	end
	for _, y in ipairs({ 0.6, 4.6, 8.8 }) do
		bar(model, "Rail", base, Vector3.new(0, y, 0), Vector3.new(length, y, 0), 0.22, steel, Enum.Material.Metal)
	end
	for x = 1, length - 1, 1.4 do
		local mesh = bar(model, "Wire", base, Vector3.new(x, 0.4, 0), Vector3.new(x, 8.8, 0), 0.08, steel, Enum.Material.Metal)
		mesh.CastShadow = false
	end
end

local function lootBeam(parent, position, color, height)
	local holder = part(parent, "LootBeam", Vector3.new(0.5, 0.5, 0.5), CFrame.new(position), color, Enum.Material.Neon)
	holder.Transparency = 1
	holder.CastShadow = false
	local bottom = Instance.new("Attachment")
	bottom.Name = "Bottom"
	bottom.Parent = holder
	local top = Instance.new("Attachment")
	top.Name = "Top"
	top.Position = Vector3.new(0, height, 0)
	top.Parent = holder
	for _, layer in ipairs({ { "Glow", 1.8, 0.9, color }, { "Mid", 0.8, 0.6, color }, { "Core", 0.3, 0.15, color:Lerp(Color3.new(1, 1, 1), 0.65) } }) do
		local beam = Instance.new("Beam")
		beam.Name = layer[1]
		beam.Attachment0, beam.Attachment1 = bottom, top
		beam.Width0, beam.Width1 = layer[2], layer[2] * 0.55
		beam.FaceCamera = true
		beam.LightEmission = 0.5
		beam.LightInfluence = 0
		beam.Brightness = 1.3
		beam.Segments = 12
		beam.Color = ColorSequence.new(layer[4])
		beam.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, layer[3]),
			NumberSequenceKeypoint.new(0.45, layer[3] + (1 - layer[3]) * 0.35),
			NumberSequenceKeypoint.new(1, 1),
		})
		beam.Parent = holder
	end
	local sparks = Instance.new("ParticleEmitter")
	sparks.Name = "Sparks"
	sparks.Color = ColorSequence.new(color:Lerp(Color3.new(1, 1, 1), 0.4))
	sparks.LightEmission = 1
	sparks.LightInfluence = 0
	sparks.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.28), NumberSequenceKeypoint.new(1, 0) })
	sparks.Lifetime = NumberRange.new(1.2, 2.6)
	sparks.Rate = 14
	sparks.Speed = NumberRange.new(1.5, 4)
	sparks.SpreadAngle = Vector2.new(22, 22)
	sparks.Parent = bottom
	local light = Instance.new("PointLight")
	light.Color = color
	light.Brightness = 1
	light.Range = 13
	light.Parent = holder
end

local function place(parent, template, name, x, z, yaw, scale, lift)
	local copy = template:Clone()
	copy.Name = name
	if scale then
		copy:ScaleTo(scale)
	end
	copy:PivotTo(at(x, heightAt(x, z) + (lift or 0), z, yaw))
	copy.Parent = parent
	return copy
end

-- Like at(), standing on the ground.
local function on(x, z, yaw, lift)
	return at(x, heightAt(x, z) + (lift or 0), z, yaw)
end

-- Block trees: very cheap to draw, and in the style of the reference artwork.
-- Canopy boxes: centre, size, then pitch, yaw and roll in degrees. Front is +Z.
local OAK_LEAVES = {
	{ Vector3.new(0.3, 23.6, 4.5), Vector3.new(15, 8, 11), 4, -4, 0 },
	{ Vector3.new(-11.5, 19.6, 1), Vector3.new(11, 8.5, 14), 0, 8, 20 },
	{ Vector3.new(-9, 24.6, -2), Vector3.new(9, 5, 10), 0, -6, 20 },
	{ Vector3.new(-3.6, 28.2, -1), Vector3.new(12, 6, 12), 4, 5, 16 },
	{ Vector3.new(5, 29, -1.5), Vector3.new(13, 5.6, 13), 8, -8, -3 },
	{ Vector3.new(11.5, 22.2, 0.5), Vector3.new(12, 10, 14), 0, -10, -10 },
	{ Vector3.new(11, 27, -2), Vector3.new(7, 4.5, 8), 0, 6, -4 },
	{ Vector3.new(-1, 18.8, -1), Vector3.new(21, 4.6, 14), -4, 0, 2 },
	{ Vector3.new(0, 23.5, -6), Vector3.new(21, 9, 10), 0, 4, 3 },
}

local function oak(parent, x, z, yaw, scale)
	local model = group(parent, "Oak")
	local base = at(x, heightAt(x, z) - 0.8, z, yaw)
	local bark = Color3.fromRGB(78, 54, 38)
	local function v(a, b, c)
		return Vector3.new(a, b, c) * scale
	end
	bar(model, "Trunk", base, v(0.2, -1, 0), v(0.1, 4, 0), 4 * scale, bark, Enum.Material.Wood)
	bar(model, "Trunk", base, v(0.2, 2, 0), v(0, 8.6, 0), 3.3 * scale, bark, Enum.Material.Wood)
	bar(model, "Trunk", base, v(0.1, 7.6, 0), v(-1.8, 19, 0), 2.7 * scale, bark, Enum.Material.Wood)
	bar(model, "Branch", base, v(-0.8, 13.4, 0), v(-8, 17, 0), 1.5 * scale, bark, Enum.Material.Wood)
	bar(model, "Branch", base, v(0, 10.4, 0), v(6, 17.5, 0), 1.8 * scale, bark, Enum.Material.Wood)
	for _, leaf in ipairs(OAK_LEAVES) do
		part(model, "Leaves", leaf[2] * scale,
			base * CFrame.new(leaf[1] * scale) * CFrame.fromOrientation(math.rad(leaf[3]), math.rad(leaf[4]), math.rad(leaf[5])),
			shade(LEAF, 0.08), Enum.Material.Grass)
	end
end

-- Four tiers, each turned a little so the edge looks jagged.
local PINE_TIERS = {
	{ 0.15, 0.6, 0.32, 0 }, { 0.32, 0.5, 0.3, 33 }, { 0.49, 0.39, 0.28, 12 }, { 0.66, 0.27, 0.34, 40 },
}

local function pine(parent, x, z, yaw, height)
	local model = group(parent, "Pine")
	local base = at(x, heightAt(x, z) - 0.8, z, yaw)
	part(model, "Trunk", Vector3.new(0.07, 0.3, 0.07) * height, base * CFrame.new(0, height * 0.13, 0), WOOD_DARK, Enum.Material.Wood)
	local color = shade(PINE, 0.12)
	for _, tier in ipairs(PINE_TIERS) do
		pyramid(model, "Needles", height * tier[2], height * tier[3],
			base * CFrame.new(0, height * tier[1], 0) * CFrame.Angles(0, math.rad(tier[4]), 0), color, Enum.Material.Grass)
	end
end

local function buildScene(models)
	random = Random.new(7)
	local scene = Instance.new("Model")
	scene.Name = "MenuScene"

	local trees = group(scene, "Trees")
	-- x, z, yaw, scale
	for _, t in ipairs({
		{ 66, -88, -24, 1 }, { -56, -88, 24, 0.95 }, { 42, -172, 15, 0.95 }, { -36, -166, -30, 1 },
		{ 118, -176, 40, 1 }, { -14, -186, 80, 0.9 }, { -104, -150, 20, 1.1 },
	}) do
		oak(trees, t[1], t[2], t[3], t[4])
	end
	-- x, z, height
	for _, p in ipairs({
		{ 92, -152, 24 }, { 130, -166, 29 }, { 152, -142, 30 }, { 172, -196, 34 }, { 104, -206, 26 }, { 74, -222, 26 },
		{ 22, -232, 26 }, { -16, -236, 29 }, { -52, -206, 29 }, { -84, -196, 31 }, { 200, -236, 36 }, { -124, -232, 34 },
		{ 46, -252, 31 }, { 128, -246, 34 }, { 160, -270, 36 }, { 8, -276, 34 }, { -40, -280, 36 }, { 84, -290, 36 },
		{ 232, -190, 36 }, { -94, -290, 38 },
	}) do
		pine(trees, p[1], p[2], random:NextNumber(0, 90), p[3])
	end
	for _, b in ipairs({ { -13, -58, 1.1 }, { 30, -58, 1 }, { 46, -66, 1.3 }, { -8, -104, 1.2 }, { -30, -100, 1.5 }, { 55, -142, 1.3 }, { 84, -110, 1.2 }, { 36, -33, 0.8 } }) do
		place(trees, models.BushModel, "Bush", b[1], b[2], random:NextNumber(0, 360), b[3], -0.3)
	end

	local buildings = group(scene, "Buildings")
	watchtower(buildings, "WatchtowerLeft", on(-20, -112, 28, -0.5), 20)
	watchtower(buildings, "WatchtowerRight", on(50, -158, -22, -0.5), 18)
	house(buildings, on(9, -138, 24, -0.5))
	place(buildings, models.BarnModel, "Barn", -44, -160, 165, 0.95, -0.5)
	windmill(buildings, on(80, -190, -14, -0.5))

	local props = group(scene, "Props")
	wall(props, on(-22, -66, 4, -0.6), 36, 8.5)
	wall(props, on(44, -136, 0, -0.5), 27, 6)
	-- x, z, yaw, scale
	for _, b in ipairs({
		{ -4, -46, -16, 1.3 }, { -2, -62, 8, 1.2 }, { 18, -28, -14, 1.35 }, { 29.5, -25, -14, 1.35 },
		{ 36, -50, -8, 1.3 }, { 48, -48, -8, 1.3 }, { 37, -110, 10, 1.2 }, { -14, -45, 6, 1.3 },
	}) do
		local barrier = place(props, models.Barrier, "Barrier", b[1], b[2], b[3], b[4], -0.2)
		for _, d in ipairs(barrier:GetDescendants()) do
			if d:IsA("SurfaceAppearance") then
				d.Color = shade(Color3.fromRGB(150, 138, 120), 0.08) -- Weathered concrete.
			end
		end
	end
	place(props, models.SuppliesModel, "Supplies", -3, -114, 190, 1.1)
	place(props, models.SuppliesModel, "Supplies", 12, -60, 160, 0.75)
	place(props, models.SuppliesModel, "Supplies", 42, -118, 220, 0.9)
	fence(props, on(70, -128, 4, -0.4), 100)
	place(props, models.Jeep, "Jeep", 76, -118, 235)

	-- Loot chests. Beam colours match the rarity glow.
	local loot = group(scene, "LootChests")
	for _, c in ipairs({
		{ "ChestBlue", 5, -52, 152, 1.45, Color3.fromRGB(70, 170, 255) },
		{ "ChestYellow", 25, -46, 205, 1.35, Color3.fromRGB(255, 205, 70) },
		{ "ChestPurple", 20, -104, 172, 1.35, Color3.fromRGB(180, 80, 255) },
		{ "ChestGreen", 31, -104, 190, 1.35, Color3.fromRGB(80, 235, 100) },
	}) do
		local chest = place(loot, models.LootChest, c[1], c[2], c[3], c[4], c[5])
		lootBeam(chest, chest:GetPivot().Position + Vector3.new(0, 2.2, 0), c[6], 24)
	end

	local soldier = place(scene, models.Soldier, "Soldier", 8, -29, 172, 1.45)
	for _, eye in ipairs({ Vector3.new(0.5, 5.26, -0.47), Vector3.new(0.07, 5.26, -0.45) }) do
		local goggle = part(soldier, "GoggleGlow", Vector3.new(0.17, 0.17, 0.1), soldier:GetPivot() * CFrame.new(eye), Color3.fromRGB(95, 255, 215), Enum.Material.Neon)
		goggle.CastShadow = false
	end
	-- The sun is behind the soldier: a soft light in front keeps the gear readable.
	local fill = part(scene, "SoldierFillLight", Vector3.one, at(5, 6, -21), Color3.new(1, 1, 1), Enum.Material.SmoothPlastic)
	fill.Transparency = 1
	fill.CastShadow = false
	local fillLight = Instance.new("PointLight")
	fillLight.Color = Color3.fromRGB(255, 228, 200)
	fillLight.Brightness = 0.9
	fillLight.Range = 15
	fillLight.Parent = fill
	place(scene, models.Soldier, "TowerGuard", -18, -107, 200, 1.4, 19.9)

	-- Dust drifting in the low sun.
	local dust = part(scene, "DustMotes", Vector3.new(70, 14, 60), at(8, 8, -36), Color3.new(1, 1, 1), Enum.Material.SmoothPlastic)
	dust.Transparency = 1
	dust.CastShadow = false
	local motes = Instance.new("ParticleEmitter")
	motes.Name = "Motes"
	motes.Shape = Enum.ParticleEmitterShape.Box
	motes.Color = ColorSequence.new(Color3.fromRGB(255, 226, 180))
	motes.LightEmission = 0.8
	motes.LightInfluence = 0.2
	motes.Size = NumberSequence.new(0.07)
	motes.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, 0.45),
		NumberSequenceKeypoint.new(0.7, 0.45), NumberSequenceKeypoint.new(1, 1),
	})
	motes.Lifetime = NumberRange.new(5, 9)
	motes.Rate = 40
	motes.Speed = NumberRange.new(0.2, 0.9)
	motes.SpreadAngle = Vector2.new(180, 180)
	motes.Acceleration = Vector3.new(0.12, 0.03, 0)
	motes.Parent = dust

	-- Framing. The menu reads this part's CFrame.
	local camera = part(scene, "MenuCamera", Vector3.one, CFrame.lookAt(Vector3.new(0, 7.6, 0), Vector3.new(0, 7.3, -30)), Color3.new(1, 1, 1), Enum.Material.SmoothPlastic)
	camera.Transparency = 1
	camera.CastShadow = false

	-- Shadows are the costly part of the scene; these are too small or too far to miss theirs.
	local shadowless = { Pine = true, Bush = true, Supplies = true, Jeep = true, Fence = true, Rotor = true, LootChests = true, TowerGuard = true }
	for _, model in ipairs(scene:GetDescendants()) do
		if model:IsA("Model") and shadowless[model.Name] then
			for _, d in ipairs(model:GetDescendants()) do
				if d:IsA("BasePart") then
					d.CastShadow = false
				end
			end
		end
	end

	scene.WorldPivot = CFrame.new()
	scene:PivotTo(MenuTerrain.SCENE_CFRAME)
	return scene
end

function Builder.Install(models, menuTerrain)
	MenuTerrain = menuTerrain
	heightAt = menuTerrain.HeightAt
	local scene = buildScene(models)
	local storage = game:GetService("ReplicatedStorage")
	local previous = storage:FindFirstChild(scene.Name)
	if previous then
		previous:Destroy()
	end
	scene.Parent = storage
	return scene
end

return Builder
