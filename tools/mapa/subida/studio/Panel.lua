-- El botón y el panel del plugin.
if not plugin then
	return
end

local ChangeHistoryService = game:GetService("ChangeHistoryService")
local Montar = require(script.Parent.Montar)

local FONDO, APAGADO, ENCENDIDO = Color3.fromRGB(34, 36, 40), Color3.fromRGB(58, 62, 70), Color3.fromRGB(38, 110, 70)

local boton = plugin:CreateToolbar("Visionary"):CreateButton("Montar el mapa", "Montar los modelos del mapa que se han subido a Roblox", "")
boton.ClickableWhenViewportHidden = true
local ventana = plugin:CreateDockWidgetPluginGui("VisionaryMapa",
	DockWidgetPluginGuiInfo.new(Enum.InitialDockState.Float, false, false, 360, 600, 300, 400))
ventana.Title = "Visionary: montar el mapa"

local lista = Instance.new("ScrollingFrame")
lista.Size = UDim2.fromScale(1, 1)
lista.BackgroundColor3 = FONDO
lista.BorderSizePixel = 0
lista.CanvasSize = UDim2.new()
lista.AutomaticCanvasSize = Enum.AutomaticSize.Y
lista.Parent = ventana
local orden = Instance.new("UIListLayout")
orden.Padding = UDim.new(0, 6)
orden.HorizontalAlignment = Enum.HorizontalAlignment.Center
orden.SortOrder = Enum.SortOrder.LayoutOrder
orden.Parent = lista

local puesto = 0
local function crear(clase, texto, alto, color)
	puesto += 1
	local o = Instance.new(clase)
	o.Size = UDim2.new(1, -20, 0, alto)
	o.BackgroundColor3 = color
	o.BorderSizePixel = 0
	o.TextColor3 = Color3.fromRGB(235, 235, 235)
	o.Font = Enum.Font.SourceSans
	o.TextSize = 17
	o.TextWrapped = true
	o.Text = texto
	o.LayoutOrder = puesto
	o.Parent = lista
	return o
end

local estado = crear("TextLabel", "Elige uno o varios lotes. Antes de tocar el juego real, guarda una copia (Archivo > Guardar en archivo como).", 78, FONDO)
local elegidos, filas = {}, {}
local ocupado, seguro = false, nil

local function pintar()
	for lote, fila in pairs(filas) do
		fila.BackgroundColor3 = elegidos[lote] and ENCENDIDO or APAGADO
	end
end

for _, lote in ipairs(Montar.LOTES) do
	local hay, total = #(Montar.subido.modelos[lote] or {}), Montar.subido.total[lote]
	local fila = crear("TextButton", ("%s (%d de %d subidos)"):format(Montar.subido.nombres[lote], hay, total), 30, APAGADO)
	filas[lote] = fila
	fila.Activated:Connect(function()
		if not ocupado and hay > 0 then
			elegidos[lote] = not elegidos[lote] or nil
			seguro = nil
			pintar()
		end
	end)
end

local function avisar(texto)
	estado.Text = texto
end

-- Hace algo con los lotes elegidos, en su orden, y dice cómo acabó.
local function lanzar(nombre, hacer)
	if ocupado then
		return
	end
	local lotes = {}
	for _, lote in ipairs(Montar.LOTES) do
		if elegidos[lote] then
			table.insert(lotes, lote)
		end
	end
	if #lotes == 0 then
		avisar("Primero elige algún lote de los que ya están subidos.")
		return
	end
	ocupado, seguro = true, nil
	task.spawn(function()
		local ok, res = pcall(hacer, lotes)
		avisar(ok and res or "Se paró por un error: " .. tostring(res))
		if not ok then
			warn(res)
		end
		pcall(function()
			ChangeHistoryService:SetWaypoint("Visionary: " .. nombre)
		end)
		ocupado = false
	end)
end

crear("TextButton", "1. Traer de Roblox lo elegido", 38, Color3.fromRGB(40, 84, 130)).Activated:Connect(function()
	lanzar("traer", function(lotes)
		local n, mal = 0, 0
		for _, lote in ipairs(lotes) do
			local bien, fallos = Montar.cargar(lote, avisar)
			n, mal = n + bien, mal + #fallos
		end
		return mal > 0 and ("%d archivos listos y %d con problemas: están en la ventana Output."):format(n, mal)
			or ("%d archivos listos, con sus medidas comprobadas. Todavía no he tocado el juego."):format(n)
	end)
end)
crear("TextButton", "2. Ponerlo a la vista, con su nombre", 38, Color3.fromRGB(40, 84, 130)).Activated:Connect(function()
	lanzar("filas", function(lotes)
		local n, m = Montar.filas(lotes, avisar)
		return ("%d modelos y %d materiales en Workspace.VisionaryFilas, encima del mapa: selecciónala y pulsa F para verla. Los sitios grandes salen enteros."):format(n, m) .. Montar.texturas()
	end)
end)
crear("TextButton", "Quitar lo puesto a la vista", 28, APAGADO).Activated:Connect(function()
	if not ocupado then
		avisar(Montar.quitarFilas() and "Quitado." or "No hay nada puesto a la vista.")
	end
end)
crear("TextButton", "Reintentar las texturas lisas", 28, APAGADO).Activated:Connect(function()
	if ocupado then
		return
	end
	local elegido = game:GetService("Selection"):Get()
	if #elegido == 0 then
		avisar("Primero elige en Studio las piezas o los cuadros que se ven lisos.")
		return
	end
	ocupado = true
	task.spawn(function()
		local ok, n = pcall(Montar.reintentar, elegido, avisar)
		avisar(ok and ("%d texturas pedidas de nuevo. Pueden tardar un par de minutos en verse."):format(n) .. Montar.texturas() or "Se paró por un error: " .. tostring(n))
		ocupado = false
	end)
end)
-- Los lotes elegidos que aquí no tienen dónde ir, y qué les falta. En un lugar de prueba, ninguno.
local function sinSitio()
	local nombres, faltan = {}, {}
	for _, lote in ipairs(Montar.dePrueba() and {} or Montar.LOTES) do
		local falta = elegidos[lote] and Montar.falta(lote)
		if falta then
			table.insert(nombres, Montar.subido.nombres[lote])
			table.insert(faltan, falta)
		end
	end
	return nombres, faltan
end

crear("TextButton", "3. Montarlo aquí", 38, ENCENDIDO).Activated:Connect(function()
	if ocupado then
		return
	end
	local nombres, faltan = sinSitio()
	if #nombres > 0 then
		seguro = nil
		avisar("Aquí no se puede montar " .. table.concat(nombres, ", ") .. ". Falta " .. table.concat(faltan, ", ")
			.. ". No he tocado nada.")
		return
	end
	if seguro ~= "poner" then
		seguro = "poner"
		avisar(Montar.dePrueba() and "Aquí no está el mapa del juego: lo montaré entero alrededor del centro, para recorrerlo. Pulsa otra vez para seguir."
			or "Este es el juego real. ¿Ya guardaste una copia? Si es así, pulsa otra vez \"Montarlo aquí\".")
		return
	end
	lanzar("montar", function(lotes)
		local dicho = {}
		for _, lote in ipairs(lotes) do
			avisar("Montando " .. Montar.subido.nombres[lote] .. "...")
			task.wait()
			table.insert(dicho, Montar.subido.nombres[lote] .. ": " .. Montar.poner(lote, avisar))
		end
		return table.concat(dicho, ". ") .. (Montar.dePrueba() and ". Pulsa Play para recorrerlo: la base queda al norte, la central al este, el búnker y las filas al oeste, y al sur el campamento, la cantera, el coliseo y la torre."
			or ". Revísalo antes de guardar.") .. Montar.texturas()
	end)
end)
crear("TextButton", "Quitarlo todo y dejarlo como estaba", 30, Color3.fromRGB(110, 44, 44)).Activated:Connect(function()
	if ocupado then
		return
	end
	if seguro ~= "quitar" then
		seguro = "quitar"
		avisar("Voy a quitar los lotes elegidos y todo lo puesto a la vista. Pulsa otra vez para seguir.")
		return
	end
	lanzar("quitar", function(lotes)
		for _, lote in ipairs(lotes) do
			avisar("Quitando " .. Montar.subido.nombres[lote] .. "...")
			task.wait()
			Montar.quitar(lote)
		end
		Montar.quitarFilas()
		return "Quitado. Lo que había antes sigue en su sitio."
	end)
end)
crear("TextButton", "Parar", 28, APAGADO).Activated:Connect(function()
	Montar.parar = true
end)

if not next(Montar.subido.modelos) then
	avisar("Todavía no hay nada subido. Súbelo con la ventana, pulsa \"Preparar Studio\" y vuelve a abrir Studio.")
end

boton.Click:Connect(function()
	ventana.Enabled = not ventana.Enabled
end)
