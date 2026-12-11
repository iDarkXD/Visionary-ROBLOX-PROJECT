--[[
	The trees and the rocks of the map (see MapBuilder). Studio tool: the game does not run it.
	They are those of the town (see TownKit): each kind is made once and copied.
]]

local Town = script.Parent.Parent.town
local Kit = require(Town.TownKit)
local TownGround = require(Town.TownGround)
local Ground = require(script.Parent.MapGround)
local Plan = require(script.Parent.MapPlan)

local Wilds = {}

local rgb = Color3.fromRGB
local SPACING = 38 -- There is one thing at most in each square of this size.
local TOWN_RADIUS = TownGround.RADIUS -- The town has its own (see TownOutside).
local HIGHEST = 260 -- Nothing grows higher up.
local FLAT = 0.25 -- Nothing grows where the ground is flatter than this: things are built there.
local TILE = 512 -- Those of each square of this size go in the same model.
local EDGE = 45 -- Beyond the wall of the map nobody can look at them from close.

-- chance: of there being something in a square, in the thickest part. kinds: { kind, how often, the
-- least and most scale, color }. steep: the most that the ground goes up there, for each stud.
local GROWTH = {
	Desert = { chance = 0.07, kinds = {
		{ "Cactus", 5, 0.7, 1.4 }, { "Rock", 3, 0.6, 2.2, rgb(150, 122, 88) }, { "Bush", 3, 0.6, 1.1, rgb(134, 122, 74) },
	} },
	Canyon = { chance = 0.12, kinds = {
		{ "Rock", 6, 0.7, 3.2, rgb(148, 92, 64) }, { "Bush", 5, 0.6, 1.3, rgb(134, 118, 70) }, { "Cactus", 2, 0.8, 1.5 }, { "DeadTree", 2, 0.8, 1.3 },
	} },
	Savanna = { chance = 0.2, kinds = {
		{ "Acacia", 5, 0.8, 1.5 }, { "Bush", 7, 0.7, 1.6, rgb(138, 124, 66) }, { "Rock", 1.5, 0.6, 1.8 },
	} },
	Meadow = { chance = 0.3, kinds = {
		{ "Oak", 5, 0.8, 1.3 }, { "Bush", 7, 0.8, 1.7 }, { "Pine", 2, 1.1, 1.9 }, { "Rock", 1.5, 0.5, 1.5 },
	} },
	Forest = { chance = 0.85, kinds = {
		{ "Pine", 10, 1.3, 2.5 }, { "Oak", 5, 0.8, 1.25 }, { "Bush", 4, 1, 2 }, { "Rock", 1.2, 0.6, 1.6 },
	} },
	Burnt = { chance = 0.42, kinds = {
		{ "DeadTree", 9, 1, 2, rgb(48, 43, 40) }, { "Rock", 1, 0.6, 1.6, rgb(84, 80, 76) }, { "Bush", 1, 0.6, 1.2, rgb(92, 78, 58) },
	} },
	Jungle = { chance = 0.66, kinds = {
		{ "Oak", 6, 0.8, 1.35, rgb(62, 92, 48) }, { "Palm", 5, 0.9, 1.5 }, { "Bush", 8, 1.2, 2.6, rgb(62, 92, 48) }, { "Rock", 1, 0.7, 1.5, rgb(96, 98, 78) },
	} },
	Swamp = { chance = 0.5, kinds = {
		{ "Oak", 4, 0.8, 1.2, rgb(74, 84, 46) }, { "DeadTree", 4, 1, 1.7, rgb(84, 76, 60) }, { "Bush", 7, 0.9, 2, rgb(82, 92, 46) },
	} },
	Snow = { chance = 0.17, kinds = {
		{ "Pine", 8, 1.2, 2.3, rgb(96, 112, 104) }, { "Rock", 2, 0.7, 2.6, rgb(112, 116, 124) }, { "DeadTree", 1, 1, 1.6 },
	} },
	Plains = { chance = 0.16, kinds = {
		{ "Bush", 6, 0.7, 1.5, rgb(120, 116, 66) }, { "Oak", 3, 0.7, 1.1 }, { "Rock", 2, 0.5, 1.4 },
	} },
	Toxic = { chance = 0.12, kinds = { { "Rock", 1, 0.5, 1.4, rgb(90, 92, 60) }, { "DeadTree", 2, 0.9, 1.5, rgb(90, 86, 58) } } },
}
for _, growth in pairs(GROWTH) do
	growth.total = 0
	for _, kind in ipairs(growth.kinds) do
		growth.total += kind[2]
	end
end

local function pick(growth)
	local roll = Kit.Random(0, growth.total)
	for _, kind in ipairs(growth.kinds) do
		roll -= kind[2]
		if roll <= 0 then
			return kind
		end
	end
	return growth.kinds[1]
end

local function slopeAt(x, z, height)
	return math.max(math.abs(Ground.Sample(x + 4, z) - height), math.abs(Ground.Sample(x, z + 4) - height)) / 4
end

-- Yields. Returns how many of each kind there are.
function Wilds.Draw(parent, origin)
	Kit.Seed(21)
	local counts, tiles = {}, {}
	local sinceRest = 0
	for x0 = Plan.LOW.X + EDGE, Plan.HIGH.X - EDGE, SPACING do
		for z0 = Plan.LOW.Y + EDGE, Plan.HIGH.Y - EDGE, SPACING do
			local x, z = x0 + Kit.Random(0, SPACING), z0 + Kit.Random(0, SPACING)
			local height, land, flat, water = Ground.Sample(x, z)
			local growth = GROWTH[Plan.LANDS[land]]
			-- They grow together, with clearings between them.
			local chance = growth.chance * math.clamp(0.8 + math.noise(x / 190, z / 190, 6.4) * 1.8, 0.12, 1.3)
			local roll, kind, scale = Kit.Random(0, 1), pick(growth), Kit.Random(0, 1)
			local turned = Kit.Turn(Kit.Random(0, 360))
			if roll < chance and flat < FLAT and height < HIGHEST and height > (water or -math.huge) + 0.4 and x * x + z * z > TOWN_RADIUS * TOWN_RADIUS
				and slopeAt(x, z, height) < (kind[1] == "Rock" and 1.2 or 0.75) then
				local key = math.floor(x / TILE) .. "," .. math.floor(z / TILE)
				if not tiles[key] then
					tiles[key] = Kit.Group(parent, "Wilds " .. key)
				end
				Kit.Plant(tiles[key], kind[1], origin * CFrame.new(x, height - 0.5, z) * turned, kind[3] + (kind[4] - kind[3]) * scale, kind[5])
				counts[kind[1]] = (counts[kind[1]] or 0) + 1
			end
			sinceRest += 1
			if sinceRest >= 250 then
				sinceRest = 0
				task.wait()
			end
		end
	end
	return counts
end

return Wilds
