local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local DayCycle = require(Shared:WaitForChild("DayCycle"))
local Catalog = require(Shared:WaitForChild("SurvivalCatalog"))
local Campfires = require(script.Parent.Campfires)
local Weather = require(Shared:WaitForChild("Weather"))
local Exposure = {}

-- Region and clock are shared with the visual effects. Roof protection is applied in Thermal.
function Exposure.Sample(humanoid, root, landName)
	local event, intensity, rain, wind, offset = Weather.At(landName)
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
		fallout = event == "RadioactiveRain" and intensity or 0,
		swimming = swimming,
		wading = feet ~= nil and feet.Material == Enum.Material.Water,
		air = (DayCycle.IsNight() and land.night or land.day) + offset,
		wind = (workspace.GlobalWind * horizontal).Magnitude + wind,
		rain = rain,
		fire = Campfires.WarmthAt(pos),
		activity = running and math.clamp((speed - 6) / 18, 0, 1) or 0,
	}
end

return Exposure
