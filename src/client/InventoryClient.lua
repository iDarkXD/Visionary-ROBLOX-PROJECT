--[[
	InventoryClient (ModuleScript, client only)

	What the player carries, as the server last said (see PlayerInventory):
		{ [container] = { entry or false... }, Crate?, crateRarity?, crateTitle? }

		InventoryClient.Get() -> that, or nil until it arrives
		InventoryClient.Listen(callback)
			-- callback(state, message?, previousState?, isGood?) on each change. isGood: the
			-- message is good news.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local InventoryClient = {}

local state
local listeners = {}

function InventoryClient.Get()
	return state
end

function InventoryClient.Listen(callback)
	table.insert(listeners, callback)
	if state then
		task.spawn(callback, state)
	end
end

function InventoryClient.Start()
	ReplicatedStorage:WaitForChild("InventoryState").OnClientEvent:Connect(function(newState, message, isGood)
		local previous = state
		state = newState
		for _, callback in ipairs(listeners) do
			task.spawn(callback, newState, message, previous, isGood)
		end
	end)
end

return InventoryClient
