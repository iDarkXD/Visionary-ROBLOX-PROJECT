--[[
	WormActs (ModuleScript, server only)

	What the boss and the other worms do in the same way: waiting while they move, hurting who they reach,
	throwing things, and going from one place to another. All of it yields.

		WormActs.Wait(worm, seconds, step?)     -> false if it was cut short: it is dead, gone or stunned. step(deltaTime)
		WormActs.Do(worm, arena, move, step?)   -> the same: a whole move, hurting whoever its jaws reach meanwhile
		WormActs.Hurt(character, blow, from)    -- blow: see WormKinds
		WormActs.Place(worm, position, facing)  -- Its root, on the ground, facing that way
		WormActs.Face(worm, position, turn, deltaTime) -> whether it already faces there
		WormActs.Throw(worm, arena, what, target) -- what: a name of THROWS. It falls near there, if nothing is in the way.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Motion = require(Shared:WaitForChild("SandwormMotion"))
local Fights = require(script.Parent.Parent.Fights)
local Harm = require(script.Parent.Parent.Harm)
local WormBody = require(script.Parent.WormBody)
local WormWorld = require(script.Parent.WormWorld)

local WormActs = {}

local STEP = 0.05
-- While the whole body goes through the air, its jaws hurt all along the way: from, to (seconds).
local PASSING = { Breach = { 0.1, 2.3 }, Leap = { 0.08, 1.1 } }
local PUSH_UP = 0.55
-- What they throw. The clients have how it looks (see Worms, on the client).
-- pool: what it leaves on the ground hurts too: { seconds, every, damage }.
-- TODO: decision pending (balance).
local THROWS = {
	Acid = {
		speed = 62,
		gravity = 55,
		radius = 6,
		blow = { damage = 18, infect = 0.2 },
		pool = { seconds = 4, every = 0.5, damage = 4 },
	},
	Block = { speed = 80, gravity = 70, radius = 10, blow = { damage = 38, push = 42, bleed = 0.4 } },
}
local FLIGHT = NumberRange.new(0.7, 2.6) -- Seconds.
local MOST_FLIGHT, FLIGHT_STEP = 6, 0.05

local function flat(vector)
	return Vector3.new(vector.X, 0, vector.Z)
end

function WormActs.Wait(worm, seconds, step)
	local ends, last = os.clock() + seconds, os.clock()
	while os.clock() < ends do
		task.wait(STEP)
		if worm.isOver or worm.isStunned then
			return false
		end
		if step then
			local now = os.clock()
			step(now - last)
			last = now
		end
	end
	return not worm.isOver
end

function WormActs.Hurt(character, blow, from)
	local player, root = Players:GetPlayerFromCharacter(character), character:FindFirstChild("HumanoidRootPart")
	local isHurt = Harm.Hurt(character, blow.damage, blow)
	Fights.Join(player)
	if isHurt and player and root and blow.push then
		local away = flat(root.Position - from)
		away = away.Magnitude > 0.1 and away.Unit or Vector3.xAxis
		ReplicatedStorage:WaitForChild("Combat")
			:FireClient(player, "Push", (away + Vector3.yAxis * PUSH_UP) * blow.push)
	end
end

function WormActs.Do(worm, arena, move, step)
	WormBody.Play(worm, move)
	local info, blow = Motion.MovesOf(worm.name)[move], worm.kind.blows[move]
	local hits = info.hits
	local from, to = hits and hits.from, hits and hits.to
	if PASSING[move] then
		from, to = PASSING[move][1], PASSING[move][2]
	end
	local struck = {}
	return WormActs.Wait(worm, info.seconds, function(deltaTime)
		local t = WormBody.Time(worm)
		-- What sprays does not strike (see WormBoss).
		if blow and from and not hits.sweep and t >= from and t <= to + STEP then
			local tip = WormBody.Tip(worm)
			for character, root in pairs(WormWorld.Prey(arena, worm.kind.reach * 2)) do
				if not struck[character] and (root.Position - tip).Magnitude < worm.kind.reach then
					struck[character] = true
					WormActs.Hurt(character, blow, tip)
				end
			end
		end
		if step then
			step(deltaTime, t)
		end
	end)
end

function WormActs.Place(worm, position, facing)
	facing = flat(facing)
	worm.root.CFrame =
		CFrame.lookAlong(position, facing.Magnitude > 0.05 and facing.Unit or flat(worm.root.CFrame.LookVector).Unit)
end

function WormActs.Face(worm, position, turn, deltaTime)
	local toward = flat(position - worm.root.Position)
	if toward.Magnitude < 0.5 then
		return true
	end
	local look = flat(worm.root.CFrame.LookVector).Unit
	local angle = look:Angle(toward.Unit)
	local share = angle < 1e-3 and 1 or math.min(1, turn * deltaTime / angle)
	local side = look:Cross(toward.Unit).Y >= 0 and 1 or -1
	WormActs.Place(worm, worm.root.Position, CFrame.Angles(0, side * angle * share, 0) * look)
	return angle * (1 - share) < math.rad(6)
end

-- Where what is thrown stops, and when: against the world, or in the air if it never does.
local function flightOf(from, velocity, gravity)
	local params = WormWorld.Params()
	local position = from
	for i = 1, MOST_FLIGHT / FLIGHT_STEP do
		local t = i * FLIGHT_STEP
		local nextPosition = from + velocity * t - Vector3.new(0, gravity * t * t / 2, 0)
		local hit = workspace:Raycast(position, nextPosition - position, params)
		if hit then
			local share = (hit.Position - position).Magnitude / math.max((nextPosition - position).Magnitude, 1e-3)
			return hit.Position, t - FLIGHT_STEP * (1 - share), hit.Normal
		end
		position = nextPosition
	end
	return position, MOST_FLIGHT, Vector3.yAxis
end

-- Whoever is that near where it fell, with nothing in between.
local function splash(arena, position, normal, radius, blow)
	for character, root in pairs(WormWorld.Prey(arena, 60)) do
		if
			(root.Position - position).Magnitude < radius + 2 and WormWorld.IsClear(position + normal, root.Position)
		then
			WormActs.Hurt(character, blow, position)
		end
	end
end

function WormActs.Throw(worm, arena, what, target)
	local info = THROWS[what]
	local from = WormBody.Tip(worm)
	local path = target - from
	local seconds = math.clamp(path.Magnitude / info.speed, FLIGHT.Min, FLIGHT.Max)
	local velocity = path / seconds + Vector3.new(0, info.gravity * seconds / 2, 0)
	local landing, lands, normal = flightOf(from, velocity, info.gravity)
	local poolSeconds = info.pool and normal.Y > 0.6 and info.pool.seconds or 0
	ReplicatedStorage:WaitForChild("Worms")
		:FireAllClients("Throw", what, from, velocity, info.gravity, lands, landing, info.radius, poolSeconds)
	task.spawn(function()
		task.wait(lands)
		splash(arena, landing, normal, info.radius, info.blow)
		for _ = 1, poolSeconds / (info.pool and info.pool.every or 1) do
			task.wait(info.pool.every)
			splash(arena, landing, normal, info.radius, { damage = info.pool.damage })
		end
	end)
end

return WormActs
