--[[
	WorldLoading (ModuleScript, client only)

	The town arrives little by little when a player comes into the world (see StreamingEnabled). This
	waits for it, behind the LoadingScreen, and tells how it goes.

		WorldLoading.Report()     -- Says on the LoadingScreen how much of the town has arrived.
		WorldLoading.IsTownHere() -> whether there is enough of it to be in it
		WorldLoading.Wait()       -- Until it is, and it has settled. Yields.
		WorldLoading.Settle()     -- Until what has just appeared can be seen without freezing. Yields.
]]

local ContentProvider = game:GetService("ContentProvider")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local RunService = game:GetService("RunService")

local LoadingScreen = require(ReplicatedFirst:WaitForChild("LoadingScreen"))

local WorldLoading = {}

local TOWN, PIECES = "Town", "TownPieces" -- The model, and how many parts it has: an attribute of Workspace (see Main.server).
local CHECK_SECONDS = 0.25
local ALMOST_ALL, ENOUGH = 0.98, 0.6 -- Shares of the town.
-- On weak devices it may never arrive whole: it is over if nothing more does for this long.
local STILL_SECONDS = 2
local TOWN_SECONDS, IMAGE_SECONDS, STEADY_SECONDS = 25, 5, 4 -- The most that each thing is waited for.
local FEW_IMAGES = 4
local STEADY_FRAMES, SHORT_FRAME = 8, 0.12

local function townShare()
	local town, pieces = workspace:FindFirstChild(TOWN), workspace:GetAttribute(PIECES)
	if not pieces or pieces == 0 then
		return 1
	end
	local count = 0
	for _, instance in ipairs(town and town:GetDescendants() or {}) do
		if instance:IsA("BasePart") then
			count += 1
		end
	end
	return count / pieces
end

function WorldLoading.IsTownHere()
	return townShare() >= ENOUGH
end

function WorldLoading.Report()
	local share = townShare()
	LoadingScreen.Say("Loading the town", share)
	return share
end

local function waitForTown()
	local limit = os.clock() + TOWN_SECONDS
	local most, grewAt = 0, os.clock()
	repeat
		local share = WorldLoading.Report()
		if share > most then
			most, grewAt = share, os.clock()
		end
		task.wait(CHECK_SECONDS)
	until share >= ALMOST_ALL or os.clock() - grewAt > STILL_SECONDS or os.clock() > limit
end

local function waitForImages()
	LoadingScreen.Say("Loading images")
	local limit = os.clock() + IMAGE_SECONDS
	while ContentProvider.RequestQueueSize > FEW_IMAGES and os.clock() < limit do
		task.wait(CHECK_SECONDS)
	end
end

-- What has just arrived makes some long frames.
local function waitForSteadiness()
	LoadingScreen.Say("Almost ready")
	local limit, short = os.clock() + STEADY_SECONDS, 0
	while short < STEADY_FRAMES and os.clock() < limit do
		short = RunService.RenderStepped:Wait() < SHORT_FRAME and short + 1 or 0
	end
end

function WorldLoading.Settle()
	waitForImages()
	waitForSteadiness()
end

function WorldLoading.Wait()
	waitForTown()
	WorldLoading.Settle()
end

return WorldLoading
