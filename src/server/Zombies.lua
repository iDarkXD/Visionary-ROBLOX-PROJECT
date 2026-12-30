local Regions = require(script.Parent.Regions)
--[[
	Zombies (ModuleScript, server only)

	They come out as players move out of the safe zone: every so many studs walked, some may come
	out far ahead of them, where nobody sees (one now and then for who stays still); more of them
	and faster at night. They wander until they notice somebody (see Perception) and go after
	them. They never enter the safe zone. Those that have seen nobody for a while go away, if nobody
	is looking. Far from everybody they think less often. Dead, some leave a bag (see LootTable).
	Every night a Juggernaut comes out too, and it knows where to go.

		Zombies.Start()
		Zombies.Alert(zombie, player)  -- They hurt it: it goes after them.
		Zombies.GetHunters(zombie)     -> list of the players who have hurt it
		Zombies.IsAfter(zombie, player) -> whether it is going after them
		Zombies.Shove(zombie, velocity) -- Along the ground, for a moment. The Juggernaut is too heavy.
		Zombies.Reveal(player)         -- They have attacked: those that cannot be noticed are, for a while.
		Zombies.Lure(position, seconds) -- Smoke, noise: those that wander near go there, and a horde
		                               -- comes out around it while somebody is near (see Airdrops).

	Each one is a model tagged "Zombie". The clients move its body (see BodyAnimator), make it
	growl (see ZombieSounds) and show the Juggernaut (see Juggernauts). Its attributes:
		Kind      a name of ZombieKinds
		Armor     share of the damage that its body does not take
		Attacks   how many times it has struck
		WindUp    from starting to strike to hitting, in seconds (see ZombieKinds)
		Chasing   it is going after somebody
		Charges   how many times it has got ready to charge
		GoneAt    dead, when its body disappears, in server time (workspace:GetServerTimeNow())

	TODO: decision pending. All these numbers are a first proposal for the team to balance.
]]

local CollectionService = game:GetService("CollectionService")
local Debris = game:GetService("Debris")
local Abilities = require(script.Parent.NPC.Abilities)
local Siege = require(script.Parent.TownSiege)
local Population = require(script.Parent.NPC.Population)
local Navigation = require(script.Parent.NPC.Navigation)
local Perception = require(script.Parent.NPC.Perception)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Assets = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("AssetRegistry"))
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Currencies = require(Shared:WaitForChild("Currencies"))
local DayCycle = require(Shared:WaitForChild("DayCycle"))
local Perks = require(Shared:WaitForChild("Perks"))
local Avatar = require(script.Parent.Avatar)
local Drops = require(script.Parent.Drops)
local Fights = require(script.Parent.Fights)
local MutationService = require(script.Parent.MutationService)
local Harm = require(script.Parent.Harm)
local Hitboxes = require(script.Parent.Hitboxes)
local LootTable = require(script.Parent.LootTable)
local Boosts = require(script.Parent.Boosts)
local PlayerInventory = require(script.Parent.PlayerInventory)
local Ragdoll = require(script.Parent.Ragdoll)
local TestWorld = require(script.Parent.TestWorld)
local WornModels = require(script.Parent.WornModels)
local ZombieKinds = require(script.Parent.ZombieKinds)

local Zombies = {}

local TAG = "Zombie"
local CROWD_DISTANCE, CROWD_PUSH = 4, 3 -- They keep this far from one another, if they can.

local REVEALED_SECONDS = 10
local SHOVE_SECONDS = 0.2

local NEAR_PLAYER, MAX_TOTAL = 150, 64 -- How many within that distance of each player.
local SPAWN_SECONDS = 2
local SPAWN_DISTANCE = NumberRange.new(90, 140)
local SPAWN_ATTEMPTS = 6
local AHEAD_SPREAD = math.rad(75) -- Each way from where they go.
local TELEPORT = 200 -- Studs in one go: they did not walk them.
local UNSEEN_SECONDS = 45 -- With nobody seen for this long, it goes away when nobody looks.
local IDLE_THINK_SECONDS = 0.6 -- How often those far from everybody think.
local IDLE_MARGIN = 25 -- Studs beyond their sight that count as far.
local JUGGERNAUT_CHANCE = 0.06 -- Of coming out, each time that zombies do, at night.
local JUGGERNAUT_DISTANCE = NumberRange.new(70, 110)
local JUGGERNAUT_NEWS = "Juggernaut sighted at Airfield"
local CORPSE_SECONDS = 8
local LURE_REACH = 220 -- Studs: wandering zombies this near a lure go to it.
local LURE_SPOT = 10 -- ...to somewhere this near it.
local LURE_HORDE, LURE_NIGHT_HORDE = 5, 8 -- How many come out around it, in all.
local LURE_SPAWN_EVERY = 6 -- Seconds between them.
local LURE_SPAWN_DISTANCE = NumberRange.new(60, 110) -- From the lure.
local LURE_PLAYER_NEAR = 260 -- They come out only while a player is this near it.
-- Where its arms are when it falls, if it was going after somebody: up to the front, as the
-- clients show them (see poseZombieArm in BodyAnimator). If not, they hang as at rest.
local REACHING = {
	{ "RightShoulder", CFrame.Angles(math.rad(78), 0, 0) },
	{ "RightElbow", CFrame.Angles(math.rad(14), 0, 0) },
	{ "LeftShoulder", CFrame.Angles(math.rad(62), 0, 0) },
	{ "LeftElbow", CFrame.Angles(math.rad(34), 0, 0) },
}
local FALL_SECONDS = 0.7 -- What the body takes to fall: its bag appears after that...
local DROP_DISTANCE = 30 -- ...on the ground, if it is not farther down than this.

local THINK_SECONDS = 0.15

local WANDER_RADIUS = 24
local WANDER_SECONDS = NumberRange.new(4, 10)
local EYES = Perception.EYES
local ZONE_MARGIN = 6 -- Studs.
local IN_VIEW_DISTANCE, IN_VIEW = 160, 0.2 -- Of a player, and the cosine of the angle from where they face.

local random = Random.new()
-- [model] = { humanoid, root, kind (of ZombieKinds), target (a character), hunters ({ [player] =
-- true }), seenAt, attackAt, wanderAt, path, chargeAt and chargeEnds (while it charges), restUntil }
local zombies = {}
local count, reserved = 0, 0
local juggernaut -- The one there is, or nil.
local wasNight, isJuggernautOver = false, false -- Over for tonight.
local revealed = {} -- [player] = until when. See Zombies.Reveal.
local walks = {} -- [player] = { last (position), travel (studs since the last chance), heading, stillAt }
local lures = {} -- { { position, endsAt, left (to come out), nextAt } }
local combatRemote
local folder

local function flat(vector)
	return Vector3.new(vector.X, 0, vector.Z)
end

------------------------------------------------------------------------------- The world

local function livingRoot(character)
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	return humanoid and humanoid.Health > 0 and character:FindFirstChild("HumanoidRootPart") or nil
end

-- What can be attacked: { [character] = root }.
local function findPrey()
	local prey = {}
	for _, player in ipairs(Players:GetPlayers()) do
		local root = livingRoot(player.Character)
		if root and not player.Character:GetAttribute("OpsInvisible") and not TestWorld.IsSafePosition(root.Position) then
			prey[player.Character] = root
		end
	end
	return prey
end

-- Ignores bodies: only the world.
local function worldParams()
	local bodies = { folder }
	for _, player in ipairs(Players:GetPlayers()) do
		table.insert(bodies, player.Character)
	end
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = bodies
	params.RespectCanCollide = true
	return params
end

local context = { zombies = zombies, prey = findPrey, params = worldParams }

local function isNearSafeZone(position)
	for _, offset in ipairs({ Vector3.zero, Vector3.xAxis, -Vector3.xAxis, Vector3.zAxis, -Vector3.zAxis }) do
		if TestWorld.IsSafePosition(position + offset * ZONE_MARGIN) then
			return true
		end
	end
	return false
end

-- Whether some player could see it appear there.
local function isInView(position, params)
	for _, player in ipairs(Players:GetPlayers()) do
		local root = livingRoot(player.Character)
		local offset = root and position - root.Position
		if offset and offset.Magnitude < IN_VIEW_DISTANCE and offset.Unit:Dot(root.CFrame.LookVector) > IN_VIEW
			and not workspace:Raycast(root.Position + EYES, offset - EYES, params) then
			return true
		end
	end
	return false
end

-- A spot around there where one can stand, out of everybody's sight, or nil. `heading`: the way
-- they go, if they do, for it to be ahead.
local function findGround(around, distances, heading)
	local angle = heading and math.atan2(heading.Z, heading.X) + random:NextNumber(-AHEAD_SPREAD, AHEAD_SPREAD)
		or random:NextNumber(0, 2 * math.pi)
	local distance = random:NextNumber(distances.Min, distances.Max)
	local above = around + Vector3.new(math.cos(angle) * distance, 30, math.sin(angle) * distance)
	local params = worldParams()
	local hit = workspace:Raycast(above, Vector3.new(0, -80, 0), params)
	if not hit or hit.Normal.Y < 0.7 or hit.Material == Enum.Material.Water or isNearSafeZone(hit.Position + EYES) then
		return nil
	elseif workspace:Raycast(hit.Position + Vector3.new(0, 0.5, 0), Vector3.new(0, 6, 0), params) then
		return nil -- No room for the head.
	elseif Population.Blocked(hit.Position, os.clock()) or isInView(hit.Position + EYES, params) then
		return nil
	end
	for _, player in Players:GetPlayers() do
		local root = livingRoot(player.Character)
		if root and (root.Position - hit.Position).Magnitude < 55 then return nil end
	end
	for _, data in pairs(zombies) do
		if (data.root.Position - hit.Position).Magnitude < 8 then return nil end
	end
	if hit.Position.Y > around.Y + 12 then
		return nil
	end
	return hit.Position
end

------------------------------------------------------------------------------- Coming and going

local function newBody(kindName)
	local kind = ZombieKinds[kindName]
	local body = Avatar.NewBody()
	body.Name = kindName
	body:SetAttribute("Kind", kindName)
	body:SetAttribute("Armor", kind.armor)
	body:SetAttribute("WindUp", kind.windUp)
	local skin = kind.skins[random:NextInteger(1, #kind.skins)]
	for _, part in ipairs(body:GetDescendants()) do
		if part:IsA("BasePart") then
			part.Color = skin
		elseif part:IsA("Decal") then
			part:Destroy() -- The smile.
		end
	end
	local humanoid = body:FindFirstChildOfClass("Humanoid")
	humanoid.MaxHealth, humanoid.Health = kind.health, kind.health
	humanoid.WalkSpeed = kind.walk
	humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	humanoid.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	for _, state in ipairs({ "Climbing", "FallingDown", "Ragdoll", "Seated", "PlatformStanding" }) do
		humanoid:SetStateEnabled(Enum.HumanoidStateType[state], false)
	end
	local outfit = kind.variant and Assets.Get("WornModels", kind.variant)
	local clothes = WornModels.Wear(outfit and kind.variant or kind.clothes)
	clothes.Name = "Worn"
	WornModels.Attach(clothes, body)
	clothes.Parent = body
	body:ScaleTo(kind.scale)
	Hitboxes.Add(body)
	return body, humanoid
end

local function forget(model)
	if zombies[model] then
		zombies[model] = nil
		count -= 1
	end
	if model == juggernaut then
		juggernaut = nil
	end
end

local function leaveBag(model, kindName, hunters)
	local entries, virions = LootTable.RollBag(ZombieKinds[kindName].variant and "Zombie" or kindName, hunters)
	if entries then
		task.wait(FALL_SECONDS)
		local torso = model:FindFirstChild("UpperTorso")
		if torso and torso:IsDescendantOf(workspace) then
			local ground = workspace:Raycast(torso.Position, Vector3.new(0, -DROP_DISTANCE, 0), worldParams())
			if ground then
				Drops.Place(entries, ground.Position, { virions = virions, scale = ZombieKinds[kindName].bagScale })
			end
		end
	end
end

local function payBounty(hunters, usual, what)
	for _, player in ipairs(hunters) do
		local bounty = Boosts.Apply(player, "Virions", math.round(usual * (1 + Perks.Share(player, "Bounty"))))
		if PlayerInventory.AddMoney(player, "Virions", bounty, what) then
			PlayerInventory.Notify(player, "+" .. Currencies.Name(bounty, "Virions"), true)
		end
	end
end

local function spawnAt(ground, kindName)
	local kind = ZombieKinds[kindName]
	local model, humanoid = newBody(kindName)
	model:SetAttribute("OpsOrigin",ground)
	local root = model:FindFirstChild("HumanoidRootPart")
	local turn = CFrame.Angles(0, random:NextNumber(0, 2 * math.pi), 0)
	model:PivotTo(CFrame.new(ground + Vector3.new(0, 3.2 * kind.scale, 0)) * turn * root.CFrame:ToObjectSpace(model:GetPivot()))
	local data = { humanoid = humanoid, root = root, kind = kind, hunters = {}, seenAt = 0, attackAt = 0, wanderAt = 0, restUntil = 0,
		lastSeen = os.clock(), thinkAt = 0 }
	zombies[model] = data
	count += 1
	CollectionService:AddTag(model, TAG)
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	model.Parent = folder
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") and part:CanSetNetworkOwnership() then
			part:SetNetworkOwner(nil)
			break
		end
	end
	Ragdoll.Watch(model, function()
		return model:GetAttribute("Chasing") and not kind.slams and REACHING or nil
	end)
	humanoid.Died:Once(function()
		Population.Killed(ground, root.Position, os.clock())
		local hunters = Zombies.GetHunters(model)
		if data.onDefended then data.onDefended(hunters) end
		Hitboxes.Remove(model)
		forget(model)
		Debris:AddItem(model, CORPSE_SECONDS)
		model:SetAttribute("GoneAt", workspace:GetServerTimeNow() + CORPSE_SECONDS)
		if kind.bounty then
			payBounty(hunters, kind.bounty, kindName .. " bounty")
		end
		leaveBag(model, kindName, hunters)
	end)
	model.Destroying:Once(function()
		forget(model)
	end)
	return model, data
end

local function createJuggernaut(ground, character)
	local model, data = spawnAt(ground, "Juggernaut")
	juggernaut = model
	data.home = ground
	data.target, data.seenAt = character, os.clock()
	data.humanoid.Died:Once(function()
		isJuggernautOver = true
	end)
	for _, player in ipairs(Players:GetPlayers()) do
		PlayerInventory.Notify(player, JUGGERNAUT_NEWS)
	end
	return model
end

function Zombies.SpawnForOps(ground, kind, character)
	if not ZombieKinds[kind] then return end
	if count >= MAX_TOTAL - reserved then return nil, "Population limit reached." end
	if isNearSafeZone(ground + EYES) then return nil, "Too close to safe zone." end
	if kind == "Juggernaut" then
		if juggernaut then return nil, "Juggernaut already active." end
		if not Regions.In("Airfield", character:GetPivot().Position) or not Regions.In("Airfield", ground) then
			return nil, "Move inside Airfield."
		end
		return createJuggernaut(ground, character)
	end
	return (spawnAt(ground, kind))
end

-- At night, one, near somebody. Once it is dead, no more until the next night.
local function summonJuggernaut()
	local isNight = DayCycle.IsNight()
	if isNight ~= wasNight then
		wasNight, isJuggernautOver = isNight, false
	end
	if count >= MAX_TOTAL - reserved or not isNight or juggernaut or isJuggernautOver or random:NextNumber() > JUGGERNAUT_CHANCE then
		return
	end
	for character, root in pairs(findPrey()) do
		local ground = Regions.In("Airfield",root.Position) and findGround(root.Position, JUGGERNAUT_DISTANCE)
		if ground and Regions.In("Airfield",ground) then
			createJuggernaut(ground, character)
			return
		end
	end
end

-- Whether it is time for one to come out near that player: by what they have walked.
local function isDue(player, root, now, profile)
	local walk = walks[player]
	if not walk then
		walks[player] = { last = root.Position, travel = 0, stillAt = now }
		return false, nil
	end
	local moved = flat(root.Position - walk.last)
	walk.last = root.Position
	if moved.Magnitude < TELEPORT then
		walk.travel += moved.Magnitude
	end
	if moved.Magnitude > 1 then
		walk.heading = moved.Unit
	end
	if walk.travel >= profile.travel then
		walk.travel, walk.stillAt = math.min(walk.travel - profile.travel, profile.travel), now
		return random:NextNumber() < (DayCycle.IsNight() and math.min(1, profile.chance + 0.3) or profile.chance), walk.heading
	elseif now - walk.stillAt > profile.idle then
		walk.stillAt = now
		return true, nil
	end
	return false, nil
end

local function populate()
	local budget = 6
	local now = os.clock()
	local prey, order = findPrey(), {}
	for character in pairs(prey) do table.insert(order, character) end
	-- Rotate priority so a full city does not starve distant players of spawn checks.
	for i = #order, 1, -1 do
		local index = random:NextInteger(1, i)
		local character = order[index]
		order[index] = order[i]
		local preyRoot = prey[character]
		local profile = Population.At(preyRoot.Position)
		local wanted = DayCycle.IsNight() and profile.night or profile.day
		local due, heading = isDue(Players:GetPlayerFromCharacter(character), preyRoot, now, profile)
		if Population.Blocked(preyRoot.Position, now) then continue end
		local near = 0
		for _, data in pairs(zombies) do
			if (data.root.Position - preyRoot.Position).Magnitude < NEAR_PLAYER then
				near += 1
			end
		end
		if due or near < profile.initial then
			local need = due and wanted or profile.initial
			local pack = math.min(profile.pack or 1, need - near, MAX_TOTAL - reserved - count, budget)
			for _ = 1, pack do
				for _ = 1, SPAWN_ATTEMPTS do
					local ground = findGround(preyRoot.Position, SPAWN_DISTANCE, heading)
					if ground then
						spawnAt(ground, Population.Kind(ground, random))
						budget -= 1
						break
					end
				end
			end
		end
		if budget == 0 then break end
	end
end

-- The nearest lure within reach of there, or nil.
local function lureNear(position, now)
	local best, bestDistance = nil, LURE_REACH
	for _, lure in ipairs(lures) do
		local distance = (lure.position - position).Magnitude
		if now < lure.endsAt and distance < bestDistance then
			best, bestDistance = lure, distance
		end
	end
	return best
end

-- The horde of each lure, one at a time, while somebody is near it.
local function feedLures()
	local now = os.clock()
	for index = #lures, 1, -1 do
		local lure = lures[index]
		if now >= lure.endsAt then
			table.remove(lures, index)
		elseif lure.left > 0 and now >= lure.nextAt and count < MAX_TOTAL - reserved then
			local isNear = false
			for _, root in pairs(findPrey()) do
				isNear = isNear or (root.Position - lure.position).Magnitude < LURE_PLAYER_NEAR
			end
			if isNear then
				lure.nextAt = now + LURE_SPAWN_EVERY
				for _ = 1, SPAWN_ATTEMPTS do
					local ground = findGround(lure.position, LURE_SPAWN_DISTANCE)
					if ground then
						local _, data = spawnAt(ground, "Zombie")
						data.wanderAt = 0 -- Straight to the smoke.
						lure.left -= 1
						break
					end
				end
			end
		end
	end
end

function Zombies.Lure(position, seconds)
	table.insert(lures, {
		position = position,
		endsAt = os.clock() + seconds,
		left = DayCycle.IsNight() and LURE_NIGHT_HORDE or LURE_HORDE,
		nextAt = 0,
	})
end

local function removeFarAway()
	local now, params = os.clock(), nil
	for model, data in pairs(table.clone(zombies)) do
		if data.siegeGoal then continue end
		local isNear = false
		for _, player in ipairs(Players:GetPlayers()) do
			local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
			isNear = isNear or root ~= nil and (root.Position - data.root.Position).Magnitude < data.kind.forget
		end
		if not isNear or not data.root:IsDescendantOf(workspace) then
			model:Destroy()
		elseif model ~= juggernaut and not data.target and now - data.lastSeen > UNSEEN_SECONDS
			and not lureNear(data.root.Position, now) then -- Those at a lure wait there.
			params = params or worldParams()
			if not isInView(data.root.Position + EYES, params) then
				model:Destroy() -- Nobody for a while, and nobody looking: it goes.
			end
		end
	end
end

------------------------------------------------------------------------------- Thinking

local function countUp(model, attribute)
	model:SetAttribute(attribute, (model:GetAttribute(attribute) or 0) + 1)
end

local function hit(data, character, root)
	local kind = data.kind
	local body = character:FindFirstChildOfClass("Humanoid")
	local before = body and body.Health or 0
	local isHurt = Harm.Hurt(character, kind.damage, kind)
	local player = Players:GetPlayerFromCharacter(character)
	Fights.Join(player)
	if isHurt and player and body and body.Health < before and kind.bite then MutationService.Bite(player, kind) end
	if isHurt and player and kind.push then
		local away = flat(root.Position - data.root.Position)
		if away.Magnitude > 0.1 then
			combatRemote:FireClient(player, "Push", (away.Unit + Vector3.yAxis * 0.5) * kind.push)
		end
	end
end

local function strike(model, data, character)
	local kind = data.kind
	data.attackAt = os.clock()
	countUp(model, "Attacks")
	task.wait(kind.windUp)
	if data.humanoid.Health <= 0 then
		return
	end
	for other, root in pairs(findPrey()) do
		if (other == character or kind.slams) and (root.Position - data.root.Position).Magnitude < kind.reach
			and Perception.canSee(data, root, worldParams()) then
			hit(data, other, root)
		end
	end
end

-- Where the other zombies push it.
local function pushOf(data)
	local push = Vector3.zero
	for _, other in pairs(zombies) do
		local offset = flat(data.root.Position - other.root.Position)
		local distance = offset.Magnitude
		if other ~= data and distance < CROWD_DISTANCE and distance > 0.01 then
			push += offset / distance * (1 - distance / CROWD_DISTANCE)
		end
	end
	return push * CROWD_PUSH
end

-- Goes on with its charges: first it stops for a moment, and then it runs. Returns its speed
-- meanwhile, or nil.
local function charge(model, data, distance, sees, now)
	local info = data.kind.charge
	if not info then
		return nil
	elseif not data.chargeAt then
		if not sees or now < data.restUntil or distance < info.from or distance > info.to then
			return nil
		end
		data.chargeAt = now + info.windUp
		data.chargeEnds = data.chargeAt + info.seconds
		countUp(model, "Charges")
	end
	if now > data.chargeEnds then
		data.chargeAt, data.restUntil = nil, now + info.rest
		return nil
	end
	return now < data.chargeAt and 0 or info.speed
end

local function chase(model, data, character, root, params, now)
	local humanoid, kind = data.humanoid, data.kind
	local position = data.root.Position
	local distance = (root.Position - position).Magnitude
	local toward = flat(root.Position - position)
	local sees = Perception.canSee(data, root, params)
	if sees and Abilities.Try(context, model, data, character, root, distance, now) then return end
	local attacks = sees and distance < kind.range and kind.variant ~= "Exploder"
	humanoid.WalkSpeed = charge(model, data, distance, sees, now) or DayCycle.IsNight() and kind.nightChase * (workspace:GetAttribute("BloodMoon") and 1.18 or 1) or kind.chase
	if kind.variant == "HalfTurned" and now >= (data.lurchAt or 0) then
		data.lurchAt = now + random:NextNumber(0.65, 1.45)
		data.pace, data.side = random:NextNumber(0.55, 1.55), random:NextNumber(-4, 4)
	end
	if data.pace then humanoid.WalkSpeed *= data.pace end
	humanoid.AutoRotate = not attacks
	if attacks and toward.Magnitude > 0.1 then
		data.root.CFrame = data.root.CFrame:Lerp(CFrame.lookAlong(position, toward), 0.5)
	end
	if sees then
		data.path = nil
		-- A little ahead of them, or it would always arrive where they were.
		local goal = root.Position + flat(root.AssemblyLinearVelocity) * 0.2 + pushOf(data)
		if toward.Magnitude > 0.1 then
			goal -= toward.Unit * kind.stop
			if data.side and distance > 7 then goal += toward.Unit:Cross(Vector3.yAxis) * data.side end
		end
		humanoid:MoveTo(goal)
	else
		Navigation.followPath(data, root.Position, now)
	end
	if attacks and now - data.attackAt > kind.cooldown then
		data.chargeEnds = 0 -- It got there.
		task.spawn(strike, model, data, character)
	end

	-- It jumps when something stops it.
	if distance > kind.range and humanoid.WalkSpeed > 0 and data.lastPosition and (position - data.lastPosition).Magnitude < 0.3 then
		data.stuck = (data.stuck or 0) + 1
		if data.stuck > 4 then
			humanoid.Jump = true
			data.stuck = 0
		end
	else
		data.stuck = 0
	end
	data.lastPosition = position
end

local function wander(data, now)
	data.humanoid.WalkSpeed = data.kind.walk
	data.humanoid.AutoRotate = true
	if now < data.wanderAt then
		return
	end
	data.wanderAt = now + random:NextNumber(WANDER_SECONDS.Min, WANDER_SECONDS.Max)
	local goal = data.root.Position + random:NextUnitVector() * Vector3.new(WANDER_RADIUS, 0, WANDER_RADIUS)
	local lure = lureNear(data.root.Position, now)
	if lure then
		-- Towards the smoke, a stretch at a time (MoveTo gives up after a few seconds).
		local spot = lure.position + random:NextUnitVector() * Vector3.new(LURE_SPOT, 0, LURE_SPOT)
		local toward = flat(spot - data.root.Position)
		goal = toward.Magnitude > WANDER_RADIUS * 2 and data.root.Position + toward.Unit * WANDER_RADIUS * 2 or spot
		data.wanderAt = now + WANDER_SECONDS.Min
	end
	if not isNearSafeZone(goal) then
		data.humanoid:MoveTo(goal)
	end
end

-- Out of the safe zone by the nearest side: away from where it is safe.
local function leaveSafeZone(data)
	local position = data.root.Position
	for _, distance in ipairs({ 10, 20, 40, 70 }) do
		for i = 1, 8 do
			local angle = i / 8 * 2 * math.pi
			local goal = position + Vector3.new(math.cos(angle), 0, math.sin(angle)) * distance
			if not isNearSafeZone(goal) then
				data.humanoid:MoveTo(goal)
				return
			end
		end
	end
end

-- It stops to look at who it is noticing (see Perception).
local function look(data)
	local toward = flat(data.noticing.root.Position - data.root.Position)
	data.humanoid:MoveTo(data.root.Position)
	data.humanoid.AutoRotate = false
	if toward.Magnitude > 0.1 then
		data.root.CFrame = data.root.CFrame:Lerp(CFrame.lookAlong(data.root.Position, toward), 0.25)
	end
	data.wanderAt = os.clock() + 2 -- And then it goes on wandering, if it does not go after them.
end

-- Whether nobody is near enough for it to notice: then it only wanders, and thinks less often.
local function isIdle(data, prey)
	if data.target or data.noticing then
		return false
	end
	local far = math.max(data.kind.sight, data.kind.nightSight) + IDLE_MARGIN
	for _, root in pairs(prey) do
		if (root.Position - data.root.Position).Magnitude < far then
			return false
		end
	end
	return true
end

local function think(model, data, prey, params, now)
	if data.home and not Regions.In("Airfield",data.root.Position) then
		model:PivotTo(CFrame.new(data.home + Vector3.yAxis*5))
		data.target=nil
		data.humanoid:MoveTo(data.home)
		return
	end
	if data.kind.rage then Abilities.Rage(data) end
	if data.casting or now < data.thinkAt then
		return
	end
	if TestWorld.IsSafePosition(data.root.Position) then
		data.target = nil
		leaveSafeZone(data)
		return
	end
	if not data.siegeGoal and isIdle(data, prey) then
		data.thinkAt = now + IDLE_THINK_SECONDS
		data.perceivedAt = nil
		wander(data, now)
		return
	end
	local character, root = Perception.chooseTarget(data, prey, params, now, revealed)
	if data.home and root and not Regions.In("Airfield",root.Position) then character,root=nil,nil end
	if data.siegeGoal and (not character or (root.Position - data.siegeGoal).Magnitude > 180) then
		data.target, data.noticing = nil, nil
		data.humanoid.AutoRotate = true
		data.humanoid.WalkSpeed = data.kind.walk + 3
		local delta = data.siegeGoal - data.root.Position
		model:SetAttribute("Chasing", true)
		if delta.Magnitude <= 9 then
			data.humanoid:MoveTo(data.root.Position)
			if now - data.attackAt > data.kind.cooldown then
				data.attackAt = now
				countUp(model, "Attacks")
			end
		elseif not workspace:Raycast(data.root.Position, delta + Vector3.yAxis * 3, params) then
			data.humanoid:MoveTo(data.siegeGoal + pushOf(data))
		else
			Navigation.followPath(data, data.siegeGoal, now)
		end
		return
	end
	if character then
		data.lastSeen = now
		chase(model, data, character, root, params, now)
	elseif data.noticing then
		data.lastSeen = now
		look(data)
	else
		if data.target then
			data.path, data.wanderAt = nil, 0 -- It has just lost them.
		end
		wander(data, now)
	end
	data.target = character
	local targetName=character and character.Name
	if model:GetAttribute("OpsTarget")~=targetName then model:SetAttribute("OpsTarget",targetName) end
	if model:GetAttribute("Chasing") ~= (character ~= nil) then
		model:SetAttribute("Chasing", character ~= nil)
	end
end

-------------------------------------------------------------------------------

function Zombies.Alert(zombie, player)
	local data = zombies[zombie]
	if not data then
		return
	end
	data.hunters[player] = true
	data.noticing, data.lastSeen = nil, os.clock()
	if not data.target then
		data.target, data.seenAt = player.Character, os.clock()
	end
end

function Zombies.IsAfter(zombie, player)
	local data = zombies[zombie]
	return data ~= nil and data.target ~= nil and data.target == player.Character
end

function Zombies.Shove(zombie, velocity)
	local data = zombies[zombie]
	if not data or data.kind.slams then
		return
	end
	local over = os.clock() + SHOVE_SECONDS
	task.spawn(function()
		-- Its legs would stop it at once.
		while os.clock() < over and data.humanoid.Health > 0 and data.root:IsDescendantOf(workspace) do
			data.root.AssemblyLinearVelocity = flat(velocity) + Vector3.yAxis * data.root.AssemblyLinearVelocity.Y
			RunService.Heartbeat:Wait()
		end
	end)
end

function Zombies.Reveal(player)
	revealed[player] = os.clock() + REVEALED_SECONDS
end

function Zombies.GetHunters(zombie)
	local hunters = {}
	for player in pairs(zombies[zombie] and zombies[zombie].hunters or {}) do
		table.insert(hunters, player)
	end
	return hunters
end

local function siegeSpawn(point, kind, goal, onDefended)
	if count >= MAX_TOTAL then return end
	if kind == "Juggernaut" then return end
	local ground = findGround(point, NumberRange.new(0, 4))
	if not ground then return end
	local model, data = spawnAt(ground, kind)
	data.siegeGoal, data.onDefended = goal, onDefended
	model:SetAttribute("TownAttacker", true)
	return model
end

function Zombies.Start()
	Population.Index(workspace:FindFirstChild("Map"))
	combatRemote = ReplicatedStorage:WaitForChild("Combat")
	context.remote = combatRemote
	folder = Instance.new("Folder")
	folder.Name = "Zombies"
	folder.Parent = workspace
	Siege.Start({ spawn = siegeSpawn, params = worldParams, reserve = function(n) reserved = n end })
	Players.PlayerRemoving:Connect(function(player)
		revealed[player] = nil
		walks[player] = nil
	end)

	task.spawn(function()
		while true do
			task.wait(SPAWN_SECONDS)
			removeFarAway()
			populate()
			feedLures()
			summonJuggernaut()
		end
	end)
	task.spawn(function()
		while true do
			task.wait(THINK_SECONDS)
			if next(zombies) then
				local prey, params, now = findPrey(), worldParams(), os.clock()
				for model, data in pairs(zombies) do
					if data.humanoid.Health > 0 and data.root:IsDescendantOf(workspace) then
						think(model, data, prey, params, now)
					end
				end
			end
		end
	end)
end

return Zombies
