local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local LootChest = require(Shared:WaitForChild("LootChest"))

local TestWorld = {}
local SAFE_ZONE_TAG = "SafeZone"
local createdSpawn

local ZONE_SIZE = Vector3.new(64, 36, 64)
-- From the spawn surface: covers 4 studs below it (to tolerate positions at floor level) and 32 above.
local ZONE_CENTER_OFFSET = Vector3.new(0, 14, 0)
-- Default menu shot, relative to the spawn. A MenuCamera part placed in the map replaces it.
local MENU_CAMERA_OFFSET = Vector3.new(-44, 20, -29)
local MENU_LOOK_OFFSET = Vector3.new(186, 43, 41)
-- In Studio, a chest of each rarity stands in a row in front of the spawn, to look at them.
local SHOW_CHESTS = true
local SHOWCASE_DISTANCE = 26
local SHOWCASE_SPACING = 8

local function invisiblePart(name, size, cframe)
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.Transparency = 1
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	part.Size = size
	part.CFrame = cframe
	return part
end

-- The map owns the spawn: everything else is placed around it. With several spawns,
-- name the safe one "SafeSpawn".
local function findSpawn()
	local named = workspace:FindFirstChild("SafeSpawn", true)
	if named and named:IsA("SpawnLocation") then
		return named
	end
	return workspace:FindFirstChildWhichIsA("SpawnLocation", true)
end

local function createFallbackSpawn(parent)
	warn("TestWorld: the map has no SpawnLocation; creating one at the origin.")
	local spawn = Instance.new("SpawnLocation")
	spawn.Name = "SafeSpawn"
	spawn.Anchored = true
	spawn.Neutral = true
	spawn.Duration = 0
	spawn.Size = Vector3.new(8, 1, 8)
	spawn.Position = Vector3.new(0, 0.5, 0)
	spawn.Parent = parent
	return spawn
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

local function showChests(spawn, parent)
	local count = 0
	for _ in pairs(ItemCatalog.RARITIES) do
		count += 1
	end
	for name, rarity in pairs(ItemCatalog.RARITIES) do
		if ReplicatedStorage:FindFirstChild(rarity.chest) then
			local x = (rarity.order - (count + 1) / 2) * SHOWCASE_SPACING
			local spot = spawn.CFrame * CFrame.new(x, 0, -SHOWCASE_DISTANCE)
			local ground = workspace:Raycast(spot.Position + Vector3.new(0, 10, 0), Vector3.new(0, -30, 0))
			local chest = LootChest.ForRarity(name)
			chest.Name = name .. "Chest"
			-- Chests face -Z: turned around, they face whoever spawns.
			chest:PivotTo((spot - spot.Position + (ground and ground.Position or spot.Position)) * CFrame.Angles(0, math.pi, 0))
			chest.Parent = parent
		else
			warn(("TestWorld: ReplicatedStorage has no %s model."):format(rarity.chest))
		end
	end
end

-- Sets up the safe zone and the menu shot around the map's spawn, once; later calls
-- return the same spawn.
function TestWorld.Create()
	if createdSpawn then
		return createdSpawn
	end
	local world = Instance.new("Folder")
	world.Name = "VisionaryTestWorld"
	world.Parent = workspace

	local spawn = findSpawn() or createFallbackSpawn(world)
	local ground = spawn.Position + Vector3.new(0, spawn.Size.Y / 2, 0)

	local zone = invisiblePart("SafeZoneBounds", ZONE_SIZE, CFrame.new(ground + ZONE_CENTER_OFFSET))
	CollectionService:AddTag(zone, SAFE_ZONE_TAG)
	zone.Parent = world

	if not workspace:FindFirstChild("MenuCamera") then
		invisiblePart(
			"MenuCamera",
			Vector3.one,
			CFrame.lookAt(ground + MENU_CAMERA_OFFSET, ground + MENU_LOOK_OFFSET)
		).Parent = workspace
	end

	if SHOW_CHESTS and RunService:IsStudio() then
		showChests(spawn, world)
	end

	createdSpawn = spawn
	return spawn
end

return TestWorld
