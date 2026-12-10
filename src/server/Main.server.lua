local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Avatar = require(script.Parent.Avatar)
local Combat = require(script.Parent.Combat)
local Crates = require(script.Parent.Crates)
local DeathLoot = require(script.Parent.DeathLoot)
local Drops = require(script.Parent.Drops)
local Fights = require(script.Parent.Fights)
local HeldItems = require(script.Parent.HeldItems)
local ItemUse = require(script.Parent.ItemUse)
local Magazines = require(script.Parent.Magazines)
local PlayerInventory = require(script.Parent.PlayerInventory)
local TestWorld = require(script.Parent.TestWorld)
local Vault = require(script.Parent.Vault)
local Wardrobe = require(script.Parent.Wardrobe)
local Zombies = require(script.Parent.Zombies)
local spawnLocation = TestWorld.Create()
local requestSpawn = ReplicatedStorage:WaitForChild("RequestSpawn")
local setStance = ReplicatedStorage:WaitForChild("SetStance")
local setLook = ReplicatedStorage:WaitForChild("SetLook")
local setLight = ReplicatedStorage:WaitForChild("SetLight")
local RETRY_DELAY = 2
local MAX_RETRY_DELAY = 15
local HUMANOID_TIMEOUT = 10
local LEAVING_SECONDS = 0.2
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
		-- Whoever leaves the game loses their character too, but not their things, unless they
		-- are in a fight (see DeathLoot).
		task.wait(LEAVING_SECONDS)
		if player.Parent == Players then
			DeathLoot.Drop(player, character)
		end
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

Avatar.Start() -- Before anybody can come into the world.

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

	PlayerInventory.WaitUntilLoaded(player)
	-- A client request must not skip the respawn delay.
	if session.pendingRespawns == 0 then
		loadCharacter(player, session, nil)
	end
end)

-- The player's own client moves the character (see Movement); the attributes let the others
-- pose it.
setStance.OnServerEvent:Connect(function(player, stance)
	if player.Character then
		player.Character:SetAttribute("Stance", STANCES[stance] and stance or nil)
	end
end)

setLook.OnServerEvent:Connect(function(player, look)
	if player.Character and typeof(look) == "number" and look == look then
		player.Character:SetAttribute("LookPitch", math.round(math.clamp(look, -90, 90)))
	end
end)

-- Its flashlight, on or off (see Flashlight).
setLight.OnServerEvent:Connect(function(player, isOn)
	if player.Character then
		player.Character:SetAttribute("Light", isOn == true or nil)
	end
end)

PlayerInventory.Start()
HeldItems.Start()
Crates.Start()
Drops.Start()
Fights.Start()
DeathLoot.Start()
ItemUse.Start()
Magazines.Start()
Vault.Start()
Wardrobe.Start()
Combat.Start()
Zombies.Start()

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
