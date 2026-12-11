--[[
	MenuTerrain (ModuleScript, client only)

	Ground and hills of the menu scene, drawn into this client's own terrain while the menu is
	open. (A stored TerrainRegion would not work: its contents do not replicate to clients.)

	Scene space: the camera sits near the origin and looks towards -Z; the yard is at Y = 0.
	tools/MenuSceneBuilder.lua uses HeightAt to stand the props on this ground, so run it again
	after changing the shape.
]]

local MenuTerrain = {}

-- Far from the playable map. The sun sets towards world -X -Z: this yaw puts it ahead of the
-- camera, on the right.
MenuTerrain.SCENE_CFRAME = CFrame.new(8000, 100, 8000) * CFrame.Angles(0, math.rad(104), 0)

local CELL = 4
-- Scene-space area, and world heights around the yard.
local MIN_X, MAX_X, MIN_Z, MAX_Z = -370, 370, -430, 56
local DEPTH_BELOW, HEIGHT_ABOVE = 16, 104
-- Only this many studs under the surface are filled: nobody sees the rest.
local CRUST = 10
local FRAME_SECONDS = 0.03 -- What is drawn of it in each frame.

local COLORS = {
	[Enum.Material.Grass] = Color3.fromRGB(104, 112, 56),
	[Enum.Material.Ground] = Color3.fromRGB(122, 99, 74),
	[Enum.Material.Mud] = Color3.fromRGB(96, 76, 58),
	[Enum.Material.Rock] = Color3.fromRGB(118, 106, 88),
}

-- Dirt track: from the camera, past the soldier, to the house and off to the right.
local TRACK = {
	Vector2.new(3, 30), Vector2.new(5, -14), Vector2.new(11, -44), Vector2.new(22, -78), Vector2.new(32, -108),
	Vector2.new(62, -126), Vector2.new(110, -134), Vector2.new(190, -150),
}

local function trackDistance(x, z)
	local p, best = Vector2.new(x, z), math.huge
	for i = 1, #TRACK - 1 do
		local a, b = TRACK[i], TRACK[i + 1]
		local ab = b - a
		local t = math.clamp((p - a):Dot(ab) / ab:Dot(ab), 0, 1)
		best = math.min(best, (p - (a + ab * t)).Magnitude)
	end
	return best
end

local function smoothstep(a, b, v)
	local t = math.clamp((v - a) / (b - a), 0, 1)
	return t * t * (3 - 2 * t)
end

-- How far inside the dirt a point is: positive on the track, negative in the grass.
local function dirtAmount(x, z)
	local width = 10.5 + math.noise(x / 14, z / 14, 5) * 5
	local yard = 25 - (Vector2.new(x, z) - Vector2.new(24, -100)).Magnitude + math.noise(x / 11, z / 11, 9) * 8
	return math.max(width - trackDistance(x, z), yard)
end

-- Ground height in scene space.
function MenuTerrain.HeightAt(x, z)
	local distance = math.sqrt(x * x + z * z)
	local hills = smoothstep(185, 390, distance)
	local relief = 34 + math.noise(x / 120, z / 120, 1.7) * 70 + math.noise(x / 38, z / 38, 4.2) * 16
	local bumps = math.noise(x / 22, z / 22, 8.1) * 0.9 * smoothstep(0, 8, -dirtAmount(x, z))
	local dip = -0.5 * smoothstep(0, 7, dirtAmount(x, z))
	return hills * math.max(relief, 6) + bumps + dip
end

local function materialAt(x, z, height)
	local slope = math.max(
		math.abs(MenuTerrain.HeightAt(x + CELL, z) - height),
		math.abs(MenuTerrain.HeightAt(x, z + CELL) - height)
	) / CELL
	if slope > 0.62 then
		return Enum.Material.Rock
	elseif dirtAmount(x, z) > 0 then
		return math.noise(x / 9, z / 9, 2.5) > 0.22 and Enum.Material.Mud or Enum.Material.Ground
	end
	return Enum.Material.Grass
end

local function isInView(x, z)
	return x >= MIN_X and x <= MAX_X and z >= MIN_Z and z <= MAX_Z and math.abs(x) <= 60 + 1.15 * math.max(-z, 0)
end

local function worldBounds()
	local low, high = Vector3.one * math.huge, Vector3.one * -math.huge
	for _, x in ipairs({ MIN_X, MAX_X }) do
		for _, z in ipairs({ MIN_Z, MAX_Z }) do
			local corner = MenuTerrain.SCENE_CFRAME * Vector3.new(x, 0, z)
			low, high = low:Min(corner), high:Max(corner)
		end
	end
	local function snap(value)
		return math.floor(value / CELL) * CELL
	end
	return Vector3.new(snap(low.X), snap(low.Y - DEPTH_BELOW), snap(low.Z)),
		Vector3.new(snap(high.X), snap(high.Y + HEIGHT_ABOVE), snap(high.Z))
end

-- Yields for about a second, longer on weak devices, doing a little in each frame. Returns a function
-- that removes the ground again, or nil if isStillWanted() turned false meanwhile.
-- onProgress(share): optional.
function MenuTerrain.Show(isStillWanted, onProgress)
	local terrain = workspace.Terrain
	local low, high = worldBounds()
	local sizeY, sizeZ = (high.Y - low.Y) / CELL, (high.Z - low.Z) / CELL
	local toScene = MenuTerrain.SCENE_CFRAME:Inverse()
	local originalColors = {}
	for material, color in pairs(COLORS) do
		originalColors[material] = terrain:GetMaterialColor(material)
		terrain:SetMaterialColor(material, color)
	end

	local function hide()
		terrain:FillRegion(Region3.new(low, high), CELL, Enum.Material.Air)
		for material, color in pairs(originalColors) do
			terrain:SetMaterialColor(material, color)
		end
	end

	local SLICE = 2
	local began = os.clock()
	for x0 = low.X, high.X - CELL, SLICE * CELL do
		local sizeX = math.min(SLICE, (high.X - x0) / CELL)
		local materials, occupancies = {}, {}
		for ix = 1, sizeX do
			materials[ix], occupancies[ix] = {}, {}
			for iy = 1, sizeY do
				materials[ix][iy] = table.create(sizeZ, Enum.Material.Air)
				occupancies[ix][iy] = table.create(sizeZ, 0)
			end
			for iz = 1, sizeZ do
				local point = toScene * Vector3.new(x0 + (ix - 0.5) * CELL, MenuTerrain.SCENE_CFRAME.Y, low.Z + (iz - 0.5) * CELL)
				if isInView(point.X, point.Z) then
					local height = MenuTerrain.HeightAt(point.X, point.Z)
					local material = materialAt(point.X, point.Z, height)
					-- Above the lowest cell. Roblox draws the surface half a cell higher than the fill says.
					local surface = height + MenuTerrain.SCENE_CFRAME.Y - low.Y - CELL / 2
					for iy = math.max(1, math.floor((surface - CRUST) / CELL)), math.min(sizeY, math.ceil(surface / CELL) + 1) do
						local fill = math.clamp((surface - (iy - 0.5) * CELL) / CELL + 0.5, 0, 1)
						if fill > 0 then
							materials[ix][iy][iz] = material
							occupancies[ix][iy][iz] = fill
						end
					end
				end
			end
		end
		terrain:WriteVoxels(
			Region3.new(Vector3.new(x0, low.Y, low.Z), Vector3.new(x0 + sizeX * CELL, high.Y, high.Z)),
			CELL, materials, occupancies
		)
		if os.clock() - began > FRAME_SECONDS then
			if onProgress then
				onProgress((x0 - low.X) / (high.X - low.X))
			end
			task.wait()
			began = os.clock()
			if not isStillWanted() then
				hide()
				return nil
			end
		end
	end
	return hide
end

return MenuTerrain
