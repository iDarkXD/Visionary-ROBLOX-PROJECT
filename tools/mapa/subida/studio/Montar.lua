--[[
	Montar (herramienta de Studio, el juego no la ejecuta). Trae de Roblox los modelos que subió la ventana y los monta por lotes.
	Lo normal es usar el botón "Montar el mapa" del plugin.

		cargar(lote)      los trae a ServerStorage.VisionaryMapa y comprueba sus medidas. No toca el juego.
		materiales(lotes) crea en MaterialService solo los materiales que usan esos lotes.
		filas(lotes)      los pone en filas, con su nombre, encima del mapa.
		poner(lote)       lo monta en el juego. quitar(lote) lo deja como estaba.

	En un lugar que no es el juego (dePrueba), poner lo monta entero en su propia parcela: ver Prueba.
]]

local AssetService = game:GetService("AssetService")
local HttpService = game:GetService("HttpService")
local InsertService = game:GetService("InsertService")
local MaterialService = game:GetService("MaterialService")
local ServerStorage = game:GetService("ServerStorage")

local root = script.Parent
local Bunker = require(root.Bunker)
local Criaturas = require(root.Criaturas)
local Filas = require(root.Filas)
local Lugares = require(root.Lugares)
local Prueba = require(root.Prueba)
local Pueblo = require(root.Pueblo)
local TableBuilder = require(root.TableBuilder)
local TableData = require(root.TableData)
local Texturas = require(root.Texturas)

local M = {}

M.LOTES = { "pueblo", "mesas", "piezas", "base", "central", "bunker", "campamento", "cantera", "coliseo", "radio", "zombis", "mutaciones" }
M.A_LA_VEZ = 3 -- modelos que se piden a la vez
M.ESPERA = 120 -- segundos que se espera a Roblox por cada modelo
M.parar = false

local CASA, CRIATURAS, ANTERIOR = "VisionaryMapa", "VisionaryCriaturas", "VisionaryAnterior"
local MODULOS = { base = "AirBase", central = "NuclearPlant" }

local function nada() end

local function folder(parent, name)
	local f = parent:FindFirstChild(name)
	if not f then
		f = Instance.new("Folder")
		f.Name = name
		f.Parent = parent
	end
	return f
end

local function leer(caja)
	local trozos, texto = caja:GetChildren(), {}
	table.sort(trozos, function(a, b)
		return a.Name < b.Name
	end)
	for _, t in ipairs(trozos) do
		table.insert(texto, t.Value)
	end
	return HttpService:JSONDecode(table.concat(texto))
end

M.subido = leer(root.Datos.subido)

local leidos = {}
local function datosDe(lote)
	if not leidos[lote] then
		leidos[lote] = MODULOS[lote] and require(root[MODULOS[lote]]).data() or leer(root.Datos[lote])
	end
	return leidos[lote]
end

------------------------------------------------------------------------------- Traer de Roblox

local function pedir(id)
	local r = {}
	task.spawn(function()
		local ok, res = pcall(function()
			return AssetService:LoadAssetAsync(id)
		end)
		if not ok then
			local primero = tostring(res)
			ok, res = pcall(function()
				return InsertService:LoadAsset(id)
			end)
			res = ok and res or primero
		end
		r.ok, r.res, r.fin = ok, res, true
	end)
	local limite = os.clock() + M.ESPERA
	while not r.fin and os.clock() < limite do
		task.wait(0.05)
	end
	if not r.fin then
		error("Roblox no lo entregó en " .. M.ESPERA .. " s", 0)
	elseif not r.ok then
		error(tostring(r.res), 0)
	end
	return r.res
end

-- El nombre de la malla lo puede llevar ella o el modelo que la envuelve.
local function nombreDe(parte, buscadas)
	local paso = parte
	while paso do
		if buscadas[paso.Name] then
			return paso.Name
		end
		paso = paso.Parent
	end
	return nil
end

-- Cómo llegó una malla: nil si bien, o qué le pasa. El tamaño da igual, porque se le pone el suyo; la forma, no.
local function defecto(parte, medida)
	local s, c = medida.s, medida.c
	local es, debe = parte.Size, Vector3.new(s[1], s[2], s[3])
	local escala, margen = es.Magnitude / debe.Magnitude, debe.Magnitude * 0.03 + 0.05
	if (es / escala - debe).Magnitude > margen then
		return "llegó girada o deformada"
	end
	-- Una media vuelta no cambia la medida, pero sí el lado en que está.
	if (parte.Position / escala - Vector3.new(c[1], c[2], c[3])).Magnitude > margen then
		return "llegó fuera de su sitio, quizá con media vuelta"
	end
	return nil
end

local function cargarArchivo(lote, archivo, medidas)
	local casa = folder(folder(ServerStorage, CASA), lote)
	local nombre = archivo.archivo
	local hay = casa:FindFirstChild(nombre)
	if hay and hay:GetAttribute("Id") == archivo.id then
		return
	end
	local buscadas, faltan = {}, 0
	for _, n in ipairs(archivo.mallas) do
		buscadas[n] = medidas[n] and true -- Las que un arreglo dejó sin uso no hacen falta.
	end
	local traido = pedir(archivo.id)
	local nuevo, malas = Instance.new("Folder"), {}
	nuevo.Name = nombre
	for _, d in ipairs(traido:GetDescendants()) do
		if d:IsA("MeshPart") then
			local n = nombreDe(d, buscadas)
			if n then
				buscadas[n] = nil
				local mal = defecto(d, medidas[n])
				if mal then
					table.insert(malas, n .. " " .. mal)
				end
				local copia = d:Clone()
				copia:ClearAllChildren()
				copia.Name = n
				copia.Anchored = true
				copia.Parent = nuevo
			end
		end
	end
	traido:Destroy()
	for _ in pairs(buscadas) do
		faltan += 1
	end
	if faltan > 0 or #malas > 0 then
		nuevo:Destroy()
		error(faltan > 0 and faltan .. " mallas no vinieron en el modelo" or #malas .. " mallas mal: " .. malas[1], 0)
	end
	if hay then
		hay:Destroy()
	end
	nuevo:SetAttribute("Id", archivo.id)
	nuevo.Parent = casa
end

-- avisar(texto) es opcional. Devuelve cuántos archivos hay cargados y la lista de fallos.
function M.cargar(lote, avisar)
	avisar = avisar or nada
	M.parar = false
	local cola, medidas, fallos = M.subido.modelos[lote] or {}, datosDe(lote).meshes, {}
	local siguiente, vivos, vistos, bien = 1, 0, 0, 0
	for _ = 1, math.min(M.A_LA_VEZ, #cola) do
		vivos += 1
		task.spawn(function()
			while siguiente <= #cola and not M.parar do
				local archivo = cola[siguiente]
				siguiente += 1
				local ok, err = pcall(cargarArchivo, lote, archivo, medidas)
				if ok then
					bien += 1
				else
					table.insert(fallos, lote .. "/" .. archivo.archivo .. ": " .. tostring(err))
				end
				vistos += 1
				avisar(("%s: %d de %d"):format(M.subido.nombres[lote], vistos, #cola))
				task.wait()
			end
			vivos -= 1
		end)
	end
	while vivos > 0 do
		task.wait(0.1)
	end
	for _, f in ipairs(fallos) do
		warn("Visionary: " .. f)
	end
	return bien, fallos
end

-- Las mallas cargadas de un lote, por su nombre.
local function mallasDe(lote)
	local todas = {}
	local casa = ServerStorage:FindFirstChild(CASA)
	casa = casa and casa:FindFirstChild(lote)
	for _, archivo in ipairs(casa and casa:GetChildren() or {}) do
		for _, malla in ipairs(archivo:GetChildren()) do
			todas[malla.Name] = malla
		end
	end
	return todas
end

------------------------------------------------------------------------------- Materiales

-- Solo los que usan esos lotes: todos los jugadores los reciben al entrar. Devuelve las variantes.
function M.materiales(lotes, avisar)
	Texturas.fallos = 0
	local quiero, hechas = {}, {}
	for _, lote in ipairs(lotes) do
		quiero[lote] = true
	end
	for _, m in ipairs(leer(root.Datos.materiales)) do
		local usa = false
		for _, lote in ipairs(m.lotes) do
			usa = usa or quiero[lote] or false
		end
		if usa then
			local v = MaterialService:FindFirstChild(m.n, true)
			if not v then
				v = Instance.new("MaterialVariant")
				v.Name = m.n
			end
			v.BaseMaterial = Enum.Material[m.base]
			v.StudsPerTile = m.studs
			v.MaterialPattern = m.org and Enum.MaterialPattern.Organic or Enum.MaterialPattern.Regular
			for _, mapa in ipairs({ "ColorMap", "NormalMap", "RoughnessMap", "MetalnessMap" }) do
				v[mapa] = m[mapa] and ("rbxassetid://%d"):format(m[mapa]) or ""
			end
			v.MetalnessMap = v:GetAttribute("Metal") or v.MetalnessMap
			if not v.Parent then
				v.Parent = MaterialService
				Texturas.ritmo(avisar)
			end
			table.insert(hechas, v)
		end
	end
	return hechas
end

------------------------------------------------------------------------------- Lo que se arma igual en las filas y en el juego

-- Los bloques de una mesa, como los espera TableBuilder.
local function mesa(nombre, mallas)
	local datos, modelo, faltan = datosDe("mesas"), Instance.new("Model"), 0
	modelo.Name = nombre
	for pieza, p in pairs(TableData.Tables[nombre].pieces) do
		local medida = datos.meshes[pieza]
		if mallas[pieza] and medida then
			local parte, r = mallas[pieza]:Clone(), medida.r
			parte.Size = Vector3.new(medida.s[1], medida.s[2], medida.s[3])
			parte.CFrame = CFrame.new(p[1], p[2], p[3], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9])
			if pieza:match("^%a+__%a+__(%a+)") == "print" then
				parte.TextureID = M.subido.imagenes.Mesas_Atlas or ""
			end
			parte.Parent = modelo
		else
			faltan += 1
		end
	end
	return modelo, faltan
end

-- Del búnker, lo que no toca a lo demás: las rocas y los árboles van sobre la montaña del juego, y el satélite, en órbita.
local SUELTAS = { ["00 Exterior/Rocas y árboles"] = true, ["00 Exterior/Helios en órbita"] = true }

-- sueltas: el búnker, sala a sala y sin lo que va sobre la montaña del juego.
local function modelosDe(lote, avisar, sueltas)
	local mallas, datos, modelos = mallasDe(lote), datosDe(lote), {}
	if not next(mallas) then
		return modelos
	end
	if lote == "pueblo" then
		modelos = Pueblo.kit(datos, mallas, M.subido.imagenes):GetChildren()
	elseif lote == "mesas" then
		for nombre in pairs(TableData.Tables) do
			local modelo = mesa(nombre, mallas)
			for _, parte in ipairs(modelo:GetChildren()) do
				local aspecto = TableData.Looks[parte.Name:match("^%a+__%a+__(%a+)")]
				parte.Material = Enum.Material[aspecto.material]
				if aspecto.variant and MaterialService:FindFirstChild(aspecto.variant, true) then
					parte.MaterialVariant = aspecto.variant
				end
				parte.Color = Color3.fromHex(aspecto.tint)
			end
			table.insert(modelos, modelo)
		end
	elseif lote == "piezas" or lote == "bunker" then
		-- El búnker sale entero: suelta, cada sala son paredes sin techo o escaleras en el aire.
		local entero = Instance.new("Model")
		entero.Name = "Búnker entero"
		for sala in pairs(datos.rooms) do
			if sueltas and sala == "00 Exterior/Rocas y árboles" then
				continue
			end
			local modelo = Bunker.room(datos, mallas, sala)
			if not sueltas and lote == "bunker" and not SUELTAS[sala] then
				modelo.Parent = entero
			else
				table.insert(modelos, modelo)
			end
			avisar("Armando " .. sala)
			task.wait()
		end
		if #entero:GetChildren() > 0 then
			table.insert(modelos, entero)
		end
	elseif Lugares.NOMBRES[lote] then
		local todo = Lugares.armar(lote, datos, mallas, M.subido.fotos, CFrame.new(), false, avisar, task.wait)
		todo.Name = M.subido.nombres[lote]
		table.insert(modelos, todo)
	elseif MODULOS[lote] then
		-- Entera, con sus puertas, sus escaleras de mano y sus bloques de choque: igual que quedará en el juego.
		avisar("Armando " .. M.subido.nombres[lote])
		local todo = require(root[MODULOS[lote]]).assemble(datos, mallas, CFrame.new(), task.wait)
		todo.Name = M.subido.nombres[lote] .. " entera"
		table.insert(modelos, todo)
	else
		for nombre in pairs(datos.creatures) do
			local criatura = Criaturas.hacer(nombre, datos, mallas, M.subido.imagenes)
			if criatura then
				table.insert(modelos, criatura)
			end
		end
	end
	return modelos
end

function M.filas(lotes, avisar)
	avisar = avisar or nada
	local variantes, secciones = M.materiales(lotes, avisar), {}
	for _, lote in ipairs(lotes) do
		local modelos = modelosDe(lote, avisar)
		if #modelos > 0 then
			table.insert(secciones, { M.subido.nombres[lote], modelos })
		end
	end
	local n = Filas.poner(secciones, avisar)
	Filas.materiales(variantes)
	return n, #variantes
end

M.quitarFilas = Filas.quitar
M.reintentar = function(elegido, avisar)
	return Texturas.reintentar(elegido, M.subido.imagenes, avisar)
end
M.texturas = Texturas.resumen

------------------------------------------------------------------------------- En el juego

local function completo(lote)
	local mallas, faltan = mallasDe(lote), 0
	for nombre in pairs(datosDe(lote).meshes) do
		faltan += mallas[nombre] and 0 or 1
	end
	assert(faltan == 0, ("Faltan %d mallas de %s: tiene que estar todo subido y cargado"):format(faltan, M.subido.nombres[lote]))
	return mallas
end

local function piezas()
	local p = ServerStorage:FindFirstChild("InteractiveProps")
	assert(p, "No encuentro ServerStorage.InteractiveProps")
	return p
end

local function criaturas(lote)
	local mallas, n = completo(lote), 0
	local casa = folder(ServerStorage, CRIATURAS)
	for nombre in pairs(datosDe(lote).creatures) do
		local vieja = casa:FindFirstChild(nombre)
		if vieja then
			vieja:Destroy()
		end
		Criaturas.hacer(nombre, datosDe(lote), mallas, M.subido.imagenes).Parent = casa
		n += 1
	end
	return n .. " modelos en ServerStorage." .. CRIATURAS
end

-- AirBase y NuclearPlant son módulos del juego: se dejan en ServerStorage, con los ids de sus imágenes.
local function sitio(lote)
	completo(lote)
	local nombre = MODULOS[lote]
	assert(not workspace:FindFirstChild(nombre), nombre .. " ya está en el mapa: primero quítalo")
	local viejo = ServerStorage:FindFirstChild(nombre)
	if viejo then
		local guarda = folder(ServerStorage, ANTERIOR)
		if guarda:FindFirstChild(nombre) then
			viejo:Destroy()
		else
			viejo.Parent = guarda
		end
	end
	local modulo = root[nombre]:Clone()
	modulo.Parent = ServerStorage
	local M2 = require(modulo)
	M2.build()
	local props, n = ServerStorage:FindFirstChild("InteractiveProps"), 0
	if props then
		n = M2.containers(props)
	end
	return nombre .. " en su sitio, con " .. n .. " contenedores de botín"
end

-- Si aquí no hay nada del juego: ni su mapa, ni su pueblo, ni sus piezas.
function M.dePrueba()
	return not workspace:FindFirstChild("Map") and not Pueblo.busca() and not ServerStorage:FindFirstChild("InteractiveProps")
end

local NOTA = { pueblo = "casas y muebles de calle en fila", mesas = "mesas en fila", piezas = "piezas en fila", zombis = "zombis en fila", mutaciones = "mutaciones en fila" }

local function enPrueba(lote, avisar)
	completo(lote)
	if MODULOS[lote] then
		Prueba.modulo(lote, require(root[MODULOS[lote]]), avisar)
		return "entera, con sus puertas"
	end
	if Lugares.NOMBRES[lote] then
		local datos, n = datosDe(lote), 0
		Prueba.lugar(lote, function(en)
			local modelo, _, puestas = Lugares.armar(lote, datos, mallasDe(lote), M.subido.fotos, en, true, avisar, task.wait)
			n = puestas
			return modelo
		end, datos.water, #datos.leaves > 0 and root.PuertasDePrueba or nil, avisar)
		return ("entero, %d mallas"):format(n)
	end
	local modelos = modelosDe(lote, avisar, true)
	if lote == "bunker" then
		return ("entero, %d salas"):format(Prueba.bunker(modelos, leer(root.Datos.bunker_solidos).blocks, avisar))
	end
	Prueba.filas(lote, M.subido.nombres[lote], modelos, lote == "pueblo" or lote == "mesas" or lote == "piezas", avisar)
	return NOTA[lote]
end

-- Lo que al juego le falta para poder montar el lote, o nil.
function M.falta(lote)
	local mapa = workspace:FindFirstChild("Map")
	local sitios = mapa and mapa:FindFirstChild("Places")
	if lote == "pueblo" then
		return not Pueblo.busca() and "el pueblo del juego" or nil
	elseif lote == "piezas" then
		return not ServerStorage:FindFirstChild("InteractiveProps") and "las piezas interactivas del juego" or nil
	elseif lote == "base" then
		return not (sitios and sitios:FindFirstChild("Airfield")) and "el aeropuerto del mapa" or nil
	elseif lote == "central" then
		return not (sitios and sitios:FindFirstChild("ToxicLake")) and "el lago tóxico del mapa" or nil
	elseif Lugares.NOMBRES[lote] then
		return "preparar en el mapa el terreno de " .. M.subido.nombres[lote]
	elseif lote == "bunker" then
		return not (sitios and sitios:FindFirstChild("Bunker")) and "el búnker del mapa" or nil
	end
	return nil
end

local PONER = {
	pueblo = function()
		local r = Pueblo.install(datosDe("pueblo"), completo("pueblo"), M.subido.imagenes)
		return ("%d casas y %d partes con textura nueva"):format(r.houses, r.painted)
	end,
	mesas = function()
		local mallas = completo("mesas")
		local antes, donde = workspace:FindFirstChild("Tables"), {}
		if antes then
			for _, m in ipairs(antes:GetChildren()) do
				if m:IsA("Model") and m.PrimaryPart then
					donde[m.Name] = m.PrimaryPart.CFrame
				end
			end
			local guarda = folder(ServerStorage, ANTERIOR)
			if not guarda:FindFirstChild("Tables") then
				antes:Clone().Parent = guarda
			end
		end
		local sueltas = Instance.new("Model")
		sueltas.Name = "MesasSueltas"
		for nombre in pairs(TableData.Tables) do
			local m = mesa(nombre, mallas)
			m.Parent = sueltas
		end
		sueltas.Parent = workspace
		local ok, modelos = pcall(TableBuilder.install)
		if not ok then
			sueltas:Destroy()
			error(modelos, 0)
		end
		local foco, i, nuevas = workspace.CurrentCamera.Focus.Position, 0, 0
		for nombre, m in pairs(modelos) do
			local base = m.PrimaryPart.CFrame
			local a = donde[nombre]
			if not a then
				a, i, nuevas = CFrame.new(foco + Vector3.new(i * 14, 0, 0)), i + 1, nuevas + 1
			end
			m:PivotTo(a * base:ToObjectSpace(m:GetPivot()))
		end
		return nuevas == 0 and "las 4 mesas, donde estaban" or nuevas .. " mesas delante de la cámara: llévalas a su sitio"
	end,
	piezas = function(avisar)
		local salas, n = Bunker.apply(piezas(), datosDe("piezas"), completo("piezas"), avisar)
		return ("%d piezas interactivas, %d mallas"):format(salas, n)
	end,
	bunker = function(avisar)
		local salas, n = Bunker.apply(nil, datosDe("bunker"), completo("bunker"), avisar)
		return ("%d salas, %d mallas"):format(salas, n)
	end,
	base = function()
		return sitio("base")
	end,
	central = function()
		return sitio("central")
	end,
	zombis = function()
		return criaturas("zombis")
	end,
	mutaciones = function()
		return criaturas("mutaciones")
	end,
}

local QUITAR = {
	pueblo = function()
		Pueblo.restore()
	end,
	mesas = function()
		local hay, guarda = workspace:FindFirstChild("Tables"), ServerStorage:FindFirstChild(ANTERIOR)
		if hay then
			hay:Destroy()
		end
		local antes = guarda and guarda:FindFirstChild("Tables")
		if antes then
			antes.Parent = workspace
		end
	end,
	piezas = function()
		Bunker.restore(piezas())
	end,
	bunker = function()
		Bunker.restore()
	end,
	base = function()
		require(root.AirBase).restore()
	end,
	central = function()
		require(root.NuclearPlant).restore()
	end,
}

local function soloEdicion()
	local run = game:GetService("RunService")
	assert(run:IsStudio() and not run:IsRunning(), "Solo en Studio, con el juego parado")
end

function M.poner(lote, avisar)
	avisar = avisar or nada
	soloEdicion()
	local prueba = M.dePrueba()
	assert(prueba or not M.falta(lote), "A este juego le falta " .. tostring(M.falta(lote)))
	Filas.quitar()
	M.materiales({ lote }, avisar)
	if prueba then
		return enPrueba(lote, avisar)
	end
	return PONER[lote](function(i, total)
		avisar(("%s: %d de %d"):format(M.subido.nombres[lote], i, total))
	end)
end

function M.quitar(lote)
	soloEdicion()
	local prueba = M.dePrueba()
	Prueba.quitar(lote, prueba and MODULOS[lote] and require(root[MODULOS[lote]]) or nil)
	if prueba then
		return
	end
	if QUITAR[lote] then
		-- La base y la central se quitan aunque ya no esté el mapa.
		if not M.falta(lote) or MODULOS[lote] then
			QUITAR[lote]()
		end
		return
	end
	local casa = ServerStorage:FindFirstChild(CRIATURAS)
	for nombre in pairs(casa and datosDe(lote).creatures or {}) do
		local c = casa:FindFirstChild(nombre)
		if c then
			c:Destroy()
		end
	end
end

return M
