--[[
	MissionsClient (ModuleScript, client only)

	The missions that the player has taken, as the server last said (see Missions).

		MissionsClient.Start()
		MissionsClient.GetProgress(mission) -> of one of MissionCatalog: how many are done, up to its
		                                       goal; nil if the player has not taken it
		MissionsClient.Listen(callback)     -- callback() on each change.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))

local MissionsClient = {}

local state = {} -- [id] = progress
local listeners = {}

local function changed()
	for _, callback in ipairs(listeners) do
		task.spawn(callback)
	end
end

function MissionsClient.GetProgress(mission)
	local progress = state[mission.id]
	if progress and mission.deliver then
		progress = InventoryClient.Count(mission.deliver)
	end
	return progress and math.min(progress, mission.goal)
end

function MissionsClient.Listen(callback)
	table.insert(listeners, callback)
	task.spawn(callback)
end

function MissionsClient.Start()
	local remote = ReplicatedStorage:WaitForChild("Missions")
	remote.OnClientEvent:Connect(function(what, newState)
		if what == "State" then
			state = newState
			changed()
		end
	end)
	InventoryClient.Listen(changed) -- What has to be handed in.
	remote:FireServer("Ready")
end

return MissionsClient
