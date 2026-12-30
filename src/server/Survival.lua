local Regions = require(script.Parent.Regions)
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
local Tree = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Mutations"))
local Mutation = require(script.Parent.MutationService)
local Thermal = require(script.Parent.Thermal)
local Weather = require(Shared.Weather)
local Lands = require(Shared:WaitForChild("Lands"))
local SurvivalCatalog = require(Shared:WaitForChild("SurvivalCatalog"))
local Exposure = require(script.Parent.Exposure)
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
local RADIATION_FADES = 0.15
local GAS_MASK, GAS_MASK_SHARE = "GasMask", 0.15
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

local KEPT = { "Hunger", "Thirst", "BodyTemp", "Wetness", "Bleeding", "Infection", "Radiation", "Fatigue", "Fracture" }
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

local function wearsGasMask(player)
	for _, entry in ipairs(PlayerInventory.GetEquipment(player) or {}) do
		if entry and entry.id == GAS_MASK and entry.condition ~= 0 then
			if not player.Character:GetAttribute("OpsNoWear") then require(script.Parent.Condition).Wear(entry, TICK * 0.03) end
			return true
		end
	end
	return false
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
	local land = Lands.At(root.Position)
	set(player, "WeatherLand", land or "Plains")
	set(player, "FalloutRain", Weather.At(land) == "RadioactiveRain")
	local env = isSafe and { safe = true } or Exposure.Sample(humanoid, root, land)
	local gear = not isSafe and SurvivalCatalog.ProtectionOf(PlayerInventory.GetEquipment(player))
	local before = get(player, "BodyTemp")
	local temp, wet = Thermal.Step(before, get(player, "Wetness"), gear, env, TICK)
	local normal = SurvivalCatalog.BODY_TEMP
	if not isSafe and ((temp < before and before <= normal) or (temp > before and before >= normal)) then
		local key = temp < before and "OpsCold" or "OpsHeat"
		temp += (before-temp) * (root.Parent:GetAttribute(key) or 0) / 100
	end
	set(player, "BodyTemp", temp)
	set(player, "Wetness", wet)
	if not isSafe then
		if temp < SurvivalCatalog.FREEZING and before >= SurvivalCatalog.FREEZING then
			PlayerInventory.Notify(player, "Hypothermia - dry off by a campfire")
		elseif temp > SurvivalCatalog.BURNING and before <= SurvivalCatalog.BURNING then
			PlayerInventory.Notify(player, "Heatstroke - rest in the shade")
		end
	end
	local isCold, isHot = temp < SurvivalCatalog.COLD, temp > SurvivalCatalog.HOT

	if isSafe then
		Survival.Add(player, "Fatigue", -FATIGUE_REST * TICK)
	else
		Survival.Add(player, "Hunger", -HUNGER_RATE * (isCold and COLD_HUNGER or 1) * TICK)
		Survival.Add(player, "Thirst", -THIRST_RATE * (isHot and HOT_THIRST or 1) * TICK)
		local strained = get(player, "Hunger") < SurvivalCatalog.LOW or get(player, "Thirst") < SurvivalCatalog.LOW or isCold or isHot
		Survival.Add(player, "Fatigue", (FATIGUE_RATE + (strained and FATIGUE_STRAIN or 0)) * TICK)
	end

	if not isSafe then Mutation.Tick(player, TICK) end
	local dose = not isSafe and Regions.Dose(root.Position) or 0
	if dose > 0 and not env.roof then dose *= 1 + env.fallout * 0.85 end
	set(player, "ReactorDose", math.round(dose * 100) / 100)
	if dose > 0 then
		if Tree.Has(player, 4, 3) then dose *= 0.5 end
		Survival.Add(player, "Radiation", dose * (1 - (root.Parent:GetAttribute("OpsRadiation") or 0) / 100) * (wearsGasMask(player) and GAS_MASK_SHARE or 1) * TICK)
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
		+ (dose > 0 and staged(get(player, "Radiation"), IRRADIATED) or 0)
		+ (get(player, "Hunger") <= 0 and STARVING or 0)
		+ (get(player, "Thirst") <= 0 and PARCHED or 0)
		+ (not isSafe and (temp < SurvivalCatalog.FREEZING or temp > SurvivalCatalog.BURNING) and FREEZING or 0)
	if hurt > 0 then
		humanoid:TakeDamage(hurt * TICK)
	elseif humanoid.Health < humanoid.MaxHealth then
		local boost = (Tree.Has(player, 2, 3) and 0.25 or 0) + (Tree.Has(player, 5, 3) and 0.6 or 0)
		humanoid.Health = math.min(humanoid.MaxHealth, humanoid.Health + humanoid.MaxHealth * REGEN * (1 + boost) * TICK)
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
	if cause.infect and random:NextNumber() < cause.infect * (cause.bite and Tree.Has(player, 1, 3) and 0.5 or 1) then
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
	local better = (itemId == "Antidote" and Mutation.Cure(player)) or (wasBlind and not SurvivalCatalog.IsBlind(player))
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
