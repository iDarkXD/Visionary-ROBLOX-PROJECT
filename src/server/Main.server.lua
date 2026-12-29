local Guard = require(script.Parent.Guard)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Achievements = require(script.Parent.Achievements)
local Airdrops = require(script.Parent.Airdrops)
local Avatar = require(script.Parent.Avatar)
local Boosts = require(script.Parent.Boosts)
local ClassXp = require(script.Parent.ClassXp)
local Combat = require(script.Parent.Combat)
local Crates = require(script.Parent.Crates)
local DeathLoot = require(script.Parent.DeathLoot)
local Drops = require(script.Parent.Drops)
local Fights = require(script.Parent.Fights)
local Harm = require(script.Parent.Harm)
local HeldItems = require(script.Parent.HeldItems)
local ItemUse = require(script.Parent.ItemUse)
local Levels = require(script.Parent.Levels)
local Magazines = require(script.Parent.Magazines)
local Missions = require(script.Parent.Missions)
local Neighbors = require(script.Parent.Neighbors)
local Physique = require(script.Parent.Physique)
local Pings = require(script.Parent.Pings)
local PlayerInventory = require(script.Parent.PlayerInventory)
local PvP = require(script.Parent.PvP)
local Reports = require(script.Parent.Reports)
local Settings = require(script.Parent.Settings)
local Shop = require(script.Parent.Shop)
local Skills = require(script.Parent.Skills)
local Spins = require(script.Parent.Spins)
local Survival = require(script.Parent.Survival)
local Campfires = require(script.Parent.Campfires)
local Falls = require(script.Parent.Falls)
local Water = require(script.Parent.Water)
local Traits = require(script.Parent.Traits)
local TestWorld = require(script.Parent.TestWorld)
local Vault = require(script.Parent.Vault)
local Wardrobe = require(script.Parent.Wardrobe)
local Workshop = require(script.Parent.Workshop)
local Zombies = require(script.Parent.Zombies)
local spawnLocation = TestWorld.Create()
local requestSpawn = ReplicatedStorage:WaitForChild("RequestSpawn")
local setStance = ReplicatedStorage:WaitForChild("SetStance")
local setLook = ReplicatedStorage:WaitForChild("SetLook")
local setLight = ReplicatedStorage:WaitForChild("SetLight")
local setAiming = ReplicatedStorage:WaitForChild("SetAiming")
local setLean = ReplicatedStorage:WaitForChild("SetLean")
local RETRY_DELAY = 2
local MAX_RETRY_DELAY = 15
local HUMANOID_TIMEOUT = 10
local LEAVING_SECONDS = 0.2
local STREAM_SECONDS = 6
local NOWHERE = CFrame.new(-9000, 0, -9000) -- Far from the map, and from the scene of the menu.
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
		if scheduled or session.inMenu or not needsCharacter(player, session, character) then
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
	PvP.Spawn(character, humanoid)
	humanoid.Died:Once(scheduleRespawn)
	if humanoid.Health <= 0 then
		scheduleRespawn()
	end
end

-- With StreamingEnabled, what arrives first to a player without a character is what is around here. If
-- the menu has a scene of its own (see MenuScene) that is nothing, as the whole town at once, behind
-- the menu, would freeze the game.
local menuFocus = spawnLocation
if ReplicatedStorage:FindFirstChild("MenuScene") then
	menuFocus = Instance.new("Part")
	menuFocus.Name = "MenuFocus"
	menuFocus.Anchored = true
	menuFocus.Transparency = 1
	menuFocus.CanCollide, menuFocus.CanTouch, menuFocus.CanQuery = false, false, false
	menuFocus.CFrame = NOWHERE
	menuFocus.Parent = workspace
end

local function streamMenuScene(player)
	if not player.Character then
		player.ReplicationFocus = menuFocus
	end
end

-- Before they come into the world, so that they do not see how it appears. Yields.
local function streamSpawn(player)
	player.ReplicationFocus = spawnLocation
	pcall(player.RequestStreamAroundAsync, player, spawnLocation.Position, STREAM_SECONDS)
end

-- For the clients to know how much of the town has arrived (see WorldLoading).
local function countTown()
	local pieces = 0
	local town = workspace:FindFirstChild("Town")
	for _, instance in ipairs(town and town:GetDescendants() or {}) do
		if instance:IsA("BasePart") then
			pieces += 1
		end
	end
	workspace:SetAttribute("TownPieces", pieces)
end

-- Back to the start menu. They keep it all, so not in the middle of a fight.
local function leaveWorld(player, session)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not humanoid or humanoid.Health <= 0 or session.loading then
		return
	elseif Fights.IsIn(player) then
		PlayerInventory.Notify(player, "You cannot leave in the middle of a fight")
		return
	end
	session.inMenu = true
	PlayerInventory.CloseVault(player)
	PlayerInventory.SetCrates(player, {})
	player.Character = nil
	character:Destroy()
	player.ReplicationFocus = spawnLocation -- They will be back.
end

Avatar.Start() -- Before anybody can come into the world.

-- The client asks to come into the world or, with `toMenu`, to leave it.
Guard.Connect(requestSpawn, function(player, toMenu)
	if player.Parent ~= Players then
		return
	end

	local session = sessions[player]
	if toMenu then
		if session then
			leaveWorld(player, session)
		end
		return
	end
	if not session then
		session = { loading = false, pendingRespawns = 0 }
		sessions[player] = session
		player.CharacterAdded:Connect(function(character)
			player.ReplicationFocus = nil -- Stream around the character from now on.
			watchCharacter(player, session, character)
		end)
	end

	if session.entering then
		return
	end
	session.entering = true
	PlayerInventory.WaitUntilLoaded(player)
	if needsCharacter(player, session, nil) then
		streamSpawn(player)
	end
	session.entering = false
	session.inMenu = false
	-- A client request must not skip the respawn delay.
	if session.pendingRespawns == 0 then
		loadCharacter(player, session, nil)
	end
end)

-- The player's own client moves the character (see Movement); the attributes let the others
-- pose it.
Guard.Connect(setStance, function(player, stance)
	if player.Character then
		player.Character:SetAttribute("Stance", STANCES[stance] and stance or nil)
	end
end)

Guard.Connect(setLook, function(player, look)
	if player.Character and typeof(look) == "number" and look == look then
		player.Character:SetAttribute("LookPitch", math.round(math.clamp(look, -90, 90)))
	end
end)

-- Its flashlight, on or off (see Flashlight).
Guard.Connect(setLight, function(player, isOn)
	if player.Character then
		local entry = ItemUse.GetReady(player)
		local enabled = isOn == true and entry and entry.id == "Flashlight" and entry.condition ~= 0
		player.Character:SetAttribute("Light", enabled or nil)
	end
end)

-- Things are picked up and opened with F: Q and E are for peeking (see Peek, on the client).
-- Prompts placed in the map with Roblox's default key change too.
local function useInteractKey(prompt)
	if prompt:IsA("ProximityPrompt") and prompt.KeyboardKeyCode == Enum.KeyCode.E then
		prompt.KeyboardKeyCode = Enum.KeyCode.F
	end
end
for _, item in ipairs(workspace:GetDescendants()) do
	useInteractKey(item)
end
workspace.DescendantAdded:Connect(useInteractKey)

-- Leaning out to a side (see Peek): -1, 1, or not at all.
Guard.Connect(setLean, function(player, side)
	if player.Character then
		player.Character:SetAttribute("Lean", (side == -1 or side == 1) and side or nil)
	end
end)

Guard.Connect(setAiming, function(player, isAiming)
	if player.Character then
		player.Character:SetAttribute("Aiming", isAiming == true or nil)
	end
end)

PlayerInventory.Start()
Settings.Start()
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
Shop.Start()
Workshop.Start()
Neighbors.Start()
Missions.Start()
Levels.Start()
Achievements.Start()
Traits.Start()
Skills.Start()
Spins.Start()
Physique.Start()
Harm.Start()
Pings.Start()
ClassXp.Start()
Boosts.Start()
require(script.Parent.WeatherService).Start()
require(script.Parent.MutationService).Start()
Survival.Start()
Campfires.Start()
Falls.Start()
Water.Start()
Reports.Start()
Guard.Start()
require(script.Parent.Condition).Start()
require(script.Parent.Community).Start()
require(script.Parent.Facilities).Start()
Airdrops.Start()
require(script.Parent.Frontier).Start()
require(script.Parent.FieldEvents).Start()
require(script.Parent.StaffConsole).Start()

countTown()
Players.PlayerAdded:Connect(streamMenuScene)
for _, player in ipairs(Players:GetPlayers()) do
	streamMenuScene(player)
end

Players.PlayerRemoving:Connect(function(player)
	sessions[player] = nil
end)

print("Visionary Roblox Project: servidor conectado.")
