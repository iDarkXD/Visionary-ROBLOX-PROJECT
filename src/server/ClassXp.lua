--[[
	ClassXp (ModuleScript, server only)

	What the players do for their class gives XP to its branch (see Skills.AddBranchXp), besides
	the spins. Each class has its own ways (XP below):
		Soldier      kills with firearms, and more with headshots
		Butcher      kills with blades
		Hunter       Juggernauts, and a little for any kill
		Stalker      kills at night
		Scavenger    crates opened and bags searched
		Medic        health given back, to themself or to others
		Survivalist  food and drinks, and every minute alive
		Scout        the ground covered

		ClassXp.Start()
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local DayCycle = require(Shared:WaitForChild("DayCycle"))
local Boosts = require(script.Parent.Boosts)
local Combat = require(script.Parent.Combat)
local Crates = require(script.Parent.Crates)
local Drops = require(script.Parent.Drops)
local ItemUse = require(script.Parent.ItemUse)
local Skills = require(script.Parent.Skills)

local ClassXp = {}

local XP = {
	GunKill = 8, GunHeadKill = 4, -- Soldier
	BladeKill = 12, -- Butcher
	Juggernaut = 150, Sandworm = 400, AnyKill = 2, -- Hunter
	NightKill = 8, -- Stalker
	Crate = 15, Bag = 8, -- Scavenger
	PerHealth = 0.5, -- Medic
	Meal = 10, AliveMinute = 3, -- Survivalist
	PerStuds = 1 / 100, -- Scout
}
local WALK_SECONDS = 2 -- How often the ground covered is measured...
local MOST_STEP = 120 -- ...and more than this in that time is not walking (a teleport, a fall).

local function give(player, className, amount)
	if amount > 0 and player:GetAttribute("Class") == className then
		Skills.AddBranchXp(player, Boosts.Apply(player, "BranchXp", amount))
	end
end

local function onKill(player, zombie, how)
	if how.isMelee then
		give(player, "Butcher", XP.BladeKill)
	else
		give(player, "Soldier", XP.GunKill + (how.isHead and XP.GunHeadKill or 0))
	end
	if DayCycle.IsNight() then
		give(player, "Stalker", XP.NightKill)
	end
	local kind = zombie:GetAttribute("Kind")
	if kind == "Juggernaut" or kind == "Sandworm" then
		for _, hunter in ipairs(how.hunters or { player }) do
			give(hunter, "Hunter", XP[kind])
		end
	else
		give(player, "Hunter", XP.AnyKill)
	end
end

-- The Scout's ground, and the Survivalist's minutes, now and then.
local function watch()
	local walked = {} -- [player] = { position, studs }
	local alive = {} -- [player] = seconds
	while true do
		task.wait(WALK_SECONDS)
		for _, player in ipairs(Players:GetPlayers()) do
			local character = player.Character
			local root = character and character:FindFirstChild("HumanoidRootPart")
			local humanoid = character and character:FindFirstChildOfClass("Humanoid")
			if not root or not humanoid or humanoid.Health <= 0 then
				walked[player], alive[player] = nil, nil
				continue
			end
			local flat = Vector3.new(root.Position.X, 0, root.Position.Z)
			local last = walked[player]
			if last then
				local step = (flat - last.position).Magnitude
				last.studs += step <= MOST_STEP and step or 0
				last.position = flat
				local whole = math.floor(last.studs * XP.PerStuds)
				if whole > 0 then
					last.studs -= whole / XP.PerStuds
					give(player, "Scout", whole)
				end
			else
				walked[player] = { position = flat, studs = 0 }
			end
			alive[player] = (alive[player] or 0) + WALK_SECONDS
			if alive[player] >= 60 then
				alive[player] -= 60
				give(player, "Survivalist", XP.AliveMinute)
			end
		end
		for player in pairs(walked) do
			if player.Parent ~= Players then
				walked[player], alive[player] = nil, nil
			end
		end
	end
end

function ClassXp.Start()
	Combat.OnKill(onKill)
	Crates.OnOpened(function(player)
		give(player, "Scavenger", XP.Crate)
	end)
	Drops.OnSearched(function(player)
		give(player, "Scavenger", XP.Bag)
	end)
	ItemUse.OnUsed(function(player, _, use, healed)
		if use.health then
			give(player, "Medic", math.floor(healed * XP.PerHealth + 0.5))
		else
			give(player, "Survivalist", XP.Meal)
		end
	end)
	task.spawn(watch)
end

return ClassXp
