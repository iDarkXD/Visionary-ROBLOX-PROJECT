--[[
	Worms (ModuleScript, server only)

	The Sandworm, the boss of the pyramid, and the worms that it calls. It sleeps under the sand around the
	pyramid until somebody makes a noise there; it goes back to sleep, and heals, when everybody has left. Once it
	is dead, another one takes a while to come.

		Worms.Start()
		Worms.TAG                               -- Of every worm: a model with a Humanoid, only for its health.
		Worms.Has(model)                        -> whether it is one of them, alive
		Worms.IsAt(model, part, position)       -> whether that piece of it was there, for who has just hit it
		Worms.Nearest(model, position)          -> its nearest piece, and how far it is (for explosions)
		Worms.Read(model, part)                 -> whether it is a weak spot, and the share of the damage that it stops
		Worms.Hurt(model, player, part, damage) -- Pulls off its plates and bursts its sacs, too.
		Worms.GetHunters(model)                 -> list of the players who have hurt it
		Worms.Hear(position, isBlast?)          -- A shot, or an explosion, there.

	What each one does is in NPC/WormBoss and NPC/WormBrood; the numbers, in NPC/WormKinds; how its pieces are,
	in NPC/WormBody. The clients move them, and show and play the rest (see Worms, on the client).

	Its arena is a part tagged "SandwormArena" or, without one, the Pyramid of the map (see NPC/WormWorld). To try
	it in Studio in a place with neither, turn on the attribute SandwormTest of Workspace while playing: its arena
	is then around the first player.

	Attributes of the models, for the clients: Body and Kind (a name of WormKinds), Move (see WormBody), Stalking
	(it goes under the sand), Phase; and of its pieces: Zone, Breaks, Broken.
]]

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Drops = require(script.Parent.Drops)
local LootTable = require(script.Parent.LootTable)
local PlayerInventory = require(script.Parent.PlayerInventory)
local WormBody = require(script.Parent.NPC.WormBody)
local WormBoss = require(script.Parent.NPC.WormBoss)
local WormBrood = require(script.Parent.NPC.WormBrood)
local WormWorld = require(script.Parent.NPC.WormWorld)
local Zombies = require(script.Parent.Zombies)

local Worms = {}

Worms.TAG = WormWorld.TAG

local BOSS = "Sandworm"
-- TODO: decision pending (balance).
local THINK_SECONDS = 0.2
local AGAIN_SECONDS = 30 * 60 -- After it dies.
local LEFT_SECONDS, LEFT_MARGIN, SLEEP_SECONDS = 25, 60, 15 -- With nobody in the arena, nor that near it, it goes to sleep: for so long at least.
local SLEEPS_AT = NumberRange.new(150, 300) -- From the middle of the arena, where it is when it wakes up.
local WAKES_WITH = 40 -- How loud somebody has to be (see WormWorld.Loudness): walking is enough.
local SHOT, BLAST = 420, 520 -- How loud they are: studs.
local MOST_BROOD = 14
local BROOD_FROM, BROOD_TO = 22, 60 -- Studs from the players, where they come out.
local FURY_PLATES = 0.3 -- Share of them that it loses at once.
local MOST_BAGS = 8
local TEST_ATTRIBUTE, TEST_RADIUS = "SandwormTest", 260

local worms = {} -- [model] = worm (see WormBody)
local boss
local readyAt = 0
local arena, testArena
local noise -- Where there has been a shot, while it sleeps.
local folder
local random = Random.new()

local function notifyAll(prey, text, isGood)
	for character in pairs(prey) do
		local player = Players:GetPlayerFromCharacter(character)
		if player then
			PlayerInventory.Notify(player, text, isGood)
		end
	end
end

------------------------------------------------------------------------------- Coming and going

local function add(name, position, facing)
	local worm = WormBody.New(name, CFrame.lookAlong(position, facing), folder)
	worms[worm.model] = worm
	return worm
end

local function remove(worm)
	worm.isOver = true
	worms[worm.model] = nil
	worm.model:Destroy()
end

-- It goes away under the sand, alive.
local function leave(worm)
	if worm.isOver then
		return
	end
	worm.isOver = true
	WormBody.SetSolid(worm, false)
	WormBody.Play(worm, "Dive")
	task.delay(WormBody.SecondsOf(worm, "Dive"), remove, worm)
end

local function countBrood(name)
	local count, all = 0, 0
	for _, worm in pairs(worms) do
		if worm ~= boss and not worm.isOver then
			all += 1
			count += worm.name == name and 1 or 0
		end
	end
	return count, all
end

-- So many of that kind, counting those that are still there.
local function callBrood(name, wanted, around)
	local count, all = countBrood(name)
	for i = 1, math.min(wanted - count, MOST_BROOD - all) do
		local ground = WormWorld.NearestOpen(boss.arena, around, 3, BROOD_FROM, BROOD_TO)
		if ground then
			task.delay(i * 0.25, function()
				if boss and not boss.isOver then
					local worm = add(name, ground, (around - ground) * Vector3.new(1, 0, 1) + Vector3.new(0.01, 0, 0))
					WormBrood.Run(worm, boss.arena)
				end
			end)
		end
	end
end

local function wake(prey)
	local ground = WormWorld.NearestOpen(
		arena,
		arena.center,
		10,
		math.min(SLEEPS_AT.Min, arena.radius / 2),
		math.min(SLEEPS_AT.Max, arena.radius)
	)
	if not ground then
		return
	end
	local players = 0
	for _ in pairs(prey) do
		players += 1
	end
	boss = add(BOSS, ground, Vector3.zAxis)
	boss.counted = math.max(1, players)
	local health = boss.kind.health + boss.kind.perPlayer * (boss.counted - 1)
	boss.humanoid.MaxHealth, boss.humanoid.Health = health, health
	boss.taken = {} -- [part] = damage that it has taken: its plates and sacs.
	boss.arena = arena
	boss.seenAt = os.clock()
	notifyAll(prey, "Something moves under the sand. It cannot see you, but it hears you")
	task.spawn(WormBoss.Run, boss, arena, callBrood)
end

-- On the sand: if its head has fallen over the pyramid, at its foot.
local function groundUnder(worm, position)
	local ground, _, part = WormWorld.Ground(position)
	if not ground or not WormWorld.IsSand(part) then
		ground = WormWorld.NearestOpen(worm.arena or arena, worm.root.Position, 3, 4, 20)
	end
	return ground or WormWorld.Ground(worm.root.Position) or worm.root.Position
end

-- A bag for each of those who have hurt the boss; one for everybody, of the others.
local function leaveBags(worm, hunters)
	local head = WormBody.Joint(worm, "Head").Position
	local isBoss = worm.name == BOSS
	for i = 1, isBoss and math.min(#hunters, MOST_BAGS) or 1 do
		local entries, virions = LootTable.RollBag(worm.name, isBoss and { hunters[i] } or hunters)
		if entries then
			local angle = i * 2 * math.pi / MOST_BAGS
			local aside = isBoss and Vector3.new(math.cos(angle), 0, math.sin(angle)) * 16 or Vector3.zero
			Drops.Place(entries, groundUnder(worm, head + aside), { virions = virions, scale = worm.kind.bagScale })
		end
	end
end

local function die(worm)
	worm.isOver = true
	WormBody.SetSolid(worm, false)
	WormBody.Play(worm, "Death")
	local hunters = Worms.GetHunters(worm.model)
	if worm.kind.bounty then
		Zombies.PayBounty(hunters, worm.kind.bounty, worm.name .. " bounty")
	end
	local seconds = WormBody.SecondsOf(worm, "Death")
	worm.model:SetAttribute("GoneAt", workspace:GetServerTimeNow() + seconds + worm.kind.corpse)
	task.delay(seconds, leaveBags, worm, hunters)
	task.delay(seconds + worm.kind.corpse, remove, worm)
	if worm == boss then
		notifyAll(WormWorld.Prey(worm.arena, LEFT_MARGIN), "The Sandworm is dead", true)
		boss, readyAt = nil, os.clock() + AGAIN_SECONDS
		for _, other in pairs(table.clone(worms)) do
			leave(other)
		end
	end
end

-- Everybody has gone: it heals, and those it has called go with it.
local function sleep()
	boss, readyAt = nil, os.clock() + SLEEP_SECONDS
	for _, worm in pairs(table.clone(worms)) do
		leave(worm)
	end
end

------------------------------------------------------------------------------- Being hurt

-- What it has already taken there, and whether that is enough. Shared by its plates and its sacs.
local function wear(worm, part, damage, most)
	worm.taken[part] = (worm.taken[part] or 0) + damage
	return worm.taken[part] >= most and not part:GetAttribute("Broken")
end

local function hurtBoss(worm, part, damage)
	local humanoid, kind = worm.humanoid, worm.kind
	local whole = humanoid.MaxHealth
	if WormBody.Zone(part) == "Weak" then
		if wear(worm, part, damage, whole * kind.sac.share) then
			WormBody.Break(part)
			humanoid:TakeDamage(whole * kind.sac.burst)
			-- Not again and again, or it would never get to do anything.
			local now = os.clock()
			if worm.isOut and now > (worm.stunAgainAt or 0) then
				worm.isStunned = true
				worm.stunAgainAt = now + kind.stun + kind.stunEvery
			end
		end
	elseif part:GetAttribute("Breaks") and wear(worm, part, damage, whole * kind.plate) then
		WormBody.Break(part)
	end
	if WormBoss.OnHurt(worm) then
		for other in pairs(worm.pieces) do
			if
				other:GetAttribute("Breaks")
				and not other:GetAttribute("Broken")
				and random:NextNumber() < FURY_PLATES
			then
				WormBody.Break(other)
			end
		end
	end
	worm.model:SetAttribute("Phase", worm.phase)
end

-- With each one who joins the fight, it can take more.
local function countHunter(worm, player)
	worm.hunters[player] = true
	local count = #Worms.GetHunters(worm.model)
	if worm == boss and count > worm.counted then
		local humanoid = worm.humanoid
		local share = humanoid.Health / humanoid.MaxHealth
		worm.counted = count
		humanoid.MaxHealth += worm.kind.perPlayer
		humanoid.Health = humanoid.MaxHealth * share
	end
end

function Worms.Hurt(model, player, part, damage)
	local worm = worms[model]
	if not worm or worm.isOver then
		return
	end
	countHunter(worm, player)
	worm.humanoid:TakeDamage(damage)
	if worm == boss then
		hurtBoss(worm, part, damage)
	end
	if worm.humanoid.Health <= 0 then
		die(worm)
	end
end

function Worms.Has(model)
	local worm = worms[model]
	return worm ~= nil and not worm.isOver
end

function Worms.IsAt(model, part, position)
	return WormBody.IsAt(worms[model], part, position)
end

function Worms.Nearest(model, position)
	return WormBody.Nearest(worms[model], position)
end

function Worms.Read(model, part)
	local zone = WormBody.Zone(part)
	return zone == "Weak" or zone == "Mouth", worms[model].kind.armor[zone] or 0
end

function Worms.GetHunters(model)
	local hunters = {}
	for player in pairs(worms[model] and worms[model].hunters or {}) do
		if player.Parent then
			table.insert(hunters, player)
		end
	end
	return hunters
end

function Worms.Hear(position, isBlast)
	if boss then
		WormBoss.Hear(boss, position, isBlast and BLAST or SHOT)
	else
		noise = position
	end
end

-------------------------------------------------------------------------------

local function think()
	local now = os.clock()
	if boss then
		WormBoss.Listen(boss, boss.arena)
		if next(WormWorld.Prey(boss.arena, LEFT_MARGIN)) then
			boss.seenAt = now
		elseif now - boss.seenAt > LEFT_SECONDS then
			sleep()
		end
		return
	end
	arena = testArena or arena or WormWorld.FindArena()
	if not arena or now < readyAt then
		noise = nil
		return
	end
	local prey = WormWorld.Prey(arena)
	local isAwake = noise ~= nil and WormWorld.IsInside(arena, noise)
	for character, root in pairs(prey) do
		isAwake = isAwake or WormWorld.Loudness(character, root) >= WAKES_WITH
	end
	noise = nil
	if isAwake and next(prey) then
		wake(prey)
	end
end

-- To try it in Studio: around the first player, and at once.
local function watchTest()
	workspace:GetAttributeChangedSignal(TEST_ATTRIBUTE):Connect(function()
		local player = Players:GetPlayers()[1]
		local root = player and player.Character and player.Character:FindFirstChild("HumanoidRootPart")
		testArena = workspace:GetAttribute(TEST_ATTRIBUTE) and root and { center = root.Position, radius = TEST_RADIUS }
			or nil
		if boss then
			sleep()
		end
		readyAt = 0
	end)
end

function Worms.Start()
	folder = Instance.new("Folder")
	folder.Name = "Worms"
	folder.Parent = workspace
	if RunService:IsStudio() then
		watchTest()
	end
	task.spawn(function()
		while true do
			task.wait(THINK_SECONDS)
			think()
		end
	end)
end

return Worms
