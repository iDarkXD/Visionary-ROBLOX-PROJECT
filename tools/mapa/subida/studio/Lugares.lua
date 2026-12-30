--[[
	Lugares: arma el campamento, la cantera con su mina, el coliseo o la torre de radio con las mallas que ya se trajeron. Lo mismo vale para
	verlos enteros y para recorrerlos en un lugar de prueba.

	Dentro del modelo: una zona por cada parte del sitio, con sus bloques de choque invisibles; Leaves, lo que cambia (los bloqueos que se
	pican, los rastrillos y las puertas del coliseo); y Places, las marcas del juego con sus atributos (contenedores, minerales, consola...).
]]

local CollectionService = game:GetService("CollectionService")
local MaterialService = game:GetService("MaterialService")

local Lugares = {}

Lugares.NOMBRES = { campamento = "VisionaryCamp", cantera = "Quarry", coliseo = "Coliseum", radio = "RadioTower" }

local function marco(f)
	return CFrame.new(f[1], f[2], f[3], f[4], f[5], f[6], f[7], f[8], f[9], f[10], f[11], f[12]):Orthonormalize()
end

local function vestir(parte, aspecto, fotos)
	parte.Anchored, parte.CanCollide, parte.CanTouch, parte.CanQuery = true, false, false, false
	parte.Transparency = aspecto.t
	parte.Material = Enum.Material[aspecto.m]
	local variante = aspecto.v ~= "" and MaterialService:FindFirstChild(aspecto.v, true)
	if variante and variante:IsA("MaterialVariant") then
		parte.Material, parte.MaterialVariant = variante.BaseMaterial, aspecto.v
		parte.Color = Color3.fromHex(aspecto.k)
	else
		parte.Color = Color3.fromHex(aspecto.a or aspecto.k)
	end
	local foto = aspecto.p and fotos[aspecto.p]
	parte.TextureID = foto or ""
	if aspecto.p and not foto then
		parte.Color = Color3.fromRGB(24, 58, 46)
	end
	parte.RenderFidelity = Enum.RenderFidelity.Automatic
	parte.CollisionFidelity = Enum.CollisionFidelity.Box
	-- Solo da sombra lo grande y grueso.
	local s = aspecto.s
	local largo, fino = math.max(s[1], s[2], s[3]), math.min(s[1], s[2], s[3])
	parte.CastShadow = aspecto.m ~= "Neon" and aspecto.t < 0.3 and (largo > 30 and fino > 0.1 or largo > 6 and fino > 0.4)
end

local function invisible(nombre, donde, medida)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = nombre, true, false, false, false
	p.Transparency, p.CastShadow, p.Size, p.CFrame = 1, false, medida, donde
	return p
end

local function bloque(f, en)
	local p = Instance.new("Part")
	p.Name = "Solid"
	p.Size = Vector3.new(f[13], f[14], f[15])
	p.CFrame = en * marco(f)
	p.Anchored, p.Transparency, p.CastShadow, p.CanTouch = true, 1, false, false
	return p
end

local function fuego(p)
	local f = Instance.new("ParticleEmitter")
	f.Name = "Flame"
	f.Texture = "rbxasset://textures/particles/fire_main.dds"
	f.Color = ColorSequence.new(Color3.fromRGB(255, 170, 70), Color3.fromRGB(200, 60, 20))
	f.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.4), NumberSequenceKeypoint.new(1, 0.3) })
	f.Lifetime, f.Rate, f.Speed = NumberRange.new(0.5, 0.9), 7, NumberRange.new(2, 4)
	f.EmissionDirection = Enum.NormalId.Top
	f.LightEmission = 0.9
	f.Parent = p
end

-- en: dónde va el centro del sitio. macizo: con sus bloques de choque, luces y marcas. Devuelve el modelo y cuántas mallas faltan.
function Lugares.armar(lote, datos, mallas, fotos, en, macizo, avisar, respiro)
	local modelo = Instance.new("Model")
	modelo.Name = Lugares.NOMBRES[lote]
	modelo:SetAttribute("Origin", en)
	local listas, faltan = {}, 0
	for nombre, aspecto in pairs(datos.meshes) do
		if mallas[nombre] then
			local copia = mallas[nombre]:Clone()
			copia:ClearAllChildren()
			vestir(copia, aspecto, fotos)
			listas[nombre] = copia
		else
			faltan += 1
		end
	end
	local puestas = 0
	local function poner(i, padre)
		local aspecto, de = datos.meshes[i.n], listas[i.n]
		if not de then
			return
		end
		local p, escala = de:Clone(), i.x and Vector3.new(i.x[1], i.x[2], i.x[3]) or Vector3.one
		p.Size = Vector3.new(aspecto.s[1], aspecto.s[2], aspecto.s[3]) * escala
		p.CFrame = en * marco(i.f) * CFrame.new(Vector3.new(aspecto.c[1], aspecto.c[2], aspecto.c[3]) * escala)
		if i.i then
			p:SetAttribute("Container", (en * marco(i.f)).Position)
		end
		p.Parent = padre
		puestas += 1
	end
	for titulo, zona in pairs(datos.zones) do
		avisar("Armando " .. titulo)
		local casa = Instance.new("Model")
		casa.Name = titulo
		casa.ModelStreamingMode = Enum.ModelStreamingMode.Nonatomic
		for _, i in ipairs(zona.items) do
			poner(i, casa)
		end
		if macizo then
			local grupo
			for n, f in ipairs(zona.solid) do
				if n % 1000 == 1 then
					if grupo then
						grupo.Parent = casa
						avisar(("%s: bloque %d de %d"):format(titulo, n, #zona.solid))
						respiro()
					end
					grupo = Instance.new("Folder")
					grupo.Name = "Collisions"
				end
				bloque(f, en).Parent = grupo
			end
			if grupo then
				grupo.Parent = casa
			end
			for _, l in ipairs(zona.lights) do
				local base, luz = invisible("Light", en * CFrame.new(l[1], l[2], l[3]), Vector3.one * 0.2), Instance.new("PointLight")
				luz.Color, luz.Brightness, luz.Range = Color3.new(l[4], l[5], l[6]), l[7], math.min(l[8], 60)
				luz.Parent = base
				base.Parent = casa
			end
		end
		casa.Parent = modelo
		respiro()
	end
	-- Lo que cambia. State 1 es como empieza: los otros estados están escondidos.
	local hojas = Instance.new("Folder")
	hojas.Name = "Leaves"
	for _, h in ipairs(datos.leaves) do
		if macizo or h.s == 1 then
			local una = Instance.new("Model")
			una.Name = "Leaf"
			una:SetAttribute("Group", h.g)
			una:SetAttribute("State", h.s)
			una:SetAttribute("Zone", h.z)
			local eje = invisible("Pivot", en * marco(h.at), Vector3.one * 0.2)
			eje.Parent = una
			una.PrimaryPart = eje
			for _, i in ipairs(h.items) do
				poner(i, una)
			end
			for _, f in ipairs(macizo and h.solid or {}) do
				bloque(f, en).Parent = una
			end
			if h.s ~= 1 then
				for _, p in ipairs(una:GetChildren()) do
					p:SetAttribute("Seen", p.Transparency)
					p.Transparency = 1
					p.CanCollide, p.CanQuery = false, false
				end
			end
			una.Parent = hojas
		end
	end
	hojas.Parent = modelo
	if not macizo then
		return modelo, faltan, puestas
	end
	local sitios = Instance.new("Folder")
	sitios.Name = "Places"
	for _, m in ipairs(datos.marks) do
		local aqui = en * marco(m.f)
		if m.n == "Ladder" then
			local alto = math.max(2, math.round(m.height / 2) * 2)
			local e = Instance.new("TrussPart")
			e.Name, e.Anchored, e.Transparency, e.CastShadow = "Ladder", true, 1, false
			e.Size = Vector3.new(2, alto, 2)
			e.CFrame = aqui * CFrame.new(0, alto / 2, 0.6)
			e.Parent = sitios
			continue
		end
		local p = invisible(m.n, aqui, Vector3.one)
		for k, v in pairs(m) do
			if k == "z" then
				p:SetAttribute("Zone", v)
			elseif k ~= "n" and k ~= "f" and type(v) ~= "table" then
				p:SetAttribute(k, v)
			end
		end
		if m.n == "Fire" then
			fuego(p)
		end
		p.Parent = sitios
	end
	sitios.Parent = modelo
	if lote == "radio" then -- Con esto encuentra el juego la consola de los airdrops.
		CollectionService:AddTag(modelo, "RadioTower")
	end
	return modelo, faltan, puestas
end

return Lugares
