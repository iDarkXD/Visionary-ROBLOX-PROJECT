--[[
	WormBoss (ModuleScript, server only)

	What the Sandworm does (see Worms). It is blind, and hunts by what it hears:

		1. It goes under the sand towards the last noise. Whoever stays still, or crouches, is not found.
		2. The sand rumbles where it is about to come out; and it comes out there.
		3. It stays out for some attacks, turning to who it hears: it slams its jaws on who is at the right
		   distance, and sprays sand at the others. Then it goes back under.

	Phases, by the health it has left: at 75% it calls spitters too; at 50%, in its fury, it loses some of its
	plates, rests less, leaps over the arena, throws blocks of the pyramid and calls an armored worm.

		WormBoss.Run(worm, arena, callBrood)  -- Yields until it is over. callBrood(name, count, around)
		WormBoss.Hear(worm, position, loud)   -- loud: studs from which it is heard
		WormBoss.Listen(worm, arena)          -- To who moves in the arena.
		WormBoss.OnHurt(worm)                 -- Its health has changed: the phase may too.

	TODO: decision pending. All these numbers are a first proposal for the team to balance.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local WormActs = require(script.Parent.WormActs)
local WormBody = require(script.Parent.WormBody)
local WormWorld = require(script.Parent.WormWorld)

local WormBoss = {}

local PHASES = { 0.75, 0.5 } -- Share of the health at which each next one starts.
local WIDTH = 10 -- Studs of flat sand that it needs to come out, each way.
local STALK_SECONDS = NumberRange.new(3.5, 13) -- The least, and the most, that it goes under the sand.
local FURY_STALK = 2
local FRESH_SECONDS = 7 -- That a noise is remembered.
local ARRIVED = 9 -- Studs.
local NEAR = NumberRange.new(16, 80) -- Where it comes out if it cannot do it right there.
local RUMBLE_SECONDS, FURY_RUMBLE_SECONDS = 1.3, 0.95 -- The warning. Whoever runs can get away.
local ATTACKS = { 3, 4, 5 } -- Each time it is out, in each phase.
local SLAM = NumberRange.new(54, 92) -- From where it lands its jaws. Its bite falls at 72 (see SandwormMotion).
local SPRAY = { reach = 125, cosine = math.cos(math.rad(11)), every = 0.2 }
local BLOCKS = 4 -- Thrown each time.
local BLOCK_SPREAD = 16 -- Studs.
local LEAP_HALF = 58 -- Of the leap: from its middle to where it comes out.
local LEAP_CHANCE, MOST_LEAPS = 0.55, 3
local ROAR_EVERY = 50 -- Seconds.
local NEAR_PATIENCE = 1 -- Times that it stays out with somebody at its foot.
local OUT_AT = 0.7 -- Seconds after it starts to come out, when it is already in the way of the players.

local random = Random.new()

local function flat(vector)
	return Vector3.new(vector.X, 0, vector.Z)
end

local function tell(what, ...)
	ReplicatedStorage:WaitForChild("Worms"):FireAllClients(what, ...)
end

local function isFury(worm)
	return worm.phase >= 3
end

------------------------------------------------------------------------------- What it hears

function WormBoss.Hear(worm, position, loud)
	local strength = loud - (position - worm.root.Position).Magnitude
	local heard, now = worm.heard, os.clock()
	if strength > 0 and (not heard or now - heard.at > 0.5 or strength > heard.strength) then
		worm.heard = { position = position, strength = strength, at = now }
	end
end

function WormBoss.Listen(worm, arena)
	for character, root in pairs(WormWorld.Prey(arena)) do
		WormBoss.Hear(worm, root.Position, WormWorld.Loudness(character, root) * (isFury(worm) and 1.5 or 1))
	end
end

-- Where the last noise came from, if it still remembers it.
local function heardAt(worm)
	return worm.heard and os.clock() - worm.heard.at < FRESH_SECONDS and worm.heard.position or nil
end

------------------------------------------------------------------------------- Under the sand

-- Towards the noise, until it is under it. Without any, around.
local function stalk(worm, arena)
	worm.model:SetAttribute("Stalking", true)
	local least = isFury(worm) and FURY_STALK or STALK_SECONDS.Min
	local began, wander = os.clock(), nil
	local params = WormWorld.Params()
	local isThere = false
	while not isThere and not worm.isOver and os.clock() - began < STALK_SECONDS.Max do
		WormActs.Wait(worm, 0.1, function(deltaTime)
			local goal = heardAt(worm)
			if not goal then
				wander = wander
					or WormWorld.NearestOpen(arena, arena.center, WIDTH, 0, arena.radius)
					or worm.root.Position
				goal = wander
			end
			local offset = flat(goal - worm.root.Position)
			if offset.Magnitude < ARRIVED then
				isThere = os.clock() - began > least and heardAt(worm) ~= nil
				wander = nil
				return
			end
			local position = worm.root.Position + offset.Unit * math.min(worm.kind.speed * deltaTime, offset.Magnitude)
			local ground, _, part = WormWorld.Ground(position, params)
			if ground and WormWorld.IsSand(part) then
				position = ground
			end
			WormActs.Place(worm, position, offset)
		end)
	end
	worm.model:SetAttribute("Stalking", nil)
	return not worm.isOver
end

local function rumble(worm, spot, width)
	local seconds = isFury(worm) and FURY_RUMBLE_SECONDS or RUMBLE_SECONDS
	tell("Rumble", spot, seconds, width)
	return WormActs.Wait(worm, seconds)
end

local function comeOut(worm, arena)
	local around = heardAt(worm) or worm.root.Position
	local spot = WormWorld.OpenGround(around, WIDTH)
		or WormWorld.NearestOpen(arena, around, WIDTH, NEAR.Min, NEAR.Max)
		or WormWorld.NearestOpen(arena, arena.center, WIDTH, 0, arena.radius)
	if not spot then
		return false
	end
	WormActs.Place(worm, spot, around - spot)
	if not rumble(worm, spot, WIDTH) then
		return false
	end
	return WormActs.Do(worm, arena, "Emerge", function(_, t)
		if t > OUT_AT and not worm.isOut then
			worm.isOut = true
			WormBody.SetSolid(worm, true)
		end
	end)
end

local function goUnder(worm, arena)
	worm.isOut, worm.isStunned = false, false
	WormBody.SetSolid(worm, false)
	return WormActs.Do(worm, arena, "Dive")
end

-- Out of the sand and into it again, over where the noise was. Several times.
local function leapAround(worm, arena)
	for _ = 1, random:NextInteger(1, MOST_LEAPS) do
		local goal = heardAt(worm)
		local middle, ahead
		for _ = 1, goal and 8 or 0 do
			local angle = random:NextNumber(0, 2 * math.pi)
			local way = Vector3.new(math.cos(angle), 0, math.sin(angle))
			if
				WormWorld.OpenGround(goal - way * LEAP_HALF, WIDTH)
				and WormWorld.OpenGround(goal + way * LEAP_HALF, WIDTH)
			then
				middle, ahead = WormWorld.Ground(goal), way
				break
			end
		end
		if not middle then
			return true
		end
		WormActs.Place(worm, middle, ahead)
		if not rumble(worm, middle - ahead * LEAP_HALF, WIDTH) or not WormActs.Do(worm, arena, "Breach") then
			return false
		end
		WormActs.Place(worm, middle + ahead * LEAP_HALF, ahead)
	end
	return true
end

------------------------------------------------------------------------------- Out of it

local function spray(worm, arena)
	local nextAt = 0
	return WormActs.Do(worm, arena, "SandSpit", function(_, t)
		if t < 1.18 or t > 2.4 or t < nextAt then
			return
		end
		nextAt = t + SPRAY.every
		local tip, look = WormBody.Tip(worm)
		for character, root in pairs(WormWorld.Prey(arena, 60)) do
			local offset = root.Position - tip
			local side = flat(offset)
			if
				offset.Magnitude < SPRAY.reach
				and side.Magnitude > 1
				and side.Unit:Dot(flat(look).Unit) > SPRAY.cosine
				and WormWorld.IsClear(tip, root.Position)
			then
				WormActs.Hurt(character, worm.kind.blows.SandSpit, tip)
			end
		end
	end)
end

local function throwBlocks(worm, arena, target)
	local thrown = 0
	return WormActs.Do(worm, arena, "SandSpit", function(_, t)
		if thrown < BLOCKS and t > 1.2 + thrown * 0.3 then
			thrown += 1
			local spread = thrown == 1 and Vector3.zero
				or Vector3.new(random:NextNumber(-1, 1), 0, random:NextNumber(-1, 1)) * BLOCK_SPREAD
			WormActs.Throw(worm, arena, "Block", (heardAt(worm) or target) + spread - Vector3.new(0, 2.5, 0))
		end
	end)
end

-- Who has come when it roars: more of them with more players, and other kinds in each phase.
local function roar(worm, arena, callBrood)
	worm.roaredAt = os.clock()
	local hasCalled = false
	return WormActs.Do(worm, arena, "Roar", function(_, t)
		if t > 0.9 and not hasCalled then
			hasCalled = true
			local players = 0
			for _ in pairs(WormWorld.Prey(arena)) do
				players += 1
			end
			local around = heardAt(worm) or worm.root.Position
			callBrood("SandwormHatchling", math.min(3 + players, 8), around)
			if worm.phase >= 2 then
				callBrood("SandwormSpitter", players > 3 and 3 or 2, around)
			end
			if isFury(worm) then
				callBrood("SandwormArmored", players > 3 and 2 or 1, around)
			end
		end
	end)
end

-- One of its sacs has burst: for a moment, it can do nothing.
local function recover(worm, arena)
	worm.isStunned = false
	if WormActs.Do(worm, arena, "Hurt") then
		WormActs.Wait(worm, worm.kind.stun - WormBody.SecondsOf(worm, "Hurt"))
	end
end

local function rest(worm)
	local range = isFury(worm) and worm.kind.furyRest or worm.kind.rest
	if worm.move ~= "Idle" then
		WormBody.Play(worm, "Idle")
	end
	return WormActs.Wait(worm, random:NextNumber(range.Min, range.Max), function(deltaTime)
		local goal = heardAt(worm)
		if goal then
			WormActs.Face(worm, goal, worm.kind.turn, deltaTime)
		end
	end)
end

local function fightOut(worm, arena, callBrood)
	local left, patience = ATTACKS[worm.phase], NEAR_PATIENCE
	while left > 0 and not worm.isOver do
		if worm.isStunned then
			recover(worm, arena)
		elseif worm.phase ~= worm.shownPhase or os.clock() - worm.roaredAt > ROAR_EVERY then
			worm.shownPhase = worm.phase
			roar(worm, arena, callBrood)
		elseif rest(worm) then
			left -= 1
			local goal = heardAt(worm)
			local distance = goal and flat(goal - worm.root.Position).Magnitude or math.huge
			if distance < SLAM.Min * 0.6 and patience > 0 then
				patience -= 1 -- They are at its foot, where it cannot reach them: it waits for them to run.
			elseif distance < SLAM.Min * 0.6 or distance > SPRAY.reach + 15 then
				return -- Still too near, or too far, or nobody is heard: it goes under for them.
			elseif distance > SLAM.Min and distance < SLAM.Max and random:NextNumber() < 0.7 then
				WormActs.Do(worm, arena, "Slam")
			elseif isFury(worm) and random:NextNumber() < 0.6 then
				throwBlocks(worm, arena, goal)
			else
				spray(worm, arena)
			end
		end
	end
end

-------------------------------------------------------------------------------

function WormBoss.OnHurt(worm)
	local share = worm.humanoid.Health / worm.humanoid.MaxHealth
	local phase = 1
	for i, least in ipairs(PHASES) do
		if share <= least then
			phase = i + 1
		end
	end
	if phase > worm.phase then
		worm.phase = phase
		return isFury(worm) -- It has just got furious.
	end
	return false
end

function WormBoss.Run(worm, arena, callBrood)
	worm.phase, worm.shownPhase, worm.roaredAt = 1, 0, -math.huge
	local hasLeapt = false
	while not worm.isOver do
		if not stalk(worm, arena) then
			return
		end
		-- Never twice in a row: they need it out to hurt it well.
		if isFury(worm) and worm.shownPhase == worm.phase and not hasLeapt and random:NextNumber() < LEAP_CHANCE then
			hasLeapt = true
			leapAround(worm, arena)
		elseif comeOut(worm, arena) or worm.isOut then
			hasLeapt = false
			fightOut(worm, arena, callBrood)
			if not worm.isOver then
				goUnder(worm, arena)
			end
		else
			WormActs.Wait(worm, 0.5)
		end
	end
end

return WormBoss
