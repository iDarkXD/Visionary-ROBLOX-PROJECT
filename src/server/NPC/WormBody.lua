--[[
	WormBody (ModuleScript, server only)

	The body of a worm: its model, what it is doing, and where each piece is meanwhile.

	The models are those that the upload tool leaves in ServerStorage.Bosses (Sandworm, SandwormHatchling,
	SandwormSpitter and SandwormArmored). Without them, plain ones are made of parts, to try the fight.

	Every piece hangs from the root, which is anchored, and only the clients move them (see Worms, on the
	client). Here they always stay as at rest, so where they are is worked out from the move and its time, with
	the same SandwormMotion that the clients use.

		WormBody.New(name, cframe, parent)   -> worm, under the sand: { model, humanoid, root, kind, name, move, movedAt, rate... }
		WormBody.Play(worm, move, rate?)     -- For everybody. Its attribute Move is "name|server time|rate".
		WormBody.Bury(worm)                  -- Under the sand, at once: as at the end of Dive.
		WormBody.Time(worm)                  -> seconds since that move began, at its rate
		WormBody.SecondsOf(worm, move)       -> how long it lasts
		WormBody.Joint(worm, name, ago?)     -> the CFrame of a joint (Head, Jaw1, Ring01, Tail...)
		WormBody.Tip(worm)                   -> where the tip of its jaws is, and towards where it looks
		WormBody.IsAt(worm, part, position)  -> whether that piece was there a moment ago
		WormBody.Nearest(worm, position)     -> the piece nearest to there, and how far it is
		WormBody.Zone(part)                  -> "Armor", "Flesh", "Mouth" or "Weak"
		WormBody.Break(part)                 -- It comes off: the clients see it fly (its attribute Broken).
		WormBody.SetSolid(worm, isSolid)     -- The players cannot walk through it (only the boss).
]]

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Motion = require(Shared:WaitForChild("SandwormMotion"))
local WormKinds = require(script.Parent.WormKinds)
local WormWorld = require(script.Parent.WormWorld)

local WormBody = {}

local MODELS = "Bosses"
local LATE = { 0, 0.1, 0.2, 0.35, 0.5 } -- Seconds ago that a player may have seen it: the lag, and the flight of the bullet.
local TRUNK = Vector3.new(12, 26, 12) -- What stops the players, of the boss.
local BLEND = 0.25 -- Seconds from one move to the next: see Worms, on the client.
-- The plain ones.
local SAND, SHELL, SOFT, GLOW =
	Color3.fromRGB(150, 118, 82), Color3.fromRGB(72, 60, 48), Color3.fromRGB(150, 90, 84), Color3.fromRGB(255, 124, 32)

------------------------------------------------------------------------------- Plain models

local function plainPart(name, size, color, zone, shape)
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.Color = color
	part.Material = zone == "Weak" and Enum.Material.Neon or Enum.Material.Slate
	part.Shape = shape or Enum.PartType.Block
	part.CanCollide = false
	part.CanTouch = false
	part.Massless = true
	part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	part:SetAttribute("Zone", zone)
	return part
end

local function newPlain(name)
	local body = Motion.Bodies[name]
	local isBoss, size = not body.minion, body.size
	local rest = Motion.Pose("Idle", 0, name)
	local model = Instance.new("Model")
	model.Name = name
	local root = plainPart("HumanoidRootPart", Vector3.new(1, 1, 1), SAND, nil)
	root.Transparency = 1
	root.CanQuery = false
	root.Anchored = true
	root.CFrame = CFrame.identity
	root.Parent = model
	model.PrimaryPart = root
	local function joint(jointName, part, offset)
		part.CFrame = rest[jointName] * offset
		part.Parent = model
		local motor = Instance.new("Motor6D")
		motor.Name = jointName
		motor.Part0, motor.Part1 = root, part
		motor.C0, motor.C1 = rest[jointName], offset:Inverse()
		motor.Parent = root
		return part
	end
	local function attach(base, part, offset)
		part.CFrame = base.CFrame * offset
		part.Parent = base
		local weld = Instance.new("WeldConstraint")
		weld.Part0, weld.Part1 = base, part
		weld.Parent = part
		return part
	end
	local hard = (isBoss or name == "SandwormArmored") and "Armor" or "Flesh"
	local skin = hard == "Armor" and SHELL or name == "SandwormHatchling" and SOFT or SAND
	local head = joint("Head", plainPart("Head", Vector3.new(17, 17, 14) * size, skin, hard), CFrame.new())
	if hard == "Armor" then
		local mouth = isBoss and "Mouth" or "Weak"
		attach(head, plainPart("Throat", Vector3.new(11, 11, 2) * size, GLOW, mouth), CFrame.new(0, 0, -7 * size))
	end
	for i = 1, body.jaws do
		joint("Jaw" .. i, plainPart("Jaw" .. i, Vector3.new(7, 2, 17) * size, skin, hard), CFrame.new(0, 0, -8 * size))
	end
	for i, scale in ipairs(body.scales) do
		local wide = 17 * scale * size
		local ringName = ("Ring%02d"):format(i)
		local ring = joint(
			ringName,
			plainPart(
				ringName,
				Vector3.new(wide, wide, 7 * scale * size),
				isBoss and SAND or skin,
				isBoss and "Flesh" or hard
			),
			CFrame.new()
		)
		if isBoss then
			local plate = attach(
				ring,
				plainPart("PlateTop", Vector3.new(wide * 0.9, 3, 7.6 * scale), SHELL, "Armor"),
				CFrame.new(0, wide / 2 + 1, 0)
			)
			plate:SetAttribute("Breaks", true)
			for _, side in ipairs({ -1, 1 }) do
				local flank = plainPart(
					side < 0 and "PlateSideL" or "PlateSideR",
					Vector3.new(3, wide * 0.8, 7.6 * scale),
					SHELL,
					"Armor"
				)
				attach(ring, flank, CFrame.new(side * (wide / 2 + 1), 1, 0)):SetAttribute("Breaks", true)
			end
		end
		local hasSacs = isBoss and (i == 2 or i == 4 or i == 6)
		for _, side in ipairs(hasSacs and { -1, 1 } or name == "SandwormSpitter" and i == 2 and { 0 } or {}) do
			local sac = plainPart(
				side < 0 and "WeakSacL" or side > 0 and "WeakSacR" or "Sac",
				Vector3.one * 5 * size,
				GLOW,
				"Weak",
				Enum.PartType.Ball
			)
			attach(ring, sac, CFrame.new(side * wide * 0.28, -wide / 2, 0))
		end
	end
	joint("Tail", plainPart("Tail", Vector3.new(6, 6, 20) * size, skin, hard), CFrame.new(0, 0, 10 * size))
	return model
end

-------------------------------------------------------------------------------

local function template(name)
	local models = ServerStorage:FindFirstChild(MODELS)
	local model = models and models:FindFirstChild(name)
	return model and model:Clone() or newPlain(name)
end

-- Every piece, with the joint that it follows and where it is from it.
local function readPieces(model, root)
	local pieces, back = {}, root.CFrame:Inverse()
	for _, motor in ipairs(root:GetChildren()) do
		if motor:IsA("Motor6D") and motor.Part1 then
			local toJoint = motor.C0:Inverse() * back
			pieces[motor.Part1] = { joint = motor.Name, offset = toJoint * motor.Part1.CFrame }
			for _, part in ipairs(motor.Part1:GetDescendants()) do
				if part:IsA("BasePart") then
					pieces[part] = { joint = motor.Name, offset = toJoint * part.CFrame }
				end
			end
		end
	end
	for part, piece in pairs(pieces) do
		piece.radius = part.Size.Magnitude / 2
	end
	return pieces
end

local function newHumanoid(health)
	local humanoid = Instance.new("Humanoid")
	-- It is only here for its health: nothing of how a person moves, or dies.
	humanoid.EvaluateStateMachine = false
	humanoid.RequiresNeck = false
	humanoid.BreakJointsOnDeath = false
	humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	humanoid.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	humanoid.MaxHealth = health
	humanoid.Health = health
	return humanoid
end

function WormBody.New(name, cframe, parent)
	local kind = WormKinds[name]
	local model = template(name)
	local root = model.PrimaryPart
	model:SetAttribute("Body", name)
	model:SetAttribute("Kind", name)
	local worm = {
		name = name,
		kind = kind,
		model = model,
		root = root,
		pieces = readPieces(model, root),
		hunters = {},
	}
	worm.humanoid = newHumanoid(kind.health)
	worm.humanoid.Parent = model
	if not Motion.Bodies[name].minion then
		local trunk = Instance.new("Part")
		trunk.Name = "Trunk"
		trunk.Size = TRUNK
		trunk.Transparency = 1
		trunk.CanCollide, trunk.CanTouch, trunk.CanQuery = false, false, false
		trunk.Massless = true
		trunk.CFrame = root.CFrame
		trunk:SetAttribute("Zone", "Flesh")
		local weld = Instance.new("WeldConstraint")
		weld.Part0, weld.Part1 = root, trunk
		weld.Parent = trunk
		trunk.Parent = model
		worm.trunk = trunk
	end
	root.CFrame = cframe
	WormBody.Bury(worm)
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	model.Parent = parent
	CollectionService:AddTag(model, WormWorld.TAG)
	return worm
end

function WormBody.Play(worm, move, rate)
	assert(Motion.MovesOf(worm.name)[move], move)
	worm.last = worm.move and { move = worm.move, time = WormBody.Time(worm) } or nil
	worm.move, worm.movedAt, worm.rate = move, os.clock(), rate or 1
	worm.model:SetAttribute("Move", ("%s|%.3f|%.3f"):format(move, workspace:GetServerTimeNow(), worm.rate))
end

function WormBody.Bury(worm)
	local since = WormBody.SecondsOf(worm, "Dive") + 1
	worm.last = nil
	worm.move, worm.movedAt, worm.rate = "Dive", os.clock() - since, 1
	worm.model:SetAttribute("Move", ("Dive|%.3f|1"):format(workspace:GetServerTimeNow() - since))
end

function WormBody.SecondsOf(worm, move)
	return Motion.MovesOf(worm.name)[move].seconds
end

function WormBody.Time(worm, ago)
	return math.max(0, os.clock() - worm.movedAt - (ago or 0)) * worm.rate
end

-- How it is, from its root. The move that it was in counts while the clients still see it.
local function poseOf(worm, ago)
	local move, t = worm.move, WormBody.Time(worm, ago)
	if worm.last and os.clock() - worm.movedAt < (ago or 0) then
		move, t = worm.last.move, worm.last.time
	end
	local info = Motion.MovesOf(worm.name)[move]
	if info.loops then
		t %= info.seconds
	elseif t > info.seconds then
		if info.after then
			move, t = info.after, (t - info.seconds) % Motion.MovesOf(worm.name)[info.after].seconds
		else
			t = info.seconds
		end
	end
	return Motion.Pose(move, t, worm.name)
end

function WormBody.Joint(worm, name, ago)
	return worm.root.CFrame * poseOf(worm, ago)[name]
end

function WormBody.Tip(worm)
	local head = WormBody.Joint(worm, "Head")
	return head * Vector3.new(0, 0, -worm.kind.tip), head.LookVector
end

function WormBody.IsAt(worm, part, position)
	if part == worm.trunk then
		return (part.Position - position).Magnitude < part.Size.Y
	end
	local piece = worm.pieces[part]
	if not piece or part:GetAttribute("Broken") then
		return false
	end
	for _, ago in ipairs(LATE) do
		local center = (worm.root.CFrame * poseOf(worm, ago)[piece.joint] * piece.offset).Position
		-- Between one move and the next, the clients blend them: it is not exactly in either.
		local blending = os.clock() - worm.movedAt - ago < BLEND and worm.kind.margin or 0
		if (center - position).Magnitude < piece.radius + worm.kind.margin + blending then
			return true
		end
	end
	return false
end

function WormBody.Nearest(worm, position)
	local pose, best, bestDistance = poseOf(worm), nil, math.huge
	for part, piece in pairs(worm.pieces) do
		if not part:GetAttribute("Broken") then
			local center = (worm.root.CFrame * pose[piece.joint] * piece.offset).Position
			local distance = math.max(0, (center - position).Magnitude - piece.radius * 0.6)
			-- What is weak catches the explosions that touch it.
			if WormBody.Zone(part) == "Weak" then
				distance *= 0.8
			end
			if distance < bestDistance then
				best, bestDistance = part, distance
			end
		end
	end
	return best, bestDistance
end

function WormBody.Zone(part)
	return part:GetAttribute("Zone") or "Flesh"
end

function WormBody.Break(part)
	part:SetAttribute("Broken", true)
	part.Transparency = 1
	part.CanQuery = false
	local light = part:FindFirstChildOfClass("PointLight")
	if light then
		light.Enabled = false
	end
end

function WormBody.SetSolid(worm, isSolid)
	if worm.trunk then
		worm.trunk.CanCollide, worm.trunk.CanQuery = isSolid, isSolid
	end
end

return WormBody
