local Community = require(script.Parent.Community)
-- The shooter and target must both be exposed. Check again on impact, even for shots in flight.
local Players = game:GetService("Players")
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Flight = require(Shared:WaitForChild("ProjectileFlight"))
local Ballistics = require(Shared:WaitForChild("Ballistics"))
local Damage = require(script.Parent.Damage)
local Harm = require(script.Parent.Harm)
local Fights = require(script.Parent.Fights)
local TestWorld = require(script.Parent.TestWorld)
local ShootingRange = require(script.Parent.ShootingRange)

local Frontier=require(script.Parent.Frontier)
local PvP = {}
local listeners = {}
local contributors = setmetatable({}, { __mode = "k" })
local SPAWN_GRACE = 5

function PvP.Spawn(character, humanoid)
	humanoid.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	character:SetAttribute("PvPReadyAt", workspace:GetServerTimeNow() + SPAWN_GRACE)
end

function PvP.OnKill(callback)
	table.insert(listeners, callback)
end

function PvP.Exposed(player, character)
	if not character or player.Parent ~= Players or player.Character ~= character then return false end
	local root = character:FindFirstChild("HumanoidRootPart")
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	return root ~= nil and humanoid ~= nil and humanoid.Health > 0
		and workspace:GetServerTimeNow() >= (character:GetAttribute("PvPReadyAt") or math.huge)
		and not character:FindFirstChildOfClass("ForceField")
		and not TestWorld.IsSafePosition(root.Position) and not ShootingRange.IsIn(player)
end

local function hurt(player, character, target, attack, head, share, remote)
	if PvP.Exposed(player, character) and Frontier.Hit(player,target,(character:GetAttribute("OpsMultiplier") or 1)*attack.damage*share*(head and 1.5 or 1)) then
		remote:FireClient(player,"Hit",head,not target.Parent or target.Humanoid.Health<=0)
		return
	end
	local victim = Players:GetPlayerFromCharacter(target)
	if not victim or Community.Friendly(player,victim) or victim == player or not PvP.Exposed(player, character) or not PvP.Exposed(victim, target) then return end
	local humanoid = target:FindFirstChildOfClass("Humanoid")
	local damage = Damage.Of(player, target, attack, { isHead = head, isPvP = true }) * share
	if not Harm.Hurt(target, damage, "PvP") then return end
	Fights.Join(player)
	Fights.Join(victim)
	local dead = humanoid.Health <= 0
	remote:FireClient(player, "Hit", head, dead)
	local hunters = contributors[target] or {}
	contributors[target] = hunters
	hunters[player] = player:GetAttribute("FightEnds") or 0
	if dead then
		Community.TeamKill(player,victim)
		contributors[target] = nil
		local now = workspace:GetServerTimeNow()
		local assists = {}
		for other, expires in pairs(hunters) do
			if other ~= player and other.Parent == Players and expires > now then
				table.insert(assists, other)
			end
		end
		for _, callback in ipairs(listeners) do callback(player, assists) end
	end
end

local function visible(from, to, ignore)
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = ignore
	params.RespectCanCollide = true
	return not workspace:Raycast(from, to - from, params)
end

function PvP.Blow(player, root, hit, attack, reach, remote)
	local part = hit.part
	if typeof(part) ~= "Instance" or not part:IsA("BasePart") then return end
	local target = part:FindFirstAncestorOfClass("Model")
	if not target or not target:FindFirstChildOfClass("Humanoid") then return end
	local torso = target:FindFirstChild("HumanoidRootPart")
	local from = root.Position + Vector3.yAxis
	if not torso or (torso.Position - root.Position).Magnitude > reach + 2
		or (part.Position - from).Magnitude > reach + 2 or (part.Position - hit.position).Magnitude > 2
		or not visible(from, part.Position, { root.Parent, target }) then return end
	hurt(player, root.Parent, target, attack, part == target:FindFirstChild("Head"), 1, remote)
end

-- Player damage never uses the client-reported bullet hits or blast center.
function PvP.Fire(player, character, from, directions, attack, free, edge, remote)
	if not PvP.Exposed(player, character) or TestWorld.IsSafePosition(from) then return end
	for index, direction in ipairs(directions) do
		local struck = {}
		Flight.Fire({
			from = from, direction = direction, attack = attack, free = free, ignore = { character },
			onBody = function(hit, spent)
				local target = hit.Instance:FindFirstAncestorOfClass("Model")
				if not target or struck[target] then return end
				struck[target] = true
				local head = hit.Instance == target:FindFirstChild("Head")
				hurt(player, character, target, attack, head, Ballistics.Share(spent, attack.penetration or 0), remote)
			end,
			onEnd = function(position)
				if not attack.blast or index ~= 1 or TestWorld.IsSafePosition(position) then return end
				for _, other in ipairs(Players:GetPlayers()) do
					local target = other.Character
					local torso = target and target:FindFirstChild("HumanoidRootPart")
					if not torso or struck[target] then continue end
					local distance = (torso.Position - position).Magnitude
					if distance < attack.blast and visible(position, torso.Position, { character, target }) then
						hurt(player, character, target, attack, false, 1 - (1 - edge) * distance / attack.blast, remote)
					end
				end
			end,
		})
	end
end

return PvP
