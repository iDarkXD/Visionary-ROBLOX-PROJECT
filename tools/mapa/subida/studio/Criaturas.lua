--[[
	Criaturas: arma los zombis y las mutaciones con sus mallas. Cada uno es un R15 (15 partes con sus Motor6D y un Humanoid), y lo que
	lleva encima (pelo, placas, garras...) va soldado a su parte. No los conecta al juego: quedan en ServerStorage para usarlos después.
]]

local Texturas = require(script.Parent.Texturas)

local Criaturas = {}

local MOTORES = {
	LowerTorso = "Root", UpperTorso = "Waist", Head = "Neck",
	LeftUpperArm = "LeftShoulder", LeftLowerArm = "LeftElbow", LeftHand = "LeftWrist",
	RightUpperArm = "RightShoulder", RightLowerArm = "RightElbow", RightHand = "RightWrist",
	LeftUpperLeg = "LeftHip", LeftLowerLeg = "LeftKnee", LeftFoot = "LeftAnkle",
	RightUpperLeg = "RightHip", RightLowerLeg = "RightKnee", RightFoot = "RightAnkle",
}

local function vector(v)
	return Vector3.new(v[1], v[2], v[3])
end

local function vestir(parte, aspecto, imagenes)
	parte.Material = Enum.Material.SmoothPlastic
	parte.Color = aspecto.Color and Color3.new(aspecto.Color[1], aspecto.Color[2], aspecto.Color[3]) or Color3.new(1, 1, 1)
	local mapas = {}
	for _, mapa in ipairs({ "ColorMap", "NormalMap", "RoughnessMap" }) do
		mapas[mapa] = aspecto[mapa] and imagenes[aspecto[mapa]]
	end
	Texturas.piel(parte, mapas)
end

-- Devuelve el modelo, o nil y el número de mallas que faltan.
function Criaturas.hacer(nombre, datos, mallas, imagenes)
	local ficha, faltan = datos.creatures[nombre], 0
	for _, p in ipairs(ficha.parts) do
		faltan += mallas[p[1]] and 0 or 1
	end
	if faltan > 0 then
		return nil, faltan
	end
	local modelo = Instance.new("Model")
	modelo.Name = nombre
	local raiz = Instance.new("Part")
	raiz.Name, raiz.Size, raiz.CFrame = "HumanoidRootPart", Vector3.new(2, 2, 1), CFrame.new(0, 3, 0)
	raiz.Transparency, raiz.CanCollide = 1, false
	raiz.Parent = modelo
	modelo.PrimaryPart = raiz

	local cuerpo, extras = {}, {}
	for _, p in ipairs(ficha.parts) do
		local malla, hueso, titulo, aspecto = p[1], p[2], p[3], p[4]
		local medida = datos.meshes[malla]
		local parte = mallas[malla]:Clone()
		parte:ClearAllChildren()
		parte.Name = titulo
		parte.Size, parte.CFrame = vector(medida.s), CFrame.new(vector(medida.c))
		parte.Anchored, parte.CanCollide, parte.CanTouch = false, false, false
		vestir(parte, ficha.looks[aspecto], imagenes)
		if titulo == hueso then
			cuerpo[hueso] = parte
		else
			parte.Massless = true
			table.insert(extras, { parte, hueso })
		end
		parte.Parent = modelo
	end
	for hueso, j in pairs(ficha.joints) do
		local desde, hasta, punto = j[1] and cuerpo[j[1]] or raiz, cuerpo[hueso], Vector3.new(j[2], j[3], j[4])
		local motor = Instance.new("Motor6D")
		motor.Name = MOTORES[hueso]
		motor.Part0, motor.Part1 = desde, hasta
		motor.C0, motor.C1 = CFrame.new(punto - desde.Position), CFrame.new(punto - hasta.Position)
		motor.Parent = hasta
	end
	for _, e in ipairs(extras) do
		local union = Instance.new("WeldConstraint")
		union.Part0, union.Part1 = cuerpo[e[2]], e[1]
		union.Parent = e[1]
	end
	local humanoide = Instance.new("Humanoid")
	humanoide.RigType = Enum.HumanoidRigType.R15
	humanoide.HipHeight = 2
	humanoide.Parent = modelo
	Instance.new("Animator").Parent = humanoide
	return modelo, 0
end

return Criaturas
