local Debris = game:GetService("Debris")
local TweenService = game:GetService("TweenService")
local Players = game:GetService("Players")
local Harm = require(script.Parent.Parent.Harm)
local Fights = require(script.Parent.Parent.Fights)
local World = require(script.Parent.Parent.TestWorld)
local Abilities = {}
local acid = Color3.fromRGB(166, 217, 65)
local warning = Color3.fromRGB(255, 95, 29)

-- Rage is private to this boss. Never change the shared kind or another boss.
function Abilities.Rage(data)
	local kind = data.kind
	if not kind.rage or data.humanoid.Health <= 0 or data.humanoid.Health > data.humanoid.MaxHealth * kind.rage.threshold then return false end
	local nextKind = table.clone(kind)
	for key, value in pairs(kind.rage) do nextKind[key] = value end
	nextKind.rage = nil
	data.kind = nextKind
	data.restUntil = 0
	data.chargeAt = nil
	data.humanoid.Parent:SetAttribute("Enraged", true)
	return true
end

local function effect(name, pos, size, color, lifetime)
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.CanCollide, part.CanTouch, part.CanQuery, part.CastShadow = false, false, false, false
	part.Material = Enum.Material.Neon
	part.Size, part.Position, part.Color = size, pos, color
	part.Parent = workspace
	Debris:AddItem(part, lifetime)
	return part
end

local function area(ctx, pos, radius, damage, cause)
	if World.IsSafePosition(pos) then return end
	local params = ctx.params()
	for character, root in pairs(ctx.prey()) do
		local offset = root.Position - pos
		if offset.Magnitude < radius and not workspace:Raycast(pos, offset, params) then
			local amount = cause == "Blast" and damage * (1 - offset.Magnitude / radius) or damage
			if Harm.Hurt(character, amount, cause) then Fights.Join(Players:GetPlayerFromCharacter(character)) end
		end
	end
end

local function spit(ctx, from, aim)
	local params = ctx.params()
	local floor = workspace:Raycast(aim, -Vector3.yAxis * 8, params)
	if not floor or floor.Material == Enum.Material.Water then return end
	local to = floor.Position + Vector3.yAxis * 0.13
	if World.IsSafePosition(to) or workspace:Raycast(from, to - from, params) then return end
	local duration = (to - from).Magnitude / 50
	local glob = effect("Spit", from, Vector3.one * 0.85, acid, duration + 0.1)
	glob.Shape = Enum.PartType.Ball
	TweenService:Create(glob, TweenInfo.new(duration, Enum.EasingStyle.Linear), {Position = to}):Play()
	task.wait(duration)
	if workspace:Raycast(from, to - from, ctx.params()) then return end
	local pool = effect("CorrosivePool", to, Vector3.new(0.12, 12, 12), acid, 5)
	pool.Shape = Enum.PartType.Cylinder
	pool.CFrame = CFrame.new(to) * CFrame.Angles(0, 0, math.pi / 2)
	pool.Transparency = 0.48
	area(ctx, to, 7, 10, "Acid")
	for _ = 1, 4 do
		task.wait(1)
		area(ctx, to, 7, 4, "Acid")
	end
end

local function scream(ctx, data, character)
	local pos = data.root.Position
	local now = os.clock()
	for _, ally in pairs(ctx.zombies) do
		if ally ~= data and not ally.target and (ally.root.Position - pos).Magnitude < 105 then
			ally.target, ally.seenAt, ally.lastSeen = character, now, now
			ally.noticing, ally.thinkAt = nil, 0
		end
	end
end

local attacks = {
	Spitter = { min = 10, max = 58, delay = 0.75, rest = 6 },
	Screamer = { min = 0, max = 65, delay = 0.8, rest = 16 },
	Exploder = { min = 0, max = 8, delay = 1.6, rest = 3 },
}

function Abilities.Try(ctx, model, data, character, root, distance, now)
	local name = data.kind.variant
	local attack = attacks[name]
	if not attack or distance < attack.min or distance > attack.max or now < (data.ready or 0) then return false end
	data.ready, data.attackAt = now + attack.rest, now
	data.casting = true
	data.humanoid:MoveTo(data.root.Position)
	data.humanoid.WalkSpeed = 0
	model:SetAttribute("Casting", name)
	local aim = root.Position
	local glow = Instance.new("PointLight")
	glow.Color = name == "Exploder" and warning or name == "Spitter" and acid or Color3.fromRGB(188, 160, 255)
	glow.Range, glow.Brightness, glow.Parent = 13, 4, data.root
	Debris:AddItem(glow, attack.delay)
	task.delay(attack.delay, function()
		data.casting = false
		if not ctx.zombies[model] or data.humanoid.Health <= 0 then return end
		model:SetAttribute("Casting", nil)
		local pos = data.root.Position
		if World.IsSafePosition(pos) then return end
		if name == "Exploder" then
			area(ctx, pos, 16, 65, "Blast")
			for _, p in Players:GetPlayers() do
				local r = p.Character and p.Character:FindFirstChild("HumanoidRootPart")
				if r and (r.Position - pos).Magnitude < 300 then ctx.remote:FireClient(p, "Blast", pos, 16) end
			end
			data.humanoid.Health = 0
		elseif name == "Spitter" then
			spit(ctx, pos + Vector3.yAxis * 1.2, aim)
		elseif ctx.prey()[character] then
			scream(ctx, data, character)
		end
	end)
	return true
end

return Abilities
