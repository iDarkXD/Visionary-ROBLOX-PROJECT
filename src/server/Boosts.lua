--[[
	Boosts (ModuleScript, server only)

	The boosters that players win in the Booster Spins (see SpinCatalog): more XP, Virions or
	branch XP, for some minutes (of real time) or for good, up to a limit. They are saved with what
	the player carries. The client sees them in the attribute "Boosts" of the player: JSON of
	{ permanent = { [boost] = share }, timed = { { boost, share, ends (os.time) }... } }.

		Boosts.Add(player, prize)           -- A prize of the Booster Spins.
		Boosts.Share(player, boost)         -> how much more of it they get now (0.5 is +50%)
		Boosts.Apply(player, boost, amount) -> the amount, with what they get more of it
		Boosts.Start()
]]

local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local SpinCatalog = require(Shared:WaitForChild("SpinCatalog"))
local PlayerInventory = require(script.Parent.PlayerInventory)

local Boosts = {}

local CHECK_SECONDS = 5 -- How often the ones that are over are taken away.

-- { permanent = { [boost] = share }, timed = { { boost, share, ends }... } }, or nil until loaded.
local function dataOf(player)
	local record = PlayerInventory.GetRecord(player)
	if not record then
		return nil
	end
	local data = type(record.boosts) == "table" and record.boosts or {}
	data.permanent = type(data.permanent) == "table" and data.permanent or {}
	data.timed = type(data.timed) == "table" and data.timed or {}
	for boost in pairs(data.permanent) do
		if not SpinCatalog.BOOSTS[boost] or type(data.permanent[boost]) ~= "number" then
			data.permanent[boost] = nil
		end
	end
	for i = #data.timed, 1, -1 do
		local timed = data.timed[i]
		if type(timed) ~= "table" or not SpinCatalog.BOOSTS[timed.boost] or type(timed.share) ~= "number"
			or type(timed.ends) ~= "number" or timed.ends <= os.time() then
			table.remove(data.timed, i)
		end
	end
	record.boosts = data
	return data
end

local function publish(player, data)
	player:SetAttribute("Boosts", HttpService:JSONEncode(data))
end

function Boosts.Add(player, prize)
	local data = dataOf(player)
	if not data or not SpinCatalog.BOOSTS[prize.boost] then
		return
	end
	if prize.isPermanent then
		local most = SpinCatalog.BOOSTS[prize.boost].mostPermanent
		data.permanent[prize.boost] = math.min(most, (data.permanent[prize.boost] or 0) + prize.share)
	else
		-- The same boost again lasts longer, rather than adding up.
		for _, timed in ipairs(data.timed) do
			if timed.boost == prize.boost and timed.share == prize.share then
				timed.ends += prize.minutes * 60
				publish(player, data)
				return
			end
		end
		table.insert(data.timed, { boost = prize.boost, share = prize.share, ends = os.time() + prize.minutes * 60 })
	end
	publish(player, data)
end

function Boosts.Share(player, boost)
	local data = dataOf(player)
	if not data then
		return 0
	end
	local share = data.permanent[boost] or 0
	for _, timed in ipairs(data.timed) do
		if timed.boost == boost then
			share += timed.share
		end
	end
	return share
end

function Boosts.Apply(player, boost, amount)
	return math.floor(amount * (1 + Boosts.Share(player, boost)) + 0.5)
end

function Boosts.Start()
	local function onPlayerAdded(player)
		PlayerInventory.WaitUntilLoaded(player)
		local data = dataOf(player)
		if data then
			publish(player, data)
		end
	end
	Players.PlayerAdded:Connect(onPlayerAdded)
	for _, player in ipairs(Players:GetPlayers()) do
		task.spawn(onPlayerAdded, player)
	end
	task.spawn(function()
		while true do
			task.wait(CHECK_SECONDS)
			for _, player in ipairs(Players:GetPlayers()) do
				local record = PlayerInventory.GetRecord(player)
				local count = record and type(record.boosts) == "table" and type(record.boosts.timed) == "table" and #record.boosts.timed
				local data = count and count > 0 and dataOf(player)
				if data and #data.timed < count then
					publish(player, data) -- Some are over.
				end
			end
		end
	end)
end

return Boosts
