--[[
	AirdropRules (ModuleScript, shared)

	Where a supply drop may be sent, and what it costs: the menu shows it (see AirdropMenu) and the
	server makes sure of it (see Airdrops). Points are in map space (see MapSites).

	keepOut is the ground of the tower that calls: { frame, half }. frame is a CFrame in map space,
	half a Vector2 with half its size in X and Z.

		AirdropRules.Blocked(x, z, keepOut?) -> why it cannot fall there, or nil if it can
		AirdropRules.InKeepOut(x, z, keepOut) -> boolean

	TODO: decision pending. Every number here is a first proposal for the team to balance.
]]

local MapSites = require(script.Parent:WaitForChild("MapSites"))

local AirdropRules = {}

AirdropRules.COST_ITEM, AirdropRules.COST = "Batteries", 2
AirdropRules.FALL_SECONDS = 40
AirdropRules.EDGE = 150 -- Studs from the edge of the map.
AirdropRules.WALL = Vector2.new(180, 140) -- Half of what the wall of the station encloses (see tools/radio/plan.py).
AirdropRules.CLEAR = 60 -- Studs from that wall.
-- Of a tower that does not say where its middle is: from its console to the farthest corner of the wall.
AirdropRules.UNKNOWN = Vector2.new(330, 330)
-- Circles where nothing may fall: { x, z, radius, why }.
AirdropRules.ZONES = {
	{ 6032, 4544, 500, "The town is a safe zone" },
	{ 3796, 2260, 255, "The crate would sink in the toxic lake" },
}

function AirdropRules.InKeepOut(x, z, keepOut)
	local point = keepOut.frame:PointToObjectSpace(Vector3.new(x, keepOut.frame.Position.Y, z))
	return math.abs(point.X) <= keepOut.half.X and math.abs(point.Z) <= keepOut.half.Y
end

function AirdropRules.Blocked(x, z, keepOut)
	local size, edge = MapSites.SIZE, AirdropRules.EDGE
	if not (x >= edge and z >= edge and x <= size.X - edge and z <= size.Y - edge) then
		return "Too close to the edge of the map"
	end
	if keepOut and AirdropRules.InKeepOut(x, z, keepOut) then
		return "Too close to the radio station"
	end
	for _, zone in ipairs(AirdropRules.ZONES) do
		if (x - zone[1]) ^ 2 + (z - zone[2]) ^ 2 < zone[3] ^ 2 then
			return zone[4]
		end
	end
	return nil
end

return AirdropRules
