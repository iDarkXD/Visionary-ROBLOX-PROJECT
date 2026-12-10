--[[
	Rebuilds ReplicatedStorage.LootChest, the chest used by src/shared/LootChest.lua. Studio
	tool: the game does not run it, and running it again discards hand edits to the model.

	To use (Studio, edit mode): put this file in a ModuleScript and run require(module).Install()
]]

local GeometryService = game:GetService("GeometryService")

local Builder = {}

local BODY = Color3.fromRGB(52, 51, 50)
local FRAME = Color3.fromRGB(78, 76, 74)
local DARK = Color3.fromRGB(28, 28, 31)
local DEFAULT_GLOW = Color3.fromRGB(255, 205, 70)

local YAW = { front = 0, back = math.pi, left = math.pi / 2, right = -math.pi / 2 }

local function makePart(size, cframe, color, className)
	local part = Instance.new(className or "Part")
	part.Anchored = true
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.Material = Enum.Material.Slate
	part.Size = size
	part.CFrame = cframe
	part.Color = color
	return part
end

-- All the metal pieces, and the glowing strips apart.
local function makePieces()
	local metal, glow = {}, {}
	local v = Vector3.new
	local function add(size, cframe, color, className)
		table.insert(metal, makePart(size, cframe, color, className))
	end
	local function strip(size, cframe)
		local part = makePart(size, cframe, DEFAULT_GLOW)
		part.Name = "Glow"
		part.Material = Enum.Material.Neon
		part.CastShadow = false
		table.insert(glow, part)
	end
	local function at(x, y, z)
		return CFrame.new(x, y, z)
	end

	-- Box and lid. The lid's top has bevelled edges.
	add(v(5, 1.5, 2.4), at(0, 0.75, 0), BODY)
	add(v(5.2, 0.22, 2.6), at(0, 1.61, 0), FRAME)
	add(v(5.1, 0.28, 2.5), at(0, 1.86, 0), BODY)
	add(v(4.5, 0.25, 1.9), at(0, 2.125, 0), BODY)
	add(v(1.3, 0.04, 1.5), at(0, 2.26, 0), FRAME)
	for _, yaw in pairs(YAW) do
		local alongX = yaw == YAW.front or yaw == YAW.back
		add(v(alongX and 4.5 or 1.9, 0.25, 0.3),
			CFrame.Angles(0, yaw, 0) * at(0, 2.125, alongX and -1.1 or -2.4), BODY, "WedgePart")
	end
	for i, corner in ipairs({ { -1, 1 }, { 1, 1 }, { 1, -1 }, { -1, -1 } }) do
		add(v(0.3, 0.25, 0.3), at(corner[1] * 2.4, 2.125, corner[2] * 1.1) * CFrame.Angles(0, (i - 1) * math.pi / 2, 0), BODY, "CornerWedgePart")
		add(v(0.24, 1.2, 0.24), at(corner[1] * 2.42, 0.9, corner[2] * 1.12), FRAME)
		add(v(0.7, 0.45, 0.7), at(corner[1] * 2.23, 0.225, corner[2] * 0.93), FRAME)
	end

	for _, yaw in ipairs({ YAW.front, YAW.back }) do
		local face = CFrame.Angles(0, yaw, 0)
		add(v(1.5, 0.86, 0.06), face * at(0, 0.78, -1.21), FRAME)
		add(v(1.34, 0.7, 0.1), face * at(0, 0.78, -1.21), BODY)
		add(v(0.46, 0.5, 0.16), face * at(0, 1.48, -1.36), FRAME)
		add(v(0.04, 0.22, 0.22), face * at(0, 1.46, -1.44) * CFrame.Angles(0, math.pi / 2, 0), DARK)
		for _, side in ipairs({ -1, 1 }) do
			-- Sloped end of the corner guard.
			add(v(0.16, 0.45, 0.3), face * at(side * 1.73, 0.225, -1.2) * CFrame.Angles(0, side * math.pi / 2, 0), FRAME, "WedgePart")

			-- Strap: up the front, over the bevel and across the lid, between two lit rails.
			local strap = face * at(side * 1.2, 0, 0)
			local bevel = strap * at(0, 2.14, -1.115) * CFrame.Angles(-math.atan2(0.25, 0.3), 0, 0)
			add(v(0.86, 0.5, 0.08), strap * at(0, 1.75, -1.32), FRAME)
			add(v(0.86, 0.06, 0.44), bevel, FRAME)
			add(v(0.86, 0.06, 0.96), strap * at(0, 2.27, -0.48), FRAME)
			add(v(0.44, 0.62, 0.16), strap * at(0, 1.48, -1.4), FRAME)
			add(v(0.2, 0.36, 0.04), strap * at(0, 1.5, -1.48), DARK)
			add(v(0.07, 0.24, 0.06), strap * at(0, 1.55, -1.49), FRAME)
			for _, edge in ipairs({ -0.36, 0.36 }) do
				local rail = at(edge, 0, 0)
				add(v(0.2, 1.3, 0.1), strap * at(edge, 0.85, -1.24), FRAME)
				add(v(0.18, 0.5, 0.1), strap * at(edge, 1.75, -1.36), BODY)
				add(v(0.16, 0.1, 0.46), bevel * rail * at(0, 0.05, 0), BODY)
				add(v(0.16, 0.1, 0.98), strap * at(edge, 2.3, -0.49), BODY)
				strip(v(0.07, 1.14, 0.06), strap * at(edge, 0.83, -1.28))
				strip(v(0.06, 0.06, 0.34), bevel * rail * at(0, 0.09, 0))
				strip(v(0.06, 0.06, 0.4), strap * at(edge, 2.34, -0.6))
			end
		end
	end

	for _, yaw in ipairs({ YAW.left, YAW.right }) do
		local face = CFrame.Angles(0, yaw, 0)
		add(v(1.04, 0.64, 0.06), face * at(0, 0.95, -2.5), DARK)
		add(v(0.94, 0.15, 0.14), face * at(0, 1.04, -2.66), FRAME)
		for _, x in ipairs({ -0.4, 0.4 }) do
			add(v(0.14, 0.34, 0.2), face * at(x, 0.96, -2.6), FRAME)
		end
	end
	return metal, glow
end

-- Joins the metal into one object: a chest is then about 25 instances instead of 90.
local function joinMetal(parts)
	local first = table.remove(parts, 1)
	local joined = GeometryService:UnionAsync(first, parts, {
		CollisionFidelity = Enum.CollisionFidelity.Box,
		RenderFidelity = Enum.RenderFidelity.Automatic,
		SplitApart = false,
	})[1]
	joined.Name = "Metal"
	joined.UsePartColor = false
	joined.Material = Enum.Material.Slate
	joined.Anchored = true
	joined.CanCollide = false
	joined.CanTouch = false
	joined.CanQuery = false
	return joined
end

local function addBeam(model)
	local holder = makePart(Vector3.new(0.4, 0.4, 0.4), CFrame.new(0, 2.2, 0), DEFAULT_GLOW)
	holder.Name = "LootBeam"
	holder.Transparency = 1
	holder.CastShadow = false
	holder.Parent = model
	local bottom = Instance.new("Attachment")
	bottom.Name = "Bottom"
	bottom.Position = Vector3.new(0, 0.1, 0)
	bottom.Parent = holder
	local top = Instance.new("Attachment")
	top.Name = "Top"
	top.Position = Vector3.new(0, 20, 0)
	top.Parent = holder

	-- Several widths on top of each other give it a soft edge. Name, width, transparency at the lid.
	for _, layer in ipairs({
		{ "Glow", 1.1, 0.94 }, { "Glow", 0.8, 0.9 }, { "Glow", 0.55, 0.82 }, { "Glow", 0.36, 0.6 }, { "Core", 0.18, 0.15 },
	}) do
		local beam = Instance.new("Beam")
		beam.Name = layer[1]
		beam.Attachment0, beam.Attachment1 = bottom, top
		beam.Width0, beam.Width1 = layer[2], layer[2] * 0.55
		beam.FaceCamera = true
		beam.LightEmission = 0.5
		beam.LightInfluence = 0
		beam.Brightness = 1.4
		beam.Segments = 12
		beam.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, layer[3]),
			NumberSequenceKeypoint.new(0.45, layer[3] + (1 - layer[3]) * 0.35),
			NumberSequenceKeypoint.new(1, 1),
		})
		beam.Parent = holder
	end

	-- Soft pool of light lying on the lid.
	local pool = Instance.new("ParticleEmitter")
	pool.Name = "Pool"
	pool.Texture = "rbxasset://textures/particles/smoke_main.dds"
	pool.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	pool.EmissionDirection = Enum.NormalId.Top
	pool.LightEmission = 1
	pool.LightInfluence = 0
	pool.Brightness = 2
	pool.Size = NumberSequence.new(1.5)
	pool.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, 0.55), NumberSequenceKeypoint.new(1, 1),
	})
	pool.Rotation = NumberRange.new(0, 360)
	pool.Lifetime = NumberRange.new(1.6)
	pool.Rate = 4
	pool.Speed = NumberRange.new(0.02)
	pool.Parent = bottom

	local sparks = Instance.new("ParticleEmitter")
	sparks.Name = "Sparks"
	sparks.LightEmission = 1
	sparks.LightInfluence = 0
	sparks.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.24), NumberSequenceKeypoint.new(1, 0) })
	sparks.Lifetime = NumberRange.new(1.2, 2.4)
	sparks.Rate = 8
	sparks.Speed = NumberRange.new(1.2, 3.2)
	sparks.SpreadAngle = Vector2.new(20, 20)
	sparks.Parent = bottom

	local light = Instance.new("PointLight")
	light.Brightness = 1.5
	light.Range = 11
	light.Parent = top:Clone()
	light.Parent.Name = "LightPoint"
	light.Parent.Position = Vector3.new(0, 1.3, 0)
	light.Parent.Parent = holder
end

function Builder.Install()
	local model = Instance.new("Model")
	model.Name = "LootChest"

	-- What players bump into and click: a plain box, cheaper than the real shape.
	local hitbox = makePart(Vector3.new(5.2, 2.3, 2.7), CFrame.new(0, 1.15, 0), DEFAULT_GLOW)
	hitbox.Name = "Hitbox"
	hitbox.Transparency = 1
	hitbox.CastShadow = false
	hitbox.CanCollide = true
	hitbox.CanQuery = true
	hitbox.PivotOffset = CFrame.new(0, -1.15, 0)
	hitbox.Parent = model
	model.PrimaryPart = hitbox

	local metal, glow = makePieces()
	joinMetal(metal).Parent = model
	for _, part in ipairs(glow) do
		part.Parent = model
	end
	addBeam(model)

	local storage = game:GetService("ReplicatedStorage")
	require(storage.Shared.LootChest).SetColor(model, DEFAULT_GLOW)
	local previous = storage:FindFirstChild(model.Name)
	if previous then
		previous:Destroy()
	end
	model.Parent = storage
	return model
end

return Builder
