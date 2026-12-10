--[[
	What is around the town (see TownBuilder): the woods in the north, the jungle in the south-west
	and the desert. Studio tool: the game does not run it.

	In town space: X to the east and Z to the south.
]]

local Kit = require(script.Parent.TownKit)
local Ground = require(script.Parent.TownGround)

local Outside = {}

local C, M = Kit.Colors, Enum.Material
local rgb, v3, turn, shade = Color3.fromRGB, Vector3.new, Kit.Turn, Kit.Shade

local NEAR, FAR = 184, 288 -- From the middle of the town.

local DRY = rgb(134, 122, 74)
local JUNGLE = rgb(62, 92, 48)

-- Spots apart from each other where there is that land and no road. There are more near the town.
local function scatter(land, count, spacing, far)
	local spots = {}
	for _ = 1, count * 60 do
		if #spots >= count then
			break
		end
		local angle, distance = Kit.Random(0, 2 * math.pi), Kit.Random(NEAR, far or FAR)
		local spot = Vector2.new(math.cos(angle), math.sin(angle)) * distance
		local isFree = Ground.LandAt(spot.X, spot.Y) == land and not Ground.IsRoad(spot.X, spot.Y)
		for _, other in ipairs(spots) do
			isFree = isFree and (other - spot).Magnitude >= spacing
		end
		if isFree then
			table.insert(spots, spot)
		end
	end
	return spots
end

local function deadTree(b, x, y, z, height)
	local t = b.within("DeadTree", x, y, z, turn(Kit.Random(0, 360), Kit.Random(-5, 5)))
	local color = shade(C.Bark:Lerp(C.Stone, 0.35), 0.1)
	Kit.MakeSolid(t.bar("Trunk", v3(0, -1.5, 0), v3(0, height * 0.6, 0), 1.5, color, M.Wood))
	t.bar("Trunk", v3(0, height * 0.56, 0), v3(height * 0.12, height, 0), 0.9, color, M.Wood)
	for i = 0, 2 do
		local angle = math.rad(i * 125 + Kit.Random(-20, 20))
		local from = height * (0.36 + i * 0.13)
		t.bar("Branch", v3(0, from, 0), v3(math.cos(angle) * height * 0.34, from + height * Kit.Random(0.16, 0.3), math.sin(angle) * height * 0.34), 0.6, color, M.Wood)
	end
end

local function fence(b, x, z, yaw, count)
	local f = b.within("Fence", x, Ground.HeightAt(x, z), z, turn(yaw))
	for i = 0, count do
		f.box("Post", (i - count / 2) * 5, 1.6, 0, 0.6, 4.4, 0.6, shade(C.Wood, 0.15), M.Wood, turn(0, Kit.Random(-6, 6), Kit.Random(-6, 6)))
	end
	for i = 1, count do
		for _, y in ipairs({ 1.4, 2.9 }) do
			if Kit.Random(0, 1) < 0.8 then
				f.box("Rail", (i - 0.5 - count / 2) * 5, y, 0.3, 5.3, 0.6, 0.25, shade(C.Wood, 0.2), M.Wood, turn(0, 0, Kit.Random(-4, 4)))
			end
		end
	end
end

function Outside.Draw(b)
	local function at(x, z, yaw)
		return b.at(x, Ground.HeightAt(x, z) - 0.4, z, turn(yaw or Kit.Random(0, 360)))
	end

	local woods = b.within("Woods")
	for _, spot in ipairs(scatter("Forest", 58, 13)) do
		if Kit.Random(0, 1) < 0.4 then
			Kit.Plant(woods.model, "Oak", at(spot.X, spot.Y), Kit.Random(0.75, 1.15))
		else
			Kit.Plant(woods.model, "Pine", at(spot.X, spot.Y), Kit.Random(1.2, 2.3))
		end
	end
	for _, spot in ipairs(scatter("Forest", 24, 11, 236)) do
		Kit.Plant(woods.model, "Bush", at(spot.X, spot.Y), Kit.Random(0.9, 1.8))
	end
	for _, spot in ipairs(scatter("Forest", 9, 24, 260)) do
		Kit.Plant(woods.model, "Rock", at(spot.X, spot.Y), Kit.Random(0.5, 1.2))
	end

	local jungle = b.within("Jungle")
	for _, spot in ipairs(scatter("Jungle", 13, 15)) do
		Kit.Plant(jungle.model, "Oak", at(spot.X, spot.Y), Kit.Random(0.8, 1.25), JUNGLE)
	end
	for _, spot in ipairs(scatter("Jungle", 14, 10, 250)) do
		Kit.Plant(jungle.model, "Bush", at(spot.X, spot.Y), Kit.Random(1.2, 2.4), JUNGLE)
	end

	local snow = b.within("Snow")
	for _, spot in ipairs(scatter("Snow", 12, 18)) do
		Kit.Plant(snow.model, "Pine", at(spot.X, spot.Y), Kit.Random(1.1, 1.9), rgb(96, 112, 104))
	end
	for _, spot in ipairs(scatter("Snow", 5, 24)) do
		Kit.Plant(snow.model, "Rock", at(spot.X, spot.Y), Kit.Random(0.7, 1.6))
	end

	local desert = b.within("Desert")
	for _, spot in ipairs(scatter("Desert", 40, 13, 258)) do
		Kit.Plant(desert.model, "Bush", at(spot.X, spot.Y), Kit.Random(0.5, 1.2), DRY)
	end
	for _, spot in ipairs(scatter("Desert", 22, 24)) do
		Kit.Plant(desert.model, "Rock", at(spot.X, spot.Y), Kit.Random(0.5, 2))
	end
	for _, spot in ipairs(scatter("Desert", 9, 38, 256)) do
		deadTree(desert, spot.X, Ground.HeightAt(spot.X, spot.Y), spot.Y, Kit.Random(11, 18))
	end

	-- What people left on the roads.
	local wrecks = b.within("Wrecks")
	for i, wreck in ipairs({ { 193, 30, 64 }, { 196, 112, -52 }, { 54, 198, 24 }, { -40, 214, -70 } }) do
		local x, z = wreck[1], wreck[2]
		Kit.Car(wrecks.within("Car", x, Ground.HeightAt(x, z) - 0.5, z, turn(wreck[3], Kit.Random(-3, 3), Kit.Random(-4, 4))), Kit.Pick({ C.Rust, C.Teal, C.Mustard, C.Red }))
		if i % 2 == 1 then
			Kit.Tires(wrecks.turned(x, Ground.HeightAt(x, z), z), 7, 6, 2)
		end
	end
	local x, z = 226, 142
	Kit.Container(wrecks.within("Container", x, Ground.HeightAt(x, z) - 0.6, z, turn(-38, 3)), C.Rust)
	x, z = -196, 24
	Kit.Pickup(wrecks.within("Pickup", x, Ground.HeightAt(x, z) - 0.4, z, turn(105, 0, 3)), C.Olive)
	for _, line in ipairs({ { -120, -160, 42, 6 }, { 62, -196, -14, 5 }, { -60, 196, 12, 5 }, { 178, -84, 62, 5 } }) do
		fence(wrecks, line[1], line[2], line[3], line[4])
	end
end

return Outside
