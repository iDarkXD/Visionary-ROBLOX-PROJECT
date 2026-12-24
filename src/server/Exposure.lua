local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local DayCycle = require(Shared:WaitForChild("DayCycle"))
local Catalog = require(Shared:WaitForChild("SurvivalCatalog"))
local Campfires = require(script.Parent.Campfires)
local Exposure = {}

-- RainIntensity is set by the server weather system (0..1). Existing snowfall melts slowly.
function Exposure.Sample(humanoid, root, landName)
	local land = Catalog.LANDS[landName] or Catalog.MILD
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = { root.Parent }
	params.RespectCanCollide = true
	local pos = root.Position
	local roof = workspace:Raycast(pos, Vector3.yAxis * 60, params)
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { workspace.Terrain }
	params.RespectCanCollide = false
	local feet = workspace:Raycast(pos, -Vector3.yAxis * (humanoid.HipHeight + root.Size.Y / 2 + 0.1), params)
	local swimming = humanoid:GetState() == Enum.HumanoidStateType.Swimming
	local horizontal = Vector3.new(1, 0, 1)
	local speed = (root.AssemblyLinearVelocity * horizontal).Magnitude
	local running = humanoid:GetState() == Enum.HumanoidStateType.Running
	return {
		roof = roof ~= nil,
		swimming = swimming,
		wading = feet ~= nil and feet.Material == Enum.Material.Water,
		air = DayCycle.IsNight() and land.night or land.day,
		wind = (workspace.GlobalWind * horizontal).Magnitude,
		rain = workspace:GetAttribute("RainIntensity") or (landName == "Snow" and 0.16 or 0),
		fire = Campfires.WarmthAt(pos),
		activity = running and math.clamp((speed - 6) / 18, 0, 1) or 0,
	}
end

return Exposure
