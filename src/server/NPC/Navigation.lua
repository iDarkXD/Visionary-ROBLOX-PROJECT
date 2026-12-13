local PathfindingService = game:GetService("PathfindingService")
local PATH_SECONDS = 1

local function findPath(data, goal, now)
	if data.finding or now - (data.foundAt or 0) < PATH_SECONDS then
		return
	end
	data.finding = true
	task.spawn(function()
		local path = PathfindingService:CreatePath({ AgentRadius = data.kind.radius, AgentHeight = data.kind.height, AgentCanJump = true })
		local ok = pcall(path.ComputeAsync, path, data.root.Position, goal)
		data.finding, data.foundAt = false, os.clock()
		if ok and path.Status == Enum.PathStatus.Success then
			data.path, data.step = path:GetWaypoints(), 2
		else
			data.path = nil
		end
	end)
end

-- Around the obstacles.
local function followPath(data, goal, now)
	findPath(data, goal, now)
	local waypoint = data.path and data.path[data.step]
	if not waypoint then
		data.humanoid:MoveTo(goal)
		return
	end
	local offset = waypoint.Position - data.root.Position
	if Vector3.new(offset.X, 0, offset.Z).Magnitude < 2.5 then
		data.step += 1
	end
	if waypoint.Action == Enum.PathWaypointAction.Jump then
		data.humanoid.Jump = true
	end
	data.humanoid:MoveTo(waypoint.Position)
end

return {
	followPath = followPath,
}
