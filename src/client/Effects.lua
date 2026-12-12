--[[
	Effects (ModuleScript, client only)

	What is seen and heard for a moment, only on this client.

		Effects.Sound("Rifle", position) -> whether it is heard  -- A name of SOUNDS.
		Effects.Sparks(position, direction, amount)
		Effects.Dust(position, direction, amount, color)       -- A puff.
		Effects.Splinters(position, direction, amount, color)  -- Pieces that fly off and fall.
		Effects.Flash(position)                                -- Of a shot.
		Effects.Tracer(from, to)                               -- The trail of a bullet.
		Effects.Blast(position, radius)                        -- An explosion.
]]

local ContentProvider = game:GetService("ContentProvider")
local Debris = game:GetService("Debris")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Effects = {}

-- TODO: decision pending (the team's own sounds). All of them are free for any Roblox game.
-- range: studs at which they are no longer heard. start: seconds of it that are left out.
-- length: the most seconds that it is heard. apart: the least seconds from one to the next
-- nearby; those in between, as when several crates are opened at once, are not heard.
local SOUNDS = {
	Rifle = { id = "rbxassetid://9114727430", volume = 0.6, range = 500 },
	Pistol = { id = "rbxassetid://9117396996", volume = 0.6, range = 400 },
	Shotgun = { id = "rbxassetid://9112910245", volume = 0.8, range = 500 },
	Sniper = { id = "rbxassetid://9117400892", volume = 0.9, pitch = 0.85, range = 700 },
	Silenced = { id = "rbxassetid://9119135796", volume = 0.5, range = 120 },
	Magnum = { id = "rbxassetid://9117396996", volume = 0.8, pitch = 0.78, range = 500 },
	Heavy = { id = "rbxassetid://9117400892", volume = 1, pitch = 0.62, range = 900 },
	Launcher = { id = "rbxassetid://9112910245", volume = 0.7, pitch = 0.55, range = 400 },
	Blast = { id = "rbxassetid://9120803189", volume = 1.6, pitch = 0.32, range = 700 },
	Empty = { id = "rbxassetid://9117396156", volume = 0.5, range = 40 },
	MagOut = { id = "rbxassetid://9113104335", volume = 0.7, range = 40 },
	MagIn = { id = "rbxassetid://9113104337", volume = 0.5, range = 40 },
	Bolt = { id = "rbxassetid://9113104517", volume = 0.45, pitch = 0.8, start = 0.2, range = 40 },
	Shell = { id = "rbxassetid://9113104208", volume = 0.45, pitch = 1.15, range = 40 },
	Swing = { id = "rbxassetid://9120972321", volume = 0.6, range = 60 },
	Flesh = { id = "rbxasset://sounds/splat.wav", volume = 0.5, pitch = 0.85, range = 90 },
	MetalHit = { id = "rbxassetid://9116674243", volume = 0.7, range = 120 },
	Clang = { id = "rbxassetid://9119074309", volume = 0.6, range = 120 },
	Break = { id = "rbxassetid://9120803189", volume = 0.9, range = 150, apart = 1.2 },
	Creak = { id = "rbxassetid://9116604303", volume = 0.6, range = 90 },
	LightSwitch = { id = "rbxassetid://9114480271", volume = 2, start = 0.12, range = 20 },
	PickUp = { id = "rbxassetid://9113248978", volume = 0.7, start = 0.1, range = 40, apart = 0.4 },
	Rummage = { id = "rbxassetid://9113468529", volume = 3, start = 0.8, length = 1.5, range = 60, apart = 1 },
	Slide = { id = "rbxassetid://9125380604", volume = 1.8, start = 1.45, length = 0.8, range = 90 },
	Thud = { id = "rbxassetid://9113469779", volume = 1.6, start = 1.25, length = 0.4, range = 90 },
	VaultOpen = { id = "rbxassetid://9116604318", volume = 0.8, range = 90 },
	VaultClose = { id = "rbxassetid://9116580704", volume = 0.8, range = 90 },
	Growl1 = { id = "rbxassetid://121066883602737", volume = 0.7, range = 110 },
	Growl2 = { id = "rbxassetid://129294628821291", volume = 0.7, range = 110 },
	Growl3 = { id = "rbxassetid://100949226522885", volume = 0.7, range = 110 },
	Growl4 = { id = "rbxassetid://130156156621885", volume = 0.7, range = 110 },
	Roar = { id = "rbxassetid://121066883602737", volume = 1.6, pitch = 0.5, range = 350 },
	BigGrowl = { id = "rbxassetid://129294628821291", volume = 1.2, pitch = 0.55, range = 180 },
	Stomp = { id = "rbxassetid://9116580704", volume = 0.5, pitch = 0.55, range = 110 },
	Slam = { id = "rbxassetid://9120803189", volume = 1.2, pitch = 0.5, range = 200 },
}
local SOUND_SECONDS = 6
local NEARBY = 40 -- Studs.
local SPARK, SMOKE = "rbxasset://textures/particles/sparkles_main.dds", "rbxasset://textures/particles/smoke_main.dds"
local SPLINTER_SECONDS = 2.2
local FLASH_SECONDS = 0.06
local BULLET_SPEED, TRAIL = 900, 14 -- Studs per second, and studs.
local BLAST_SECONDS = 0.45
local FIRE = Color3.fromRGB(255, 160, 70)

local random = Random.new()
local lastSounds = {} -- [name] = { at, position }, of those with `apart`.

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

function Effects.Sound(name, position)
	local info = SOUNDS[name]
	if info.apart then
		local last, now = lastSounds[name], os.clock()
		if last and now - last.at < info.apart and (position - last.position).Magnitude < NEARBY then
			return false
		end
		lastSounds[name] = { at = now, position = position }
	end
	local attachment = attachmentAt(position)
	local sound = Instance.new("Sound")
	sound.SoundId = info.id
	sound.Volume = info.volume
	sound.PlaybackSpeed = (info.pitch or 1) * random:NextNumber(0.94, 1.06)
	sound.RollOffMode = Enum.RollOffMode.InverseTapered
	sound.RollOffMinDistance = 8
	sound.RollOffMaxDistance = info.range
	sound.TimePosition = info.start or 0
	sound.Parent = attachment
	sound:Play()
	Debris:AddItem(attachment, info.length or SOUND_SECONDS)
	return true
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
function Effects.Start()
	local sounds = {}
	for _, info in pairs(SOUNDS) do
		local sound = Instance.new("Sound")
		sound.SoundId = info.id
		table.insert(sounds, sound)
	end
	task.spawn(ContentProvider.PreloadAsync, ContentProvider, sounds)
end

return Effects
