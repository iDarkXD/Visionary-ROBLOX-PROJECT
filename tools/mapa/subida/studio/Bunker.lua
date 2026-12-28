--[[
	Bunker: pone en el búnker, y en las piezas interactivas, las mallas de Blender. Es BunkerMeshes, cambiado para los datos nuevos
	(bunker.json, versión 2): cada malla va una sola vez aunque se use girada o con otro material.

	Las partes originales se quedan, sin verse: son las que se tocan y las que mueven las puertas, el ascensor, las compuertas y el
	misil. La malla de algo que se mueve va en su modelo, para que BunkerSystems se la lleve. apply() se puede repetir.

	Una puerta que el búnker del juego no tiene (data.copies) es una copia de otra suya, con su protocolo: BunkerSystems la
	encuentra por sus etiquetas. restore() la quita.
]]

local HttpService = game:GetService("HttpService")
local MaterialService = game:GetService("MaterialService")

local ROOM = "MeshRoom" -- Of the meshes, and of the parts that they replace.
local LOOK = "MeshOriginal" -- What a part was like.
local COPY = "MeshCopy" -- Of the doors that are new.

local Meshes = {}

------------------------------------------------------------------------------- What there is

local function setOf(model)
	return model:GetAttribute("MeshSet") or "Bunker"
end

-- model: nil for the bunker.
local function check(model)
	local run = game:GetService("RunService")
	assert(run:IsStudio() and not run:IsRunning(), "BunkerMeshes: only in edit mode.")
	if model then
		assert(model:GetAttribute("Pieces"), "BunkerMeshes: " .. model.Name .. " has no pieces with a number.")
		return model, game:GetService("ServerStorage")
	end
	local map = workspace:FindFirstChild("Map")
	local places = map and map:FindFirstChild("Places")
	model = places and places:FindFirstChild("Bunker")
	assert(model, "BunkerMeshes: Workspace.Map.Places.Bunker is not here.")
	assert(
		model:GetAttribute("Pieces"),
		"BunkerMeshes: this bunker is older. Do BunkerBuilder.restore() and install()."
	)
	return model, game:GetService("ServerStorage")
end

-- "1-3,7": 1, 2, 3 and 7.
local function eachOf(spans, visit)
	for first, last in string.gmatch(spans or "", "(%d+)%-?(%d*)") do
		for i = tonumber(first), tonumber(last) or tonumber(first) do
			visit(i)
		end
	end
end

------------------------------------------------------------------------------- The original parts

local function light(part, isOn)
	for _, child in ipairs(part:GetChildren()) do
		if child:IsA("SurfaceGui") or child:IsA("Light") then
			child.Enabled = isOn
		end
	end
end

local function hide(part, room, isGone)
	if not part:GetAttribute(LOOK) then
		-- The quality of the graphics must not show it again.
		local isDetail = part:HasTag("NV_UrbanDetail")
		part:SetAttribute(
			LOOK,
			HttpService:JSONEncode({ part.Transparency, part.CastShadow, part.CanCollide, part.CanQuery, isDetail })
		)
		part:RemoveTag("NV_UrbanDetail")
	end
	part:SetAttribute(ROOM, room)
	part.Transparency = 1
	part.CastShadow = false
	if isGone then
		part.CanCollide, part.CanQuery = false, false
		light(part, false)
	end
end

local function moveBy(part, base, from, to)
	if not part:GetAttribute("MeshHome") then
		part:SetAttribute("MeshHome", part.CFrame)
	end
	part.CFrame = base * to * from:Inverse() * base:Inverse() * part:GetAttribute("MeshHome")
end

local function show(part)
	local look = part:GetAttribute(LOOK)
	if look then
		if not part.CanCollide then
			light(part, true)
		end
		local isDetail
		part.Transparency, part.CastShadow, part.CanCollide, part.CanQuery, isDetail =
			table.unpack(HttpService:JSONDecode(look))
		if isDetail then
			part:AddTag("NV_UrbanDetail")
		end
	end
	if part:GetAttribute("MeshHome") then
		part.CFrame = part:GetAttribute("MeshHome")
	end
	if part:GetAttribute("MeshSize") then
		part.Size = part:GetAttribute("MeshSize")
	end
	for _, name in ipairs({ LOOK, ROOM, "MeshHome", "MeshSize" }) do
		part:SetAttribute(name, nil)
	end
end

-- room: nil for all.
local function clear(model, room)
	if not room then
		for _, thing in ipairs(model:GetDescendants()) do
			if thing:GetAttribute(COPY) then
				thing:Destroy()
			end
		end
	end
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			local mine = part:GetAttribute(ROOM)
			if mine and (not room or mine == room) then
				if part:GetAttribute("Piece") then
					show(part)
				else
					part:Destroy()
				end
			end
		end
	end
	for _, thing in ipairs(model:GetDescendants()) do
		if thing:IsA("Folder") and thing.Name == "Meshes" and #thing:GetChildren() == 0 then
			thing:Destroy()
		end
	end
end

------------------------------------------------------------------------------- The meshes

local function dress(mesh, size, data, room)
	mesh.Size = Vector3.new(size[1], size[2], size[3])
	-- A variant is only seen on the material that it was made for.
	local variant = data.v ~= "" and MaterialService:FindFirstChild(data.v, true)
	mesh.Material = variant and variant:IsA("MaterialVariant") and variant.BaseMaterial or Enum.Material[data.m]
	mesh.MaterialVariant = data.v
	if string.sub(data.v, 1, 3) == "NV_" then
		-- For the client to change its texture with the quality of the graphics.
		mesh:SetAttribute("NV_Surface", data.v)
		mesh:AddTag("NV_TownSurface")
	end
	mesh.Color = Color3.fromHex(data.k)
	mesh.Transparency = data.t
	mesh.TextureID = ""
	mesh.Anchored = true
	mesh.CanCollide, mesh.CanTouch, mesh.CanQuery = false, false, false
	mesh:SetAttribute(ROOM, room)
	for _, child in ipairs(mesh:GetChildren()) do
		child:Destroy() -- The materials of the file.
	end
end

-- The model that the meshes of a room go in, and the origin of their frames. Of BunkerProps, each room is a piece, and says
-- in Home where its main part was. Nothing, if that piece is not here.
local function homeOf(model, pieces, data)
	if setOf(model) == "Bunker" then
		return model, model.WorldPivot
	end
	local home
	for _, item in ipairs(data.items) do
		eachOf(item.r, function(i)
			home = home or pieces[i]
		end)
	end
	while home and not home:GetAttribute("Home") do
		home = home.Parent
	end
	if home then
		return home, home.PrimaryPart.CFrame * home:GetAttribute("Home"):Inverse()
	end
	return nil
end

-- "f" a mesh goes where the frame says; its middle, where c says from there.
local function meshOf(meshes, data, pair, room)
	local info = data.meshes[pair[1]]
	local mesh = meshes[pair[1]]:Clone()
	dress(mesh, info.s, data.looks[pair[2] + 1], room)
	return mesh, CFrame.new(info.c[1], info.c[2], info.c[3])
end

local function put(model, base, pieces, meshes, data, room)
	local folder = model:FindFirstChild("Meshes")
	if not folder then
		folder = Instance.new("Folder")
		folder.Name = "Meshes"
		folder.Parent = model
	end
	local count, mine = 0, {}
	for _, item in ipairs(data.rooms[room].items) do
		local frame = CFrame.new(table.unpack(item.f))
		local owner = folder
		if item.l then
			owner = pieces[item.l].Parent
		end
		eachOf(item.r, function(i)
			if item.h then
				moveBy(pieces[i], base, CFrame.new(table.unpack(item.h)), frame)
			end
			if item.n then
				hide(pieces[i], room)
			end
		end)
		for _, pair in ipairs(item.n or {}) do
			local mesh, middle = meshOf(meshes, data, pair, room)
			mesh.CFrame = base * frame * middle
			if not item.r and not item.b and not item.q then
				mesh.CanCollide, mesh.CanQuery = true, true -- New: it has no part to touch.
			end
			mesh.Parent = owner
			count += 1
		end
	end
	eachOf(data.rooms[room].mine, function(i)
		mine[i] = true
	end)
	eachOf(data.all[room], function(i) -- What was erased in Blender.
		if not mine[i] then
			hide(pieces[i], room, true)
		end
	end)
	return count
end

------------------------------------------------------------------------------- What the bunker of the game does not have

-- Another door like one that there is. Its parts have their number plus copy.more, and go in pieces.
local function copyDoor(base, pieces, copy)
	local door = pieces[copy.of]
	while door and not door:HasTag("BunkerDoor") do
		door = door.Parent
	end
	assert(door, "Bunker: no encuentro la puerta que hay que copiar para " .. copy.name .. ".")
	local new = door:Clone()
	new.Name = copy.name
	new:SetAttribute(COPY, true)
	local function step(frame)
		return base * CFrame.new(table.unpack(frame)) * base:Inverse()
	end
	local pivot = step(copy.f) * door:GetPivot()
	for _, part in ipairs(new:GetDescendants()) do
		if part:IsA("BasePart") then
			local frame, above = copy.f, part.Parent
			while above ~= new do
				if above:HasTag("BunkerSwitch") then
					frame = above:GetAttribute("IsInside") and copy.inside or copy.outside
				end
				above = above.Parent
			end
			part.CFrame = step(frame) * part.CFrame
			local piece = part:GetAttribute("Piece")
			if piece then
				part:SetAttribute("Piece", piece + copy.more)
				pieces[piece + copy.more] = part
			end
		end
	end
	new.WorldPivot = pivot
	new.Parent = door.Parent
end

-- The end of a wall that is at "at" goes to "to": so its part does not shut what its mesh leaves open.
local function shorten(base, pieces, data)
	local at, to = base * Vector3.new(table.unpack(data.at)), base * Vector3.new(table.unpack(data.to))
	eachOf(data.r, function(i)
		local part = pieces[i]
		local size, frame = part.Size, part.CFrame
		local a, b = frame:PointToObjectSpace(at), frame:PointToObjectSpace(to)
		if math.abs(a.X) > size.X / 2 + 0.1 or math.abs(a.Y) > size.Y / 2 + 0.1 or math.abs(a.Z) > size.Z / 2 + 0.1 then
			return
		end
		local isLong = size.X >= size.Z
		local axis = isLong and Vector3.new(1, 0, 0) or Vector3.new(0, 0, 1)
		local half = (isLong and size.X or size.Z) / 2
		local side = a:Dot(axis) > 0 and 1 or -1
		local cut = half - side * b:Dot(axis)
		if cut <= 0 or cut >= 2 * half then
			return
		end
		part:SetAttribute("MeshHome", part:GetAttribute("MeshHome") or frame)
		part:SetAttribute("MeshSize", size)
		part.Size = size - axis * cut
		part.CFrame = frame * CFrame.new(axis * (-side * cut / 2))
	end)
end

------------------------------------------------------------------------------- In Studio

-- target: the model whose meshes they are, or nil for the bunker. Returns how many rooms and how many meshes.
function Meshes.apply(target, data, meshes, tell)
	local model = check(target)
	assert(data.set == setOf(model), "Bunker: these meshes are of " .. data.set .. ", not of " .. model.Name .. ".")
	assert(data.pieces == model:GetAttribute("Pieces"), "Bunker: these meshes are of another version of " .. model.Name .. ".")
	local missing = 0
	for id in pairs(data.meshes) do
		missing += meshes[id] and 0 or 1
	end
	assert(missing == 0, missing .. " mallas no están cargadas")
	local bare = {}
	for _, look in ipairs(data.looks) do
		if look.v ~= "" and not bare[look.v] and not MaterialService:FindFirstChild(look.v, true) then
			bare[look.v] = true
			warn("Bunker: " .. look.v .. " no está en MaterialService: se verá su material básico.")
		end
	end
	clear(model)
	local pieces = {}
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") and part:GetAttribute("Piece") then
			pieces[part:GetAttribute("Piece")] = part
		end
	end
	local names = {}
	for room in pairs(data.rooms) do
		table.insert(names, room)
	end
	table.sort(names)
	for _, copy in ipairs(data.copies or {}) do
		copyDoor(model.WorldPivot, pieces, copy)
	end
	local done, count = 0, 0
	for i, room in ipairs(names) do
		local home, base = homeOf(model, pieces, data.rooms[room])
		if home then
			count += put(home, base, pieces, meshes, data, room)
			done += 1
		end
		if tell then
			tell(i, #names)
		end
		task.wait()
	end
	for _, wall in ipairs(data.shorter or {}) do
		shorten(model.WorldPivot, pieces, wall)
	end
	return done, count
end

-- A room by itself, for looking at it: only its meshes. Returns the model and how many meshes are not loaded.
function Meshes.room(data, meshes, room)
	local model, missing = Instance.new("Model"), 0
	model.Name = room
	for _, item in ipairs(data.rooms[room].items) do
		for _, pair in ipairs(item.n or {}) do
			if meshes[pair[1]] then
				local mesh, middle = meshOf(meshes, data, pair, room)
				mesh.CFrame = CFrame.new(table.unpack(item.f)) * middle
				mesh.Parent = model
			else
				missing += 1
			end
		end
	end
	return model, missing
end

function Meshes.restore(target)
	clear((check(target)))
end

return Meshes
