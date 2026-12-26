--[[
	Studio junta las imágenes de cada MaterialVariant y de cada SurfaceAppearance en un paquete, y lo sube él solo. Si se crean muchos a
	la vez, Roblox contesta 429 y los que pierden se ven lisos, casi blancos. Por eso aquí se crean solo los que tienen su color, los
	nuevos van de uno en uno, y los que salgan lisos se pueden pedir otra vez.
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

local function repetir(o)
	for _, mapa in ipairs(MAPAS) do
		local id = o[mapa]
		if id ~= "" then
			o[mapa] = ""
			task.wait()
			o[mapa] = id
			return
		end
	end
end

-- Vuelve a pedir el paquete de lo elegido en Studio.
function Texturas.reintentar(elegido, avisar)
	local vistos, cola = {}, {}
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
		repetir(o)
		Texturas.ritmo(avisar)
	end
	return #cola
end

function Texturas.resumen()
	return Texturas.fallos == 0 and "" or " Algunas texturas pueden verse lisas: espera unos minutos, elígelas en Studio y pulsa \"Reintentar las texturas lisas\"."
end

return Texturas
