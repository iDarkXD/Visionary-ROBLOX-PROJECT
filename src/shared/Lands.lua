--[[
	Lands (ModuleScript, shared)

	Which land of the map a point is in: Snow, Desert, Toxic, Swamp... The map says which land is
	where (see tools/map/MapBuilder.lua), in workspace.Map.Lands; without it, there are none.

		Lands.At(position) -> the name of the land, or nil
]]

local Lands = {}

function Lands.At(position)
	local map = workspace:FindFirstChild("Map")
	local lands = map and map:FindFirstChild("Lands")
	if not lands then
		return nil
	end
	local step, rows = lands:GetAttribute("Step"), lands:GetAttribute("Rows")
	local point = lands:GetAttribute("Origin"):PointToObjectSpace(position)
	local column, row = math.floor(point.X / step), math.floor(point.Z / step)
	if column < 0 or row < 0 or row >= rows then
		return nil
	end
	local letter = lands.Value:byte(column * rows + row + 1)
	return letter and lands:GetAttribute("Names"):split(",")[letter - 64]
end

return Lands
