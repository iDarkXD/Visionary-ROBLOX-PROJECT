--[[
	Effects (ModuleScript, client only)

	What is seen and heard for a moment, only on this client.

		Effects.Sound("Rifle", position) -> whether it is heard  -- See Audio/FallbackSounds.
		Effects.Sparks(position, direction, amount)
		Effects.Dust(position, direction, amount, color)       -- A puff.
		Effects.Plume(position, radius, amount, color)         -- Of sand, as wide as that, that goes up.
		Effects.Splinters(position, direction, amount, color)  -- Pieces that fly off and fall.
		Effects.Flash(position)                                -- Of a shot.
		Effects.Tracer(from, to)                               -- The trail of a bullet.
		Effects.Blast(position, radius)                        -- An explosion.
]]

local Debris = game:GetService("Debris")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Effects = {}

local Sounds = require(script.Parent:WaitForChild("Audio"):WaitForChild("FallbackSounds"))
Effects.Sound = Sounds.Play
Effects.Start = Sounds.Preload

local SPARK, SMOKE = "rbxasset://textures/particles/sparkles_main.dds", "rbxasset://textures/particles/smoke_main.dds"
local SPLINTER_SECONDS = 2.2
local FLASH_SECONDS = 0.06
local BULLET_SPEED, TRAIL = 900, 14 -- Studs per second, and studs.
local BLAST_SECONDS = 0.45
local FIRE = Color3.fromRGB(255, 160, 70)

local random = Random.new()

local function attachmentAt(position, direction)
	local attachment = Instance.new("Attachment")
	-- What it throws goes towards its Y axis.
	attachment.CFrame = CFrame.new(position) * CFrame.fromRotationBetweenVectors(Vector3.yAxis, direction or Vector3.yAxis)
	attachment.Parent = workspace.Terrain
	return attachment
end

local function emit(attachment, amount, properties)
	local emitter = Instance.new("ParticleEmitter")
	emitter.Enabled = false
	for name, value in pairs(properties) do
		emitter[name] = value
	end
	emitter.Parent = attachment
	emitter:Emit(amount)
	Debris:AddItem(attachment, emitter.Lifetime.Max + 0.1)
end

function Effects.Sparks(position, direction, amount)
	emit(attachmentAt(position, direction), amount, {
		Texture = SPARK,
		Color = ColorSequence.new(Color3.fromRGB(255, 226, 150), Color3.fromRGB(255, 120, 40)),
		LightEmission = 1,
		Brightness = 3,
		Size = NumberSequence.new(0.16, 0.02),
		Lifetime = NumberRange.new(0.15, 0.5),
		Speed = NumberRange.new(8, 22),
		SpreadAngle = Vector2.new(50, 50),
		Acceleration = Vector3.new(0, -50, 0),
		Orientation = Enum.ParticleOrientation.VelocityParallel,
		Squash = NumberSequence.new(1.5),
	})
end

function Effects.Dust(position, direction, amount, color)
	emit(attachmentAt(position, direction), amount, {
		Texture = SMOKE,
		Color = ColorSequence.new(color),
		Size = NumberSequence.new(0.4, 1.6),
		Transparency = NumberSequence.new(0.35, 1),
		Lifetime = NumberRange.new(0.3, 0.7),
		Speed = NumberRange.new(2, 6),
		SpreadAngle = Vector2.new(60, 60),
		Rotation = NumberRange.new(0, 360),
		Drag = 4,
	})
end

function Effects.Plume(position, radius, amount, color)
	emit(attachmentAt(position), amount, {
		Texture = SMOKE,
		Color = ColorSequence.new(color),
		Size = NumberSequence.new(radius * 0.35, radius * 1.1),
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.15),
			NumberSequenceKeypoint.new(0.4, 0.45),
			NumberSequenceKeypoint.new(1, 1),
		}),
		Lifetime = NumberRange.new(0.9, 2.2),
		Speed = NumberRange.new(radius * 0.8, radius * 3.2),
		SpreadAngle = Vector2.new(42, 42),
		Rotation = NumberRange.new(0, 360),
		Acceleration = Vector3.new(0, -radius * 1.6, 0),
		Drag = 1.6,
	})
end

function Effects.Splinters(position, direction, amount, color)
	for _ = 1, amount do
		local piece = Instance.new("Part")
		piece.Size = Vector3.new(random:NextNumber(0.1, 0.3), random:NextNumber(0.05, 0.1), random:NextNumber(0.2, 0.7))
		piece.Color = color:Lerp(Color3.new(), random:NextNumber(0, 0.4))
		piece.Material = Enum.Material.Metal
		piece.CanQuery = false
		piece.CanTouch = false
		piece.CastShadow = false
		piece.CustomPhysicalProperties = PhysicalProperties.new(0.2, 0.5, 0.45)
		piece.CFrame = CFrame.new(position) * CFrame.fromOrientation(random:NextNumber(0, 6), random:NextNumber(0, 6), 0)
		piece.Parent = workspace
		piece.AssemblyLinearVelocity = (direction + random:NextUnitVector() * 0.7) * random:NextNumber(10, 24)
		piece.AssemblyAngularVelocity = random:NextUnitVector() * 25
		TweenService:Create(piece, TweenInfo.new(0.5, Enum.EasingStyle.Linear, Enum.EasingDirection.In, 0, false, SPLINTER_SECONDS - 0.5),
			{ Transparency = 1 }):Play()
		Debris:AddItem(piece, SPLINTER_SECONDS)
	end
end

function Effects.Flash(position)
	local attachment = attachmentAt(position)
	local light = Instance.new("PointLight")
	light.Color = Color3.fromRGB(255, 206, 130)
	light.Brightness = 2
	light.Range = 12
	light.Parent = attachment
	task.delay(FLASH_SECONDS, light.Destroy, light)
	emit(attachment, 2, {
		Texture = SPARK,
		Color = ColorSequence.new(Color3.fromRGB(255, 220, 150)),
		LightEmission = 1,
		Brightness = 3,
		Size = NumberSequence.new(0.7, 0.2),
		Lifetime = NumberRange.new(FLASH_SECONDS),
		Speed = NumberRange.new(0),
		Rotation = NumberRange.new(0, 360),
	})
end

function Effects.Tracer(from, to)
	local path = to - from
	local distance = path.Magnitude
	if distance < 4 then
		return
	end
	local direction = path / distance
	local trail = Instance.new("Part")
	trail.Anchored = true
	trail.CanCollide = false
	trail.CanQuery = false
	trail.CanTouch = false
	trail.CastShadow = false
	trail.Material = Enum.Material.Neon
	trail.Color = Color3.fromRGB(255, 214, 140)
	trail.Transparency = 0.35
	trail.Parent = workspace
	local travelled = 0
	local connection
	connection = RunService.RenderStepped:Connect(function(deltaTime)
		local length = math.min(TRAIL, distance - travelled)
		if length <= 0 then
			connection:Disconnect()
			trail:Destroy()
			return
		end
		trail.Size = Vector3.new(0.05, 0.05, length)
		trail.CFrame = CFrame.lookAlong(from + direction * (travelled + length / 2), direction)
		travelled += BULLET_SPEED * deltaTime
	end)
end

function Effects.Blast(position, radius)
	Effects.Sound("Blast", position)
	local ball = Instance.new("Part")
	ball.Shape = Enum.PartType.Ball
	ball.Anchored, ball.CanCollide, ball.CanQuery, ball.CanTouch, ball.CastShadow = true, false, false, false, false
	ball.Material = Enum.Material.Neon
	ball.Color = FIRE
	ball.Size = Vector3.one
	ball.Position = position
	ball.Parent = workspace
	TweenService:Create(ball, TweenInfo.new(BLAST_SECONDS, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ Size = Vector3.one * radius * 1.4, Transparency = 1 }):Play()
	Debris:AddItem(ball, BLAST_SECONDS)
	local attachment = attachmentAt(position)
	local light = Instance.new("PointLight")
	light.Color, light.Brightness, light.Range = FIRE, 6, radius * 3
	light.Parent = attachment
	task.delay(BLAST_SECONDS / 2, light.Destroy, light)
	emit(attachment, 24, {
		Texture = SMOKE,
		Color = ColorSequence.new(Color3.fromRGB(70, 66, 62)),
		Size = NumberSequence.new(radius * 0.3, radius * 0.7),
		Transparency = NumberSequence.new(0.2, 1),
		Lifetime = NumberRange.new(1.2, 2),
		Speed = NumberRange.new(radius * 0.5, radius),
		SpreadAngle = Vector2.new(180, 180),
		Rotation = NumberRange.new(0, 360),
	})
end

-- Loads the sounds ahead of time, or the first one of each kind would be late.

return Effects
