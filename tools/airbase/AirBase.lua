--!strict
--[[
	Puts the military base together in Studio, from the meshes of mallas/*.fbx. The game does not run it.

		local AirBase = require(game.ServerStorage.AirBase)
		AirBase.build()       -- Over the airfield of the map, turned as it is. Or AirBase.build(where): its middle at ground
		                      -- level, with -Z to the north. The map is turned: CFrame.new(x, y, z) * CFrame.Angles(0, math.pi / 2, 0).
		AirBase.restore()     -- Leaves the map as it was.
		AirBase.containers(game.ServerStorage.InteractiveProps) -- Changes the lockers and crates for those that hold loot.
]]

local HttpService = game:GetService("HttpService")
local MaterialService = game:GetService("MaterialService")
local ServerStorage = game:GetService("ServerStorage")

local AirBase = {}

-- The images of mallas/imagenes, once uploaded: "rbxassetid://..." of each one. Without them their panels are plain.
AirBase.PICTURES = {} :: { [string]: string }

local NAME, KEPT = "AirBase", "AirBaseOriginal"
-- What the base takes, from its middle, as (x, z): its own ground is 1340 x 1050.
local LOW, HIGH = Vector2.new(-700, -480), Vector2.new(640, 570)
local STORED = { -- The name that each container has in InteractiveProps.
	ToolCart = "ToolChest",
	MilitaryCrate = "SupplyCrate",
	WoodenCrate = "WoodCrate",
	AmmoBox = "AmmoCan",
	WallMedkit = "MedCabinet",
}

local function frame(f: { number }): CFrame
	return CFrame.new(f[1], f[2], f[3], f[4], f[5], f[6], f[7], f[8], f[9], f[10], f[11], f[12])
end

function AirBase.data(): any
	local pieces = (script :: any).Data:GetChildren()
	table.sort(pieces, function(a, b)
		return a.Name < b.Name
	end)
	local text = table.create(#pieces)
	for _, piece in pieces do
		table.insert(text, piece.Value)
	end
	return HttpService:JSONDecode(table.concat(text))
end

-- The meshes that were imported, wherever they are.
local function imported(): { [string]: MeshPart }
	local found = {}
	for _, place in { workspace, ServerStorage } do
		for _, d in place:GetDescendants() do
			if d:IsA("MeshPart") and string.sub(d.Name, 1, 3) == "AB_" and not d:FindFirstAncestor(NAME) then
				found[d.Name] = d
			end
		end
	end
	return found
end

local function dress(part: BasePart, look: any)
	part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery = true, false, false, false
	part.Transparency = look.t
	part.Material = (Enum.Material :: any)[look.m]
	local variant = look.v ~= "" and MaterialService:FindFirstChild(look.v, true)
	if variant and variant:IsA("MaterialVariant") then
		part.Material, part.MaterialVariant = variant.BaseMaterial, look.v
		part.Color = Color3.fromHex(look.k)
	else
		part.Color = Color3.fromHex(look.a or look.k)
	end
	local picture = look.p and AirBase.PICTURES[look.p]
	if part:IsA("MeshPart") then
		part.TextureID = picture or ""
		part.RenderFidelity = Enum.RenderFidelity.Automatic
	end
	if look.p and not picture then
		part.Color = Color3.fromRGB(24, 58, 46)
	end
	part.CastShadow = look.m ~= "Neon" and look.t < 0.3 and math.max(look.s[1], look.s[2], look.s[3]) > 2
end

local function block(f: { number }, at: CFrame): Part
	local part = Instance.new("Part")
	part.Name = "Solid"
	part.Size = Vector3.new(f[13], f[14], f[15])
	part.CFrame = at * frame(f)
	part.Anchored, part.Transparency, part.CastShadow, part.CanTouch = true, 1, false, false
	return part
end

-- The model of the base, with no parent. meshes: the MeshPart of each name; those that are not there are counted.
function AirBase.assemble(data: any, meshes: { [string]: BasePart }, at: CFrame, breathe: (() -> ())?): (Model, number)
	local model = Instance.new("Model")
	model.Name = NAME
	local ready, missing = {}, 0
	for name, look in data.meshes do
		local mesh = meshes[name]
		if mesh then
			local copy = mesh:Clone()
			copy:ClearAllChildren()
			dress(copy, look)
			ready[name] = copy
		else
			missing += 1
		end
	end
	local function place(item: any, parent: Instance)
		local look, from = data.meshes[item.n], ready[item.n]
		if not from then
			return
		end
		local part, scale = from:Clone(), item.x or 1
		part.Size = Vector3.new(look.s[1], look.s[2], look.s[3]) * scale
		part.CFrame = at * frame(item.f) * CFrame.new(Vector3.new(look.c[1], look.c[2], look.c[3]) * scale)
		if item.i then
			part:SetAttribute("Container", (at * frame(item.f)).Position)
		end
		part.Parent = parent
	end
	for title, zone in data.zones do
		local folder = Instance.new("Model")
		folder.Name = title
		local solids = Instance.new("Folder")
		solids.Name = "Collisions"
		solids.Parent = folder
		for i, item in zone.items do
			place(item, folder)
		end
		for _, f in zone.solid do
			block(f, at).Parent = solids
		end
		if #zone.lights > 0 then
			local holder = Instance.new("Part")
			holder.Name, holder.Anchored, holder.CanCollide, holder.CanQuery, holder.CanTouch = "Lights", true, false, false, false
			holder.Transparency, holder.Size, holder.CFrame = 1, Vector3.one, at
			for _, l in zone.lights do
				local spot, light = Instance.new("Attachment"), Instance.new("PointLight")
				spot.Position = Vector3.new(l[1], l[2], l[3])
				light.Color, light.Brightness, light.Range = Color3.new(l[4], l[5], l[6]), l[7], math.min(l[8], 60)
				light.Parent, spot.Parent = spot, holder
			end
			holder.Parent = folder
		end
		folder.Parent = model
		if breathe then
			breathe()
		end
	end
	-- What opens and closes. Each leaf knows its two places.
	local doors = Instance.new("Folder")
	doors.Name = "Doors"
	for _, leaf in data.leaves do
		local one = Instance.new("Model")
		one.Name = leaf.g
		local pivot = Instance.new("Part")
		pivot.Name, pivot.Size, pivot.Anchored, pivot.CanCollide, pivot.CanQuery, pivot.Transparency = "Pivot", Vector3.one * 0.2, true, false, false, 1
		pivot.CFrame = at * frame(leaf.from)
		pivot.Parent = one
		one.PrimaryPart = pivot
		for _, item in leaf.items do
			place(item, one)
		end
		for _, f in leaf.solid do
			block(f, at).Parent = one
		end
		local from, to = at * frame(leaf.from), at * frame(leaf.to)
		one:SetAttribute("Open", if leaf.is == "open" then from else to)
		one:SetAttribute("Closed", if leaf.is == "open" then to else from)
		one:SetAttribute("IsOpen", leaf.is == "open")
		one.Parent = doors
	end
	doors.Parent = model
	-- The places of the game.
	local places = Instance.new("Folder")
	places.Name = "Places"
	for _, mark in data.marks do
		local here = at * frame(mark.f)
		if mark.n == "Ladder" then
			local truss = Instance.new("TrussPart")
			local high = math.max(2, math.round(mark.height / 2) * 2)
			truss.Name, truss.Anchored, truss.Transparency, truss.CastShadow = "Ladder", true, 1, false
			truss.Size = Vector3.new(2, high, 2)
			truss.CFrame = here * CFrame.new(0, high / 2, 0.6)
			truss.Parent = places
			continue
		end
		local spot = Instance.new("Part")
		spot.Name, spot.Anchored, spot.CanCollide, spot.CanQuery, spot.CanTouch = mark.n, true, false, false, false
		spot.Transparency, spot.Size, spot.CFrame = 1, Vector3.one, here
		for key, value in mark do
			if key ~= "n" and key ~= "f" then
				spot:SetAttribute(if key == "z" then "Zone" else key, value)
			end
		end
		if mark.n == "Control" then
			local prompt = Instance.new("ProximityPrompt")
			prompt.ObjectText, prompt.ActionText, prompt.HoldDuration, prompt.MaxActivationDistance = mark.title, "Use", 1, 9
			prompt.RequiresLineOfSight = false
			prompt.Parent = spot
			spot.CFrame = here * CFrame.new(0, 3.6, 1)
		end
		spot.Parent = places
	end
	places.Parent = model
	return model, missing
end

-- Flat ground, and the hole of the basement. The original is kept.
local function dig(at: CFrame, holes: { { number } }, keep: Folder)
	local terrain = workspace.Terrain
	local a, b = at * Vector3.new(LOW.X, 0, LOW.Y), at * Vector3.new(HIGH.X, 0, HIGH.Y)
	local low = Vector3.new(math.min(a.X, b.X) - 48, at.Y - 48, math.min(a.Z, b.Z) - 48) // 4
	local high = Vector3.new(math.max(a.X, b.X) + 48, at.Y + 160, math.max(a.Z, b.Z) + 48) // 4
	-- By strips: a region cannot be too big.
	for x = low.X, high.X - 1, 64 do
		local from = Vector3int16.new(x, low.Y, low.Z)
		local to = Vector3int16.new(math.min(x + 64, high.X) - 1, high.Y - 1, high.Z - 1)
		local region = terrain:CopyRegion(Region3int16.new(from, to))
		region.Name = "Ground"
		region:SetAttribute("Corner", Vector3.new(x, low.Y, low.Z))
		region.Parent = keep
		task.wait()
	end
	local size, middle = HIGH - LOW, (LOW + HIGH) / 2
	-- The ground is made of cubes of 4 studs: what is cut between two of them stands out of the slabs of the base.
	local rim, bed = at.Y // 4 * 4, (at.Y - 2) // 4 * 4
	local function fill(grow: number, bottom: number, top: number, material: Enum.Material)
		terrain:FillBlock(at * CFrame.new(middle.X, (bottom + top) / 2 - at.Y, middle.Y), Vector3.new(size.X + grow * 2, top - bottom, size.Y + grow * 2), material)
	end
	fill(12, rim - 24, rim, Enum.Material.Ground)
	fill(0, bed, at.Y + 160, Enum.Material.Air)
	-- Banks around it, for the ground not to be cut as with a knife.
	for i = 1, 8 do
		local grow = i * 5
		terrain:FillBlock(at * CFrame.new(middle.X, 80 + i * 4, middle.Y), Vector3.new(size.X + grow * 2, 160, size.Y + grow * 2), Enum.Material.Air)
	end
	-- x, y, x, y and the bottom, in the axes of the map: its y goes to the north, that here is -Z.
	for _, hole in holes do
		local place = CFrame.new((hole[1] + hole[3]) / 2, (hole[5] + 1) / 2, -(hole[2] + hole[4]) / 2)
		terrain:FillBlock(at * place, Vector3.new(hole[3] - hole[1], 1 - hole[5], hole[4] - hole[2]), Enum.Material.Air)
	end
end

-- What was there, but the ground, goes to ServerStorage.
local function clear(at: CFrame, keep: Folder)
	local size, middle = HIGH - LOW, (LOW + HIGH) / 2
	local overlap = OverlapParams.new()
	overlap.MaxParts = 0
	local parents: { [Instance]: Folder } = {}
	for _, part in workspace:GetPartBoundsInBox(at * CFrame.new(middle.X, 60, middle.Y), Vector3.new(size.X, 170, size.Y), overlap) do
		if part:IsA("Terrain") or part:FindFirstAncestor(NAME) or string.sub(part.Name, 1, 3) == "AB_" then
			continue
		end
		local parent = part.Parent :: Instance
		local folder = parents[parent]
		if not folder then
			folder = Instance.new("Folder")
			folder.Name = "Parts"
			local link = Instance.new("ObjectValue")
			link.Name, link.Value, link.Parent = "From", parent, folder
			folder.Parent = keep
			parents[parent] = folder
		end
		part.Parent = folder
	end
end

-- Where the base goes, from the straight runway of the sketch (see draw.Airfield in tools/map/MapPlaces.lua): the map is
-- turned in the world, and the runway with it. The other runway is askew, and the box of the model takes in its sign.
function AirBase.origin(): CFrame
	local map = workspace:FindFirstChild("Map")
	local places = map and map:FindFirstChild("Places")
	local field = places and places:FindFirstChild("Airfield")
	for _, part in if field then field:GetDescendants() else {} do
		if part:IsA("BasePart") and part.Name == "Tarmac" and math.abs(part.Size.X - 560) < 1 then
			return part.CFrame * CFrame.new(-120, 0.25, 34)
		end
	end
	error("Map.Places.Airfield has no straight runway (a Tarmac of 560 studs): AirBase.build(where)")
end

function AirBase.build(where: CFrame?): Model
	assert(not workspace:FindFirstChild(NAME), "AirBase is already in the Workspace: AirBase.restore() first")
	local spot = where or AirBase.origin()
	local data = AirBase.data()
	local meshes = imported()
	local model, missing = AirBase.assemble(data, meshes, spot, task.wait)
	if missing > 0 then
		model:Destroy()
		error(missing .. " meshes are not in the place: import all the files of mallas/ first")
	end
	local keep = Instance.new("Folder")
	keep.Name = KEPT
	keep.Parent = ServerStorage
	clear(spot, keep)
	dig(spot, data.digs, keep)
	local doors = script:FindFirstChild("AirBaseDoors")
	if doors then
		local copy = doors:Clone();
		(copy :: any).Disabled = false
		copy.Parent = model
	end
	-- By zones: all of it at once would freeze Studio.
	local zones = model:GetChildren()
	for _, zone in zones do
		zone.Parent = nil
	end
	model.Parent = workspace
	for _, zone in zones do
		zone.Parent = model
		task.wait()
	end
	print("AirBase: ready at", spot.Position)
	return model
end

function AirBase.restore()
	local model = workspace:FindFirstChild(NAME)
	if model then
		model:Destroy()
	end
	local keep = ServerStorage:FindFirstChild(KEPT)
	if not keep then
		return
	end
	for _, one in keep:GetChildren() do
		if one:IsA("TerrainRegion") then
			local corner = one:GetAttribute("Corner") :: Vector3
			workspace.Terrain:PasteRegion(one, Vector3int16.new(corner.X, corner.Y, corner.Z), true)
			task.wait()
		else
			local link = one:FindFirstChild("From") :: ObjectValue?
			local parent = link and link.Value
			if parent then
				for _, part in one:GetChildren() do
					if part ~= link then
						part.Parent = parent
					end
				end
			end
		end
	end
	keep:Destroy()
end

-- The lockers and crates that hold loot, in the place of their drawings. Returns how many.
function AirBase.containers(props: Instance): number
	local model = workspace:FindFirstChild(NAME)
	assert(model, "AirBase.build() first")
	local count = 0
	local drawn: { { part: BasePart, at: Vector3 } } = {}
	for _, part in (model :: any):GetDescendants() do
		if part:IsA("BasePart") and part:GetAttribute("Container") then
			table.insert(drawn, { part = part, at = part:GetAttribute("Container") })
		end
	end
	for _, spot in (model :: any).Places:GetChildren() do
		local kind = spot.Name == "Container" and spot:GetAttribute("prop")
		local source = kind and props:FindFirstChild(STORED[kind] or kind)
		if not source or not source:IsA("Model") then
			continue
		end
		local copy = source:Clone()
		-- They look to the front of the model, and the drawings to its back.
		local box, size = copy:GetBoundingBox()
		local shift = copy:GetPivot():ToObjectSpace(box).Position
		local here = spot.CFrame * CFrame.Angles(0, math.pi, 0)
		copy:PivotTo(here * CFrame.new(-shift.X, size.Y / 2 - shift.Y, 0))
		copy.Parent = (model :: any).Places
		count += 1
		for _, part in drawn do
			if (part.at - spot.Position).Magnitude < 0.2 then
				part.part.Transparency = 1
			end
		end
	end
	return count
end

return AirBase
