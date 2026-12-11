--[[
	InventoryClient (ModuleScript, client only)

	What the player carries, as the server last said (see PlayerInventory):
		{ [container] = { entry or false... }, Crates, atVault, wallet... }
	The crates within reach are in Crates, and each one is a container too.

		InventoryClient.Get() -> that, or nil until it arrives
		InventoryClient.Count(itemId) -> how many units of that the player carries
		InventoryClient.CountAll(itemId) -> the same, and those in their stash
		InventoryClient.Listen(callback)
			-- callback(state, message?, previousState?, isGood?) on each change. isGood: the
			-- message is good news.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local InventoryLayout = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("InventoryLayout"))

local InventoryClient = {}

local state
local listeners = {}

function InventoryClient.Get()
	return state
end

local function countIn(itemId, containers)
	local total = 0
	for _, container in ipairs(containers) do
		for _, entry in ipairs(state and state[container] or {}) do
			if entry and entry.id == itemId then
				total += entry.amount or 1
			end
		end
	end
	return total
end

function InventoryClient.Count(itemId)
	return countIn(itemId, { "Hotbar", table.unpack(InventoryLayout.STORAGE) })
end

function InventoryClient.CountAll(itemId)
	return countIn(itemId, { "Hotbar", "Stash", table.unpack(InventoryLayout.STORAGE) })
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
		for _, crate in ipairs(newState.Crates) do
			newState[crate.key] = crate.contents
		end
		newState.wallet = newState.wallet or (previous and previous.wallet)
		for _, callback in ipairs(listeners) do
			task.spawn(callback, newState, message, previous, isGood)
		end
	end)
end

return InventoryClient
