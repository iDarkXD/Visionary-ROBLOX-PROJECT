-- Identical trajectories on both peers. Only the client supplies trail callbacks.
local RunService = game:GetService("RunService")
local Ballistics = require(script.Parent:WaitForChild("Ballistics"))
local Flight = {}

local MOST_STOPS = 12 -- Things that a bullet meets in one frame.
local MOST_SECONDS = 6

local flying = {}

-- The character or the zombie of which that is a part, or nil.
local function bodyOf(part)
	local model = part:FindFirstAncestorOfClass("Model")
	return model and model:FindFirstChildOfClass("Humanoid") and model or nil
end

local function finish(bullet, position, hit)
	bullet.done = true
	if bullet.trail then bullet.trail:Destroy() end
	if bullet.onEnd then
		bullet.onEnd(position, hit, bullet.spent)
	end
end

-- Moves it along what it covers in that time, through what it can.
local function step(bullet, deltaTime)
	local gravity = Vector3.new(0, -Ballistics.GRAVITY * bullet.drop, 0)
	local start = bullet.position
	local travel = bullet.velocity * deltaTime + gravity * (deltaTime * deltaTime / 2)
	local remaining = bullet.reach - bullet.travelled
	local finish_ = start + (travel.Magnitude > remaining and travel.Unit * remaining or travel)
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
	if bullet.travelled >= bullet.reach - 0.001 then
		finish(bullet, finish_, nil)
	end
end

function Flight.Fire(options)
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
		trail = options.trail,
		draw = options.draw,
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
		elseif bullet.draw then
			bullet.draw(bullet)
		end
	end
end)

return Flight
