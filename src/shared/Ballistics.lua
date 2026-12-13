--[[
	Ballistics (ModuleScript, shared)

	What bullets go through, for the client that flies them (see Bullets) and for the server that
	checks what they hit (see Combat). The `penetration` of an attack (see WeaponCatalog) is spent
	on what the bullet goes through, in studs of wood: each stud of a wall takes what its material
	does (DENSITY), and each body BODY. When it has not enough for the next thing, it stops there.
	What it has spent makes it hurt less (Share).

		Ballistics.GRAVITY                       -- studs per second squared, times the `drop` of the attack
		Ballistics.BODY                          -- what going through a body takes
		Ballistics.Wall(hit, direction) -> what going through it takes, and where it comes out; or
			math.huge if it cannot be gone through (the ground, or thicker than MOST_THICKNESS)
		Ballistics.IsSolid(part) -> whether a bullet stops or slows there (leaves and the like do not)
		Ballistics.WallsBetween(from, to, ignore, near) -> what the walls from one point to the other
			take. ignore: what does not count (the bodies). near: walls that close to `to` do not
			count either, because where things are is a little different for each one.
		Ballistics.Share(spent, penetration) -> share of the damage that is left

	TODO: decision pending. Every number here is a first proposal for the team to balance.
]]

local Ballistics = {}

Ballistics.GRAVITY = 40
Ballistics.BODY = 1.5
local MOST_THICKNESS = 6 -- Studs: anything thicker stops any bullet.
local MOST_LOST = 0.5 -- Of the damage, after going through almost all that it could; less, the less it spent.
local MOST_WALLS = 8
local STEP = 0.05 -- Studs past where it comes out, to go on from there.

-- What each stud of each material takes; DEFAULT_DENSITY those that are not here.
local M = Enum.Material
local DENSITY = {
	[M.Wood] = 1, [M.WoodPlanks] = 1, [M.Cardboard] = 0.4, [M.Fabric] = 0.3, [M.Glass] = 0.3,
	[M.Ice] = 0.8, [M.Plastic] = 1.5, [M.SmoothPlastic] = 1.5, [M.Neon] = 1.5, [M.ForceField] = 0.2,
	[M.Brick] = 2.5, [M.Concrete] = 3, [M.Cobblestone] = 3, [M.Pavement] = 3, [M.Asphalt] = 3,
	[M.Slate] = 3.5, [M.Granite] = 3.5, [M.Marble] = 3.5, [M.Basalt] = 3.5, [M.Rock] = 3.5,
	[M.Metal] = 5, [M.DiamondPlate] = 5, [M.CorrodedMetal] = 4.5, [M.Foil] = 1,
}
local DEFAULT_DENSITY = 2

function Ballistics.IsSolid(part)
	return part:IsA("Terrain") or part.CanCollide
end

function Ballistics.Wall(hit, direction)
	local part = hit.Instance
	if part:IsA("Terrain") then
		return math.huge, nil
	end
	-- From beyond it, back to where it went in: where it comes out.
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { part }
	local beyond = hit.Position + direction * MOST_THICKNESS
	local back = workspace:Raycast(beyond, hit.Position - beyond, params)
	if not back then
		return math.huge, nil -- Thicker than that: the ray starts inside it.
	end
	local thickness = (back.Position - hit.Position).Magnitude
	return thickness * (DENSITY[hit.Material] or DEFAULT_DENSITY), back.Position + direction * STEP
end

function Ballistics.WallsBetween(from, to, ignore, near)
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = ignore
	params.IgnoreWater = true
	local spent = 0
	local at = from
	for _ = 1, MOST_WALLS do
		local path = to - at
		if path.Magnitude < (near or 0) then
			return spent
		end
		local hit = workspace:Raycast(at, path, params)
		if not hit or (hit.Position - to).Magnitude < (near or 0) then
			return spent
		end
		if Ballistics.IsSolid(hit.Instance) then
			local cost, out = Ballistics.Wall(hit, path.Unit)
			spent += cost
			if not out then
				return spent
			end
			at = out
		else
			params:AddToFilter(hit.Instance)
			at = hit.Position
		end
	end
	return spent
end

function Ballistics.Share(spent, penetration)
	if spent <= 0 then
		return 1
	end
	return 1 - MOST_LOST * math.min(1, spent / math.max(penetration, 0.01))
end

return Ballistics
