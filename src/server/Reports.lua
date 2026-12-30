local Guard = require(script.Parent.Guard)
--[[
	Reports (ModuleScript, server only)

	Players report others in their server (see ReportPanel), through the RemoteFunction "Report":
	(userId of who they report, a reason of ReportCatalog, what they write) -> sent, text to show.
	Each report is kept for the team to read in the Data Stores Manager of the Creator Hub:
		DataStore "Reports", key "User_<userId of who was reported>": the last MOST_KEPT reports about
		them, { by, byName, name, reason, details, at (os.time()), server (JobId) }.
		OrderedDataStore "ReportCounts", same key: how many times they have been reported, to find
		those reported most.
	The keys carry the user ids, so that Roblox can delete them when a player asks it to (see
	"RTBF Deletion" in the Data Stores Manager: add the template User_{UserId}).
	What they write is only for the team, never shown to other players, so it is not filtered.

	The team (see ReportCatalog.ADMINS) also reads them in the game (see ReportViewer), through the
	RemoteFunction "ReportAdmin":
		"Top"               -> ok, { { userId, name, count } } of the most reported, or a problem
		"List", userId      -> ok, { report... } about them, the newest first, or a problem
		"Clear", userId     -> ok, text: their reports are dealt with, and their count starts over

		Reports.Start()
		Reports.IsAdmin(player) -> boolean

	TODO: decision pending (how long to wait between reports, how many are kept).
]]

local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local ReportCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ReportCatalog"))

local Reports = {}

local STORE, COUNTS = "Reports", "ReportCounts"
local MOST_KEPT = 50
local EVERY = 30 -- Seconds between two reports of a player.
local SAME_AGAIN = 600 -- Seconds before they can report the same player again.

local TOP = 25 -- How many of the most reported are shown.
local ADMIN_EVERY = 1 -- Seconds between two questions of an admin (the Data Stores have limits).

local lastAt = {} -- [player] = os.clock()
local askedAt = {} -- [admin] = os.clock()
local names = {} -- [userId] = name, of those already looked up
local reportedAt = {} -- [player] = { [userId] = os.clock() }

local function keyOf(userId)
	return "User_" .. userId
end

local function save(reporter, target, reason, details)
	local report = {
		by = reporter.UserId,
		byName = reporter.Name,
		name = target.Name,
		reason = reason,
		details = details,
		at = os.time(),
		server = game.JobId,
	}
	local key = keyOf(target.UserId)
	local ok, problem = pcall(function()
		DataStoreService:GetDataStore(STORE):UpdateAsync(key, function(list, info)
			list = type(list) == "table" and list or {}
			table.insert(list, report)
			while #list > MOST_KEPT do
				table.remove(list, 1)
			end
			-- Everybody in them, so that Roblox can delete them with any of their data.
			local ids = info and info:GetUserIds() or {}
			for _, id in ipairs({ target.UserId, reporter.UserId }) do
				if not table.find(ids, id) then
					table.insert(ids, id)
				end
			end
			return list, ids
		end)
		DataStoreService:GetOrderedDataStore(COUNTS):IncrementAsync(key, 1)
	end)
	if not ok then
		warn("Reports: could not keep a report: " .. tostring(problem))
	end
	return ok
end

local function onReport(player, userId, reason, details)
	if type(userId) ~= "number" or type(reason) ~= "string" or not ReportCatalog.IsReason(reason) then
		return false, "Choose a player and a reason"
	end
	details = type(details) == "string" and details:sub(1, ReportCatalog.MAX_DETAILS) or ""
	local target = Players:GetPlayerByUserId(userId)
	if not target or target == player then
		return false, "That player is not in this server"
	end
	local now = os.clock()
	if now - (lastAt[player] or -math.huge) < EVERY then
		return false, "Wait a little before sending another report"
	end
	reportedAt[player] = reportedAt[player] or {}
	if now - (reportedAt[player][userId] or -math.huge) < SAME_AGAIN then
		return false, "You have already reported " .. target.DisplayName
	end
	lastAt[player] = now
	if not save(player, target, reason, details) then
		return false, "The report could not be sent. Try again later"
	end
	reportedAt[player][userId] = now
	return true, "Report sent. Thank you!"
end

function Reports.IsAdmin(player)
	local role = require(script.Parent.StaffRoles)[player.UserId]
	if role then return role == "Admin" or role=="Owner" end
	if RunService:IsStudio() or table.find(ReportCatalog.ADMINS, player.UserId) then
		return true
	elseif game.CreatorType == Enum.CreatorType.User then
		return player.UserId == game.CreatorId
	end
	local ok, rank = pcall(player.GetRankInGroup, player, game.CreatorId)
	return ok and rank >= ReportCatalog.ADMIN_RANK
end

local function nameOf(userId)
	if not names[userId] then
		local ok, name = pcall(Players.GetNameFromUserIdAsync, Players, userId)
		names[userId] = ok and name or ("User " .. userId)
	end
	return names[userId]
end

local function top()
	local pages = DataStoreService:GetOrderedDataStore(COUNTS):GetSortedAsync(false, TOP, 1)
	local list = {}
	for _, row in ipairs(pages:GetCurrentPage()) do
		local userId = tonumber(row.key:match("^User_(%d+)$"))
		if userId then
			table.insert(list, { userId = userId, name = nameOf(userId), count = row.value })
		end
	end
	return list
end

local function listOf(userId)
	local list = DataStoreService:GetDataStore(STORE):GetAsync(keyOf(userId))
	local newestFirst = {}
	for index = #(type(list) == "table" and list or {}), 1, -1 do
		table.insert(newestFirst, list[index])
	end
	return newestFirst
end

local function clear(userId)
	local key = keyOf(userId)
	DataStoreService:GetDataStore(STORE):RemoveAsync(key)
	DataStoreService:GetOrderedDataStore(COUNTS):RemoveAsync(key)
	return "Their reports are cleared"
end

local ADMIN_ACTIONS = { Top = top, List = listOf, Clear = clear }

local function onAdmin(player, action, userId)
	local act = ADMIN_ACTIONS[action]
	if not act or not Reports.IsAdmin(player) then
		return false, "Only the team can do that"
	elseif action ~= "Top" and type(userId) ~= "number" then
		return false, "Choose a player"
	end
	local now = os.clock()
	if now - (askedAt[player] or -math.huge) < ADMIN_EVERY then
		return false, "Wait a moment"
	end
	askedAt[player] = now
	local ok, result = pcall(act, userId)
	if not ok then
		warn("Reports: " .. tostring(result))
		return false, "The reports could not be read: " .. tostring(result)
	end
	return true, result
end

function Reports.Start()
	ReplicatedStorage:WaitForChild("Report").OnServerInvoke = Guard.Wrap("Report", onReport)
	ReplicatedStorage:WaitForChild("ReportAdmin").OnServerInvoke = Guard.Wrap("ReportAdmin", onAdmin)
	local function markAdmin(player)
		if Reports.IsAdmin(player) then
			player:SetAttribute(ReportCatalog.ADMIN_ATTRIBUTE, true)
		end
	end
	Players.PlayerAdded:Connect(markAdmin)
	for _, player in ipairs(Players:GetPlayers()) do
		task.spawn(markAdmin, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		lastAt[player], reportedAt[player], askedAt[player] = nil, nil, nil
	end)
end

return Reports
