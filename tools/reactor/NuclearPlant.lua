--!strict
--[[
	Puts the nuclear power plant and its toxic lake together in Studio, from the meshes of mallas/*.fbx. The game does not run it.

		local NuclearPlant = require(game.ServerStorage.NuclearPlant)
		NuclearPlant.check()     -- What is still to be imported. Changes nothing.
		NuclearPlant.build()     -- Over the sketch of the map, turned as it is.
		NuclearPlant.restore()   -- Leaves the map as it was.
		NuclearPlant.containers(game.ServerStorage.InteractiveProps) -- Changes the lockers and crates for those that hold loot.
]]

local CollectionService = game:GetService("CollectionService")
local HttpService = game:GetService("HttpService")
local MaterialService = game:GetService("MaterialService")
local ServerStorage = game:GetService("ServerStorage")

local NuclearPlant = {}

-- The images of mallas/imagenes, once uploaded: "rbxassetid://..." of each one. Without them their panels are plain.
-- Those that the military base has too are taken from it, if AirBase is in ServerStorage.
NuclearPlant.PICTURES = {} :: { [string]: string }

local NAME, KEPT = "NuclearPlant", "NuclearPlantOriginal"
local PREFIX = "NP_"
local CELL, TILE = 4, 32 -- Of the terrain: studs of a cell, and cells of what is changed at once.
local DEEP, HIGH = 64, 132 -- Studs under and over the plant where the ground is changed.
local STORED = { -- The name that each container has in InteractiveProps.
	ToolCart = "ToolChest",
	MilitaryCrate = "SupplyCrate",
	WoodenCrate = "WoodCrate",
	AmmoBox = "AmmoCan",
	WallMedkit = "MedCabinet",
}
local LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+-"

local function frame(f: { number }): CFrame
	return CFrame.new(f[1], f[2], f[3], f[4], f[5], f[6], f[7], f[8], f[9], f[10], f[11], f[12]):Orthonormalize()
end

function NuclearPlant.data(): any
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
			if d:IsA("MeshPart") and string.sub(d.Name, 1, #PREFIX) == PREFIX and not d:FindFirstAncestor(NAME) then
				found[d.Name] = d
			end
		end
	end
	return found
end

local function pictures(): { [string]: string }
	local all = {}
	local base = ServerStorage:FindFirstChild("AirBase")
	if base and base:IsA("ModuleScript") then
		local ok, module = pcall(require, base)
		if ok and type(module) == "table" and type(module.PICTURES) == "table" then
			for name, id in module.PICTURES do
				all[name] = id
			end
		end
	end
	for name, id in NuclearPlant.PICTURES do
		all[name] = id
	end
	return all
end

local function dress(part: BasePart, look: any, shown: { [string]: string })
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
	local picture = look.p and shown[look.p]
	if part:IsA("MeshPart") then
		part.TextureID = picture or ""
		part.RenderFidelity = Enum.RenderFidelity.Automatic
		part.CollisionFidelity = Enum.CollisionFidelity.Box
	end
	if look.p and not picture then
		part.Color = Color3.fromRGB(24, 58, 46)
	end
	-- Only what is big and thick has a shadow: not the stains of the floor, nor what is on a table.
	local x, y, z = look.s[1], look.s[2], look.s[3]
	local long, thin = math.max(x, y, z), math.min(x, y, z)
	part.CastShadow = look.m ~= "Neon" and look.t < 0.3 and (long > 30 and thin > 0.1 or long > 6 and thin > 0.4)
end

local function block(f: { number }, at: CFrame): Part
	local part = Instance.new("Part")
	part.Name = "Solid"
	part.Size = Vector3.new(f[13], f[14], f[15])
	part.CFrame = at * frame(f)
	part.Anchored, part.Transparency, part.CastShadow, part.CanTouch = true, 1, false, false
	return part
end

local function ghost(name: string, where: CFrame, size: Vector3): Part
	local part = Instance.new("Part")
	part.Name, part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = name, true, false, false, false
	part.Transparency, part.CastShadow, part.Size, part.CFrame = 1, false, size, where
	return part
end

-- Particles that are light: few at once, and big.
local function puffs(name: string, picture: string, colors: { Color3 }, sizes: { number }, clear: number, life: NumberRange, rate: number, speed: NumberRange): ParticleEmitter
	local cloud = Instance.new("ParticleEmitter")
	cloud.Name = name
	cloud.Texture = "rbxasset://textures/particles/" .. picture
	cloud.Color = ColorSequence.new(colors[1], colors[2])
	cloud.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, sizes[1]), NumberSequenceKeypoint.new(1, sizes[2]) })
	cloud.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.15, clear), NumberSequenceKeypoint.new(1, 1) })
	cloud.Lifetime, cloud.Rate, cloud.Speed = life, rate, speed
	cloud.Rotation, cloud.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-8, 8)
	cloud.SpreadAngle = Vector2.new(10, 10)
	cloud.EmissionDirection = Enum.NormalId.Top
	return cloud
end

-- The steam of tower 1, the light of the open core and the fires.
local function effect(mark: any, here: CFrame): BasePart?
	local rgb = Color3.fromRGB
	if mark.n == "Steam" then
		local wide = mark.radius * 1.2
		local mouth = ghost("Steam", here, Vector3.new(wide, 1, wide))
		local cloud = puffs("Cloud", "smoke_main.dds", { rgb(236, 238, 240), rgb(200, 204, 208) }, { mark.radius * 0.6, mark.radius * 1.5 }, 0.55, NumberRange.new(14, 18), 3, NumberRange.new(14, 18))
		cloud.Acceleration = Vector3.new(1.6, 0, 0.5)
		cloud.LightInfluence = 1
		cloud.Parent = mouth
		return mouth
	elseif mark.n == "CoreGlow" then
		local color = Color3.fromHex(mark.color)
		local pit = ghost("CoreGlow", here * CFrame.new(0, 2, 0), Vector3.new(mark.radius, 1, mark.radius))
		local light = Instance.new("PointLight")
		light.Color, light.Brightness, light.Range = color, 3, 60
		light.Parent = pit
		local glow = puffs("Glow", "smoke_main.dds", { color, rgb(90, 40, 20) }, { mark.radius * 0.5, mark.radius * 1.1 }, 0.72, NumberRange.new(5, 7), 3, NumberRange.new(6, 9))
		glow.LightEmission = 0.8
		glow.Parent = pit
		local sparks = puffs("Sparks", "sparkles_main.dds", { color, color }, { 0.6, 0.1 }, 0, NumberRange.new(3, 5), 6, NumberRange.new(8, 14))
		sparks.LightEmission = 1
		sparks.Parent = pit
		return pit
	elseif mark.n == "Fire" then
		local pit = ghost("Fire", here * CFrame.new(0, 0.6, 0), Vector3.new(1.6, 0.4, 1.6))
		local flame = puffs("Flame", "fire_main.dds", { rgb(255, 170, 70), rgb(200, 60, 20) }, { 2.2, 0.4 }, 0.2, NumberRange.new(0.6, 1), 9, NumberRange.new(3, 5))
		flame.LightEmission = 0.9
		flame.Parent = pit
		return pit
	end
	return nil
end

-- The model of the plant, with no parent. meshes: the MeshPart of each name; those that are not there are counted.
function NuclearPlant.assemble(data: any, meshes: { [string]: BasePart }, at: CFrame, breathe: (() -> ())?): (Model, number)
	local model = Instance.new("Model")
	model.Name = NAME
	model:SetAttribute("Origin", at)
	local ready, missing, shown = {}, 0, pictures()
	for name, look in data.meshes do
		local mesh = meshes[name]
		if mesh then
			local copy = mesh:Clone()
			copy:ClearAllChildren()
			dress(copy, look, shown)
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
		local part, scale = from:Clone(), if item.x then Vector3.new(item.x[1], item.x[2], item.x[3]) else Vector3.one
		part.Size = Vector3.new(look.s[1], look.s[2], look.s[3]) * scale
		part.CFrame = at * frame(item.f) * CFrame.new(Vector3.new(look.c[1], look.c[2], look.c[3]) * scale)
		if item.i then
			part:SetAttribute("Container", (at * frame(item.f)).Position)
		end
		part.Parent = parent
	end
	-- By zones, for StreamingEnabled: each one comes and goes with the player, piece by piece.
	for title, zone in data.zones do
		local folder = Instance.new("Model")
		folder.Name = title
		folder.ModelStreamingMode = Enum.ModelStreamingMode.Nonatomic
		local solids = Instance.new("Folder")
		solids.Name = "Collisions"
		solids.Parent = folder
		for _, item in zone.items do
			place(item, folder)
		end
		for _, f in zone.solid do
			block(f, at).Parent = solids
		end
		for _, l in zone.lights do -- Each one in its own place: a holder in the middle would keep the lights of far zones awake.
			local holder, light = ghost("Light", at * CFrame.new(l[1], l[2], l[3]), Vector3.one * 0.2), Instance.new("PointLight")
			light.Color, light.Brightness, light.Range = Color3.new(l[4], l[5], l[6]), l[7], math.min(l[8], 60)
			light.Parent = holder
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
	local places = Instance.new("Folder")
	places.Name = "Places"
	local prompted: { [string]: boolean } = {}
	local function prompt(text: string, spot: BasePart, group: string)
		local ask = Instance.new("ProximityPrompt")
		ask.ObjectText, ask.ActionText, ask.HoldDuration, ask.MaxActivationDistance = text, "Open / close", 0, 8
		ask.RequiresLineOfSight = false
		ask.Parent = spot
		spot:SetAttribute("group", group)
	end
	for _, leaf in data.leaves do
		local one = Instance.new("Model")
		one.Name = "Leaf"
		one.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
		local pivot = ghost("Pivot", at * frame(leaf.at), Vector3.one * 0.2)
		pivot.Parent = one
		one.PrimaryPart = pivot
		for _, item in leaf.items do
			place(item, one)
		end
		for _, f in leaf.solid do
			block(f, at).Parent = one
		end
		one:SetAttribute("Open", at * frame(leaf.open))
		one:SetAttribute("Closed", at * frame(leaf.shut))
		one:SetAttribute("IsOpen", leaf.is)
		one:SetAttribute("Group", leaf.g)
		one:SetAttribute("Zone", leaf.z)
		if leaf.lock then -- The game says with what it opens: leaf:SetAttribute("Locked", false).
			one:SetAttribute("Locked", true)
		end
		one.Parent = doors
		if not prompted[leaf.g] and string.sub(leaf.g, 1, 4) == "Door" then
			prompted[leaf.g] = true
			local spot = ghost("Handle", at * frame(leaf.shut) * CFrame.new(3.6, 3.6, 0), Vector3.one)
			prompt("Door", spot, leaf.g)
			spot.Parent = places
		end
	end
	doors.Parent = model
	-- The places of the game.
	local pads = 0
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
		local spot = effect(mark, here) or ghost(mark.n, here, Vector3.one)
		for key, value in mark do
			if key ~= "n" and key ~= "f" then
				spot:SetAttribute(if key == "z" then "Zone" else key, value)
			end
		end
		if mark.n == "Keypad" and mark.opens == "ArmoredDoor" then
			pads += 1
			prompt("Armored door", spot, "Armored" .. pads)
		end
		spot.Parent = places
	end
	places.Parent = model
	-- Where it hurts. The game can find them by their tag: RadiationZone and ToxicWaterZone.
	local volumes = Instance.new("Folder")
	volumes.Name = "Volumes"
	for _, volume in data.volumes do
		local part = ghost(volume.n, at * frame(volume.f), Vector3.new(volume.s[1], volume.s[2], volume.s[3]))
		if volume.ball then
			part.Shape = Enum.PartType.Ball
		end
		part:SetAttribute("Kind", volume.kind)
		part:SetAttribute("Level", volume.level)
		CollectionService:AddTag(part, if volume.kind == "toxic" then "ToxicWaterZone" else "RadiationZone")
		part.Parent = volumes
	end
	volumes.Parent = model
	return model, missing
end

------------------------------------------------------------------------------- The ground

-- Three numbers from the text of the data: a letter is from 0 to 63.
local VALUE: { [number]: number } = {}
for i = 1, #LETTERS do
	VALUE[string.byte(LETTERS, i)] = i - 1
end

local function ease(a: number, b: number, t: number): number
	t = math.clamp(t, 0, 1)
	return a + (b - a) * t * t * (3 - 2 * t)
end

-- The height that the ground has to have at a place of the plant, and nil where it stays as it is. x to the east, y to the north,
-- old: the height that it has. All from the ground of the plant.
function NuclearPlant.height(ground: any, x: number, y: number, old: number): number?
	local x0, y0, x1, y1 = ground.area[1], ground.area[2], ground.area[3], ground.area[4]
	local dx, dy = math.max(x0 - x, x - x1), math.max(y0 - y, y - y1)
	local plain: number
	if dx < 0 and dy < 0 then
		plain = if math.max(dx, dy) > -6 then -0.4 else ground.flat -- Under its slabs.
	else
		local far = math.sqrt(math.max(0, dx) ^ 2 + math.max(0, dy) ^ 2)
		plain = ease(-0.1, old, far / (if old < 0 then 55 else ground.far))
	end
	-- Where the canal and the lake are, there is a height for each 4 studs.
	local u, v = (x - ground.x0) / ground.step, (y - ground.y0) / ground.step
	if u < 0 or v < 0 or u >= ground.nx - 1 or v >= ground.ny - 1 then
		return plain
	end
	local i, j = math.floor(u), math.floor(v)
	local a, b = u - i, v - j
	local height, weight = 0, 0
	for p = 0, 1 do
		for q = 0, 1 do
			local n = (i + p) * ground.ny + j + q
			local share = (if p == 1 then a else 1 - a) * (if q == 1 then b else 1 - b)
			local code = VALUE[string.byte(ground.heights, n * 2 + 1)] * 64 + VALUE[string.byte(ground.heights, n * 2 + 2)]
			height += share * (code / 100 - 32)
			weight += share * VALUE[string.byte(ground.weights, n + 1)] / 63
		end
	end
	return plain + (height - plain) * weight
end

-- The four corners of what changes, in the world: lowest and highest, in cells.
local function bounds(at: CFrame, ground: any): (Vector3, Vector3)
	local area, far = ground.area, ground.far + 8
	local x0, x1 = math.min(area[1] - far, ground.x0), math.max(area[3] + far, ground.x0 + ground.nx * ground.step)
	local y0, y1 = math.min(area[2] - far, ground.y0), math.max(area[4] + far, ground.y0 + ground.ny * ground.step)
	local low, high = Vector3.one * math.huge, Vector3.one * -math.huge
	for _, x in { x0, x1 } do
		for _, y in { y0, y1 } do
			local corner = at * Vector3.new(x, 0, -y)
			low, high = low:Min(corner), high:Max(corner)
		end
	end
	return Vector3.new(low.X // CELL, (at.Y - DEEP) // CELL, low.Z // CELL), Vector3.new(high.X // CELL + 1, (at.Y + HIGH) // CELL, high.Z // CELL + 1)
end

-- Changes the ground by tiles, and keeps each tile before. Returns how much each column went up or down, by its place in cells.
local function shape(at: CFrame, ground: any, keep: Folder): { [string]: number }
	local terrain = workspace.Terrain
	local low, high = bounds(at, ground)
	local moved: { [string]: number } = {}
	local tall = high.Y - low.Y
	for cx = low.X, high.X, TILE do
		for cz = low.Z, high.Z, TILE do
			local from = Vector3.new(cx, low.Y, cz)
			local region = Region3.new(from * CELL, Vector3.new(cx + TILE, high.Y, cz + TILE) * CELL)
			local cells = terrain:ReadVoxelChannels(region, CELL, { "SolidMaterialIndex", "SolidOccupancy", "LiquidOccupancy" })
			local slots, solids, liquids = cells.SolidMaterialIndex, cells.SolidOccupancy, cells.LiquidOccupancy
			local changed = false
			for ix = 1, TILE do
				for iz = 1, TILE do
					local place = at:PointToObjectSpace(Vector3.new((cx + ix - 0.5) * CELL, at.Y, (cz + iz - 0.5) * CELL))
					local x, y = place.X, -place.Z
					-- Its surface now. Roblox draws it half a cell higher than the fill says (see MapGround).
					local top = tall
					while top > 0 and solids[ix][top][iz] <= 0 do
						top -= 1
					end
					if top == 0 or top == tall then -- Nothing, or a mountain that goes on over it.
						continue
					end
					local slot = slots[ix][top][iz]
					local old = (low.Y + top - 0.5) * CELL + (solids[ix][top][iz] - 0.5) * CELL + CELL / 2 - at.Y
					local new = NuclearPlant.height(ground, x, y, old)
					if not new or math.abs(new - old) < 0.05 then
						continue
					end
					changed = true
					moved[(cx + ix - 1) .. "," .. (cz + iz - 1)] = new - old
					for iy = 1, tall do
						local middle = (low.Y + iy - 0.5) * CELL - at.Y
						local fill = math.clamp((new - CELL / 2 - middle) / CELL + 0.5, 0, 1)
						if fill > 0 and solids[ix][iy][iz] <= 0 then
							slots[ix][iy][iz] = slot
						elseif fill <= 0 then
							slots[ix][iy][iz] = 0
						end
						solids[ix][iy][iz] = fill
						liquids[ix][iy][iz] = 0
					end
				end
			end
			if changed then
				-- A cell more on each side, that has not changed yet: so it is all there whether the last cell counts or not.
				local last = Vector3int16.new(cx + TILE, high.Y, cz + TILE)
				local copy = terrain:CopyRegion(Region3int16.new(Vector3int16.new(cx, low.Y, cz), last))
				copy.Name = "Ground"
				copy:SetAttribute("Corner", from)
				copy.Parent = keep
				terrain:WriteVoxelChannels(region, CELL, { SolidMaterialIndex = slots, SolidOccupancy = solids, LiquidOccupancy = liquids })
			end
			task.wait()
		end
	end
	return moved
end

------------------------------------------------------------------------------- What was there

local function store(some: { Instance }, keep: Folder)
	local parents: { [Instance]: Folder } = {}
	for _, one in some do
		local parent = one.Parent
		if not parent then
			continue
		end
		local folder = parents[parent]
		if not folder then
			folder = Instance.new("Folder")
			folder.Name = "Parts"
			local link = Instance.new("ObjectValue")
			link.Name, link.Value, link.Parent = "From", parent, folder
			folder.Parent = keep
			parents[parent] = folder
		end
		one.Parent = folder
	end
end

-- The sketch of the plant, the barrels of the lake, and what grows where the ground changed. ToxicWater stays in its place: it is the water, and the
-- small map looks for it (see MinimapSurvey).
local function clear(at: CFrame, ground: any, moved: { [string]: number }, keep: Folder)
	local map = workspace:FindFirstChild("Map")
	if not map then
		return
	end
	local some: { Instance } = {}
	local places = map:FindFirstChild("Places")
	local sketch = places and places:FindFirstChild("PowerPlant")
	if sketch then
		for _, one in sketch:GetChildren() do
			table.insert(some, one)
		end
	end
	local lake = places and places:FindFirstChild("ToxicLake")
	if lake then
		for _, one in lake:GetChildren() do
			if one.Name ~= "ToxicWater" then
				table.insert(some, one)
			end
		end
	end
	local wilds = map:FindFirstChild("Wilds")
	if wilds then
		local area = ground.area
		for _, tile in wilds:GetChildren() do
			for _, one in tile:GetChildren() do
				if not one:IsA("PVInstance") then
					continue
				end
				local where = one:GetPivot().Position
				local here = at:PointToObjectSpace(where)
				local x, y = here.X, -here.Z
				local inside = x > area[1] and x < area[3] and y > area[2] and y < area[4]
				local up = moved[(where.X // CELL) .. "," .. (where.Z // CELL)]
				if inside or up and math.abs(up) > 0.8 or NuclearPlant.near(ground, x, y) then
					table.insert(some, one)
				end
			end
		end
	end
	store(some, keep)
end

-- Whether a place is on the shore of the lake or in the canal, that have their own trees and rocks.
function NuclearPlant.near(ground: any, x: number, y: number): boolean
	local i, j = math.round((x - ground.x0) / ground.step), math.round((y - ground.y0) / ground.step)
	if i < 0 or j < 0 or i >= ground.nx or j >= ground.ny then
		return false
	end
	return VALUE[string.byte(ground.weights, i * ground.ny + j + 1)] > 50
end

------------------------------------------------------------------------------- Putting it, and taking it away

-- Where the plant goes, from the water of the lake of the map: the map is turned in the world, and the water with it.
function NuclearPlant.origin(data: any): CFrame
	local map = workspace:FindFirstChild("Map")
	local places = map and map:FindFirstChild("Places")
	local lake = places and places:FindFirstChild("ToxicLake")
	local water = lake and lake:FindFirstChild("ToxicWater", true)
	assert(water and water:IsA("BasePart"), "There is no Map.Places.ToxicLake.ToxicWater: NuclearPlant.build(CFrame.new(x, y, z))")
	return water.CFrame * CFrame.new(-data.lake[1], -data.lake[2], -data.lake[3])
end

-- What is missing. Changes nothing.
function NuclearPlant.check(): boolean
	local data, meshes = NuclearPlant.data(), imported()
	local total, missing, plain = 0, 0, {}
	for name, look in data.meshes do
		total += 1
		if not meshes[name] then
			missing += 1
		end
		if look.v ~= "" and not MaterialService:FindFirstChild(look.v, true) then
			plain[look.v] = true
		end
	end
	local without = 0
	for _ in plain do
		without += 1
	end
	print(NAME .. ": " .. (total - missing) .. " of " .. total .. " meshes are in the place; " .. without .. " textures are not, and will be seen as plain materials")
	return missing == 0
end

function NuclearPlant.build(where: CFrame?): Model
	assert(not workspace:FindFirstChild(NAME), "The plant is already in the Workspace: NuclearPlant.restore() first")
	assert(not ServerStorage:FindFirstChild(KEPT), "ServerStorage." .. KEPT .. " is from another time: NuclearPlant.restore() first")
	local data = NuclearPlant.data()
	local at = where or NuclearPlant.origin(data)
	-- All of it is ready before anything of the map is touched.
	local model, missing = NuclearPlant.assemble(data, imported(), at, task.wait)
	if missing > 0 then
		model:Destroy()
		error(missing .. " meshes are not in the place: import all the files of mallas/ first")
	end
	local keep = Instance.new("Folder")
	keep.Name = KEPT
	keep.Parent = ServerStorage
	local ok, problem = pcall(function()
		clear(at, data.ground, shape(at, data.ground, keep), keep)
	end)
	if not ok then
		model:Destroy()
		NuclearPlant.restore()
		error("The map is as it was. " .. tostring(problem))
	end
	if where then -- Away from the lake of the map: with its own water.
		local water = ghost("ToxicWater", at * CFrame.new(data.lake[1], data.lake[2], data.lake[3]), Vector3.new(460, 1, 380))
		water.Material, water.Color, water.Transparency = Enum.Material.Neon, Color3.fromRGB(58, 132, 12), 0.25
		water.Parent = model
	end
	local doors = script:FindFirstChild("NuclearPlantDoors")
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
	print(NAME .. ": ready at", at.Position)
	return model
end

function NuclearPlant.restore()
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
function NuclearPlant.containers(props: Instance): number
	local model = workspace:FindFirstChild(NAME)
	assert(model, "NuclearPlant.build() first")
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

return NuclearPlant
