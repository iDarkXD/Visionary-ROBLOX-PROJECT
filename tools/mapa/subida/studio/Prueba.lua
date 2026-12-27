--[[
	Prueba: monta los lotes en un lugar que no es el juego, para recorrerlos. Cada sitio entero va en su parcela, alrededor de la placa de
	2048 studs de un lugar nuevo, con la entrada hacia el centro; lo pequeño, en filas a ras de suelo. Lo demás del lugar no se toca:
	quitar() borra lo suyo y devuelve el terreno.
]]

local ServerStorage = game:GetService("ServerStorage")

local Filas = require(script.Parent.Filas)

local Prueba = {}

Prueba.NOMBRE = "VisionaryPrueba"
Prueba.SUELOS = "VisionarySuelo"

local GIRO = math.pi / 2
-- El centro de cada sitio, y su suelo: desde y hasta, en studs del mundo.
local SITIOS = {
	base = { en = CFrame.new(0, 0, -1606) }, -- Su módulo ya pone el suyo.
	central = { en = CFrame.new(1964, 0, -340) * CFrame.Angles(0, -GIRO, 0), suelo = { Vector3.new(1024, -96, -1440), Vector3.new(2976, 0, 704) } },
	bunker = { en = CFrame.new(-2056, 0, 0) * CFrame.Angles(0, GIRO, 0), suelo = { Vector3.new(-2208, -8, -224), Vector3.new(-1024, 0, 224) } },
}
-- Dónde empieza la fila de los lotes pequeños.
local FILAS = {
	pueblo = Vector3.new(-960, 0.3, 120),
	mesas = Vector3.new(-960, 0.3, 230),
	zombis = Vector3.new(-960, 0.3, 280),
	mutaciones = Vector3.new(-760, 0.3, 280),
	piezas = Vector3.new(-960, 0.3, 340),
}
local ANCHO = 780
local CELDA, TROZO = 4, 64

local function carpeta(padre, nombre)
	local f = padre:FindFirstChild(nombre)
	if not f then
		f = Instance.new("Folder")
		f.Name = nombre
		f.Parent = padre
	end
	return f
end

-- Rellena de tierra la parcela, guardando antes lo que hubiera.
local function allanar(lote, avisar)
	local suelo = SITIOS[lote].suelo
	if not suelo then
		return
	end
	local terreno, guarda = workspace.Terrain, Instance.new("Folder")
	guarda.Name = lote
	guarda.Parent = carpeta(ServerStorage, Prueba.SUELOS)
	local a, b = suelo[1], suelo[2]
	local paso = TROZO * CELDA
	for x = a.X, b.X - 1, paso do
		avisar("Poniendo el suelo")
		for z = a.Z, b.Z - 1, paso do
			local x2, z2 = math.min(x + paso, b.X), math.min(z + paso, b.Z)
			-- Una celda más por cada lado, cuente o no la última: por eso devolver() va del último trozo al primero.
			local desde = Vector3.new(x // CELDA, a.Y // CELDA, z // CELDA)
			local copia = terreno:CopyRegion(Region3int16.new(Vector3int16.new(desde.X, desde.Y, desde.Z),
				Vector3int16.new(x2 // CELDA, b.Y // CELDA, z2 // CELDA)))
			copia:SetAttribute("Esquina", desde)
			copia.Parent = guarda
			terreno:FillBlock(CFrame.new((x + x2) / 2, (a.Y + b.Y) / 2, (z + z2) / 2), Vector3.new(x2 - x, b.Y - a.Y, z2 - z), Enum.Material.Ground)
		end
		task.wait()
	end
end

local function devolver(lote)
	local todos = ServerStorage:FindFirstChild(Prueba.SUELOS)
	local guarda = todos and todos:FindFirstChild(lote)
	if not guarda then
		return
	end
	local copias = guarda:GetChildren()
	for i = #copias, 1, -1 do
		local copia = copias[i]
		local e = copia:GetAttribute("Esquina")
		workspace.Terrain:PasteRegion(copia, Vector3int16.new(e.X, e.Y, e.Z), true)
		if i % 8 == 0 then
			task.wait()
		end
	end
	guarda:Destroy()
	if #todos:GetChildren() == 0 then
		todos:Destroy()
	end
end

-- La base o la central, con su propio módulo: así abren sus puertas y suben sus ascensores al jugar.
function Prueba.modulo(lote, modulo, avisar)
	Prueba.quitar(lote, modulo)
	allanar(lote, avisar)
	avisar("Armando el sitio entero: tarda un poco")
	modulo.build(SITIOS[lote].en)
end

-- El búnker, por salas. bloques: lo que se pisa y lo que para, que en el juego real son sus piezas de siempre.
function Prueba.bunker(salas, bloques, avisar)
	Prueba.quitar("bunker")
	allanar("bunker", avisar)
	local en, casa = SITIOS.bunker.en, Instance.new("Model")
	casa.Name = "Búnker"
	casa.Parent = carpeta(carpeta(workspace, Prueba.NOMBRE), "bunker")
	for i, sala in ipairs(salas) do
		for _, p in ipairs(sala:GetChildren()) do
			p.CFrame = en * p.CFrame
		end
		sala.Parent = casa
		avisar(("Colocando las salas: %d de %d"):format(i, #salas))
		task.wait()
	end
	local grupo
	for i, b in ipairs(bloques) do
		if i % 1000 == 1 then
			if grupo then
				grupo.Parent = casa
				avisar(("Poniendo sus bloques: %d de %d"):format(i, #bloques))
				task.wait()
			end
			grupo = Instance.new("Folder")
			grupo.Name = "Bloques"
		end
		local p = Instance.new("Part")
		p.Name = "Bloque"
		p.Anchored, p.Transparency, p.CastShadow, p.CanTouch = true, 1, false, false
		p.Size = Vector3.new(b[4], b[5], b[6])
		p.CFrame = en * (b[7] and CFrame.new(b[1], b[2], b[3], b[7], b[8], b[9], b[10], b[11], b[12], b[13], b[14], b[15]) or CFrame.new(b[1], b[2], b[3]))
		p.Parent = grupo
	end
	if grupo then
		grupo.Parent = casa
	end
	return #salas
end

-- Lo pequeño, en filas a ras de suelo. macizo: que además no se pueda atravesar.
function Prueba.filas(lote, titulo, modelos, macizo, avisar)
	Prueba.quitar(lote)
	local casa = carpeta(carpeta(workspace, Prueba.NOMBRE), lote)
	if macizo then
		for _, m in ipairs(modelos) do
			for _, p in ipairs(m:GetDescendants()) do
				if p:IsA("MeshPart") then
					-- Con su forma: la caja taparía la puerta de las casas. Solo Studio deja cambiarlo.
					pcall(function()
						p.CollisionFidelity = Enum.CollisionFidelity.PreciseConvexDecomposition
					end)
					p.CanCollide = true
				end
			end
		end
	end
	return Filas.colocar(casa, { { titulo, modelos } }, FILAS[lote], ANCHO, avisar)
end

-- modulo: el de la base o la central. Devuelve si había algo.
function Prueba.quitar(lote, modulo)
	local todo = workspace:FindFirstChild(Prueba.NOMBRE)
	local casa = todo and todo:FindFirstChild(lote)
	if casa then
		casa:Destroy()
	end
	if todo and #todo:GetChildren() == 0 then
		todo:Destroy()
	end
	if modulo then
		modulo.restore()
	end
	devolver(lote)
	return casa ~= nil
end

return Prueba
