local Guard = require(script.Parent.Guard)
--[[
	Pings (ModuleScript, server only)

	The marks that players put where they look (see Pings, on the client). Through the RemoteEvent
	Ping, from the client: position, kind (a name of KINDS). They are shown to the player who
	marks and to those in the same Roblox party (Player.PartyId); to the client: who (their
	display name), position, kind.

		Pings.Start()
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SocialService = game:GetService("SocialService")

local Pings = {}

local KINDS = { Here = true, Enemy = true, Loot = true }
local SECONDS_BETWEEN = 0.5 -- At most one mark in this time.
local MOST_DISTANCE = 1200 -- From the player.

local remote
local lastAt = {} -- [player] = os.clock()

-- Whoever sees the marks of that player: themself and their party in this server.
local function audienceOf(player)
	local partyId = player.PartyId
	if partyId == "" then
		return { player }
	end
	local ok, members = pcall(SocialService.GetPlayersByPartyId, SocialService, partyId)
	if not ok or type(members) ~= "table" or not table.find(members, player) then
		return { player }
	end
	return members
end

local function onPing(player, position, kind)
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	local now = os.clock()
	if typeof(position) ~= "Vector3" or position ~= position or type(kind) ~= "string" or not KINDS[kind]
		or not root or now - (lastAt[player] or -math.huge) < SECONDS_BETWEEN then
		return
	end
	if (position - root.Position).Magnitude > MOST_DISTANCE then
		return
	end
	lastAt[player] = now
	for _, other in ipairs(audienceOf(player)) do
		remote:FireClient(other, player.DisplayName, position, kind)
	end
end

function Pings.Start()
	remote = ReplicatedStorage:WaitForChild("Ping")
	Guard.Connect(remote, onPing)
	Players.PlayerRemoving:Connect(function(player)
		lastAt[player] = nil
	end)
end

return Pings
