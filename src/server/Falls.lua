--[[
	Falls (ModuleScript, server only)

	Hard landings hurt, and the hardest break a leg (see Survival.Break and SurvivalCatalog: the
	Fracture is set with a Splint). Each player's body is watched as it moves: from the highest
	point before it started falling, down to where it stopped, is how far it fell.
	Into water, nothing happens.

		Falls.Start()

	TODO: decision pending. Every number here is a first proposal for the team to balance.
]]

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Survival = require(script.Parent.Survival)

local Falls = {}

local FALLING = 30 -- Studs a second down: from this, they are falling.
local STOPPED = 10 -- ...and down to this, they have landed.
local SAFE_HEIGHT = 16 -- Studs: a fall from up to this height does not hurt.
local DAMAGE_PER_STUD = 4 -- Over SAFE_HEIGHT.
local BREAK_FROM, BREAK_SURE = 24, 36 -- Studs: a leg may break from the first; from the second, it does.
local WATER_CHECK = 6

local falling = {} -- [player] = height they started falling from, while they fall
local lastHeight = {} -- [player] = where they were, before they started falling
local random = Random.new()

local function intoWater(root)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { root.Parent }
	params.IgnoreWater = false
	local hit = workspace:Raycast(root.Position, Vector3.yAxis * -WATER_CHECK, params)
	return hit ~= nil and hit.Material == Enum.Material.Water
end

local function land(player, humanoid, root, from)
	local height = from - root.Position.Y
	if height <= SAFE_HEIGHT or intoWater(root) then
		return
	end
	humanoid:TakeDamage((height - SAFE_HEIGHT) * DAMAGE_PER_STUD)
	local chance = math.clamp((height - BREAK_FROM) / (BREAK_SURE - BREAK_FROM), 0, 1)
	if humanoid.Health > 0 and chance > 0 and random:NextNumber() < chance then
		Survival.Break(player)
	end
end

local function watch()
	for _, player in ipairs(Players:GetPlayers()) do
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local root = character and character:FindFirstChild("HumanoidRootPart")
		if not humanoid or not root or humanoid.Health <= 0 then
			falling[player], lastHeight[player] = nil, nil
			continue
		end
		local down = -root.AssemblyLinearVelocity.Y
		local y = root.Position.Y
		if down > FALLING then
			-- The highest they were since: a jump goes up first, and a fall then starts from there.
			falling[player] = math.max(falling[player] or lastHeight[player] or y, y)
		elseif falling[player] and down < STOPPED then
			local from = falling[player]
			falling[player] = nil
			land(player, humanoid, root, from)
		end
		if not falling[player] then
			-- Up in a jump, its top; on the ground, where they stand.
			lastHeight[player] = (down < 0 and lastHeight[player]) and math.max(lastHeight[player], y) or y
		end
	end
end

function Falls.Start()
	RunService.Heartbeat:Connect(watch)
	Players.PlayerRemoving:Connect(function(player)
		falling[player], lastHeight[player] = nil, nil
	end)
end

return Falls
