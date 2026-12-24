-- Run in Studio Play on the server. No changes to player records.
local server = game.ServerScriptService.Server
local PvP = require(server.PvP)
local flight = require(game.ReplicatedStorage.Shared.ProjectileFlight)
local zone = assert(game.CollectionService:GetTagged("SafeZone")[1])
local folder = Instance.new("Folder")
folder.Name = "PvPTest"
folder.Parent = workspace
local function part(name, parent, position)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.Position, p.Size = name, true, position, Vector3.new(2, 6, 6)
	p.Parent = parent
	return p
end
local function test()
	local pos = Vector3.new(0, 8000, 0)
	local char = Instance.new("Model")
	char.Parent = folder
	local root = part("HumanoidRootPart", char, pos)
	local h = Instance.new("Humanoid")
	h.RequiresNeck = false
	h.Parent = char
	local player = { Character = char, Parent = game.Players }
	PvP.Spawn(char, h)
	assert(h.HealthDisplayType == Enum.HumanoidHealthDisplayType.AlwaysOff, "health")
	assert(not PvP.Exposed(player, char), "grace")
	char:SetAttribute("PvPReadyAt", 0)
	assert(PvP.Exposed(player, char), "open")
	root.Position = zone.Position
	assert(not PvP.Exposed(player, char), "safe")
	root.Position = pos
	local ff = Instance.new("ForceField", char)
	assert(not PvP.Exposed(player, char), "force field")
	ff:Destroy()
	assert(not PvP.Exposed(player, folder), "old life")
	local function fire(penetration, reach, count)
		local hits, stopped = 0, false
		flight.Fire({
			from = pos - Vector3.xAxis * 20, direction = Vector3.xAxis,
			attack = { penetration = penetration, reach = reach, velocity = 300, drop = 0 },
			onBody = function(hit) if hit.Instance == root then hits += 1 end end,
			onEnd = function() stopped = true end,
		})
		for _ = 1, 90 do
			if stopped then break end
			game:GetService("RunService").Heartbeat:Wait()
		end
		assert(stopped and hits == count, "projectile " .. tostring(hits) .. " expected " .. count)
	end
	fire(0, 40, 1)
	fire(0, 10, 0)
	local wall = part("TestWall", folder, pos - Vector3.xAxis * 10)
	wall.Material = Enum.Material.Wood
	fire(0, 40, 0)
	fire(5, 40, 1)
end
local ok, problem = pcall(test)
folder:Destroy()
assert(ok, tostring(problem))
return "PvP eligibility and projectile tests passed"
