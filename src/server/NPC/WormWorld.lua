--[[
	WormWorld (ModuleScript, server only)

	Where the Sandworm lives (its arena, around the pyramid), who is in it and what is heard there.

		WormWorld.FindArena()                 -> { center, radius }, or nil if the map has none: a part tagged
		                                         "SandwormArena" (as wide as it is), or the Pyramid of the map
		WormWorld.IsInside(arena, position, margin?)
		WormWorld.Prey(arena, margin?)        -> { [character] = root } of those who can be attacked in it
		WormWorld.Params()                    -> RaycastParams that only see the world
		WormWorld.Ground(position)            -> the ground there, its normal and the part it is of; nil if there is none
		WormWorld.IsSand(part)                -> whether a worm can go through that ground
		WormWorld.OpenGround(position, width) -> the same, but only where a worm that wide can come out
		WormWorld.NearestOpen(arena, position, width, from, to) -> that near there, at those distances, or nil
		WormWorld.Loudness(character, root)   -> from how far they are heard now
		WormWorld.IsClear(from, to)           -> nothing of the world is in the way

	The worms are blind: whoever stays still, or crouches, is not found.

	TODO: decision pending. All these numbers are a first proposal for the team to balance.
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Perks = require(Shared:WaitForChild("Perks"))
local TestWorld = require(script.Parent.Parent.TestWorld)

local WormWorld = {}

WormWorld.TAG = "Sandworm" -- Of every worm. Combat and the clients look for it.
local ARENA_TAG = "SandwormArena"
local PYRAMID_RADIUS = 340 -- From its middle: its courtyard, and the dunes around it.
local WALK, RUN, HIDDEN = 62, 150, 12 -- Studs from which they are heard walking, running and hidden.
local STILL_SPEED, RUN_SPEED = 2, 20
local HIDDEN_STANCES = { Crouch = true, Prone = true }
local ABOVE, BELOW = 90, 140 -- Studs, to look for the ground.
local FLAT = 0.75 -- Of the normal of the ground, upwards.
local UNEVEN = 9 -- Studs that the ground may go up or down around where one comes out.

local random = Random.new()

local function flat(vector)
	return Vector3.new(vector.X, 0, vector.Z)
end

-- The widest step of the pyramid says where its middle is: the model also has walls and a sign.
local function pyramidCenter()
	local map = workspace:FindFirstChild("Map")
	local places = map and map:FindFirstChild("Places")
	local pyramid = places and places:FindFirstChild("Pyramid")
	local widest
	for _, part in ipairs(pyramid and pyramid:GetChildren() or {}) do
		if part:IsA("BasePart") and part.Name == "Step" and (not widest or part.Size.X > widest.Size.X) then
			widest = part
		end
	end
	return widest and widest.Position
end

function WormWorld.FindArena()
	local part = CollectionService:GetTagged(ARENA_TAG)[1]
	if part and part:IsA("BasePart") then
		return { center = part.Position, radius = math.max(part.Size.X, part.Size.Z) / 2 }
	end
	local center = pyramidCenter()
	return center and { center = center, radius = PYRAMID_RADIUS } or nil
end

function WormWorld.IsInside(arena, position, margin)
	return flat(position - arena.center).Magnitude < arena.radius + (margin or 0)
end

function WormWorld.Prey(arena, margin)
	local prey = {}
	for _, player in ipairs(Players:GetPlayers()) do
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local root = humanoid and humanoid.Health > 0 and character:FindFirstChild("HumanoidRootPart")
		if
			root
			and WormWorld.IsInside(arena, root.Position, margin)
			and not TestWorld.IsSafePosition(root.Position)
		then
			prey[character] = root
		end
	end
	return prey
end

function WormWorld.Params()
	local bodies = CollectionService:GetTagged(WormWorld.TAG)
	for _, player in ipairs(Players:GetPlayers()) do
		table.insert(bodies, player.Character)
	end
	table.insert(bodies, workspace:FindFirstChild("Zombies"))
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = bodies
	params.RespectCanCollide = true
	params.IgnoreWater = false
	return params
end

function WormWorld.Ground(position, params)
	local hit = workspace:Raycast(
		position + Vector3.new(0, ABOVE, 0),
		Vector3.new(0, -ABOVE - BELOW, 0),
		params or WormWorld.Params()
	)
	if hit and hit.Material ~= Enum.Material.Water then
		return hit.Position, hit.Normal, hit.Instance
	end
	return nil
end

-- Out of the sand, and not through the steps of the pyramid. Where the map has no terrain (a test place), any floor will do.
function WormWorld.IsSand(part)
	return part:IsA("Terrain") or not workspace:FindFirstChild("Map")
end

function WormWorld.OpenGround(position, width)
	local params = WormWorld.Params()
	local ground, normal, part = WormWorld.Ground(position, params)
	if
		not ground
		or normal.Y < FLAT
		or not WormWorld.IsSand(part)
		or TestWorld.IsSafePosition(ground + Vector3.new(0, 3, 0))
	then
		return nil
	end
	for i = 0, 5 do
		local angle = i * math.pi / 3
		local side = WormWorld.Ground(ground + Vector3.new(math.cos(angle), 0, math.sin(angle)) * width, params)
		if not side or math.abs(side.Y - ground.Y) > UNEVEN then
			return nil
		end
	end
	return ground, normal
end

function WormWorld.NearestOpen(arena, position, width, from, to)
	for _ = 1, 14 do
		local angle, distance = random:NextNumber(0, 2 * math.pi), random:NextNumber(from, to)
		local spot = position + Vector3.new(math.cos(angle), 0, math.sin(angle)) * distance
		local ground, normal = nil, nil
		if WormWorld.IsInside(arena, spot) then
			ground, normal = WormWorld.OpenGround(spot, width)
		end
		if ground then
			return ground, normal
		end
	end
	return nil
end

function WormWorld.Loudness(character, root)
	local speed = flat(root.AssemblyLinearVelocity).Magnitude
	if speed < STILL_SPEED then
		return 0
	end
	local loud = HIDDEN_STANCES[character:GetAttribute("Stance")] and HIDDEN or speed > RUN_SPEED and RUN or WALK
	return loud * (1 - Perks.Share(Players:GetPlayerFromCharacter(character), "Quiet"))
end

function WormWorld.IsClear(from, to)
	return workspace:Raycast(from, to - from, WormWorld.Params()) == nil
end

return WormWorld
