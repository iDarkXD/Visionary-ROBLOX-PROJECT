local Players = game:GetService("Players")
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local DayCycle = require(Shared.DayCycle)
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
	local encoded = table.concat({ name, start, duration }, "|")
	fronts[region] = { name = name, ends = start + duration, encoded = encoded }
	workspace:SetAttribute("Weather" .. region, encoded)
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
	local candidates, distant = {}, {}
	for _, p in ipairs(Players:GetPlayers()) do
		local root = p.Character and p.Character:FindFirstChild("HumanoidRootPart")
		if root and Weather.Region(Lands.At(root.Position)) == "Temperate" then
			table.insert(distant, root)
			if exposed(root) then table.insert(candidates, root) end
		end
	end
	if #distant == 0 then return end
	local far = #candidates == 0 or random:NextNumber() < 0.35
	if far then candidates = distant end
	local root = candidates[random:NextInteger(1, #candidates)]
	local angle = random:NextNumber(0, 2 * math.pi)
	local distance = far and random:NextNumber(380, 540) or random:NextNumber(6, 95)
	local offset = Vector3.new(math.cos(angle), 0, math.sin(angle)) * distance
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
	workspace:SetAttribute("WeatherStrike", pos)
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
			local moon = DayCycle.IsBloodMoon()
			workspace:SetAttribute("BloodMoon", moon)
			for region, front in pairs(fronts) do
				-- Studio server commands can use a different module cache.
				local state = workspace:GetAttribute("Weather" .. region)
				if state and state ~= front.encoded then
					local fields = string.split(state, "|")
					local start, duration = tonumber(fields[2]), tonumber(fields[3])
					if start and duration and Weather.Events[fields[1]] then
						fronts[region] = { name = fields[1], ends = start + duration, encoded = state }
						if region == "Temperate" then nextBolt = start + 15 end
					end
				elseif moon and (front.name == "RadioactiveRain" or front.name == "Thunderstorm") then
					Service.Set(region, "Clear")
				elseif now >= front.ends then
					local choices = Weather.Regions[region]
					local event = "Clear"
					if front.name == "Clear" then
						if region == "Temperate" then
							if not moon and random:NextNumber() < 0.08 then
								event = "RadioactiveRain"
							else
								event = choices[random:NextInteger(1, moon and 4 or 5)]
							end
						else
							event = choices[1]
						end
					end
					Service.Set(region, event)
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
