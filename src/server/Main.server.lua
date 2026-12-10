local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Crates = require(script.Parent.Crates)
local DeathLoot = require(script.Parent.DeathLoot)
local ItemUse = require(script.Parent.ItemUse)
local PlayerInventory = require(script.Parent.PlayerInventory)
local TestWorld = require(script.Parent.TestWorld)
local spawnLocation = TestWorld.Create()
local requestSpawn = ReplicatedStorage:WaitForChild("RequestSpawn")
local setStance = ReplicatedStorage:WaitForChild("SetStance")
local RETRY_DELAY = 2
local MAX_RETRY_DELAY = 15
local HUMANOID_TIMEOUT = 10
local STANCES = { Crouch = true, Slide = true, Dive = true, Prone = true }

local sessions = {}

-- player.Character keeps pointing at the corpse after death, so a respawn passes the
-- character it is replacing: that one does not count as "already has a character".
local function needsCharacter(player, session, replaced)
	return player.Parent == Players
		and sessions[player] == session
		and (player.Character == nil or player.Character == replaced)
end

local function loadCharacter(player, session, replaced)
	if session.loading or not needsCharacter(player, session, replaced) then
		return false
	end

	session.loading = true
	local ok, errorMessage = pcall(function()
		player.RespawnLocation = spawnLocation
		player:LoadCharacterAsync()
	end)
	session.loading = false
	if not ok then
		warn(("Character load failed for %d: %s"):format(player.UserId, tostring(errorMessage)))
	end
	return ok
end

-- Keeps trying until the player has a new character: there is no menu to retry from here.
local function respawn(player, session, character)
	session.pendingRespawns += 1
	task.wait(Players.RespawnTime)
	local retryDelay = RETRY_DELAY
	while needsCharacter(player, session, character) do
		if loadCharacter(player, session, character) then
			break
		end
		task.wait(retryDelay)
		retryDelay = math.min(retryDelay * 2, MAX_RETRY_DELAY)
	end
	session.pendingRespawns -= 1
end

local function watchCharacter(player, session, character)
	local scheduled = false
	local function scheduleRespawn()
		if scheduled or not needsCharacter(player, session, character) then
			return
		end
		scheduled = true
		task.spawn(respawn, player, session, character)
		DeathLoot.Drop(player, character)
	end

	-- Fallback for characters removed without Humanoid.Died (void, scripted Destroy).
	character.Destroying:Once(scheduleRespawn)
	character.AncestryChanged:Connect(function()
		if not character:IsDescendantOf(game) then
			scheduleRespawn()
		end
	end)

	local humanoid = character:WaitForChild("Humanoid", HUMANOID_TIMEOUT)
	if not humanoid then
		scheduleRespawn()
		return
	end
	humanoid.Died:Once(scheduleRespawn)
	if humanoid.Health <= 0 then
		scheduleRespawn()
	end
end

requestSpawn.OnServerEvent:Connect(function(player)
	if player.Parent ~= Players then
		return
	end

	local session = sessions[player]
	if not session then
		session = { loading = false, pendingRespawns = 0 }
		sessions[player] = session
		player.CharacterAdded:Connect(function(character)
			player.ReplicationFocus = nil -- Stream around the character from now on.
			watchCharacter(player, session, character)
		end)
	end

	-- A client request must not skip the respawn delay.
	if session.pendingRespawns == 0 then
		loadCharacter(player, session, nil)
	end
end)

-- The player's own client moves the character (see Movement); the attribute lets the others
-- pose it.
setStance.OnServerEvent:Connect(function(player, stance)
	if player.Character then
		player.Character:SetAttribute("Stance", STANCES[stance] and stance or nil)
	end
end)

PlayerInventory.Start()
Crates.Start()
DeathLoot.Start()
ItemUse.Start()

-- With StreamingEnabled, a player without a character has nothing to stream around and
-- would see an empty world behind the menu.
local function streamMenuScene(player)
	if not player.Character then
		player.ReplicationFocus = spawnLocation
	end
end
Players.PlayerAdded:Connect(streamMenuScene)
for _, player in ipairs(Players:GetPlayers()) do
	streamMenuScene(player)
end

Players.PlayerRemoving:Connect(function(player)
	sessions[player] = nil
end)

print("Visionary Roblox Project: servidor conectado.")
