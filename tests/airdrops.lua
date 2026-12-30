-- Run in the Studio command bar. Where a supply drop may fall (see AirdropRules).
local shared = game.ReplicatedStorage.Shared
local rules = require(shared.AirdropRules)
local sites = require(shared.MapSites)
local clear = Vector2.new(rules.CLEAR, rules.CLEAR)

local function check(turn)
	local keepOut = { frame = CFrame.new(8838, 90, 1232) * CFrame.Angles(0, turn, 0), half = rules.WALL + clear }
	-- Every point of the wall is out, and what is past the clear ground is not.
	for step = -10, 10 do
		for _, side in ipairs({ -1, 1 }) do
			local share = step / 10
			local ends = {
				{ Vector3.new(share * rules.WALL.X, 0, side * rules.WALL.Y), Vector3.new(share * rules.WALL.X, 0, side * (keepOut.half.Y + 1)) },
				{ Vector3.new(side * rules.WALL.X, 0, share * rules.WALL.Y), Vector3.new(side * (keepOut.half.X + 1), 0, share * rules.WALL.Y) },
			}
			for _, pair in ipairs(ends) do
				local wall, past = keepOut.frame * pair[1], keepOut.frame * pair[2]
				assert(rules.Blocked(wall.X, wall.Z, keepOut), "It can fall on the wall")
				assert(not rules.Blocked(past.X, past.Z, keepOut), "It cannot fall outside")
			end
		end
	end
end
for _, turn in ipairs({ 0, 0.4, math.pi / 2, 2.5 }) do
	check(turn)
end
assert(rules.Blocked(6032, 4544) and rules.Blocked(3796, 2260))
assert(rules.Blocked(-5, 4000) and rules.Blocked(11990, 4000) and rules.Blocked(0 / 0, 4000))
assert(not rules.Blocked(1408, 7523) and sites.NameAt(1408, 7523) == "QUARRY")
return "Airdrops OK"
