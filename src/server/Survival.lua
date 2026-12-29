--[[
	Survival (ModuleScript, server only)

	Keeps up to date what SurvivalCatalog explains: hunger, thirst and body temperature, and
	bleeding, infection, radiation, blindness and fatigue, in the attributes of each player. A lit
	campfire warms those next to it (see Campfires). They
	start over with each life, but are kept (in the record, see PlayerInventory.GetRecord) when the
	player leaves alive and comes back. In the safe zone nothing goes down, the body warms up and
	fatigue goes away; out of it, everything counts.
	Health comes back by itself as with Roblox's own Health script (which this takes the place of),
	but not while something is hurting them.

		Survival.Start()
		Survival.Blind(player, seconds)
		Survival.Add(player, name, amount)   -- Infection, Radiation or Fatigue, up to 100.
		Survival.Break(player)               -- A broken leg (see Falls), until a Splint sets it.
		Survival.OnCured(listener)           -- listener(player, itemId), when medicine made something better

	TODO: decision pending. Every number here is a first proposal for the team to balance.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local DayCycle = require(Shared:WaitForChild("DayCycle"))
local Lands = require(Shared:WaitForChild("Lands"))
local SurvivalCatalog = require(Shared:WaitForChild("SurvivalCatalog"))
local Campfires = require(script.Parent.Campfires)
local Harm = require(script.Parent.Harm)
local ItemUse = require(script.Parent.ItemUse)
local PlayerInventory = require(script.Parent.PlayerInventory)
local TestWorld = require(script.Parent.TestWorld)

local Survival = {}

local TICK = 1 -- Seconds.
local FULL = SurvivalCatalog.FULL
-- Per second, out of the safe zone: from full to empty in 60 and 40 minutes.
local HUNGER_RATE, THIRST_RATE = FULL / 3600, FULL / 2400
local COLD_HUNGER, HOT_THIRST = 1.5, 2 -- Times as fast, cold or hot.
local TEMP_RATE = 0.03 -- Degrees a second, at most, towards what the air makes it.
local COLD_SHARE, HEAT_SHARE = 0.3, 0.25 -- Degrees of the body, for each one of the air.
local CLOTHES_IN_HEAT = 0.25 -- Share of the warmth of the clothes that counts in the heat.
local RADIATION_LAND, RADIATION_RATE, RADIATION_FADES = "Toxic", 0.6, 0.01
local GAS_MASK, GAS_MASK_SHARE = "GasMask", 0.15
-- The mask goes on the helmet. It needs the tank: together, nothing of the air outside gets in.
local AIR_TANK, AIR_MASK = "AirTankHarness", "FireMask"
local INFECTION_GROWS = 0.04
local LIGHT_BLEEDING_SECONDS = 90 -- A light wound closes by itself.
local HEAVY_BLOW, WORSE_WOUND = 30, 0.4 -- A blow this hard bleeds heavily; one on a wound, this often.
local FATIGUE_RATE, FATIGUE_STRAIN, FATIGUE_REST = 0.012, 0.03, 0.4
-- Health a second.
local STARVING, PARCHED, FREEZING = 0.3, 0.4, 0.3
local BLEEDING = { 0.35, 1 }
local INFECTED = { { 90, 0.6 }, { 60, 0.2 } } -- From this much infection, this much health.
local IRRADIATED = { { 95, 0.9 }, { 70, 0.3 } }
local REGEN = 0.01 -- Share of their health that comes back each second, as Roblox's own.
local ROBLOX_HEALTH = "Health" -- Roblox's script in each character, that does the same.

local KEPT = { "Hunger", "Thirst", "BodyTemp", "Bleeding", "Infection", "Radiation", "Fatigue", "Fracture" }
local BODY_TEMP_RANGE = { 30, 43 } -- What a kept temperature can be.

local bleedingSince = {} -- [player] = os.clock() of the last light wound
local curedListeners = {}
local TREATED = { "Bleeding", "Infection", "Radiation", "Fracture" } -- What a cure is counted for, if it goes down.
local joining = {} -- [player] = true until their first body: what was kept comes back then
local random = Random.new()

local get = SurvivalCatalog.Get

local function set(player, name, value)
	player:SetAttribute(name, value)
end

local function reset(player)
	for name, value in pairs(SurvivalCatalog.DEFAULTS) do
		set(player, name, value)
	end
	bleedingSince[player] = nil
end

-- What is kept of them, in the record, for when they come back.
local function keep(player)
	local record = PlayerInventory.GetRecord(player)
	if record and not joining[player] then
		local kept = {}
		for _, name in ipairs(KEPT) do
			kept[name] = get(player, name)
		end
		record.survival = kept
	end
end

-- As they were when they left, if they left alive.
local function restore(player)
	PlayerInventory.WaitUntilLoaded(player)
	local record = PlayerInventory.GetRecord(player)
	local kept = record and record.survival
	if type(kept) ~= "table" then
		return
	end
	for _, name in ipairs(KEPT) do
		local value = kept[name]
		if type(value) == "number" and value == value then
			local low, high = 0, FULL
			if name == "BodyTemp" then
				low, high = BODY_TEMP_RANGE[1], BODY_TEMP_RANGE[2]
			end
			set(player, name, math.clamp(value, low, high))
		end
	end
end

function Survival.Add(player, name, amount)
	set(player, name, math.clamp(get(player, name) + amount, 0, FULL))
end

function Survival.Blind(player, seconds)
	local now = workspace:GetServerTimeNow()
	set(player, "BlindUntil", math.max(get(player, "BlindUntil"), now + seconds))
end

function Survival.Break(player)
	if get(player, "Fracture") == 0 then
		set(player, "Fracture", 1)
		PlayerInventory.Notify(player, "You broke your leg: a splint will set it")
	end
end

local function bleed(player, level)
	if level > get(player, "Bleeding") then
		set(player, "Bleeding", level)
		PlayerInventory.Notify(player, level >= 2 and "You are bleeding heavily" or "You are bleeding")
	end
	bleedingSince[player] = os.clock()
end

-- How much of what is in the air gets to the lungs, from 0 to 1.
local function airShare(player)
	local share, hasTank, hasMask = 1, false, false
	for _, entry in ipairs(PlayerInventory.GetEquipment(player) or {}) do
		if entry and entry.id == GAS_MASK then
			share = GAS_MASK_SHARE
		elseif entry and entry.id == AIR_TANK then
			hasTank = true
		end
		local parts = entry and entry.build and entry.build.parts
		hasMask = hasMask or (parts ~= nil and parts.Face == AIR_MASK)
	end
	return hasTank and hasMask and 0 or share
end

-- The degrees the body goes towards, there and then.
local function bodyTarget(player, position)
	local land = SurvivalCatalog.LANDS[Lands.At(position)] or SurvivalCatalog.MILD
	local air = DayCycle.IsNight() and land.night or land.day
	local warmth = SurvivalCatalog.WarmthOf(PlayerInventory.GetEquipment(player))
	if air > 0 then
		return SurvivalCatalog.BODY_TEMP + (air + warmth * CLOTHES_IN_HEAT) * HEAT_SHARE
	end
	-- Next to a fire the cold goes away, but it does not make them hot.
	return SurvivalCatalog.BODY_TEMP + math.min(0, air + warmth + Campfires.WarmthAt(position)) * COLD_SHARE
end

local function staged(value, stages)
	for _, stage in ipairs(stages) do
		if value >= stage[1] then
			return stage[2]
		end
	end
	return 0
end

local function tick(player, humanoid, root)
	local isSafe = TestWorld.IsSafePosition(root.Position)
	local temp = get(player, "BodyTemp")
	local target = isSafe and SurvivalCatalog.BODY_TEMP or bodyTarget(player, root.Position)
	temp += math.clamp(target - temp, -TEMP_RATE * TICK, TEMP_RATE * TICK)
	set(player, "BodyTemp", math.floor(temp * 100 + 0.5) / 100)
	local isCold, isHot = temp < SurvivalCatalog.COLD, temp > SurvivalCatalog.HOT

	if isSafe then
		Survival.Add(player, "Fatigue", -FATIGUE_REST * TICK)
	else
		Survival.Add(player, "Hunger", -HUNGER_RATE * (isCold and COLD_HUNGER or 1) * TICK)
		Survival.Add(player, "Thirst", -THIRST_RATE * (isHot and HOT_THIRST or 1) * TICK)
		local strained = get(player, "Hunger") < SurvivalCatalog.LOW or get(player, "Thirst") < SurvivalCatalog.LOW or isCold
		Survival.Add(player, "Fatigue", (FATIGUE_RATE + (strained and FATIGUE_STRAIN or 0)) * TICK)
	end

	if not isSafe and Lands.At(root.Position) == RADIATION_LAND then
		Survival.Add(player, "Radiation", RADIATION_RATE * airShare(player) * TICK)
	else
		Survival.Add(player, "Radiation", -RADIATION_FADES * TICK)
	end
	if get(player, "Infection") > 0 then
		Survival.Add(player, "Infection", INFECTION_GROWS * TICK)
	end
	local bleeding = get(player, "Bleeding")
	bleedingSince[player] = bleeding > 0 and (bleedingSince[player] or os.clock()) or nil
	if bleeding == 1 and os.clock() - bleedingSince[player] > LIGHT_BLEEDING_SECONDS then
		set(player, "Bleeding", 0)
		bleeding = 0
	end

	local hurt = (bleeding > 0 and BLEEDING[bleeding] or 0)
		+ staged(get(player, "Infection"), INFECTED)
		+ staged(get(player, "Radiation"), IRRADIATED)
		+ (get(player, "Hunger") <= 0 and STARVING or 0)
		+ (get(player, "Thirst") <= 0 and PARCHED or 0)
		+ ((temp < SurvivalCatalog.FREEZING or temp > SurvivalCatalog.BURNING) and FREEZING or 0)
	if hurt > 0 then
		humanoid:TakeDamage(hurt * TICK)
	elseif humanoid.Health < humanoid.MaxHealth then
		humanoid.Health = math.min(humanoid.MaxHealth, humanoid.Health + humanoid.MaxHealth * REGEN * TICK)
	end
end

-- After a blow: wounds, infection and dust in the eyes, by what struck (see ZombieKinds).
local function onHurt(player, damage, cause)
	if type(cause) ~= "table" then
		return
	end
	if cause.bleed and random:NextNumber() < cause.bleed then
		local heavy = damage >= HEAVY_BLOW or get(player, "Bleeding") > 0 and random:NextNumber() < WORSE_WOUND
		bleed(player, heavy and 2 or 1)
	end
	if cause.infect and random:NextNumber() < cause.infect then
		Survival.Add(player, "Infection", random:NextInteger(8, 15))
	end
	if cause.blinds then
		Survival.Blind(player, cause.blinds)
	end
end

-- Eating, drinking and medicine.
local function onUsed(player, itemId)
	local hunger, thirst = SurvivalCatalog.FoodOf(itemId)
	Survival.Add(player, "Hunger", hunger)
	Survival.Add(player, "Thirst", thirst)
	local sickening = SurvivalCatalog.SICKENING[itemId]
	if sickening and random:NextNumber() < sickening then
		Survival.Add(player, "Infection", SurvivalCatalog.SICKNESS)
		PlayerInventory.Notify(player, "That made you sick")
	end
	local cure = SurvivalCatalog.CURES[itemId]
	if not cure then
		return
	end
	local before = {}
	for _, name in ipairs(TREATED) do
		before[name] = get(player, name)
	end
	local wasBlind = SurvivalCatalog.IsBlind(player)
	if cure.bleeding then
		set(player, "Bleeding", math.max(0, get(player, "Bleeding") - cure.bleeding))
		bleedingSince[player] = os.clock() -- What is left of a heavy wound still takes its time.
	end
	for _, name in ipairs({ "Infection", "Radiation", "Fatigue" }) do
		local amount = cure[string.lower(name)]
		if amount then
			Survival.Add(player, name, -amount)
		end
	end
	if cure.blind then
		set(player, "BlindUntil", 0)
	end
	if cure.fracture then
		set(player, "Fracture", 0)
	end
	if cure.warmth then
		set(player, "BodyTemp", math.min(SurvivalCatalog.BODY_TEMP, get(player, "BodyTemp") + cure.warmth))
	end
	local better = wasBlind and not SurvivalCatalog.IsBlind(player)
	for _, name in ipairs(TREATED) do
		better = better or get(player, name) < before[name]
	end
	if better then
		for _, listener in ipairs(curedListeners) do
			task.spawn(listener, player, itemId)
		end
	end
end

function Survival.OnCured(listener)
	table.insert(curedListeners, listener)
end

local function watchPlayer(player)
	joining[player] = true
	local function onCharacter(character)
		reset(player)
		if joining[player] then
			restore(player)
			joining[player] = nil
		end
		local humanoid = character:WaitForChild("Humanoid", 10)
		if humanoid then
			humanoid.Died:Connect(function()
				local record = PlayerInventory.GetRecord(player)
				if record then
					record.survival = nil -- A new life starts over.
				end
			end)
		end
		local robloxHealth = character:WaitForChild(ROBLOX_HEALTH, 10)
		if robloxHealth and robloxHealth:IsA("Script") then
			robloxHealth:Destroy()
		end
	end
	player.CharacterAdded:Connect(onCharacter)
	if player.Character then
		task.spawn(onCharacter, player.Character)
	end
end

function Survival.Start()
	Players.PlayerAdded:Connect(watchPlayer)
	for _, player in ipairs(Players:GetPlayers()) do
		watchPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		bleedingSince[player] = nil
		joining[player] = nil
	end)
	Harm.OnHurt(onHurt)
	ItemUse.OnUsed(onUsed)
	task.spawn(function()
		while true do
			task.wait(TICK)
			for _, player in ipairs(Players:GetPlayers()) do
				local character = player.Character
				local humanoid = character and character:FindFirstChildOfClass("Humanoid")
				local root = character and character:FindFirstChild("HumanoidRootPart")
				if humanoid and root and humanoid.Health > 0 then
					local ok, problem = pcall(tick, player, humanoid, root)
					if ok then
						keep(player)
					end
					if not ok then
						warn("Survival: " .. tostring(problem))
					end
				end
			end
		end
	end)
end

return Survival
