-- Record validation and progress rules, independent of remotes and player storage.
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local MissionCatalog = require(Shared:WaitForChild("MissionCatalog"))

local function read(record)
	if not record then
		return nil
	elseif type(record.missions) ~= "table" then
		record.missions = {}
	end
	for id, progress in pairs(record.missions) do
		if not MissionCatalog.BY_ID[id] or type(progress) ~= "number" then
			record.missions[id] = nil -- The game has changed.
		end
	end
	return record.missions
end

local function advance(missions, event, onComplete)
	local changed = false
	for id, progress in pairs(missions or {}) do
		local mission = MissionCatalog.BY_ID[id]
		if mission.event == event and progress < mission.goal then
			missions[id] = progress + 1
			changed = true
			if missions[id] == mission.goal then
				onComplete(mission)
			end
		end
	end
	return changed
end

return {
	read = read,
	advance = advance,
}
