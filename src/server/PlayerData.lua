--[[
	PlayerData (ModuleScript, server only)

	Keeps something of each player from one visit to the next, in Roblox's data stores. What it
	is, it does not care (see PlayerInventory): any table made of lists, texts and numbers.

		PlayerData.Load(player)         -> what was saved, or {} the first time. Yields. Nil if it
		                                   could not be loaded: then nothing is saved, in order
		                                   not to lose what there was.
		PlayerData.Save(player, data)   -- In the background.
		PlayerData.Leave(player, data)  -- The last one, when they leave.

	While a player is in a server, only that server can save their data. The next one waits for
	it to finish, so that nothing is lost or duplicated on the way.

	In Studio it needs Game Settings > Security > "Enable Studio Access to API Services". Without
	it, things are only kept until the test ends.
]]

local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local PlayerData = {}

local STORE_NAME = "PlayerData"
local VERSION = 1 -- Of the format of what is saved.
local THIS_SERVER = game.JobId ~= "" and game.JobId or "Studio"
-- A server that has not saved for this long is taken for dead.
local DEAD_SECONDS = 400
local LOAD_ATTEMPTS, LEAVE_ATTEMPTS = 8, 4
local RETRY_SECONDS = 4
local CLOSE_SECONDS = 25 -- Roblox gives a server 30 to close.

local store
local states = {} -- [player] = { saving, pending (data to save after that) }, of those whose data is loaded.
local memory -- [user id] = data, in Studio without data stores.
local leaving = 0 -- Last saves in progress.

local function keyOf(player)
	return "User_" .. player.UserId
end

local function isOfAnother(session)
	return session ~= nil and session.server ~= THIS_SERVER
end

-- Takes over the data of the player. Returns whether it worked, and the data; or why not.
local function claim(player, insist)
	local busy = false
	local ok, saved = pcall(function()
		return store:UpdateAsync(keyOf(player), function(saved)
			saved = saved or {}
			busy = isOfAnother(saved.session) and os.time() - saved.session.time < DEAD_SECONDS and not insist
			if busy then
				return nil
			end
			saved.version = VERSION
			saved.session = { server = THIS_SERVER, time = os.time() }
			return saved, { player.UserId }
		end)
	end)
	if not ok then
		return false, tostring(saved)
	elseif busy or not saved then
		return false, "another server has it"
	end
	return true, saved.data or {}
end

local function write(player, data, isLast)
	return pcall(function()
		store:UpdateAsync(keyOf(player), function(saved)
			if saved and isOfAnother(saved.session) then
				warn(("PlayerData: %s is already in another server; not saved."):format(player.Name))
				return nil
			end
			return {
				version = VERSION,
				data = data,
				session = not isLast and { server = THIS_SERVER, time = os.time() } or nil,
			}, { player.UserId }
		end)
	end)
end

local function open()
	if store or memory then
		return
	end
	local ok, problem = pcall(function()
		store = DataStoreService:GetDataStore(STORE_NAME)
		if RunService:IsStudio() then
			store:GetAsync("Test") -- Whether Studio is allowed to.
		end
	end)
	if not ok and RunService:IsStudio() then
		memory = {}
		warn("PlayerData: nothing will be kept after this test. To save, turn on Game Settings > Security > "
			.. "Enable Studio Access to API Services. (" .. tostring(problem) .. ")")
	end
end

function PlayerData.IsMemoryOnly()
	return memory ~= nil
end

function PlayerData.Load(player)
	open()
	if memory then
		states[player] = {}
		return memory[player.UserId] or {}
	end
	for attempt = 1, LOAD_ATTEMPTS do
		local ok, result = claim(player, attempt == LOAD_ATTEMPTS)
		if ok then
			states[player] = {}
			return result
		elseif player.Parent ~= Players then
			return nil
		end
		warn(("PlayerData: loading %s, attempt %d: %s"):format(player.Name, attempt, result))
		task.wait(RETRY_SECONDS)
	end
	return nil
end

-- One at a time: if it is being saved, it is saved again afterwards.
function PlayerData.Save(player, data)
	local state = states[player]
	if not state then
		return
	elseif memory then
		memory[player.UserId] = data
		return
	elseif state.saving then
		state.pending = data
		return
	end
	state.saving = true
	task.spawn(function()
		repeat
			state.pending = nil
			local ok, problem = write(player, data, false)
			if not ok then
				warn(("PlayerData: saving %s: %s"):format(player.Name, tostring(problem)))
			end
			data = state.pending
		until not data
		state.saving = false
	end)
end

function PlayerData.Leave(player, data)
	local state = states[player]
	states[player] = nil
	if not state then
		return
	elseif memory then
		memory[player.UserId] = data
		return
	end
	state.pending = nil
	leaving += 1
	task.spawn(function()
		while state.saving do
			task.wait()
		end
		for attempt = 1, LEAVE_ATTEMPTS do
			local ok, problem = write(player, data, true)
			if ok then
				break
			end
			warn(("PlayerData: saving %s, attempt %d: %s"):format(player.Name, attempt, tostring(problem)))
			task.wait(attempt)
		end
		leaving -= 1
	end)
end

-- The server waits for the last saves. Whoever calls Leave does it when it closes too.
game:BindToClose(function()
	local deadline = os.clock() + CLOSE_SECONDS
	task.wait(RunService:IsStudio() and 0 or 1)
	while leaving > 0 and os.clock() < deadline do
		task.wait(0.1)
	end
end)

return PlayerData
