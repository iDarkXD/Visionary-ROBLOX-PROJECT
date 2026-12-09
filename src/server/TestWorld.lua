local CollectionService = game:GetService("CollectionService")

local TestWorld = {}
local SAFE_ZONE_TAG = "SafeZone"
local createdSpawn

local function block(parent, name, size, position, color, material, className)
	local part = Instance.new(className or "Part")
	part.Name = name
	part.Anchored = true
	part.Size = size
	part.Position = position
	part.Color = color
	part.Material = material
	part.Parent = parent
	return part
end

function TestWorld.IsSafePosition(position)
	if typeof(position) ~= "Vector3" then
		return false
	end
	for _, volume in ipairs(CollectionService:GetTagged(SAFE_ZONE_TAG)) do
		if volume:IsA("BasePart") and volume:IsDescendantOf(workspace) then
			local point = volume.CFrame:PointToObjectSpace(position)
			local half = volume.Size / 2
			if math.abs(point.X) <= half.X and math.abs(point.Y) <= half.Y and math.abs(point.Z) <= half.Z then
				return true
			end
		end
	end
	return false
end

-- Builds the world once; later calls return the same spawn.
function TestWorld.Create()
	if createdSpawn then
		return createdSpawn
	end
	local world = Instance.new("Folder")
	world.Name = "VisionaryTestWorld"
	local concrete = Color3.fromRGB(114, 121, 113)
	local steel = Color3.fromRGB(71, 83, 76)
	local exterior = Color3.fromRGB(105, 89, 63)

	block(world, "SafeZoneFloor", Vector3.new(64, 2, 64), Vector3.new(0, -1, 0), concrete, Enum.Material.Concrete)
	block(world, "Exterior", Vector3.new(120, 2, 100), Vector3.new(92, -1, 0), exterior, Enum.Material.Ground)
	block(world, "Path", Vector3.new(76, 0.2, 12), Vector3.new(65, 0.1, 0), concrete, Enum.Material.Concrete)

	for _, z in ipairs({ -31, 31 }) do
		block(world, "PerimeterWall", Vector3.new(64, 7, 2), Vector3.new(0, 3.5, z), steel, Enum.Material.Metal)
	end
	block(world, "BackWall", Vector3.new(2, 7, 60), Vector3.new(-31, 3.5, 0), steel, Enum.Material.Metal)
	for _, z in ipairs({ -18, 18 }) do
		block(world, "GateWall", Vector3.new(2, 7, 24), Vector3.new(31, 3.5, z), steel, Enum.Material.Metal)
	end

	local spawn = block(world, "SafeSpawn", Vector3.new(8, 1, 8), Vector3.new(0, 0.5, 0), Color3.fromRGB(55, 122, 102), Enum.Material.Metal, "SpawnLocation")
	spawn.Neutral = true
	spawn.Duration = 0

	-- Y spans -4 to 32 so points at or slightly under floor level still count as safe.
	local zone = block(world, "SafeZoneBounds", Vector3.new(64, 36, 64), Vector3.new(0, 14, 0), concrete, Enum.Material.SmoothPlastic)
	zone.Transparency = 1
	zone.CanCollide = false
	zone.CanTouch = false
	zone.CanQuery = false
	CollectionService:AddTag(zone, SAFE_ZONE_TAG)

	for _, position in ipairs({ Vector3.new(56, 2, -10), Vector3.new(72, 2, 10), Vector3.new(94, 2, -9) }) do
		block(world, "Cover", Vector3.new(8, 4, 3), position, concrete, Enum.Material.Concrete)
	end
	block(world, "Outpost", Vector3.new(22, 10, 16), Vector3.new(112, 5, -16), steel, Enum.Material.CorrodedMetal)
	world.Parent = workspace

	local menuCamera = Instance.new("Part")
	menuCamera.Name = "MenuCamera"
	menuCamera.Anchored = true
	menuCamera.Transparency = 1
	menuCamera.CanCollide = false
	menuCamera.CanTouch = false
	menuCamera.CanQuery = false
	menuCamera.CFrame = CFrame.lookAt(Vector3.new(6, 24, 40), Vector3.new(53, 3, -3))
	menuCamera.Parent = workspace

	createdSpawn = spawn
	return spawn
end

return TestWorld
