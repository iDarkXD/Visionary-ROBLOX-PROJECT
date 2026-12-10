--[[
	What is in the square of the town (see TownBuilder): the fountain, the market, the lamps...
	Studio tool: the game does not run it.

	In town space: X to the east and Z to the south, with the brush in the middle of the square, on
	its flagstones. Between the main gate and the town hall there is nothing in the way.
]]

local Kit = require(script.Parent.TownKit)

local Plaza = {}

local C, M = Kit.Colors, Enum.Material
local rgb, v3, turn, shade = Color3.fromRGB, Vector3.new, Kit.Turn, Kit.Shade

local WEEDS = { rgb(134, 122, 74), rgb(112, 112, 62), rgb(96, 104, 56) }

-- A spot by its direction (degrees from the north, clockwise) and its distance to the middle, and the
-- turn that makes something there look at the middle.
local function spot(direction, distance)
	local angle = math.rad(direction)
	return math.sin(angle) * distance, -math.cos(angle) * distance, -direction
end

-- Of the fountain. Lower than the clock of the town hall for whoever appears in the square.
local MAST = 14.6

-- Dry, since there is nobody to look after it. The lights of the square hang from its mast.
local function fountain(b)
	local sides = 12
	for i = 0, sides - 1 do
		local angle = i / sides * 2 * math.pi
		local placed = turn(-math.deg(angle) + 90)
		local x, z = math.cos(angle), math.sin(angle)
		b.solid("Rim", x * 9, 1, z * 9, 5, 2.2, 1.4, shade(C.Stone, 0.07), M.Slate, placed)
		b.box("RimTop", x * 9, 2.25, z * 9, 5.4, 0.5, 2.2, shade(C.StoneDark, 0.07), M.Slate, placed)
	end
	b.tube("Step", 0, 0.16, 0, 23, 0.5, C.StoneDark, M.Slate)
	b.tube("Basin", 0, 0.5, 0, 17.4, 0.3, C.ConcreteDark, M.Concrete)
	for i = 1, 9 do
		local angle = Kit.Random(0, 2 * math.pi)
		local distance = Kit.Random(3, 7.4)
		b.box("Leaves", math.cos(angle) * distance, 0.75, math.sin(angle) * distance, Kit.Random(1, 2.4), 0.16, Kit.Random(1, 2.4),
			shade(Kit.Pick({ C.Leaf, C.Olive, C.Rust }), 0.15), M.Grass, turn(Kit.Random(0, 180)))
	end
	Kit.MakeSolid(b.tube("Pedestal", 0, 2, 0, 4.4, 3.4, C.Stone, M.Slate))
	b.tube("Pedestal", 0, 3.9, 0, 5.2, 0.6, C.StoneDark, M.Slate)
	b.tube("Pedestal", 0, 6, 0, 2, 4, C.Stone, M.Slate)
	b.tube("Bowl", 0, 8.1, 0, 8.4, 0.7, C.Stone, M.Slate)
	b.tube("Bowl", 0, 7.5, 0, 5.4, 0.7, C.StoneDark, M.Slate)
	b.tube("Mast", 0, (8 + MAST) / 2, 0, 0.6, MAST - 8, C.Iron, M.Metal)
	b.ball("MastTop", 0, MAST + 0.3, 0, 1.2, C.Bronze, M.Metal)
	for i = 0, 3 do
		local angle = math.rad(45 + i * 90)
		local x, z = math.cos(angle), math.sin(angle)
		b.bar("Arm", v3(0, 11.6, 0), v3(x * 2.4, 12.6, z * 2.4), 0.25, C.Iron, M.Metal)
		Kit.NightLight(b.ball("Globe", x * 2.4, 11.8, z * 2.4, 1.4, rgb(206, 186, 150), M.SmoothPlastic), C.Glow, i == 0 and 36 or nil, 1.4)
	end
	Kit.Plant(b.model, "Bush", b.at(0, 8.2, 0), 0.8)
end

-- Cables with light bulbs, from the mast to the posts of the square.
local function lights(b)
	for _, direction in ipairs({ 40, 90, 140, 220, 270, 320 }) do
		local x, z = spot(direction, 46)
		b.solid("Post", x, 6, z, 0.6, 12, 0.6, C.WoodDark, M.Wood)
		b.box("PostFoot", x, 0.5, z, 1.8, 1, 1.8, C.ConcreteDark, M.Concrete)
		Kit.Cable(b, v3(0, MAST - 0.6, 0), v3(x, 11.6, z), 2, 5, 6)
	end
end

local function signpost(b, x, z)
	local p = b.within("Signpost", x, 0, z)
	p.solid("Post", 0, 5, 0, 0.7, 10, 0.7, C.WoodDark, M.Wood)
	p.box("Foot", 0, 0.3, 0, 2, 0.7, 2, C.Stone, M.Slate)
	for i, arrow in ipairs({ { "TOWN HALL", 0 }, { "MISSIONS", 1 }, { "ARCADE", -1 }, { "SHOP", 1 }, { "REFUGE", -1 } }) do
		local text, side = arrow[1], arrow[2]
		local y, ox = 9.4 - (i - 1) * 1.5, side * 2.2
		local color = shade(Kit.Pick({ C.Wood, C.WoodLight }), 0.1)
		Kit.Sign(p, ox, y, 0.5, 4.8, 1.2, text, color, C.Cream, { bare = true, pixels = 30, turned = turn(0, 0, Kit.Random(-3, 3)) })
		if side ~= 0 then
			p.box("Tip", ox + side * 2.5, y, 0.5, 0.86, 0.86, 0.38, color, M.WoodPlanks, turn(0, 0, 45))
		end
	end
end

local function planter(b, x, z, scale)
	local p = b.within("Planter", x, 0, z, turn(Kit.Random(0, 90)))
	for i = 0, 3 do
		local side = p.turned(0, 0, 0, turn(i * 90))
		side.solid("Rim", 0, 0.9, 5.2, 11.6, 1.8, 1.2, shade(C.Stone, 0.06), M.Slate)
		side.box("Seat", 0, 1.95, 5.2, 12, 0.3, 2, C.WoodLight, M.WoodPlanks)
	end
	p.box("Soil", 0, 1.2, 0, 9.4, 0.4, 9.4, C.WoodDark, M.Ground)
	Kit.Plant(p.model, "Oak", p.at(0, 1, 0, turn(Kit.Random(0, 360))), scale)
	Kit.Plant(p.model, "Bush", p.at(2.8, 1.3, 2.4, turn(Kit.Random(0, 360))), 0.7)
	Kit.Plant(p.model, "Bush", p.at(-2.6, 1.3, -2.8, turn(Kit.Random(0, 360))), 0.6)
end

-- joints: where its flagstones meet (see TownGround).
function Plaza.Draw(b, joints)
	fountain(b.within("Fountain"))
	lights(b.within("Lights"))

	local market = b.within("Market")
	for _, stall in ipairs({
		{ 70, 62, C.Red, C.Cream }, { 96, 68, C.Teal, C.Cream }, { 122, 63, C.Mustard, C.Cream },
		{ 247, 66, C.Purple, C.Cream }, { 284, 62, C.Blue, C.Cream },
	}) do
		local x, z, yaw = spot(stall[1], stall[2])
		Kit.Stall(market, x, z, yaw + Kit.Random(-8, 8), stall[3], stall[4])
	end

	local plants = b.within("Plants")
	for _, at in ipairs({ { 34, 73, 0.66 }, { 148, 74, 0.72 }, { 214, 73, 0.64 }, { 326, 76, 0.7 } }) do
		local x, z = spot(at[1], at[2])
		planter(plants, x, z, at[3])
	end

	local lamps = b.within("Lamps")
	for _, direction in ipairs({ 18, 62, 83, 128, 160, 200, 228, 277, 342 }) do
		local x, z, yaw = spot(direction, 92)
		Kit.LampPost(lamps, x, z, yaw)
	end

	local props = b.within("Props")
	for _, direction in ipairs({ 45, 135, 225, 315 }) do
		local x, z, yaw = spot(direction, 17)
		Kit.Bench(props, x, z, yaw)
	end
	signpost(props, 13, 62)
	for _, at in ipairs({ { 80, 78, 3.6 }, { 82.6, 79.6, 2.8 }, { 108, 72, 3.2 }, { 272, 74, 3.4 }, { 274.6, 76, 2.6 }, { 300, 70, 3 }, { 110, 93, 3.8 }, { 240, 88, 3 } }) do
		local x, z = spot(at[1], at[2])
		Kit.Crate(props, x, 0, z, at[3], Kit.Random(0, 90), Kit.Pick({ C.WoodLight, C.WoodLight, C.Olive }))
	end
	for _, at in ipairs({ { 84.8, 77.4 }, { 109.8, 70.6 }, { 270, 76.4 }, { 238.6, 90 }, { 148, 95 } }) do
		local x, z = spot(at[1], at[2])
		Kit.Barrel(props, x, 0, z, Kit.Pick({ C.Rust, C.Teal, C.Olive, C.Blue }))
	end
	for _, at in ipairs({ { 98, 80 }, { 262, 82 } }) do
		local x, z = spot(at[1], at[2])
		Kit.Pallet(props, x, 0, z, turn(Kit.Random(0, 90)))
	end
	for _, at in ipairs({ { 108, 52 }, { 262, 50 } }) do
		local x, z, yaw = spot(at[1], at[2])
		Kit.Table(props, x, z, yaw + 14)
	end
	for _, at in ipairs({ { 138, 60 }, { 296, 52 } }) do
		local x, z = spot(at[1], at[2])
		Kit.FireDrum(props, x, z)
	end
	Kit.Dust(props, 0, 8, 10, 130, 14, 130)

	local weeds = b.within("Weeds")
	local function weed(x, z)
		Kit.Plant(weeds.model, "Weed", b.at(x, -0.35, z, turn(Kit.Random(0, 360))), Kit.Random(0.7, 1.7), Kit.Pick(WEEDS))
	end
	for _, joint in ipairs(joints) do
		for _ = 1, Kit.Pick({ 0, 1, 1, 2 }) do
			weed(joint.X + Kit.Random(-0.5, 0.5), joint.Y + Kit.Random(-0.5, 0.5))
		end
	end
	for _ = 1, 44 do -- At the edge, where nobody treads.
		local x, z = spot(Kit.Random(0, 360), Kit.Random(102, 108))
		weed(x, z)
	end
end

return Plaza
