--[[
	Studio junta las imágenes de cada MaterialVariant y de cada SurfaceAppearance en un paquete, y lo sube él solo. Si se crean muchos a
	la vez, Roblox contesta 429 y alguno queda roto: se ve liso, casi blanco. Pedirlo otra vez con las mismas imágenes devuelve el mismo paquete roto. Por eso aquí se
	crean solo los que tienen su color, los nuevos van de uno en uno, y al que salga liso se le cambia el tono liso de metal por el más
	parecido: casi no se nota, y así Studio hace un paquete nuevo.
]]

local LogService = game:GetService("LogService")
local MaterialService = game:GetService("MaterialService")

local Texturas = { fallos = 0, frenar = false, PAUSA = 1, FRENO = 30 }
local MAPAS = { "ColorMap", "NormalMap", "RoughnessMap", "MetalnessMap" }

LogService.MessageOut:Connect(function(texto)
	if texto:find("TexturePack", 1, true) then
		if texto:find("multiple attempts", 1, true) then
			Texturas.fallos += 1
		elseif texto:find("429", 1, true) then
			Texturas.frenar = true
		end
	end
end)

-- Se llama después de cada paquete nuevo.
function Texturas.ritmo(avisar)
	task.wait(Texturas.PAUSA)
	if Texturas.frenar then
		if avisar then
			avisar("Roblox pide ir más despacio con las texturas: espero " .. Texturas.FRENO .. " segundos y sigo.")
		end
		task.wait(Texturas.FRENO)
		Texturas.frenar = false
	end
end

-- mapas: las imágenes de cada uno, sin las que falten por subir. Sin su color no hay piel: se vería igual de lisa y gastaría un envío.
function Texturas.piel(parte, mapas)
	if (mapas.ColorMap or "") == "" then
		return nil
	end
	local piel = Instance.new("SurfaceAppearance")
	for _, mapa in ipairs(MAPAS) do
		piel[mapa] = mapas[mapa] or ""
	end
	piel.Parent = parte
	return piel
end

-- El tono de metal que sigue a cada uno; sin metal, el de cero.
local SIGUE = { [""] = "TonoLiso_00", TonoLiso_00 = "TonoLiso_25", TonoLiso_25 = "TonoLiso_00", TonoLiso_55 = "TonoLiso_75", TonoLiso_75 = "TonoLiso_92", TonoLiso_92 = "TonoLiso_75" }

local function repetir(o, imagenes)
	local ahora = o.MetalnessMap == "" and "" or nil
	for nombre in pairs(SIGUE) do
		if nombre ~= "" and imagenes[nombre] == o.MetalnessMap then
			ahora = nombre
		end
	end
	if not ahora then
		return false -- Su metal es un dibujo, no un tono: no hay otro parecido.
	end
	o.MetalnessMap = imagenes[SIGUE[ahora]] or ""
	o:SetAttribute("Metal", o.MetalnessMap) -- Para que no vuelva al de antes al montar otra vez.
	return true
end

-- Pide otro paquete para lo elegido en Studio.
function Texturas.reintentar(elegido, imagenes, avisar)
	local vistos, cola, n = {}, {}, 0
	local function poner(o)
		if o and not vistos[o] then
			vistos[o] = true
			table.insert(cola, o)
		end
	end
	local function mirar(o)
		if o:IsA("SurfaceAppearance") or o:IsA("MaterialVariant") then
			poner(o)
		elseif o:IsA("BasePart") and o.MaterialVariant ~= "" then
			local v = MaterialService:FindFirstChild(o.MaterialVariant, true)
			poner(v and v:IsA("MaterialVariant") and v or nil)
		end
	end
	for _, o in ipairs(elegido) do
		mirar(o)
		for _, d in ipairs(o:GetDescendants()) do
			mirar(d)
		end
	end
	Texturas.fallos = 0
	for i, o in ipairs(cola) do
		avisar(("Pidiendo otra vez las texturas: %d de %d"):format(i, #cola))
		if repetir(o, imagenes) then
			n += 1
			Texturas.ritmo(avisar)
		end
	end
	return n
end

function Texturas.resumen()
	return Texturas.fallos == 0 and "" or " Algunas texturas pueden verse lisas: espera unos minutos, elígelas en Studio y pulsa \"Reintentar las texturas lisas\"."
end

return Texturas
