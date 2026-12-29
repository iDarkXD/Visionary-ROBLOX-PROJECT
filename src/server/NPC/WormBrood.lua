--[[
	WormBrood (ModuleScript, server only)

	What the worms that the Sandworm calls do, from coming out of the sand until they die (see Worms):

		SandwormHatchling, SandwormArmored   crawl to the nearest player and bite; now and then they go under and
		                                     leap out at them. What is in the way, they go under.
		SandwormSpitter                      stays far away and spits acid, which leaves a pool. It bites who comes
		                                     near, and changes place after a few.

		WormBrood.Run(worm, arena)  -- Yields until it is over.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Motion = require(Shared:WaitForChild("SandwormMotion"))
local WormActs = require(script.Parent.WormActs)
local WormBody = require(script.Parent.WormBody)
local WormWorld = require(script.Parent.WormWorld)

local WormBrood = {}

local TURN = math.rad(260) -- A second.
local BITE_FROM = 1.12 -- Times how far its bite gets: from there it bites.
local LEAP_FROM = NumberRange.new(1.6, 6) -- In lengths of the leap, from its middle to where it falls.
local LEAP_EVERY = 3 -- Seconds between one chance and the next.
local LEAD = 0.35 -- Seconds ahead of where who it goes after is.
local APART = 5 -- Studs between those that crawl.
local LOST_SECONDS = 0.8 -- Between one look around and the next, with nobody there.
local BLOCKED = 2.5 -- Studs ahead that it needs clear.
local UNDER_SECONDS = 0.7 -- Below the sand, going somewhere else.

local random = Random.new()
local crawling = {} -- [worm] = true

local function flat(vector)
	return Vector3.new(vector.X, 0, vector.Z)
end

local function restOf(worm)
	return random:NextNumber(worm.kind.rest.Min, worm.kind.rest.Max)
end

local function nearestPrey(worm, arena)
	local best, bestDistance = nil, math.huge
	for _, root in pairs(WormWorld.Prey(arena, 30)) do
		local distance = flat(root.Position - worm.root.Position).Magnitude
		if distance < bestDistance then
			best, bestDistance = root, distance
		end
	end
	return best, bestDistance
end

-- Under the sand to somewhere at those distances from there, and out again.
local function burrow(worm, arena, around, from, to)
	crawling[worm] = nil
	if not WormActs.Do(worm, arena, "Dive") or not WormActs.Wait(worm, UNDER_SECONDS) then
		return false
	end
	local ground = WormWorld.NearestOpen(arena, around, 3, from, to)
	if ground then
		WormActs.Place(worm, ground, around - ground)
	end
	return WormActs.Do(worm, arena, "Emerge")
end

local function bite(worm, arena)
	return WormActs.Do(worm, arena, "Bite") and WormActs.Wait(worm, restOf(worm))
end

-- Out of the sand behind them, over, and down on them.
local function leap(worm, arena, prey, half)
	if not WormActs.Do(worm, arena, "Dive") then
		return false
	end
	local goal = prey.Position + flat(prey.AssemblyLinearVelocity) * LEAD
	local toward = flat(goal - worm.root.Position)
	toward = toward.Magnitude > 0.1 and toward.Unit or worm.root.CFrame.LookVector
	local middle = WormWorld.Ground(goal - toward * half * 0.55)
	if middle then
		WormActs.Place(worm, middle, toward)
	end
	if not WormActs.Do(worm, arena, "Leap") then
		return false
	end
	local out = WormWorld.OpenGround(worm.root.Position + toward * half, 3)
		or WormWorld.NearestOpen(arena, worm.root.Position, 3, half, half * 3)
	if out then
		WormActs.Place(worm, out, -toward)
	end
	return WormActs.Do(worm, arena, "Emerge")
end

-- One step along the ground. Returns whether it could.
local function crawl(worm, prey, params, deltaTime)
	local position = worm.root.Position
	local push = Vector3.zero
	for other in pairs(crawling) do
		local offset = flat(position - other.root.Position)
		if other ~= worm and offset.Magnitude < APART and offset.Magnitude > 0.01 then
			push += offset.Unit * (1 - offset.Magnitude / APART)
		end
	end
	local toward = flat(prey.Position - position)
	toward = toward.Magnitude > 0.1 and toward.Unit or worm.root.CFrame.LookVector
	local way = (toward + push).Magnitude > 0.1 and (toward + push).Unit or toward
	if workspace:Raycast(position + Vector3.new(0, 2, 0), way * BLOCKED, params) then
		return false
	end
	local ground, normal = WormWorld.Ground(position + way * worm.kind.speed * deltaTime, params)
	if not ground or math.abs(ground.Y - position.Y) > 4 then
		return false
	end
	-- Along the slope.
	local look = worm.root.CFrame.LookVector:Lerp(way, math.min(1, 8 * deltaTime))
	look -= normal * look:Dot(normal)
	worm.root.CFrame = CFrame.lookAlong(ground, look.Unit, normal)
	return true
end

local function runHunter(worm, arena)
	local size = Motion.Bodies[worm.name].size
	local moves = Motion.MovesOf(worm.name)
	local biteReach, half = moves.Bite.hits.at * size, moves.Leap.hits.at * size
	local rate = worm.kind.speed / Motion.CrawlSpeed(worm.name)
	local leapAt = os.clock() + LEAP_EVERY
	while not worm.isOver do
		local prey, distance = nearestPrey(worm, arena)
		if not prey then
			crawling[worm] = nil
			if worm.move ~= "Idle" then
				WormBody.Play(worm, "Idle")
			end
			WormActs.Wait(worm, LOST_SECONDS)
		elseif distance < biteReach * BITE_FROM then
			crawling[worm] = nil
			WormActs.Face(worm, prey.Position, math.huge, 1)
			bite(worm, arena)
		elseif os.clock() > leapAt and distance > half * LEAP_FROM.Min and distance < half * LEAP_FROM.Max then
			leapAt = os.clock() + LEAP_EVERY
			if random:NextNumber() < worm.kind.leaps then
				crawling[worm] = nil
				leap(worm, arena, prey, half)
			end
		else
			if worm.move ~= "Crawl" then
				WormBody.Play(worm, "Crawl", rate)
			end
			crawling[worm] = true
			local params, isBlocked = WormWorld.Params(), false
			WormActs.Wait(worm, 0.2, function(deltaTime)
				isBlocked = isBlocked or not crawl(worm, prey, params, deltaTime)
			end)
			if isBlocked then
				burrow(worm, arena, prey.Position, biteReach, biteReach * 3)
			end
		end
	end
	crawling[worm] = nil
end

local function runSpitter(worm, arena)
	local kind = worm.kind
	local biteReach = Motion.MovesOf(worm.name).Bite.hits.at * Motion.Bodies[worm.name].size
	local spits = random:NextInteger(kind.spits.Min, kind.spits.Max)
	while not worm.isOver do
		local prey, distance = nearestPrey(worm, arena)
		if not prey then
			WormActs.Wait(worm, LOST_SECONDS)
		elseif distance < biteReach * BITE_FROM then
			WormActs.Face(worm, prey.Position, math.huge, 1)
			bite(worm, arena)
			spits = 0
		elseif spits <= 0 or distance > kind.far.Max * 1.5 then
			spits = random:NextInteger(kind.spits.Min, kind.spits.Max)
			burrow(worm, arena, prey.Position, kind.far.Min, kind.far.Max)
		else
			spits -= 1
			local hasThrown = false
			local isDone = WormActs.Do(worm, arena, "Spit", function(deltaTime, t)
				if t < 0.7 then
					WormActs.Face(worm, prey.Position, TURN, deltaTime)
				elseif not hasThrown then
					hasThrown = true
					-- Where they will be, more or less, at their feet.
					local lead = flat(prey.AssemblyLinearVelocity) * random:NextNumber(0.3, 1)
					WormActs.Throw(worm, arena, kind.throws, prey.Position + lead - Vector3.new(0, 2.5, 0))
				end
			end)
			if isDone then
				WormActs.Wait(worm, restOf(worm))
			end
		end
	end
end

function WormBrood.Run(worm, arena)
	WormActs.Do(worm, arena, "Emerge")
	if worm.kind.throws then
		runSpitter(worm, arena)
	else
		runHunter(worm, arena)
	end
end

return WormBrood
