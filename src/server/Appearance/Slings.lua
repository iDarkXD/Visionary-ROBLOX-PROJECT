--[[
	How the long weapons hang on the back: from a sling, over a shoulder and across the chest.

		Slings.Hang(model, itemId, placeName, rear, layers, build) -> true if it hangs from one
			model: the weapon, already of its size. rear: how far back what is under it goes.
			layers: the models worn on the body, dressed or not on a character yet, and the other
			weapon. The sling goes over all of them.

	The strap is in a plane that leans as the weapon does and goes through the body: it is what a tight
	one does, the convex hull of all that the plane cuts, from one end of the weapon to the other. Points
	of that plane are Vector2: how far along the weapon, towards the shoulder, and how far back.

	Its pieces are those of a model of ReplicatedStorage.GearUpgrades, WeaponSling or WeaponSlingLeather, seen
	from the middle of the strap: it goes along X, its outside to +Y and the weapon to +Z. Strap and Pad are
	stretched. Buckle and Tail go on the chest, and Hook and Fold where it ends, which is their origin.
]]
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Body = require(Shared:WaitForChild("Body"))
local GearDress = require(Shared:WaitForChild("GearDress"))
local Layout = require(script.Parent.EquipmentLayout)
local SlingData = require(script.Parent.SlingData)

local Slings = {}

local SIDES = { Back1 = -1, Pack1 = -1, Back2 = 1, Pack2 = 1 } -- The shoulder where the muzzle is.
local LEAN = math.rad(44)
local SHOULDER = Vector2.new(0.79, 1.04) -- Where it goes over it: between the neck and the arm.
local MIDDLE = -1.2 -- Of the weapon, along the plane from there.
local RING = 0.1 -- From the underside of the weapon to the middle of the strap.
local GAP = 0.025 -- What it leaves to what is under it.
local SHORTEST, LONGEST = 0.07, 0.9 -- Of its pieces.
local PAD = 1.1 -- How long the one over the shoulder is.
local EDGE = 0.07 -- From the middle of the strap to its sides.
local INSIDE = Vector2.new(-1, 0) -- A point of the plane that is in the body.
local OVERLAP = 0.012 -- Of its pieces, for no gap to be seen where it turns.
local CORNER = 0.1 -- How much of each side it cuts to go around a corner.
-- What is over the shoulders, by the slot of what is worn: the box of a shirt has its collar in it.
local SHOULDER_HEIGHTS = { Shirt = 1.07, Vest = 1.17, Backpack = 1.2 }
local TORSO = { UpperTorso = true, LowerTorso = true }
local BODY = { -- Under what is worn.
	{ frame = CFrame.new(0, 0.2, 0), size = Vector3.new(2, 1.6, 1) },
	{ frame = CFrame.new(0, -0.8, 0), size = Vector3.new(2, 0.4, 1) },
}

-- Where that part of what is worn is on a body at rest, and on which limb.
local function atRest(part)
	local weld = part:FindFirstChildOfClass("Weld")
	local limb = weld and weld.Part0 and weld.Part0.Name
	if limb and Body.REST[limb] then
		return CFrame.new(Body.REST[limb]) * weld.C0, limb
	end
	return part.CFrame, part:GetAttribute("Limb")
end

local function boxesOf(layers)
	local boxes = table.clone(BODY)
	for _, model in ipairs(layers) do
		local top = SHOULDER_HEIGHTS[model:GetAttribute("Slot") or model.Name]
		for _, part in ipairs(model:GetDescendants()) do
			if part:IsA("BasePart") and part.Transparency < 1 then
				local frame, limb = atRest(part)
				if TORSO[limb] then
					table.insert(boxes, { frame = frame, size = part.Size, top = top })
				end
			end
		end
	end
	return boxes
end

local CORNERS, EDGES = {}, {}
for index = 0, 7 do
	CORNERS[index] = Vector3.new(index % 2, index // 2 % 2, index // 4) - Vector3.one / 2
	for _, bit in ipairs({ 1, 2, 4 }) do
		if index // bit % 2 == 0 then
			table.insert(EDGES, { index, index + bit })
		end
	end
end

-- Adds to `points` the corners of what the plane, `off` studs to its side, cuts of that box.
local function cut(points, box, plane, off)
	local corners, heights = {}, {}
	for index, corner in pairs(CORNERS) do
		corners[index] = box.frame * (corner * box.size) - plane.at
		heights[index] = corners[index]:Dot(plane.normal) - off
	end
	local highest = box.top and (box.top - plane.at.Y) / plane.along.Y or math.huge
	for _, edge in ipairs(EDGES) do
		local a, b = heights[edge[1]], heights[edge[2]]
		if a * b < 0 then
			local point = corners[edge[1]]:Lerp(corners[edge[2]], a / (a - b))
			local along = math.min(point:Dot(plane.along), highest)
			for _, x in ipairs({ -GAP, GAP }) do
				for _, z in ipairs({ -GAP, GAP }) do
					table.insert(points, Vector2.new(along + x, point.Z + z))
				end
			end
		end
	end
end

-- The convex hull of those points, around from the first in X.
local function hullOf(points)
	table.sort(points, function(a, b)
		return a.X < b.X or a.X == b.X and a.Y < b.Y
	end)
	local hull = {}
	local function half(from, to, step)
		local start = #hull
		for index = from, to, step do
			local point = points[index]
			while #hull >= start + 2 and (hull[#hull] - hull[#hull - 1]):Cross(point - hull[#hull - 1]) <= 1e-6 do
				table.remove(hull)
			end
			table.insert(hull, point)
		end
		table.remove(hull) -- The other half starts with it.
	end
	half(1, #points, 1)
	half(#points, 1, -1)
	return hull
end

-- From `front` to `back`, the ends of the sling, around the body.
local function pathOf(points, front, back)
	table.insert(points, front)
	table.insert(points, back)
	local hull = hullOf(points)
	local first, last = table.find(hull, front), table.find(hull, back)
	local step = hull[first % #hull + 1] == back and -1 or 1 -- Between both ends there is only the weapon.
	local path, index = { front }, first
	while index ~= last do
		index = (index - 1 + step) % #hull + 1
		table.insert(path, hull[index])
	end
	for _ = 1, 2 do
		local round = { front }
		for corner = 2, #path - 1 do
			for _, other in ipairs({ path[corner - 1], path[corner + 1] }) do
				local side = other - path[corner]
				table.insert(round, path[corner] + side * math.min(CORNER / side.Magnitude, 0.3))
			end
		end
		table.insert(round, back)
		path = round
	end
	for index = #path - 1, 2, -1 do
		if math.min((path[index] - path[index - 1]).Magnitude, (path[index + 1] - path[index]).Magnitude) < SHORTEST then
			table.remove(path, index)
		end
	end
	return path
end

-- Its corners, with another every LONGEST studs, and one at each of those lengths.
local function split(path, lengths)
	local nodes, length = { { at = path[1], length = 0 } }, 0
	for index = 2, #path do
		local from, side = path[index - 1], path[index] - path[index - 1]
		local size = side.Magnitude
		local stops = { size }
		for _, wanted in ipairs(lengths) do
			if wanted > length + 0.01 and wanted < length + size - 0.01 then
				table.insert(stops, wanted - length)
			end
		end
		table.sort(stops)
		local last = 0
		for _, stop in ipairs(stops) do
			local pieces = math.ceil((stop - last) / LONGEST)
			for piece = 1, pieces do
				local at = last + (stop - last) * piece / pieces
				table.insert(nodes, { at = from + side * (at / size), length = length + at })
			end
			last = stop
		end
		length += size
	end
	return nodes
end

-- Puts the weapon on the plane by its two ends of the sling. -> those, or nil
local function hold(model, data, plane, rear)
	local scale = model:GetScale()
	local ring = Vector3.new(0, RING, 0)
	local front, back = data.front * scale - ring, data.back * scale - ring
	local lean = math.atan2(front.Y - back.Y, front.X - back.X)
	local muzzle = plane.along * math.cos(lean) - plane.normal * math.sin(lean)
	local top = plane.along * math.sin(lean) + plane.normal * math.cos(lean)
	model:PivotTo(CFrame.fromMatrix(Vector3.zero, muzzle, top))
	local low, high = Layout.VisibleBounds(model)
	if not low then
		return nil
	end
	local center = (low + high) / 2
	local height = (muzzle * front.X + top * front.Y):Dot(plane.normal)
	local origin = plane.at + plane.along * (MIDDLE - center:Dot(plane.along)) - plane.normal * height
	origin = Vector3.new(origin.X, origin.Y, rear + GAP - low.Z)
	model:PivotTo(CFrame.fromMatrix(origin, muzzle, top))
	model:SetAttribute("Rear", high.Z + origin.Z)
	local function onPlane(point)
		return Vector2.new((origin + muzzle * point.X + top * point.Y - plane.at):Dot(plane.along), center.Z + origin.Z)
	end
	return onPlane(front), onPlane(back)
end

-- The sling along that path, a model with a piece after another.
local function newSling(template, path, plane)
	local sling = Instance.new("Model")
	sling.Name = "Sling"
	local function inSpace(point)
		return plane.along * point.X + Vector3.zAxis * point.Y
	end
	-- length: that of what is stretched.
	local function place(names, at, side, length)
		local frame = CFrame.fromMatrix(plane.at + inSpace(at), inSpace(side.Unit), plane.normal:Cross(inSpace(side.Unit)))
		for _, name in ipairs(names) do
			local piece = template:FindFirstChild(name)
			if piece then
				local part = piece:Clone()
				if length then
					part.Size = Vector3.new(length + OVERLAP, piece.Size.Y, piece.Size.Z)
				end
				part.CFrame = frame * piece.CFrame
				part:SetAttribute("Limb", "UpperTorso")
				part.Parent = sling
			end
		end
	end

	-- The outside of the strap is that of the body: which end of X makes it so depends on the shoulder.
	local turn = plane.normal:Cross(inSpace(path[2] - path[1])):Dot(inSpace(path[1] - INSIDE)) > 0 and 1 or -1
	local length, shoulder, longest, chest = 0, nil, 0, nil
	for index = 2, #path do
		local from, to = path[index - 1], path[index]
		local side = to - from
		if not shoulder and to.Y < 0 then
			shoulder = length
		end
		if to.Y < 0 and side.Magnitude > longest then
			longest, chest = side.Magnitude, { from = from, side = side }
		end
		length += side.Magnitude
	end
	local padFrom = math.max(0.12, (shoulder or 0) - 0.4)
	local padTo = padFrom + PAD
	local nodes = split(path, { padFrom, padTo })
	for index = 2, #nodes do
		local from, to = nodes[index - 1], nodes[index]
		local isPad = from.length >= padFrom - 0.02 and to.length <= padTo + 0.02
		place(isPad and { "Strap", "Pad" } or { "Strap" }, (from.at + to.at) / 2, (to.at - from.at) * turn, to.length - from.length)
	end
	if longest > 1 then
		place({ "Buckle", "Tail" }, chest.from + chest.side * 0.62, chest.side * turn)
	end
	place({ "Hook", "Fold" }, path[1], path[1] - path[2])
	place({ "Hook", "Fold" }, path[#path], path[#path] - path[#path - 1])
	return sling
end

function Slings.Hang(model, itemId, placeName, rear, layers, build)
	local side, data = SIDES[placeName], SlingData[itemId]
	local folder = ReplicatedStorage:FindFirstChild("GearUpgrades")
	local template = side and data and folder and folder:FindFirstChild(data.model)
	if not template then
		return false
	end
	for slot, id in pairs(build and build.parts or {}) do -- One bought for it: this is that one, in use.
		local own = id:find("^Sling") and model:FindFirstChild(slot)
		if own then
			own:Destroy()
		end
	end
	local plane = {
		at = Vector3.new(side * SHOULDER.X, SHOULDER.Y, 0),
		along = Vector3.new(side * math.cos(LEAN), math.sin(LEAN), 0),
		normal = Vector3.new(-side * math.sin(LEAN), math.cos(LEAN), 0), -- To where the weapon has its top.
	}
	local points = {}
	for _, box in ipairs(boxesOf(layers)) do
		for _, off in ipairs({ -EDGE, EDGE }) do
			cut(points, box, plane, off)
		end
	end
	-- It rests on the hood of a hoodie too, for one.
	for _, point in ipairs(points) do
		rear = math.max(rear or 0, point.Y - GAP)
	end
	local front, back = hold(model, data, plane, rear)
	if not front then
		return false
	end
	template = template:Clone()
	GearDress.Paint(template, data.color)
	newSling(template, pathOf(points, front, back), plane).Parent = model
	return true
end

return Slings
