--[[
	Pueblo: coloca en el pueblo las piezas de Blender y le da las texturas nuevas al resto. Es PuebloInstalador, cambiado para que
	reciba las mallas y las imágenes ya subidas en vez de buscarlas en lo importado a mano.

	No borra nada: las piezas viejas se quedan donde están, invisibles, con sus colisiones, etiquetas y luces. restore() lo deshace.
	La fuente destrozada no se toca. Tampoco los interiores, los puntos de NPC, la tienda ni la bóveda.
]]

local Collection = game:GetService("CollectionService")
local Storage = game:GetService("ServerStorage")
local MaterialService = game:GetService("MaterialService")

local Texturas = require(script.Parent.Texturas)

local Pueblo = {}

local C, V, R = CFrame.new, Vector3.new, function(x, y, z) return CFrame.Angles(math.rad(x), math.rad(y), math.rad(z)) end
local FOLDER, KIT = "PuebloDetalle", "PuebloPiezas"
local SAVED = "Pueblo_" -- Prefijo de los atributos donde se guarda cómo era cada parte.

-- La puerta de cada casa dice cuál es.
local DOORS = { "8A3C32", "4E706A", "B48E4A", "465C7A", "5C6040" }
-- Studs por repetición de cada textura.
local TILES = { Brick = 5.4, Plaster = 9, Concrete = 12, Slate = 9, RoofShingles = 9, Wood = 5, WoodPlanks = 6,
	Grass = 12, Ground = 9, CorrodedMetal = 8, Fabric = 4 }
-- Materiales de cosas finas o transparentes: no proyectan sombra.
local NO_SHADOW = { Vidrio = true, Follaje = true, Fruto = true }
-- Interiores y lugares donde los muebles se quedan como están.
local KEEP_INSIDE = { Inside = true, Hall = true, WorldMap = true, ArrivalPlaza = true }

------------------------------------------------------------------------------- Guardar y volver

local function change(p, property, value)
	local name = SAVED .. property
	if p:GetAttribute(name) == nil then
		p:SetAttribute(name, p[property])
	end
	p[property] = value
end

local function hide(p, passable)
	if not p:IsA("BasePart") or p.Transparency >= 1 then
		return
	end
	change(p, "Transparency", 1)
	change(p, "CastShadow", false)
	if passable and p.CanCollide then
		change(p, "CanCollide", false)
	end
	for _, child in p:GetChildren() do
		if child:IsA("Decal") or child:IsA("Texture") then
			change(child, "Transparency", 1)
		elseif child:IsA("SurfaceGui") then
			change(child, "Enabled", false)
		end
	end
end

function Pueblo.busca()
	for _, m in workspace:GetDescendants() do
		if m.Name == "Town" and m:FindFirstChild("Square") and m:FindFirstChild("Farm") then
			return m
		end
	end
	return nil
end

local function findTown()
	return Pueblo.busca() or error("No encuentro el pueblo (Town) en Workspace")
end

function Pueblo.restore()
	local town = findTown()
	local old = town:FindFirstChild(FOLDER)
	if old then
		old:Destroy()
	end
	local count = 0
	for _, p in town:GetDescendants() do
		local touched = false
		for _, property in { "Transparency", "CastShadow", "CanCollide", "Enabled", "MaterialVariant", "Color" } do
			local value = p:GetAttribute(SAVED .. property)
			if value ~= nil then
				p[property] = value
				p:SetAttribute(SAVED .. property, nil)
				touched = true
			end
		end
		count += touched and 1 or 0
	end
	print(("Pueblo: %d partes como estaban"):format(count))
	return count
end

------------------------------------------------------------------------------- Lo importado

-- "Casa1__Frente__Revoque__E6C3B2__2": pieza, bloque, material, tinte y trozo.
local function parse(name)
	local words = string.split(name, "__")
	local tint = words[4] and #words[4] == 6 and words[4]:match("^%x+$")
	return words[1], words[2], words[3], tint or nil
end

local function try(f)
	return (pcall(f))
end

local function surface(p, maps, images)
	local ids = {}
	for map, picture in maps do
		ids[map] = images[picture]
	end
	return Texturas.piel(p, ids)
end

-- Las piezas, montadas y en el origen. Devuelve el kit y los nombres de las mallas que faltan.
function Pueblo.kit(data, meshes, images)
	local kit, missing = Instance.new("Folder"), {}
	kit.Name = KIT
	for name, info in data.meshes do
		local source = meshes[name]
		if not source then
			table.insert(missing, name)
			continue
		end
		local asset, tag, material, tint = parse(name)
		local p = source:Clone()
		p:ClearAllChildren()
		p.Name = material
		p:SetAttribute("PuebloPieza", true)
		p.Size = V(info.s[1], info.s[2], info.s[3])
		p.CFrame = C(info.c[1], info.c[2], info.c[3])
		p.Anchored = true
		p.CanCollide, p.CanTouch, p.CanQuery = false, false, false
		p.CastShadow = not NO_SHADOW[material]
		try(function() p.CollisionFidelity = Enum.CollisionFidelity.Box end)
		try(function() p.RenderFidelity = Enum.RenderFidelity.Automatic end)
		try(function() p.DoubleSided = true end) -- Hojas, cristales y canalones se ven por las dos caras.
		local look = surface(p, data.looks[material], images)
		if tint and look then
			try(function() look.Color = Color3.fromHex(tint) end)
		elseif tint then
			p.Color = Color3.fromHex(tint) -- Su imagen aún no está subida: al menos, su color.
		end
		if look and (material == "Follaje" or material == "Vidrio") then
			try(function() look.AlphaMode = Enum.AlphaMode.Transparency end)
		end
		-- Cada bloque (fachada, agua del tejado, porche...) es un Model aparte.
		local model = kit:FindFirstChild(asset)
		if not model then
			model = Instance.new("Model")
			model.Name = asset
			model.WorldPivot = CFrame.new()
			model.Parent = kit
		end
		local block = model:FindFirstChild(tag)
		if not block then
			block = Instance.new("Model")
			block.Name = tag
			block.Parent = model
		end
		p.Parent = block
	end
	return kit, missing
end

------------------------------------------------------------------------------- Colocar

local function place(kit, folder, asset, at, scale)
	local source = assert(kit:FindFirstChild(asset), "Falta la pieza " .. asset .. " en lo importado")
	local m = source:Clone()
	if math.abs(scale - 1) > 0.001 then
		m:ScaleTo(scale)
	end
	m:PivotTo(at)
	m:SetAttribute("Pieza", asset)
	m:SetAttribute("Escala", scale)
	m.Parent = folder
	return m
end

-- La luz de noche se enciende en la parte etiquetada: se pone una igual detrás del cristal nuevo.
local function glow(source, folder, at, size, shape)
	if not (source and source:HasTag("NightLight")) then
		return
	end
	local p = Instance.new("Part")
	p.Name = "LuzDeNoche"
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	if shape then
		p.Shape = shape
	end
	p.Size, p.CFrame = size, at
	p.Color, p.Material = source:GetAttribute("DayColor") or source.Color, Enum.Material.SmoothPlastic
	p:SetAttribute("NightColor", source:GetAttribute("NightColor"))
	Collection:AddTag(p, "NightLight")
	p.Parent = folder
end

local function inside(frame, p, x, z, low, high)
	local q = frame:PointToObjectSpace(p.Position)
	return math.abs(q.X) < x and math.abs(q.Z) < z and q.Y > low and q.Y < high, q
end

local function houseKind(door)
	local best, kind = math.huge, 1
	for i, hex in DOORS do
		local c, d = Color3.fromHex(hex), door:GetAttribute("BaseTint") or door.Color
		local far = (c.R - d.R) ^ 2 + (c.G - d.G) ^ 2 + (c.B - d.B) ^ 2
		if far < best then
			best, kind = far, i
		end
	end
	return kind
end

local HOUSE_KEEP = { Walls = true, Floor = true, Ceiling = true, Plinth = true }
local FINISH_KEEP = { Lining = true, Joists = true, AirReturn = true }
local GROWTH = { straw = true, leaf = true, sage = true }

local function around(town)
	local list = {}
	for _, name in { "Reclamation", "Architecture", "Weathering", "UrbanDetail" } do
		local root = town:FindFirstChild(name)
		if root then
			for _, p in root:GetDescendants() do
				if p:IsA("BasePart") and p.Transparency < 1 then
					local group, keep = p.Parent, false
					while group and group ~= root do
						keep = keep or FINISH_KEEP[group.Name] or false
						group = group.Parent
					end
					if not keep then
						table.insert(list, { p = p, root = name })
					end
				end
			end
		end
	end
	return list
end

local function house(kit, folder, town, m, near)
	local floor, door = m:FindFirstChild("Floor"), m:FindFirstChild("Door")
	if not (floor and door) then
		return false
	end
	local base = floor.CFrame * C(0, -0.1, 0)
	place(kit, folder, "Casa" .. houseKind(door), base, 1)
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") and p.Parent == m and not HOUSE_KEEP[p.Name] then
			hide(p)
		elseif p:IsA("BasePart") and p.Parent.Name == "Bush" then
			hide(p, true)
		end
	end
	for _, p in m:GetChildren() do
		if p.Name == "Glass" and p:HasTag("NightLight") then
			glow(p, folder, base * C(0, 15.2, 12.36), V(2.7, 3.1, 0.06))
		elseif p.Name == "Lamp" then
			glow(p, folder, base * C(-0.8, 7.55, 13.3), V(0.3, 0.42, 0.3))
		end
	end
	for _, e in near do
		local is, q = inside(base, e.p, 15.6, 17, -0.6, 26)
		if is and not (e.p.Name:find("^CanopyMesh") and q.Z > 15) and not (GROWTH[e.p.Name] and math.max(math.abs(q.X) / 14, math.abs(q.Z) / 13) > 1 and q.Y < 3) then
			local indoors = math.abs(q.X) < 11.8 and math.abs(q.Z) < 10.8 and q.Y < 11
			-- Dentro solo sobra lo que envolvía las ventanas viejas.
			if e.root ~= "UrbanDetail" and (not indoors or (e.p.Parent and e.p.Parent.Name == "Casement")) then
				hide(e.p, e.root == "Reclamation")
			end
		end
	end
	return true
end

local FARM_KEEP = { FarmerSpot = true, LampCord = true, LampShade = true, Bulb = true }

local function farm(kit, folder, town, m, near)
	local field = m:FindFirstChild("Field")
	if not field then
		return false
	end
	local base = field.CFrame * C(0, -0.12, 0)
	place(kit, folder, "Huerto", base, 1)
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") and not FARM_KEEP[p.Name] and inside(base, p, 27, 24, -4, 40) then
			hide(p)
		end
	end
	for _, e in near do
		if inside(base, e.p, 26.6, 23.6, -0.6, 26) and not e.p.Name:find("^CanopyMesh") then
			hide(e.p, e.root == "Reclamation")
		end
	end
	return true
end

-- Cada mueble de la calle: su pieza, y dónde queda su base según una de sus partes.
local STREET = {
	LampPost = function(m)
		local p = m:FindFirstChild("Base")
		if p then return "Farola", p.CFrame * C(0, -p.Size.Y / 2, 0), p.Size.Y / 1.2 end
	end,
	Bench = function(m)
		local p = m:FindFirstChild("Seat")
		if p then local s = p.Size.X / 7 return "Banco", p.CFrame * C(0, -1.7 * s, 0), s end
	end,
	Table = function(m)
		local p = m:FindFirstChild("Top")
		if p and m:FindFirstChild("Seat") then local s = p.Size.X / 7 return "Mesa", p.CFrame * C(0, -3 * s, 0), s end
	end,
	Stall = function(m)
		local p = m:FindFirstChild("CounterTop")
		if p then local s = p.Size.X / 12.2 return "Puesto", p.CFrame * C(0, -3.35 * s, -2.3 * s), s end
	end,
	Crate = function(m)
		local p = m:FindFirstChild("Box")
		if p then return "Caja", p.CFrame * C(0, -p.Size.Y / 2, 0), p.Size.Y / 3 end
	end,
	Barrel = function(m)
		local p, lid = m:FindFirstChild("Drum"), m:FindFirstChild("Lid")
		if not p then return end
		local up = p.CFrame.XVector -- Un cilindro: su alto va en X.
		if lid and (lid.Position - p.Position):Dot(up) < 0 then up = -up end
		local side = p.CFrame.ZVector
		local fire = false
		for _, q in m.Parent:GetChildren() do
			fire = fire or (q.Name == "Embers" and (q.Position - p.Position).Magnitude < 3.5)
		end
		return fire and "Hoguera" or "Barril", CFrame.fromMatrix(p.Position - up * p.Size.X / 2, up:Cross(side), up, side), p.Size.X / 3.6
	end,
	Planter = function(m)
		local p = m:FindFirstChild("Soil")
		if p and m:FindFirstChild("Seat") then local s = p.Size.X / 9.4 return "Jardinera", p.CFrame * C(0, -1.2 * s, 0), s end
	end,
}

-- Aquí van las mesas de armas, misiones, ropa y personalización: esos edificios conservan sus mesas.
local WITH_TABLES = { Missions = true, Armory = true, Workshop = true, GeneralStore = true }

local function skipped(m, town)
	local up = m.Parent
	while up and up ~= town do
		if KEEP_INSIDE[up.Name] or up.Name == FOLDER or (m.Name == "Table" and WITH_TABLES[up.Name]) then
			return true
		end
		up = up.Parent
	end
	return false
end

local CANVAS = { TornCanvas = true, Canvas = true, Flap = true, ["Torn hem"] = true, ["Dropped canvas"] = true,
	["Sagging canvas"] = true, Ivy = true, Tendril = true, Climber = true, ["Split timber"] = true, SplinteredTimber = true }

local function street(kit, folder, town, near)
	local count, stalls, posts = {}, {}, {}
	for _, m in town:GetDescendants() do
		local find = m:IsA("Model") and STREET[m.Name]
		if not find or skipped(m, town) then
			continue
		end
		local asset, at, scale = find(m)
		if not asset then
			continue
		end
		place(kit, folder, asset, at, scale)
		count[asset] = (count[asset] or 0) + 1
		for _, p in m:GetDescendants() do
			-- Las plantas del jardín y las cajas de los puestos tienen su propio modelo dentro.
			if p:IsA("BasePart") and (p.Parent == m or not p.Parent:IsA("Model") or p.Parent.Name == "Bush" and asset == "Jardinera") then
				hide(p)
			end
		end
		if asset == "Puesto" then
			table.insert(stalls, { at, scale })
			glow(m:FindFirstChild("Lantern"), folder, at * C(0, 7.42 * scale, 2.6 * scale), V(0.34, 0.5, 0.34) * scale)
		elseif asset == "Farola" then
			table.insert(posts, { at, scale })
			glow(m:FindFirstChild("Bulb"), folder, at * C(0, 13.1 * scale, 3 * scale), V(0.42, 0.42, 0.42) * scale, Enum.PartType.Ball)
		end
	end
	for _, e in near do
		local group = e.p.Parent and e.p.Parent.Name
		if group == "SlattedBack" or group == "Merchant" or group == "Harvest" or group == "LampControl" then
			hide(e.p)
		elseif e.root == "Reclamation" and CANVAS[e.p.Name] then
			for _, s in stalls do
				if (e.p.Position - s[1].Position).Magnitude < 16 and inside(s[1], e.p, 8.4 * s[2], 7.4 * s[2], -1, 12 * s[2]) then
					hide(e.p, true)
					break
				end
			end
		elseif e.root == "Reclamation" then
			for _, s in posts do
				if (e.p.Position - s[1].Position).Magnitude < 16 and inside(s[1], e.p, 0.9, 0.9, 1.4, 14) then
					hide(e.p, true)
					break
				end
			end
		end
	end
	return count
end

------------------------------------------------------------------------------- Texturas del resto

local MAPS = { "ColorMap", "NormalMap", "RoughnessMap", "MetalnessMap" }

local function textures(town, data, images)
	local ready = {}
	for name, tile in TILES do
		local maps, good = data.looks["T" .. name], true
		for _, picture in maps or {} do
			good = good and images[picture] ~= nil
		end
		if not maps or not good then
			warn("Pueblo: la textura " .. name .. " todavía no está subida; ese material se queda como estaba")
			continue
		end
		local id = "Pueblo_" .. name
		local variant = MaterialService:FindFirstChild(id) or Instance.new("MaterialVariant")
		variant.Name = id
		variant.BaseMaterial = Enum.Material[name]
		for _, map in MAPS do
			variant[map] = maps[map] and images[maps[map]] or ""
		end
		variant.StudsPerTile = tile
		if not variant.Parent then
			variant.Parent = MaterialService
			Texturas.ritmo()
		end
		ready[name] = id
	end
	-- La fuente y su entorno se quedan exactamente como estaban.
	local fountain = town.Square:FindFirstChild("Fountain")
	local center, reach = Vector3.zero, 0
	if fountain then
		local cf, size = fountain:GetBoundingBox()
		center, reach = cf.Position, math.max(size.X, size.Z) / 2 + 2
	end
	local folder, count = town:FindFirstChild(FOLDER), 0
	for _, p in town:GetDescendants() do
		if not p:IsA("BasePart") or p.Transparency >= 1 or p:IsDescendantOf(folder) then
			continue
		end
		local id = ready[p.Material.Name]
		if not id or (p.MaterialVariant ~= "" and not p.MaterialVariant:find("^Town_")) or p:HasTag("NightLight") then
			continue
		end
		local d = p.Position - center
		if fountain and (p:IsDescendantOf(fountain) or (V(d.X, 0, d.Z).Magnitude < reach and p.Size.Magnitude < reach * 2)) then
			continue
		end
		if p.MaterialVariant ~= "" and p:GetAttribute("BaseTint") then
			-- Las texturas anteriores llevaban el color aclarado; las nuevas usan el de la paleta, algo más claro en el hormigón.
			change(p, "Color", p:GetAttribute("BaseTint"):Lerp(Color3.fromHex("DEDCD5"), p.Material == Enum.Material.Concrete and 0.35 or 0.12))
		end
		change(p, "MaterialVariant", id)
		count += 1
	end
	return count
end

------------------------------------------------------------------------------- Instalar

function Pueblo.install(data, meshes, images)
	local town = findTown()
	local kit, missing = Pueblo.kit(data, meshes, images)
	assert(#missing == 0, #missing .. " mallas del pueblo no están cargadas")
	local old = Storage:FindFirstChild(KIT)
	if old then
		old:Destroy()
	end
	kit.Parent = Storage
	Pueblo.restore()
	local folder = Instance.new("Folder")
	folder.Name = FOLDER
	folder.Parent = town
	local near = around(town)
	local houses, farms = 0, 0
	for _, m in town:GetChildren() do
		if m.Name == "House" and house(kit, folder, town, m, near) then
			houses += 1
		elseif m.Name == "Farm" and farm(kit, folder, town, m, near) then
			farms += 1
		end
	end
	local count = street(kit, folder, town, near)
	local painted = textures(town, data, images)
	local words = {}
	for asset, n in count do
		table.insert(words, n .. " " .. asset)
	end
	table.sort(words)
	print(("Pueblo: %d casas, %d huerto, %s; %d partes con textura nueva"):format(houses, farms, table.concat(words, ", "), painted))
	return { houses = houses, farms = farms, street = count, painted = painted }
end

return Pueblo
