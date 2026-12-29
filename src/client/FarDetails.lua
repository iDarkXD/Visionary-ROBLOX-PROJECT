--[[
	FarDetails (ModuleScript, client only)

	Stops drawing the small parts of the town and the map that are far (see Graphics). They are still
	there for everything else. They go in groups, those of each piece of the map, because each change is
	work for the game too.

		FarDetails.SetHidden(areHidden)
]]

local FarDetails = {}

local PLACES = { Town = true, Map = true } -- Models in Workspace.
local CELL = 64 -- Studs of each piece of the map.
-- Parts smaller than `size` are not drawn at that distance, or farther. Bigger ones always are.
local KINDS = {
	{ size = 4, distance = 120 },
	{ size = 8, distance = 250 },
	{ size = 60, distance = 600 },
}
local MARGIN = 24 -- They come back this much nearer, so as not to come and go all the time.
local CHECK_SECONDS = 0.5
local PARTS_PER_FRAME = 400

local areHidden = false
local connections = {}
-- [its cell and its kind, in a Vector3] = { x, z (its centre), distance, parts = { [part] = true }, isHidden }
local groups = {}
local groupOf = {} -- [part] = its group.

local function add(part)
	if not part:IsA("BasePart") or groupOf[part] or part:HasTag("TownFineDetail") then
		return
	end
	local size = part.Size.Magnitude
	for index, kind in ipairs(KINDS) do
		if size < kind.size then
			local x, z = part.Position.X // CELL, part.Position.Z // CELL
			local key = Vector3.new(x, index, z)
			local group = groups[key]
			if not group then
				group = { x = (x + 0.5) * CELL, z = (z + 0.5) * CELL, distance = kind.distance, parts = {}, isHidden = false }
				groups[key] = group
			end
			group.parts[part] = true
			groupOf[part] = group
			part.LocalTransparencyModifier = group.isHidden and 1 or 0
			return
		end
	end
end

-- It has left: it was too far (see StreamingEnabled).
local function forget(part)
	local group = groupOf[part]
	if group then
		groupOf[part] = nil
		group.parts[part] = nil
	end
end

-- Hides and shows what has to be. Yields.
local function check()
	local camera = workspace.CurrentCamera.CFrame.Position
	local changed = {}
	for key, group in pairs(groups) do
		if next(group.parts) == nil then
			groups[key] = nil
		else
			local distance = math.sqrt((group.x - camera.X) ^ 2 + (group.z - camera.Z) ^ 2)
			local isFar = distance > group.distance - (group.isHidden and MARGIN or 0)
			if isFar ~= group.isHidden then
				group.isHidden = isFar
				table.insert(changed, group)
			end
		end
	end
	local count = 0
	for _, group in ipairs(changed) do
		for part in pairs(table.clone(group.parts)) do
			part.LocalTransparencyModifier = group.isHidden and 1 or 0
			count += 1
			if count % PARTS_PER_FRAME == 0 then
				task.wait()
				if not areHidden then
					return
				end
			end
		end
	end
end

local function watch(place)
	if not PLACES[place.Name] then
		return
	end
	table.insert(connections, place.DescendantAdded:Connect(add))
	table.insert(connections, place.DescendantRemoving:Connect(forget))
	for _, part in ipairs(place:GetDescendants()) do
		add(part)
	end
end

local function start()
	table.insert(connections, workspace.ChildAdded:Connect(watch)) -- They may not have arrived yet.
	for _, place in ipairs(workspace:GetChildren()) do
		watch(place)
	end
	task.spawn(function()
		local mine = connections
		while connections == mine do
			check()
			task.wait(CHECK_SECONDS)
		end
	end)
end

local function stop()
	for _, connection in ipairs(connections) do
		connection:Disconnect()
	end
	for part in pairs(groupOf) do
		part.LocalTransparencyModifier = 0
	end
	connections, groups, groupOf = {}, {}, {}
end

function FarDetails.SetHidden(isHidden)
	if isHidden == areHidden then
		return
	end
	areHidden = isHidden
	if isHidden then
		start()
	else
		stop()
	end
end

return FarDetails
