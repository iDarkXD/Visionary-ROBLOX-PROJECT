local Players = game:GetService("Players")
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Weather = require(Shared:WaitForChild("Weather"))
local Lands = require(Shared:WaitForChild("Lands"))
local TestWorld = require(script.Parent.TestWorld)
local Inventory = require(script.Parent.PlayerInventory)
local Service = {}
local random = Random.new()
local fronts = {}
local running = false
local nextBolt = 0
local radius = 12

-- Server-only. Explicit duration and age are useful for Studio previews.
function Service.Set(region, name, duration, age)
	local options = Weather.Regions[region]
	assert(options and (name == "Clear" or table.find(options, name)), "Invalid regional weather")
	local def = Weather.Events[name]
	duration = duration or random:NextInteger(def.min, def.max)
	local start = workspace:GetServerTimeNow() - (age or 0)
	fronts[region] = { name = name, ends = start + duration }
	workspace:SetAttribute("Weather" .. region, table.concat({name, start, duration}, "|"))
	if region == "Temperate" then nextBolt = start + 15 end
end

local function exposed(root)
	if TestWorld.IsSafePosition(root.Position) then return false end
	local kind, strength = Weather.At(Lands.At(root.Position))
	if kind ~= "Thunderstorm" or strength < 0.5 then return false end
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = { root.Parent }
	params.RespectCanCollide = true
	params.IgnoreWater = true
	return not workspace:Raycast(root.Position, Vector3.yAxis * 300, params)
end

local function bolt(front)
	local candidates = {}
	for _, p in ipairs(Players:GetPlayers()) do
		local root = p.Character and p.Character:FindFirstChild("HumanoidRootPart")
		if root and exposed(root) then table.insert(candidates, root) end
	end
	if #candidates == 0 then return end
	local root = candidates[random:NextInteger(1, #candidates)]
	local angle = random:NextNumber(0, 2 * math.pi)
	local offset = Vector3.new(math.cos(angle), 0, math.sin(angle)) * random:NextNumber(6, 95)
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = { root.Parent }
	params.RespectCanCollide = true
	local hit = workspace:Raycast(root.Position + offset + Vector3.yAxis * 300, -Vector3.yAxis * 420, params)
	if not hit or TestWorld.IsSafePosition(hit.Position) or Weather.Region(Lands.At(hit.Position)) ~= "Temperate" then return end
	local pos = hit.Position
	for _, p in ipairs(Players:GetPlayers()) do
		local r = p.Character and p.Character:FindFirstChild("HumanoidRootPart")
		if r and (r.Position - pos).Magnitude < radius * 2 and exposed(r) then
			Inventory.Notify(p, "Lightning incoming! Move away from the sparks")
		end
	end
	workspace:SetAttribute("WeatherStrike", Vector3.new(pos.X, pos.Y, pos.Z))
	workspace:SetAttribute("WeatherStrikeTime", workspace:GetServerTimeNow() + 2.5)
	task.delay(2.5, function()
		if fronts.Temperate ~= front then return end
		for _, p in ipairs(Players:GetPlayers()) do
			local r = p.Character and p.Character:FindFirstChild("HumanoidRootPart")
			local h = r and r.Parent:FindFirstChildOfClass("Humanoid")
			if h and h.Health > 0 and exposed(r) then
				local distance = (r.Position - pos).Magnitude
				if distance < radius then h:TakeDamage(35 * (1 - distance / radius)) end
			end
		end
	end)
end

function Service.Start()
	if running then return end
	running = true
	for region in pairs(Weather.Regions) do Service.Set(region, "Clear", random:NextInteger(35, 95)) end
	task.spawn(function()
		while true do
			local now = workspace:GetServerTimeNow()
			for region, front in pairs(fronts) do
				if now >= front.ends then
					local choices = Weather.Regions[region]
					Service.Set(region, front.name == "Clear" and choices[random:NextInteger(1, #choices)] or "Clear")
				elseif front.name == "Thunderstorm" and now >= nextBolt then
					nextBolt = now + random:NextNumber(10, 21)
					bolt(front)
				end
			end
			task.wait(1)
		end
	end)
end

return Service
