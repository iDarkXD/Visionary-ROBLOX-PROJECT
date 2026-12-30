-- The perimeter is a PvE objective. Nothing changes the safe volumes or Town geometry.
local Players = game:GetService("Players")
local Inventory = require(script.Parent.PlayerInventory)
local World = require(script.Parent.TestWorld)
local Siege = {}
local random = Random.new()
local gates = { "MainGate", "EastGate", "NorthGate", "WestGate" }
local waves = { 5, 8, 11 }
local pool = { "Zombie", "Zombie", "Runner", "HalfTurned", "Spitter", "Exploder", "Screamer" }
local RESPITE, WARNING, REST, LIMIT = 1800, 45, 25, 180
local ctx, center, active, nextAt
local horizontal = Vector3.new(1, 0, 1)

local function nearby(player)
	local c = player.Character
	local root = c and c:FindFirstChild("HumanoidRootPart")
	local h = c and c:FindFirstChildOfClass("Humanoid")
	return root and h and h.Health > 0 and (root.Position - center).Magnitude < 630
end

local function defenders()
	local n = 0
	for _, player in Players:GetPlayers() do
		if nearby(player) then n += 1 end
	end
	return n
end

function Siege.Size(wave, players)
	return math.min(16, waves[wave] + math.max(0, players - 1) * 2)
end

local function goal(index)
	local gate = workspace.Town:FindFirstChild(gates[index])
	if not gate or not gate:IsA("Model") then return end
	local dir = ((gate:GetBoundingBox().Position - center) * horizontal).Unit
	local hit = workspace:Raycast(center + dir * 304 + Vector3.yAxis * 24, -Vector3.yAxis * 140, ctx.params())
	if hit and hit.Material ~= Enum.Material.Water and not World.IsSafePosition(hit.Position + Vector3.yAxis * 3) then
		return hit.Position, dir
	end
end

local function publish(s, text)
	for _, p in Players:GetPlayers() do
		local show = s and nearby(p)
		p:SetAttribute("SiegeGoal", show and s.goal or nil)
		p:SetAttribute("SiegeText", show and text or nil)
	end
end

local function finish(s, won, reason)
	active = nil
	nextAt = os.clock() + RESPITE
	ctx.reserve(0)
	publish(nil)
	workspace:SetAttribute("TownSiege", nil)
	if won then require(script.Parent.Community).Defended(s.credit) end
	for model in pairs(s.live) do
		if model.Parent then model:Destroy() end
	end
	for _, p in Players:GetPlayers() do
		local helped = s.credit[p] or 0
		if helped > 0 then
			local total = math.min(240, helped * 6 + (won and 60 or 0))
			if Inventory.AddMoney(p, "Virions", total, "Town defense") then
				Inventory.Notify(p, reason .. "  +" .. total .. " Virions", true)
			end
		elseif nearby(p) then
			Inventory.Notify(p, reason, won)
		end
	end
end

local function prepare(s, now, wave)
	s.wave = wave
	s.gate = (s.first + wave - 2) % #gates + 1
	s.goal, s.direction = goal(s.gate)
	if not s.goal then finish(s, false, "Town siege cancelled") return end
	s.phase = "Prepare"
	s.untilTime = now + (wave == 1 and WARNING or REST)
	s.left = s.counts and s.counts[wave] or Siege.Size(wave, defenders())
	s.sent, s.misses, s.reroutes = 0, 0, 0
	ctx.reserve(s.left)
	for _, p in Players:GetPlayers() do
		if nearby(p) then Inventory.Notify(p, "Defend Town at " .. gates[s.gate]:gsub("Gate", " Gate")) end
	end
end

-- Only the server can start an event. Automatic starts defer while the town is empty.
function Siege.Begin(total)
	if not center or active or defenders() == 0 or workspace:GetAttribute("BloodMoon") then return false end
	local s = { first = random:NextInteger(1, #gates), live = {}, credit = {}, integrity = 100 }
	if total then
		local n=math.floor(total/3)
		s.counts={n,n,total-2*n}
	end
	active = s
	prepare(s, os.clock(), 1)
	return active ~= nil
end

local function send(s)
	local side = s.direction:Cross(Vector3.yAxis)
	local kind = pool[random:NextInteger(1, s.wave == 1 and 4 or #pool)]
	for _ = 1, 8 do
		local point = s.goal + s.direction * random:NextNumber(90, 165) + side * random:NextNumber(-75, 75)
		local model = ctx.spawn(point, kind, s.goal, function(hunters)
			if active ~= s then return end
			for _, player in ipairs(hunters) do
				if player.Parent == Players and nearby(player) then
					s.credit[player] = (s.credit[player] or 0) + 1
				end
			end
		end)
		if model then
			s.live[model] = true
			s.sent += 1
			s.misses = 0
			s.left -= 1
			ctx.reserve(s.left)
			return true
		end
	end
end

local function step(now)
	local s = active
	if not s then
		if now >= nextAt and not Siege.Begin() then nextAt = now + 30 end
		return
	end
	if defenders() == 0 then
		s.empty = s.empty or now
		if now - s.empty >= 30 then finish(s, false, "Town abandoned") return end
	else
		s.empty = nil
	end
	if s.phase == "Prepare" and now >= s.untilTime then
		s.phase, s.untilTime = "Defend", now + LIMIT
	end
	local remaining = 0
	if s.phase == "Defend" then
		-- Deploy in small batches before early casualties can seal every approach.
		-- Never fill a blocked lane with replacements or keep a cleared wave waiting.
		for _ = 1, math.min(s.left, 4) do
			if not send(s) then
				s.misses += 1
				if s.misses >= 5 and s.sent == 0 then
					if s.reroutes >= #gates - 1 then
						finish(s, false, "Horde dispersed before reaching Town")
						return
					end
					s.reroutes += 1
					s.gate = s.gate % #gates + 1
					s.first = s.first % #gates + 1
					s.goal, s.direction = goal(s.gate)
					if not s.goal then finish(s, false, "Town siege interrupted") return end
					s.phase, s.untilTime, s.misses = "Prepare", now + REST, 0
				elseif s.misses >= 5 then
					s.left = 0
					ctx.reserve(0)
				end
				break
			end
		end
		for model in pairs(s.live) do
			local h = model:FindFirstChildOfClass("Humanoid")
			local root = model:FindFirstChild("HumanoidRootPart")
			if not model.Parent or not h or h.Health <= 0 or not root then
				s.live[model] = nil
			else
				remaining += 1
				if (root.Position - s.goal).Magnitude < 11
					and not workspace:Raycast(root.Position, s.goal + Vector3.yAxis * 3 - root.Position, ctx.params()) then
					s.integrity = math.max(0, s.integrity - (model:GetAttribute("Kind") == "Juggernaut" and 5 or 1))
				end
			end
		end
		if s.integrity <= 0 then finish(s, false, "Town perimeter lost") return end
		if s.left == 0 and remaining == 0 then
			if s.wave == #waves then finish(s, true, "Town defended!") return end
			prepare(s, now, s.wave + 1)
			if not active then return end
		elseif now >= s.untilTime then
			finish(s, false, "Town defense timed out")
			return
		end
	end
	workspace:SetAttribute("TownSiege", s.phase)
	local time = math.ceil(s.untilTime - now)
	local gate = gates[s.gate]:gsub("Gate", " Gate")
	local action = s.phase == "Prepare" and ("IN %ds"):format(time) or ("%d LEFT   %ds"):format(remaining + s.left, time)
	publish(s, ("TOWN   %d/3   %s   /   %s   /   %d%%"):format(s.wave, gate:upper(), action, s.integrity))
end

function Siege.Start(adapter)
	if ctx then return end
	local town = workspace:FindFirstChild("Town")
	local rules = town and town:FindFirstChild("Rules")
	local zone = rules and rules:FindFirstChild("SafeZone")
	if not zone then return end
	center, ctx, nextAt = zone.Position, adapter, os.clock() + 480
	task.spawn(function()
		while true do
			task.wait(1)
			local ok, err = pcall(step, os.clock())
			if not ok then
				warn("TownSiege: " .. tostring(err))
				if active then finish(active, false, "Town siege interrupted") end
			end
		end
	end)
end

return Siege
