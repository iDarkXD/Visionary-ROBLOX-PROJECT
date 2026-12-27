--[[
	Filas: pone copias ancladas de los modelos en filas, con su nombre, para revisarlos. Todo va dentro de Workspace.VisionaryFilas:
	quitar() lo borra y no toca nada del juego.
]]

local Filas = {}

Filas.NOMBRE = "VisionaryFilas"
Filas.SITIO = Vector3.new(0, 1500, 0) -- encima del mapa, para no mezclarse con él: crece hacia +X y +Z
local ANCHO = 3000 -- largo de cada fila, en studs

local GRANDE = 300 -- desde este tamaño es un sitio entero: el nombre va por encima y se pone poco a poco

local function letrero(pieza, texto, alto, distancia, encima)
	local gui = Instance.new("BillboardGui")
	gui.Size = UDim2.fromScale(alto * 8, alto)
	gui.StudsOffsetWorldSpace = Vector3.new(0, pieza.Size.Y / 2 + alto + (encima or 0), 0)
	gui.MaxDistance = distancia
	gui.Adornee = pieza
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.TextScaled = true
	t.Font = Enum.Font.SourceSansBold
	t.TextColor3 = Color3.new(1, 1, 1)
	t.TextStrokeTransparency = 0.4
	t.Text = texto
	t.Parent = gui
	gui.Parent = pieza
end

local function bloque(parent, nombre, size, pos)
	local p = Instance.new("Part")
	p.Name = nombre
	p.Anchored = true
	p.Size = size
	p.CFrame = CFrame.new(pos)
	p.Parent = parent
	return p
end

-- La caja que ocupan las mallas, alineada con el mundo. nil si no hay ninguna.
local function caja(model)
	local lo, hi
	for _, p in ipairs(model:GetDescendants()) do
		if p:IsA("MeshPart") then
			local c, s = p.CFrame, p.Size / 2
			local x, y, z = c.XVector * s.X, c.YVector * s.Y, c.ZVector * s.Z
			local m = Vector3.new(math.abs(x.X) + math.abs(y.X) + math.abs(z.X), math.abs(x.Y) + math.abs(y.Y) + math.abs(z.Y),
				math.abs(x.Z) + math.abs(y.Z) + math.abs(z.Z))
			lo = lo and lo:Min(c.Position - m) or c.Position - m
			hi = hi and hi:Max(c.Position + m) or c.Position + m
		end
	end
	return lo, hi
end

function Filas.quitar()
	local f = workspace:FindFirstChild(Filas.NOMBRE)
	if f then
		f:Destroy()
	end
	return f ~= nil
end

-- secciones: { { titulo, modelos }, ... }. Los modelos se quedan en las filas. Devuelve cuántos puso.
function Filas.poner(secciones, avisar)
	Filas.quitar()
	local casa = Instance.new("Folder")
	casa.Name = Filas.NOMBRE
	casa.Parent = workspace
	return Filas.colocar(casa, secciones, Filas.SITIO, ANCHO, avisar)
end

-- Lo mismo, dentro de casa y desde donde se diga.
function Filas.colocar(casa, secciones, sitio, ancho, avisar)
	local z, total = sitio.Z, 0
	for _, seccion in ipairs(secciones) do
		local titulo, modelos = seccion[1], seccion[2]
		table.sort(modelos, function(a, b)
			return a.Name < b.Name
		end)
		local f = Instance.new("Folder")
		f.Name = titulo
		f.Parent = casa
		letrero(bloque(f, "Cartel", Vector3.new(12, 6, 1), Vector3.new(sitio.X - 20, sitio.Y + 3, z + 4)), titulo, 6, 3000)
		local x, fondo = sitio.X, 0
		for i, m in ipairs(modelos) do
			local lo, hi = caja(m)
			if not lo then
				m:Destroy()
				continue
			end
			local size = hi - lo
			if x > sitio.X and x + size.X > sitio.X + ancho then
				x, z, fondo = sitio.X, z + fondo + 8, 0
			end
			local mover = CFrame.new(Vector3.new(x, sitio.Y, z) - lo)
			for n, p in ipairs(m:GetDescendants()) do
				if n % 5000 == 0 then
					avisar(("%s: colocando %s"):format(titulo, m.Name))
					task.wait()
				end
				if p:IsA("BasePart") then
					p.Anchored = true
					p.CFrame = mover * p.CFrame
				elseif p:IsA("LuaSourceContainer") then
					p:Destroy()
				end
			end
			local grande = math.max(size.X, size.Z) > GRANDE
			if grande then
				-- Todo de golpe dejaría Studio parado.
				local partes = m:GetChildren()
				for _, p in ipairs(partes) do
					p.Parent = nil
				end
				m.Parent = f
				for _, p in ipairs(partes) do
					p.Parent = m
					task.wait()
				end
			else
				m.Parent = f
			end
			local base = bloque(f, "Base", Vector3.new(math.min(size.X + 2, 2000), 0.2, math.min(size.Z + 2, 2000)),
				Vector3.new(x + size.X / 2, sitio.Y - 0.2, z + size.Z / 2))
			local alto = math.clamp(math.max(size.X, size.Z) / 12, 0.7, 14)
			letrero(base, m.Name, alto, grande and 6000 or alto * 70, grande and size.Y or 0)
			x += size.X + 6
			fondo = math.max(fondo, size.Z)
			total += 1
			if i % 10 == 0 then
				avisar(("%s: %d de %d"):format(titulo, i, #modelos))
				task.wait()
			end
		end
		z += fondo + 30
	end
	return total
end

-- Un cuadro de cada material, con su nombre.
function Filas.materiales(variantes)
	local casa = workspace:FindFirstChild(Filas.NOMBRE)
	for i, v in ipairs(variantes) do
		local n = i - 1
		local p = bloque(casa, v.Name, Vector3.new(10, 10, 1), Filas.SITIO + Vector3.new(n % 40 * 12 + 5, 5, -40 - n // 40 * 26))
		p.Color = Color3.new(1, 1, 1)
		p.Material = v.BaseMaterial
		p.MaterialVariant = v.Name
		letrero(p, v.Name, 1, 90)
	end
end

return Filas
