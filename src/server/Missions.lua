--[[
	Missions (ModuleScript, server only)

	The missions of the players (see MissionCatalog): they get them from the captain of the town,
	and go back there for the reward. Their progress is saved with what they carry. Through the
	RemoteEvent Missions:
		to the client     "Open"                -- Shows the missions (see MissionMenu).
		                  "State", { [id of those they have taken] = progress }
		from the client   "Ready"               -- It wants to know the state.
		                  "Accept" / "Drop" / "Claim", id
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Currencies = require(Shared:WaitForChild("Currencies"))
local DayCycle = require(Shared:WaitForChild("DayCycle"))
local MissionCatalog = require(Shared:WaitForChild("MissionCatalog"))
local Combat = require(script.Parent.Combat)
local Drops = require(script.Parent.Drops)
local PlayerInventory = require(script.Parent.PlayerInventory)
local Townsfolk = require(script.Parent.Townsfolk)

local Missions = {}

local TAG = "Missions"
local CAPTAIN = {
	title = "Captain",
	action = "See the missions",
	wears = { "FieldShirt", "TacticalVest", "CargoPants", "CombatBoots", "TacticalGloves", "CombatHelmet" },
	skin = Color3.fromRGB(226, 178, 144),
}
local BAG_DISTANCE = 3 -- Studs ahead, for the rewards that the player cannot carry.

local remote
local listeners = {}

-- { [id] = progress } of the player, or nil if it is not loaded yet.
local function missionsOf(player)
	local record = PlayerInventory.GetRecord(player)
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

local function send(player)
	local missions = missionsOf(player)
	if missions then
		remote:FireClient(player, "State", missions)
	end
end

-- Something of that kind has been done by the player.
local function advance(player, event)
	local missions = missionsOf(player)
	local changed = false
	for id, progress in pairs(missions or {}) do
		local mission = MissionCatalog.BY_ID[id]
		if mission.event == event and progress < mission.goal then
			missions[id] = progress + 1
			changed = true
			if missions[id] == mission.goal then
				PlayerInventory.Notify(player, ("Mission complete: %s. See the captain."):format(mission.name), true)
			end
		end
	end
	if changed then
		send(player)
	end
end

local function onKill(player, zombie, how)
	advance(player, "Kill")
	if how.isHead then
		advance(player, "HeadKill")
	end
	if how.isMelee then
		advance(player, "MeleeKill")
	end
	if DayCycle.IsNight() then
		advance(player, "NightKill")
	end
	if zombie:GetAttribute("Kind") == "Juggernaut" then
		for _, hunter in ipairs(how.hunters) do
			advance(hunter, "Juggernaut")
		end
	end
end

------------------------------------------------------------------------------- What players ask for

local function accept(player, missions, mission)
	local count = 0
	for _ in pairs(missions) do
		count += 1
	end
	if count >= MissionCatalog.MOST then
		PlayerInventory.Notify(player, ("You can only take %d missions at once"):format(MissionCatalog.MOST))
	elseif not missions[mission.id] then
		missions[mission.id] = 0
	end
end

local function reward(player, mission)
	PlayerInventory.AddMoney(player, "Virions", mission.virions, "Mission: " .. mission.name)
	local entries = {}
	for _, entry in ipairs(mission.items or {}) do
		table.insert(entries, table.clone(entry))
	end
	if not PlayerInventory.GiveAll(player, entries, "+" .. Currencies.Name(mission.virions, "Virions")) then
		local pivot = player.Character:GetPivot()
		local ground = workspace:Raycast(pivot * Vector3.new(0, 0, -BAG_DISTANCE), Vector3.yAxis * -8)
		Drops.Place(entries, ground and ground.Position or pivot.Position - Vector3.yAxis * 3)
	end
end

local function claim(player, missions, mission)
	if not missions[mission.id] then
		return
	elseif mission.deliver then
		if not PlayerInventory.Take(player, mission.deliver, mission.goal) then
			return
		end
	elseif missions[mission.id] < mission.goal then
		return
	end
	missions[mission.id] = nil
	reward(player, mission)
	for _, listener in ipairs(listeners) do
		task.spawn(listener, player)
	end
end

local function onAsked(player, what, id)
	if what == "Ready" then
		PlayerInventory.WaitUntilLoaded(player)
		send(player)
		return
	end
	local missions, mission = missionsOf(player), MissionCatalog.BY_ID[id]
	if not missions or not mission then
		return
	elseif what == "Drop" then
		missions[id] = nil
	elseif not Townsfolk.IsNear(player, TAG) then
		return
	elseif what == "Accept" then
		accept(player, missions, mission)
	elseif what == "Claim" then
		claim(player, missions, mission)
	end
	send(player)
end

-- Calls listener(player) whenever a player gets the reward of one.
function Missions.OnCompleted(listener)
	table.insert(listeners, listener)
end

function Missions.Start()
	remote = ReplicatedStorage:WaitForChild("Missions")
	remote.OnServerEvent:Connect(onAsked)
	Townsfolk.Add(TAG, CAPTAIN, function(player)
		remote:FireClient(player, "Open")
	end)
	Combat.OnKill(onKill)
	Drops.OnSearched(function(player)
		if player.Parent == Players then
			advance(player, "Bag")
		end
	end)
end

return Missions
