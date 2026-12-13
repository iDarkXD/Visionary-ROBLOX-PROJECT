--[[
	Bullets (ModuleScript, client only)

	Bullets that fly: at the `velocity` of the attack, falling with its `drop` (see Ballistics), and
	going through what its `penetration` lets them. Each one is moved every frame, and leaves a
	trail. Those of this player say what they hit (see Weapons); those of the others are only seen.

		Bullets.Fire(options)
			-- options: {
			--   from, direction    where it starts and towards where (a unit vector)
			--   muzzle             where the trail starts: it goes from there to the path
			--   attack             of ItemCatalog: velocity, drop, penetration, reach
			--   ignore             a list of what it goes through without touching (the shooter)
			--   free               bodies that it goes through without losing anything (see Perks)
			--   onBody(hit, spent) it went into a body (hit: a RaycastResult). spent: what it had
			--                      spent of its penetration before
			--   onWall(hit, out)   it went through a wall, and came out there
			--   onEnd(position, hit?, spent)  where it stopped: hit, the wall, if it was one
			-- }
]]

local RunService = game:GetService("RunService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Ballistics = require(Shared:WaitForChild("Ballistics"))

local Bullets = {}

local TRAIL = 14 -- Studs.
local TRAIL_COLOR = Color3.fromRGB(255, 214, 140)
local TO_PATH = 40 -- Studs after which the trail is on the path, and not coming from the muzzle.
local MOST_STOPS = 12 -- Things that a bullet meets in one frame.
local MOST_SECONDS = 6

local flying = {}

-- The character or the zombie of which that is a part, or nil.
local function bodyOf(part)
	local model = part:FindFirstAncestorOfClass("Model")
	return model and model:FindFirstChildOfClass("Humanoid") and model or nil
end

local function newTrail()
	local trail = Instance.new("Part")
	trail.Anchored = true
	trail.CanCollide = false
	trail.CanQuery = false
	trail.CanTouch = false
	trail.CastShadow = false
	trail.Material = Enum.Material.Neon
	trail.Color = TRAIL_COLOR
	trail.Transparency = 0.35
	trail.Size = Vector3.new(0.05, 0.05, 0.05)
	trail.Parent = workspace
	return trail
end

-- Where the trail is drawn: from the muzzle at first, then on the path.
local function seenAt(bullet, position, travelled)
	return position + bullet.offset * math.max(0, 1 - travelled / TO_PATH)
end

local function drawTrail(bullet)
	local head = seenAt(bullet, bullet.position, bullet.travelled)
	local tail = seenAt(bullet, bullet.position - bullet.velocity.Unit * math.min(TRAIL, bullet.travelled),
		math.max(0, bullet.travelled - TRAIL))
	local length = (head - tail).Magnitude
	if length < 0.05 then
		bullet.trail.Transparency = 1
		return
	end
	bullet.trail.Transparency = 0.35
	bullet.trail.Size = Vector3.new(0.05, 0.05, length)
	bullet.trail.CFrame = CFrame.lookAt((head + tail) / 2, head)
end

local function finish(bullet, position, hit)
	bullet.done = true
	bullet.trail:Destroy()
	if bullet.onEnd then
		bullet.onEnd(position, hit, bullet.spent)
	end
end

-- Moves it along what it covers in that time, through what it can.
local function step(bullet, deltaTime)
	local gravity = Vector3.new(0, -Ballistics.GRAVITY * bullet.drop, 0)
	local start = bullet.position
	local finish_ = start + bullet.velocity * deltaTime + gravity * (deltaTime * deltaTime / 2)
	bullet.velocity += gravity * deltaTime
	local from = start
	for _ = 1, MOST_STOPS do
		local path = finish_ - from
		if path.Magnitude < 1e-3 then
			break
		end
		local hit = workspace:Raycast(from, path, bullet.params)
		if not hit then
			break
		end
		local direction = path.Unit
		local body = bodyOf(hit.Instance)
		if body then
			bullet.params:AddToFilter(body)
			if bullet.onBody then
				bullet.onBody(hit, bullet.spent)
			end
			if bullet.free > 0 then
				bullet.free -= 1
			else
				bullet.spent += Ballistics.BODY
			end
			if bullet.spent >= bullet.penetration then
				bullet.position = hit.Position
				finish(bullet, hit.Position, nil)
				return
			end
			from = hit.Position
		elseif not Ballistics.IsSolid(hit.Instance) then
			bullet.params:AddToFilter(hit.Instance) -- Leaves and the like.
			from = hit.Position
		else
			local cost, out = Ballistics.Wall(hit, direction)
			if not out or bullet.spent + cost > bullet.penetration then
				bullet.position = hit.Position
				bullet.travelled += (hit.Position - start).Magnitude
				finish(bullet, hit.Position, hit)
				return
			end
			bullet.spent += cost
			if bullet.onWall then
				bullet.onWall(hit, out)
			end
			if (out - from):Dot(direction) >= path.Magnitude then
				finish_ = out -- It comes out beyond where it would have got to.
				break
			end
			from = out
		end
	end
	bullet.position = finish_
	bullet.travelled += (finish_ - start).Magnitude
	if bullet.travelled >= bullet.reach then
		finish(bullet, finish_, nil)
	end
end

function Bullets.Fire(options)
	local attack = options.attack
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = options.ignore or {}
	params.IgnoreWater = true
	local bullet = {
		position = options.from,
		velocity = options.direction * (attack.velocity or 2000),
		drop = attack.drop or 1,
		penetration = attack.penetration or 0,
		reach = attack.reach or 500,
		free = options.free or 0,
		spent = 0,
		travelled = 0,
		params = params,
		offset = (options.muzzle or options.from) - options.from,
		onBody = options.onBody,
		onWall = options.onWall,
		onEnd = options.onEnd,
		trail = newTrail(),
		firedAt = os.clock(),
	}
	table.insert(flying, bullet)
	return bullet
end

RunService.Heartbeat:Connect(function(deltaTime)
	for i = #flying, 1, -1 do
		local bullet = flying[i]
		if not bullet.done then
			step(bullet, deltaTime)
			if not bullet.done and os.clock() - bullet.firedAt > MOST_SECONDS then
				finish(bullet, bullet.position, nil)
			end
		end
		if bullet.done then
			table.remove(flying, i)
		else
			drawTrail(bullet)
		end
	end
end)

return Bullets
