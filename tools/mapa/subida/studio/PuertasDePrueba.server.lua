--[[
	Solo para el lugar de prueba: deja pasar por donde el juego tendrá su propio código. Con E, un bloqueo de la mina pasa de entero a medio
	picar y a abierto, y vuelve; los rastrillos del coliseo suben y bajan; y sus puertas y la de plomo se abren y se cierran.
]]
local modelo = script.Parent
if not modelo or not modelo:IsDescendantOf(workspace) then
	return
end
local grupos = {}
for _, h in ipairs(modelo:WaitForChild("Leaves"):GetChildren()) do
	local g = h:GetAttribute("Group")
	grupos[g] = grupos[g] or {}
	table.insert(grupos[g], h)
end

local function ver(hoja, si)
	for _, p in ipairs(hoja:GetChildren()) do
		if p.Name ~= "Pivot" then
			if p:GetAttribute("Seen") == nil then
				p:SetAttribute("Seen", p.Transparency)
			end
			p.Transparency = si and p:GetAttribute("Seen") or 1
			p.CanCollide = si and p.Name == "Solid"
			p.CanQuery = p.CanCollide
		end
	end
end

for grupo, hojas in pairs(grupos) do
	local bloqueo = string.sub(grupo, 1, 6) == "Block "
	local punto = Instance.new("Part")
	punto.Name, punto.Anchored, punto.CanCollide, punto.CanQuery, punto.CanTouch, punto.Transparency = "Handle", true, false, false, false, 1
	punto.Size = Vector3.one
	local medio = Vector3.zero
	for _, h in ipairs(hojas) do
		medio += h.PrimaryPart.Position / #hojas
	end
	punto.CFrame = CFrame.new(medio + Vector3.new(0, 4, 0))
	local boton = Instance.new("ProximityPrompt")
	boton.ObjectText = bloqueo and "Rocas" or string.sub(grupo, 1, 8) == "DuelGate" and "Rastrillo" or "Puerta"
	boton.ActionText = bloqueo and "Picar" or "Abrir / cerrar"
	boton.HoldDuration, boton.MaxActivationDistance, boton.RequiresLineOfSight = bloqueo and 0.5 or 0, bloqueo and 16 or 10, false
	boton.Parent = punto
	punto.Parent = modelo.Places
	local estado, cerradas = 1, {}
	for _, h in ipairs(hojas) do
		cerradas[h] = h:GetPivot()
	end
	boton.Triggered:Connect(function()
		estado = estado % (bloqueo and 3 or 2) + 1
		for _, h in ipairs(hojas) do
			if bloqueo then
				ver(h, h:GetAttribute("State") == estado)
			elseif boton.ObjectText == "Rastrillo" then
				h:PivotTo(cerradas[h] * CFrame.new(0, estado == 2 and 7.5 or 0, 0))
			else
				ver(h, estado == 1)
			end
		end
	end)
end
