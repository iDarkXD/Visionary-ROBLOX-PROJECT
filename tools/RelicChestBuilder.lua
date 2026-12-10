--[[
	Rebuilds the chests of the rarities above Legendary: MythicChest, OutworldlyChest and
	GodlyChest, in ReplicatedStorage. They are one design, a coffer bursting with light under a
	floating crystal, and each rarity adds something of its own. Studio tool: the game does not
	run it, and running it again discards hand edits to the models.

	To use (Studio, edit mode): put this file and LootChestBuilder.lua in two ModuleScripts with
	those names, side by side, and run require(RelicChestBuilder).Install()
]]

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Chest = require(script.Parent.LootChestBuilder)
local ItemCatalog = require(ReplicatedStorage.Shared.ItemCatalog)
local LootChest = require(ReplicatedStorage.Shared.LootChest)

local Builder = {}

local M = Enum.Material
local rgb = Color3.fromRGB
local v = Vector3.new

local function at(x, y, z)
	return CFrame.new(x, y, z)
end

local function turn(x, y, z)
	return CFrame.Angles(math.rad(x), math.rad(y), math.rad(z))
end

local STYLES = {
	Mythic = {
		body = rgb(38, 28, 30), frame = rgb(66, 48, 50), trim = rgb(112, 34, 34),
		material = M.Slate, extras = { "horns", "embers" },
	},
	Outworldly = {
		body = rgb(30, 26, 52), frame = rgb(58, 52, 92), trim = rgb(34, 92, 112),
		material = M.Slate, extras = { "shards", "ring" },
	},
	Godly = {
		body = rgb(178, 170, 156), frame = rgb(206, 198, 182), trim = rgb(236, 170, 54),
		material = M.Marble, extras = { "horns", "halo", "wings" },
	},
}

-- Pieces sorted by what they end up joined into.
local function newLists(style)
	local lists = { metal = {}, trim = {}, glow = {}, accent = {} }
	local function adder(list, color)
		return function(size, cframe, className)
			local part = Chest.MakePart(size, cframe, color, className)
			table.insert(list, part)
			return part
		end
	end
	return lists, {
		body = adder(lists.metal, style.body),
		frame = adder(lists.metal, style.frame),
		trim = adder(lists.trim, style.trim),
		glow = adder(lists.glow, Color3.new(1, 1, 1)),
		accent = adder(lists.accent, Color3.new(1, 1, 1)),
	}
end

-- Four-sided pyramid standing on `base`.
local function pyramid(add, base, half, height)
	for i = 0, 3 do
		add(v(half, height, half), base * turn(0, i * 90, 0) * at(-half / 2, height / 2, half / 2), "CornerWedgePart")
	end
end

local function crystal(add, center, half, above, below)
	pyramid(add, center, half, above)
	pyramid(add, center * turn(180, 0, 0), half, below)
end

-- Box that widens upwards by `flare` on each side.
local function flaredBox(add, center, width, height, depth, flare)
	add(v(width, height, depth), center)
	local upsideDown = center * turn(180, 0, 0)
	for _, yaw in pairs(Chest.YAW) do
		local alongX = yaw == Chest.YAW.front or yaw == Chest.YAW.back
		add(v(alongX and width or depth, height, flare),
			upsideDown * CFrame.Angles(0, yaw, 0) * at(0, 0, -(alongX and depth or width) / 2 - flare / 2), "WedgePart")
	end
	for i, corner in ipairs({ { -1, 1 }, { 1, 1 }, { 1, -1 }, { -1, -1 } }) do
		add(v(flare, height, flare), upsideDown
			* at(corner[1] * (width + flare) / 2, 0, corner[2] * (depth + flare) / 2)
			* turn(0, (i - 1) * 90, 0), "CornerWedgePart")
	end
end

-- Ring of small blocks in the XZ plane of `center`, with a bigger block every few.
local function ring(add, center, radius, thickness, count, studEvery)
	local length = 2 * math.pi * radius / count * 1.15
	for i = 0, count - 1 do
		local spot = center * turn(0, i * 360 / count, 0) * at(0, 0, radius)
		local stud = studEvery and i % studEvery == 0
		add(v(length, thickness, thickness), spot)
		if stud then
			add(Vector3.one * thickness * 2.4, spot * turn(45, 45, 0))
		end
	end
end

-- Joined neon piece. With `pivot` it floats: ChestEffects moves it around that point.
local function neon(model, parts, name, color, pivot, spin, bob)
	local piece = Chest.Join(parts, name, M.Neon)
	piece.UsePartColor = true
	piece.Color = color
	piece.CastShadow = false
	if pivot then
		piece.PivotOffset = piece.CFrame:ToObjectSpace(pivot)
		piece:SetAttribute("Spin", spin)
		piece:SetAttribute("Bob", bob)
		CollectionService:AddTag(piece, "ChestPiece")
	end
	piece.Parent = model
	return piece
end

-- Returns, for each half of the lid, its lists of pieces and its hinge.
local function buildCoffer(add, style)
	local lids = {}
	-- Base and feet.
	add.body(v(4.9, 0.35, 2.6), at(0, 0.175, 0))
	for _, x in ipairs({ -1, 1 }) do
		for _, z in ipairs({ -1, 1 }) do
			add.frame(v(1, 0.5, 1), at(x * 2.3, 0.25, z * 1.1))
			add.frame(v(0.7, 0.34, 0.7), at(x * 2.5, 0.17, z * 1.3) * turn(0, 45, 0))
			add.trim(v(0.5, 0.16, 0.5), at(x * 2.5, 0.42, z * 1.3) * turn(0, 45, 0))
		end
	end

	flaredBox(add.body, at(0, 1.1, 0), 4.4, 1.5, 2.1, 0.4)
	add.frame(v(5.5, 0.26, 3.2), at(0, 1.98, 0))
	add.trim(v(5.6, 0.1, 3.3), at(0, 1.98, 0))
	add.trim(v(4.6, 0.1, 2.3), at(0, 0.42, 0))

	-- The four sides: slanted, so each has its own frame of reference. `half` is half its width.
	local slant = -math.deg(math.atan2(0.4, 1.5))
	for name, yaw in pairs(Chest.YAW) do
		local long = name == "front" or name == "back"
		local half = long and 2.2 or 1.05
		local face = CFrame.Angles(0, yaw, 0) * at(0, 1.1, -(long and 1.05 or 2.2) - 0.2) * turn(slant, 0, 0)
		local gem = long and 1 or 0.72
		add.frame(v(1.15, 1.15, 0.22) * gem, face * turn(0, 0, 45))
		add.trim(v(0.86, 0.86, 0.3) * gem, face * turn(0, 0, 45))
		add.glow(v(0.56, 0.56, 0.4) * gem, face * turn(0, 0, 45))
		for _, side in ipairs({ -1, 1 }) do
			add.frame(v(0.34, 1.4, 0.2), face * at(side * (half + 0.1), 0, 0) * turn(0, 0, side * -14))
			if long then
				add.frame(v(1.1, 1, 0.1), face * at(side * 1.4, 0, 0))
				-- Chevrons pointing at the gem.
				for _, x in ipairs({ 1.1, 1.45, 1.8 }) do
					for _, up in ipairs({ -1, 1 }) do
						add.accent(v(0.07, 0.4, 0.1), face * at(side * x, up * 0.16, -0.04) * turn(0, 0, side * up * -28))
					end
				end
			end
		end
	end

	-- Light inside, under a lid split in two halves that rise towards the middle.
	add.glow(v(4.9, 0.14, 2.6), at(0, 2.1, 0))
	for _, side in ipairs({ -1, 1 }) do
		local lists, add = newLists(style)
		local hinge = at(side * 2.7, 2.3, 0)
		table.insert(lids, { lists = lists, hinge = hinge, openAngles = v(0, 0, side * -72) })
		local half = hinge * turn(0, 0, side * -24) * at(side * -1.15, 0.1, 0)
		add.body(v(2.3, 0.26, 2.7), half)
		for _, z in ipairs({ -1.42, 1.42 }) do
			add.frame(v(2.4, 0.4, 0.26), half * at(0, 0.02, z))
		end
		add.frame(v(0.3, 0.42, 3.06), half * at(side * 1.1, 0.02, 0))
		add.trim(v(0.26, 0.5, 3.14), half * at(side * -1.1, 0.02, 0))
		add.trim(v(2, 0.06, 0.12), half * at(0, 0.15, 0.95))
		add.trim(v(2, 0.06, 0.12), half * at(0, 0.15, -0.95))
		add.glow(v(1.5, 0.08, 0.1), half * at(0, 0.14, 0.42) * turn(0, side * 24, 0))
		add.glow(v(1.5, 0.08, 0.1), half * at(0, 0.14, -0.42) * turn(0, side * -24, 0))
	end
	return lids
end

-- Calls fn(frame) for each top corner: -Z of the frame points outwards, Y up.
local function atCorners(fn)
	for _, x in ipairs({ -1, 1 }) do
		for _, z in ipairs({ -1, 1 }) do
			local spot = v(x * 2.6, 1.9, z * 1.45)
			fn(CFrame.lookAt(spot, spot + v(x * 1.2, 0, z)))
		end
	end
end

local EXTRAS = {}

-- Horns that curve around the crystal, with lit tips.
function EXTRAS.horns(_, add)
	atCorners(function(corner)
		add.frame(v(0.7, 0.9, 0.6), corner * at(0, -0.1, -0.1) * turn(-18, 0, 0))
		add.trim(v(0.76, 0.16, 0.66), corner * at(0, 0.32, -0.22) * turn(-18, 0, 0))
		add.frame(v(0.5, 1.1, 0.46), corner * at(0, 0.75, -0.36) * turn(-14, 0, 0))
		add.frame(v(0.38, 1, 0.36), corner * at(0, 1.6, -0.38) * turn(14, 0, 0))
		add.trim(v(0.46, 0.14, 0.44), corner * at(0, 1.2, -0.46))
		pyramid(add.glow, corner * at(0, 2.02, -0.28) * turn(30, 0, 0), 0.19, 1)
		add.accent(v(0.08, 0.7, 0.06), corner * at(0, 0.76, -0.6) * turn(-14, 0, 0))
	end)
end

-- Extra sparks of the second colour.
function EXTRAS.embers(_, _, context)
	local embers = Instance.new("ParticleEmitter")
	embers.Name = "Accent"
	embers.Color = ColorSequence.new(context.accent)
	embers.LightEmission = 1
	embers.LightInfluence = 0
	embers.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.32), NumberSequenceKeypoint.new(1, 0) })
	embers.Lifetime = NumberRange.new(1.5, 3)
	embers.Rate = 22
	embers.Speed = NumberRange.new(1, 4)
	embers.SpreadAngle = Vector2.new(50, 50)
	embers.Acceleration = v(0, 1.5, 0)
	embers.Parent = context.beamFoot
end

-- The corners are gone: broken pieces of them float around the chest.
function EXTRAS.shards(model, add, context)
	atCorners(function(corner)
		add.frame(v(0.7, 0.8, 0.6), corner * at(0, -0.15, -0.1) * turn(-18, 0, 0))
		pyramid(add.glow, corner * at(0, 0.22, -0.16) * turn(-30, 0, 0), 0.22, 0.7)
	end)

	local rocks, edges = {}, {}
	local function rock(size, cframe, className)
		table.insert(rocks, Chest.MakePart(size, cframe, context.style.frame, className))
	end
	local function edge(size, cframe, className)
		table.insert(edges, Chest.MakePart(size, cframe, context.accent, className))
	end
	for i = 0, 5 do
		local spot = turn(0, i * 60, 0) * at(0, i % 2 == 0 and 2.7 or 4, i % 2 == 0 and 4.1 or 3.3)
			* turn(i * 47, i * 83, 24)
		local size = 0.26 + (i % 3) * 0.08
		crystal(rock, spot, size, size * 2.2, size * 1.6)
		crystal(edge, spot * at(0, 0, size * 0.55), size * 0.5, size * 1.9, size * 1.5)
	end
	local pivot = at(0, 3.2, 0)
	local floating = Chest.Join(rocks, "Shards", context.style.material)
	floating.PivotOffset = floating.CFrame:ToObjectSpace(pivot)
	floating:SetAttribute("Spin", 24)
	floating:SetAttribute("Bob", 0.16)
	CollectionService:AddTag(floating, "ChestPiece")
	floating.CastShadow = false
	floating.Parent = model
	neon(model, edges, "Accent", context.accent, pivot, 24, 0.16)
end

-- Two tilted rings turning around the crystal, like an orbit.
function EXTRAS.ring(model, _, context)
	for _, orbit in ipairs({ { 1.5, 24, 70 }, { 1.15, -32, -100 } }) do
		local parts = {}
		local center = at(0, 4.6, 0) * turn(orbit[2], 0, orbit[2] * 0.7)
		ring(function(size, cframe)
			table.insert(parts, Chest.MakePart(size, cframe, context.accent))
		end, center, orbit[1], 0.09, 28, 7)
		neon(model, parts, "Accent", context.accent, center, orbit[3], 0)
	end
end

function EXTRAS.halo(model, _, context)
	local parts = {}
	local center = at(0, 6, 0)
	local function add(size, cframe)
		table.insert(parts, Chest.MakePart(size, cframe, context.accent))
	end
	ring(add, center, 1.35, 0.16, 32)
	for i = 0, 11 do
		local length = i % 3 == 0 and 0.8 or 0.4
		add(v(0.1, 0.1, length), center * turn(0, i * 30, 0) * at(0, 0, 1.5 + length / 2))
	end
	neon(model, parts, "Accent", context.accent, center, 20, 0.12)
end

-- A pair of wings of light, spread behind the crystal.
function EXTRAS.wings(model, _, context)
	for _, side in ipairs({ -1, 1 }) do
		local feathers, tips = {}, {}
		local root = at(side * 0.9, 2.5, 0.95) * turn(14, side * -22, 0)
		local function feather(list, angle, length, width, depth)
			local blade = root * at(0, 0, depth) * turn(0, 0, side * -angle)
			table.insert(list, Chest.MakePart(v(width, length, 0.07), blade * at(0, 0.5 + length / 2, 0), Color3.new(1, 1, 1)))
			table.insert(list, Chest.MakePart(v(0.07, width * 1.7, width), blade
				* at(0, 0.5 + length + width * 0.85, 0) * turn(0, side * 90, 0), Color3.new(1, 1, 1), "WedgePart"))
		end
		for i = 0, 5 do
			feather(feathers, 16 + i * 15, 4.2 - i * 0.5, 0.5, 0)
		end
		for i = 0, 4 do
			feather(tips, 24 + i * 15, 2.2 - i * 0.25, 0.36, -0.1)
		end
		-- Darker than the rest, or so much white would blind.
		local wing = neon(model, feathers, "Wing", context.color:Lerp(Color3.new(), 0.28), at(0, 3, 0.95), 0, 0.1)
		wing.Transparency = 0.15
		neon(model, tips, "Accent", context.accent, at(0, 3, 0.95), 0, 0.1)
	end
end

local function build(rarity, style)
	local info = ItemCatalog.RARITIES[rarity]
	local model = Instance.new("Model")
	model.Name = info.chest
	Chest.AddHitbox(model, v(5.6, 3, 3.3))

	local lists, add = newLists(style)
	local lids = buildCoffer(add, style)
	local context = {
		style = style,
		color = info.color,
		accent = info.accent,
		beamFoot = Chest.AddBeam(model, 2.4, 1.6),
	}
	for _, name in ipairs(style.extras) do
		EXTRAS[name](model, add, context)
	end

	local function place(pieces, parent)
		Chest.Join(pieces.metal, "Metal", style.material).Parent = parent
		Chest.Join(pieces.trim, "Trim", M.Metal).Parent = parent
		neon(parent, pieces.glow, "Glow", info.color)
		if #pieces.accent > 0 then
			neon(parent, pieces.accent, "Accent", info.accent)
		end
	end
	place(lists, model)
	for _, lid in ipairs(lids) do
		place(lid.lists, Chest.AddLid(model, lid.hinge, lid.openAngles))
	end

	local heart = {}
	local center = at(0, 4.6, 0)
	crystal(function(size, cframe, className)
		table.insert(heart, Chest.MakePart(size, cframe, info.color, className))
	end, center, 0.55, 0.95, 1.2)
	neon(model, heart, "Glow", info.color, center, 50, 0.18)

	local light = model:FindFirstChildWhichIsA("PointLight", true)
	light.Brightness = 0.8
	light.Range = 14

	LootChest.SetColor(model, info.color)
	return Chest.Place(model)
end

function Builder.Install()
	local report = {}
	for rarity, style in pairs(STYLES) do
		local model = build(rarity, style)
		table.insert(report, model.Name .. " " .. #model:GetDescendants())
	end
	return table.concat(report, ", ")
end

return Builder
