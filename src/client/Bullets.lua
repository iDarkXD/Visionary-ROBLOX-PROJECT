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

local Flight = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("ProjectileFlight"))
local Bullets = {}

local TRAIL = 14 -- Studs.
local TRAIL_COLOR = Color3.fromRGB(255, 214, 140)
local TO_PATH = 40 -- Studs after which the trail is on the path, and not coming from the muzzle.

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

function Bullets.Fire(options)
	local visual = table.clone(options)
	visual.trail = newTrail()
	visual.draw = drawTrail
	return Flight.Fire(visual)
end

return Bullets
