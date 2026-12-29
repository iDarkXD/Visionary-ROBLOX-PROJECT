--[[
	Damage (ModuleScript, server only)

	How much the attacks of the players hurt, given their skills and traits (see Perks and
	TraitCatalog).

		Damage.Of(player, zombie, attack, how) -> number
			-- attack: the one of ItemCatalog. how: { isHead, isUnaware (the zombie was not after them),
			-- armor (share that it stops there; without it, that of the zombie) }.
		Damage.OnKill(player)  -- They have killed one.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Perks = require(Shared:WaitForChild("Perks"))
local TraitCatalog = require(Shared:WaitForChild("TraitCatalog"))

local Damage = {}

local HEAD = 2 -- Times the normal.
local BEHIND = 0.35 -- Cosine of the angle between where it looks and where it is hit from.
local MOST_STREAK, STREAK_SECONDS = 5, 10 -- Kills in a row, and the time between them.

local streaks = {} -- [player] = { count, at }

local function streakOf(player)
	local streak = streaks[player]
	return streak and os.clock() - streak.at < STREAK_SECONDS and streak.count or 0
end

local function isBehind(root, zombie)
	local away = (zombie.HumanoidRootPart.Position - root.Position) * Vector3.new(1, 0, 1)
	return away.Magnitude > 0.1 and zombie.HumanoidRootPart.CFrame.LookVector:Dot(away.Unit) > BEHIND
end

local function bladeBonus(player, zombie)
	local humanoid, root = player.Character:FindFirstChildOfClass("Humanoid"), player.Character.HumanoidRootPart
	local lost = 1 - math.clamp(humanoid.Health / math.max(humanoid.MaxHealth, 1), 0, 1)
	return TraitCatalog.Share(player, "Strength")
		+ Perks.Share(player, "Sharp Edge")
		+ Perks.Share(player, "Berserker") * lost
		+ (isBehind(root, zombie) and Perks.Share(player, "Backstab") or 0)
end

function Damage.Of(player, zombie, attack, how)
	local bonus = Perks.Share(player, "Apex") * streakOf(player)
	bonus += attack.ammo and Perks.Share(player, "Firepower") or bladeBonus(player, zombie)
	if how.isUnaware then
		bonus += Perks.Share(player, "Ambush")
	end
	if zombie:GetAttribute("Kind") == "Juggernaut" then
		bonus += Perks.Share(player, "Giant Slayer")
	end
	local times
	if how.isHead then
		times = HEAD * (1 + Perks.Share(player, "Executioner"))
	else
		times = 1 - (how.armor or zombie:GetAttribute("Armor") or 0) * (1 - Perks.Share(player, "Weak Spot"))
	end
	return attack.damage * (1 + bonus) * times
end

function Damage.OnKill(player)
	streaks[player] = { count = math.min(MOST_STREAK, streakOf(player) + 1), at = os.clock() }
end

Players.PlayerRemoving:Connect(function(player)
	streaks[player] = nil
end)

return Damage
