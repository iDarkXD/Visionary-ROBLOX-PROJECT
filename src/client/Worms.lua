--[[
	Worms (ModuleScript, client only)

	What is seen, heard and felt of the Sandworm and of the worms that it calls (see Worms, on the server): it moves
	their bodies, with the same SandwormMotion as the server; and besides, the sand that they throw up, what
	comes off them, what they throw, and the health of the boss.

		Worms.Start(isVisible)  -- isVisible() says when to show its health.

	The server says what each one does in its attribute Move, "name|server time|rate". Its root jumps from one
	place to another as the server moves it; here it is smoothed, unless it goes under the sand to somewhere else.

	Through the RemoteEvent Worms:
		"Rumble", position, seconds, width   -- It is about to come out there.
		"Throw", what, from, velocity, gravity, seconds, landing, radius, pool (seconds that it stays there)
]]

local CollectionService = game:GetService("CollectionService")
local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Motion = require(Shared:WaitForChild("SandwormMotion"))
local BossBar = require(script.Parent:WaitForChild("BossBar"))
local CameraFeel = require(script.Parent:WaitForChild("CameraFeel"))
local Effects = require(script.Parent:WaitForChild("Effects"))

local Worms = {}

local TAG, BOSS = "Sandworm", "Sandworm"
local BLEND = 0.25 -- Seconds, from one move to the next.
local HIDDEN_START = { Emerge = true, Breach = true, Leap = true } -- They start where nobody sees: nothing to blend.
local SMOOTH, JUMP = 14, 16 -- How fast its root is followed; and studs after which it is somewhere else.
local SEEN, NEAR = 900, 220 -- Studs: farther, it does not move; and the small ones, not in every frame.
local SKIP = 3
local SAND = Color3.fromRGB(196, 164, 118)
local SHAKE_RANGE = 230 -- Of the boss: studs.
local SHOWN_DISTANCE = 360 -- Of its health.
local BAR_TOP = 104 -- Pixels: under that of the Juggernaut.
local TRAIL_SECONDS, GROWL_SECONDS = 0.12, 2.4 -- As it goes under the sand.
local PIECE_SECONDS = 7

-- What happens at each moment of each move. ahead: studs from the root to where; else, at the tip of its jaws if
-- `tip`, or at the root. plume: how wide. For the small ones, everything is as big as they are.
local CUES = {
	Emerge = {
		{ at = 0.02, plume = 26, sound = "Slam", shake = 1.4 },
		{ at = 0.25, plume = 20 },
		{ at = 0.9, sound = "Roar", tip = true, shake = 0.5 },
	},
	Roar = { { at = 0.55, sound = "Roar", tip = true, shake = 1 }, { at = 1.3, shake = 0.8 }, { at = 2, shake = 0.5 } },
	Slam = {
		{ at = 0.35, sound = "BigGrowl", tip = true },
		{ at = 1.32, plume = 24, sound = "Slam", ahead = 72, shake = 1.7 },
	},
	SandSpit = { { at = 0.35, sound = "BigGrowl", tip = true }, { at = 1.18, sound = "Roar", tip = true, shake = 0.4 } },
	Breach = {
		{ at = 0.15, plume = 22, sound = "Slam", ahead = -58, shake = 1.2 },
		{ at = 0.8, sound = "Roar", tip = true },
		{ at = 1.8, plume = 28, sound = "Slam", ahead = 54, shake = 1.6 },
		{ at = 3, plume = 14, ahead = 54 },
	},
	Dive = { { at = 0.7, plume = 20, sound = "Stomp" }, { at = 1.3, plume = 16, shake = 0.4 } },
	Hurt = { { at = 0.05, sound = "Roar", tip = true, shake = 0.6 } },
	Death = {
		{ at = 0.2, sound = "Roar", tip = true, shake = 0.8 },
		{ at = 3.2, plume = 30, sound = "Slam", ahead = 40, shake = 1.6 },
	},
}
local SMALL_CUES = {
	Emerge = { { at = 0.08, plume = 24, sound = "Stomp" } },
	Bite = { { at = 0.4, sound = "Growl1", tip = true } },
	Spit = { { at = 0.7, sound = "Flesh", tip = true } },
	Leap = {
		{ at = 0.1, plume = 18, sound = "Growl2", ahead = -70 },
		{ at = 0.95, plume = 18, sound = "Stomp", ahead = 70 },
	},
	Dive = { { at = 0.4, plume = 20 } },
	Death = { { at = 0.1, sound = "Growl3", tip = true } },
}
local STREAM = NumberRange.new(1.18, 2.4) -- Of SandSpit: seconds.

local THROWN = {
	Acid = {
		size = Vector3.one * 1.7,
		shape = Enum.PartType.Ball,
		color = Color3.fromRGB(150, 205, 50),
		material = Enum.Material.Neon,
		sound = "Flesh",
	},
	Block = {
		size = Vector3.new(6, 4.5, 5),
		shape = Enum.PartType.Block,
		color = Color3.fromRGB(190, 158, 112),
		material = Enum.Material.Sandstone,
		sound = "Slam",
	},
}
local WARNING = Color3.fromRGB(230, 70, 40)

local worms = {} -- [model] = what is known of it (see add)
local frame = 0
local random = Random.new()

------------------------------------------------------------------------------- What it raises

local function shake(amount, position)
	local distance = (workspace.CurrentCamera.CFrame.Position - position).Magnitude
	CameraFeel.Shake(amount * math.max(0, 1 - distance / SHAKE_RANGE))
end

local function puff(position, radius, amount)
	Effects.Plume(position, radius, amount, SAND)
end

local function play(worm, cue, pose)
	local size = worm.body.size
	local position = worm.shown.Position
	if cue.tip then
		position = (worm.shown * pose.Head).Position
	elseif cue.ahead then
		position = worm.shown * Vector3.new(0, 0, -cue.ahead * size)
	end
	if cue.plume then
		puff(position, math.max(1.2, cue.plume * size), worm.isBoss and 34 or 9)
	end
	if cue.sound then
		Effects.Sound(cue.sound, position)
	end
	if cue.shake then
		shake(cue.shake, position)
	end
end

-- The sand that comes out of its mouth.
local function newStream(head)
	local attachment = Instance.new("Attachment")
	attachment.Name = "Stream"
	local emitter = Instance.new("ParticleEmitter")
	emitter.Texture = "rbxasset://textures/particles/smoke_main.dds"
	emitter.Color = ColorSequence.new(SAND)
	emitter.EmissionDirection = Enum.NormalId.Front
	emitter.Size = NumberSequence.new(4, 17)
	emitter.Transparency = NumberSequence.new(0.1, 1)
	emitter.Lifetime = NumberRange.new(0.7, 1)
	emitter.Speed = NumberRange.new(110, 135)
	emitter.SpreadAngle = Vector2.new(5, 5)
	emitter.Rotation = NumberRange.new(0, 360)
	emitter.Rate = 110
	emitter.Enabled = false
	emitter.Parent = attachment
	attachment.Parent = head
	return attachment, emitter
end

-- A plate that is pulled off, or a sac that bursts.
local function comeOff(part)
	local isSac = part:GetAttribute("Zone") == "Weak"
	if isSac then
		Effects.Plume(part.Position, 7, 16, Color3.fromRGB(240, 130, 40))
		Effects.Sound("Flesh", part.Position)
		Effects.Sparks(part.Position, Vector3.yAxis, 24)
		return
	end
	Effects.Sound("Break", part.Position)
	Effects.Dust(part.Position, Vector3.yAxis, 12, SAND)
	local piece = part:Clone()
	for _, child in ipairs(piece:GetChildren()) do
		if not child:IsA("SurfaceAppearance") then
			child:Destroy()
		end
	end
	piece.Transparency = 0
	piece.Anchored, piece.CanCollide, piece.CanQuery, piece.CanTouch = false, true, false, false
	piece.CollisionGroup = part.CollisionGroup
	piece.CFrame = part.CFrame
	piece.Parent = workspace
	local away = (part.Position - workspace.CurrentCamera.CFrame.Position) * Vector3.new(1, 0, 1)
	piece.AssemblyLinearVelocity = (away.Magnitude > 0.1 and away.Unit or Vector3.xAxis) * 14
		+ Vector3.new(random:NextNumber(-12, 12), 32, random:NextNumber(-12, 12))
	piece.AssemblyAngularVelocity = random:NextUnitVector() * 5
	TweenService:Create(
		piece,
		TweenInfo.new(1, Enum.EasingStyle.Linear, Enum.EasingDirection.In, 0, false, PIECE_SECONDS - 1),
		{ Transparency = 1 }
	):Play()
	Debris:AddItem(piece, PIECE_SECONDS)
end

------------------------------------------------------------------------------- What it throws

local function disc(position, radius, color, transparency)
	local part = Instance.new("Part")
	part.Shape = Enum.PartType.Cylinder
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
	part.Material = Enum.Material.Neon
	part.Color = color
	part.Transparency = transparency
	part.Size = Vector3.new(0.15, radius * 2, radius * 2)
	part.CFrame = CFrame.new(position + Vector3.new(0, 0.12, 0)) * CFrame.Angles(0, 0, math.pi / 2)
	part.Parent = workspace
	return part
end

local function onThrow(what, from, velocity, gravity, seconds, landing, radius, pool)
	local look = THROWN[what]
	local part = Instance.new("Part")
	part.Shape, part.Size, part.Color, part.Material = look.shape, look.size, look.color, look.material
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.CFrame = CFrame.new(from)
	part.Parent = workspace
	local mark = disc(landing, radius, WARNING, 0.75)
	local began = os.clock()
	local connection
	connection = RunService.PreSimulation:Connect(function()
		local t = os.clock() - began
		if t < seconds then
			part.CFrame = CFrame.new(from + velocity * t - Vector3.new(0, gravity * t * t / 2, 0))
				* CFrame.Angles(t * 4, t * 2.6, 0)
			return
		end
		connection:Disconnect()
		part:Destroy()
		mark:Destroy()
		Effects.Sound(look.sound, landing)
		Effects.Plume(landing, radius * 0.6, 12, look.color)
		if what == "Block" then
			Effects.Splinters(landing, Vector3.yAxis, 8, look.color)
			shake(0.7, landing)
		end
		if pool > 0 then
			local puddle = disc(landing, radius, look.color, 0.35)
			TweenService:Create(
				puddle,
				TweenInfo.new(1, Enum.EasingStyle.Linear, Enum.EasingDirection.In, 0, false, math.max(0, pool - 1)),
				{ Transparency = 1 }
			):Play()
			Debris:AddItem(puddle, pool)
		end
	end)
end

-- The sand jumps where it is about to come out.
local function onRumble(position, seconds, width)
	local mark = disc(position, width * 1.3, SAND, 0.55)
	Debris:AddItem(mark, seconds)
	Effects.Sound("BigGrowl", position)
	local ends = os.clock() + seconds
	while os.clock() < ends do
		local angle = random:NextNumber(0, 2 * math.pi)
		local out = Vector3.new(math.cos(angle), 0, math.sin(angle)) * random:NextNumber(0, width)
		puff(position + out, 5, 4)
		shake(0.45, position)
		task.wait(0.1)
	end
end

------------------------------------------------------------------------------- Its body

local function readMove(worm)
	local text = worm.model:GetAttribute("Move")
	if not text or text == worm.text then
		return
	end
	local name, at, rate = table.unpack(text:split("|"))
	if not worm.moves[name] then
		return
	end
	local isFirst = worm.text == nil
	worm.text, worm.name, worm.at, worm.rate = text, name, tonumber(at), tonumber(rate)
	worm.from = not HIDDEN_START[name] and worm.last or nil
	worm.changedAt = os.clock()
	-- What had already happened when it arrived here is not seen.
	worm.cuedTo = isFirst and (workspace:GetServerTimeNow() - worm.at) * worm.rate or -1
end

-- Which move it is in now, and at which second of it.
local function timeOf(worm)
	local name = worm.name
	local info, t = worm.moves[name], math.max(0, (workspace:GetServerTimeNow() - worm.at) * worm.rate)
	if info.loops then
		return name, t % info.seconds, t
	elseif t > info.seconds and info.after then
		return info.after, (t - info.seconds) % worm.moves[info.after].seconds, t
	end
	return name, math.min(t, info.seconds), t
end

local function followRoot(worm, deltaTime)
	local goal = worm.root.CFrame
	if (goal.Position - worm.shown.Position).Magnitude > JUMP * math.max(worm.body.size, 0.35) then
		worm.shown = goal
	else
		worm.shown = worm.shown:Lerp(goal, 1 - math.exp(-SMOOTH * deltaTime))
	end
end

local function stalk(worm, now)
	if now < worm.trailAt then
		return
	end
	worm.trailAt = now + TRAIL_SECONDS
	local position = worm.shown.Position
	puff(position, 6, 5)
	shake(0.22, position)
	if now > worm.growlAt then
		worm.growlAt = now + GROWL_SECONDS
		Effects.Sound("Stomp", position)
	end
end

local function update(worm, deltaTime, eyes)
	readMove(worm)
	if not worm.text then
		return
	end
	followRoot(worm, deltaTime)
	local distance = (worm.shown.Position - eyes).Magnitude
	if distance > SEEN or not worm.isBoss and distance > NEAR and (frame + worm.turn) % SKIP ~= 0 then
		return
	end
	local name, t, whole = timeOf(worm)
	local pose = Motion.Pose(name, t, worm.bodyName)
	local now = os.clock()
	if name ~= worm.name and worm.followed ~= worm.text then
		-- That one is over, and it goes on on its own to the next one: from where it was, too.
		worm.followed, worm.from, worm.changedAt = worm.text, worm.last, now
	end
	local blend = (now - worm.changedAt) / BLEND
	if worm.from and blend < 1 then
		for joint, cframe in pairs(pose) do
			pose[joint] = worm.from[joint]:Lerp(cframe, blend)
		end
	end
	worm.last = pose
	local offset = worm.root.CFrame:Inverse() * worm.shown
	for joint, motor in pairs(worm.motors) do
		motor.Transform = motor.C0:Inverse() * offset * pose[joint]
	end
	for _, cue in ipairs(worm.cues[worm.name] or {}) do
		if cue.at > worm.cuedTo and cue.at <= whole then
			play(worm, cue, pose)
		end
	end
	worm.cuedTo = whole
	if worm.isBoss then
		local isSpraying = worm.name == "SandSpit" and whole >= STREAM.Min and whole <= STREAM.Max
		worm.stream.Enabled = isSpraying
		if isSpraying then
			worm.mouth.WorldCFrame = worm.shown * pose.Head * CFrame.new(0, 0, -6)
		end
		if worm.model:GetAttribute("Stalking") then
			stalk(worm, now)
		end
	end
end

local function add(model)
	local root, humanoid = model:WaitForChild("HumanoidRootPart", 10), model:WaitForChild("Humanoid", 10)
	local bodyName = model:GetAttribute("Body")
	local body = Motion.Bodies[bodyName]
	local head = model:WaitForChild("Head", 10)
	if not root or not humanoid or not body or not head or worms[model] then
		return
	end
	local worm = {
		model = model,
		root = root,
		humanoid = humanoid,
		bodyName = bodyName,
		body = body,
		isBoss = bodyName == BOSS,
		moves = Motion.MovesOf(bodyName),
		cues = body.minion and SMALL_CUES or CUES,
		motors = {},
		shown = root.CFrame,
		turn = random:NextInteger(0, SKIP - 1),
		trailAt = 0,
		growlAt = 0,
	}
	for _, motor in ipairs(root:GetChildren()) do
		if motor:IsA("Motor6D") then
			worm.motors[motor.Name] = motor
		end
	end
	if worm.isBoss then
		worm.mouth, worm.stream = newStream(head)
		for _, part in ipairs(model:GetDescendants()) do
			if part:IsA("BasePart") and (part:GetAttribute("Breaks") or part:GetAttribute("Zone") == "Weak") then
				part:GetAttributeChangedSignal("Broken"):Connect(function()
					comeOff(part)
				end)
			end
		end
	end
	worms[model] = worm
end

function Worms.Start(isVisible)
	local bar = BossBar.New("VisionarySandworm", "SANDWORM", { top = BAR_TOP, marks = { 0.75, 0.5 } })
	CollectionService:GetInstanceAddedSignal(TAG):Connect(add)
	CollectionService:GetInstanceRemovedSignal(TAG):Connect(function(model)
		worms[model] = nil
	end)
	for _, model in ipairs(CollectionService:GetTagged(TAG)) do
		task.spawn(add, model)
	end
	ReplicatedStorage:WaitForChild("Worms").OnClientEvent:Connect(function(what, ...)
		if what == "Rumble" then
			onRumble(...)
		elseif what == "Throw" then
			onThrow(...)
		end
	end)
	-- Before the physics: what the motors are told now is seen in this frame.
	RunService.PreSimulation:Connect(function(deltaTime)
		frame += 1
		local eyes = workspace.CurrentCamera.CFrame.Position
		local boss
		for _, worm in pairs(worms) do
			update(worm, deltaTime, eyes)
			if worm.isBoss and worm.humanoid.Health > 0 and (worm.root.Position - eyes).Magnitude < SHOWN_DISTANCE then
				boss = worm.humanoid
			end
		end
		bar.Update(boss and isVisible() and boss or nil, deltaTime)
	end)
end

return Worms
