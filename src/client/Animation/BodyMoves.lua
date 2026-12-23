--[[
	BodyMoves (ModuleScript, client only)

	Moves of the whole body made here, over whatever its joints were doing: the attacks of the
	zombies (see ZombieAttacks). The feet stay where they were, however low the hips go, unless the
	move itself takes a step; so it can be made standing, walking or limping.

		BodyMoves.Apply(body, move, seconds)  -- body: the one of BodyAnimator, with its joints
		BodyMoves.Ground(body, change)        -- change() moves the root and the waist: the feet stay
		BodyMoves.Length(move)

	Fields of a move, all optional, tracks of Keyframes in the axes of Body:
		hips           around the hips of a body that stands still: where they go and how they turn
		waist, neck    how those joints turn
		right, left    { seconds, Vector3, style? }: where each palm goes, seen from the chest at rest.
		               The arms swing from one to the other, around the shoulder
		rightWrist, leftWrist
		rightStep, leftStep    { seconds, Vector3, style? }: how far that foot goes from its place
		blendIn, blendOut      seconds that it takes to start over what it was doing, and to leave it
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Body = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Body"))
local Keyframes = require(script.Parent.Parent:WaitForChild("Keyframes"))
local Poses = require(script.Parent:WaitForChild("BodyPoses"))

local BodyMoves = {}

local HIPS = Poses.HIPS
local BLEND_IN, BLEND_OUT = 0.08, 0.3
local SIDES = { Right = 1, Left = -1 }
local ELBOW = Vector3.new(0.9, -0.6, 0.35) -- To where the elbows go: outwards, as those who do not mind.
local TRACKS = { "hips", "waist", "neck", "right", "left", "rightStep", "leftStep" }

local arms = {} -- [track of palms] = { the same track, of the shoulder; and of the elbow }

-- What a joint has, as if the body were of the normal size; and back.
local function normal(transform, scale)
	return transform.Rotation + transform.Position / scale
end

local function blend(body, name, pose, amount)
	local motor = body.joints[name]
	motor.Transform = motor.Transform:Lerp(pose.Rotation + pose.Position * body.scale, amount)
end

-- Where each foot is, from the joints: seen from the body.
local function footOf(body, side, hips)
	local joints, place, last = body.joints, hips, nil
	for _, name in ipairs({ "Hip", "Knee", "Ankle" }) do
		local at = Body.JOINTS[side .. name].at
		place *= CFrame.new(last and at - last or at) * normal(joints[side .. name].Transform, body.scale)
		last = at
	end
	return place
end

local function hipsOf(body)
	return HIPS * normal(body.joints.Root.Transform, body.scale) * HIPS:Inverse()
end

function BodyMoves.Ground(body, change, steps, amount)
	local hips = hipsOf(body)
	local feet = { Right = footOf(body, "Right", hips), Left = footOf(body, "Left", hips) }
	change()
	hips = hipsOf(body)
	for side, sign in pairs(SIDES) do
		local foot = feet[side]
		if steps and steps[side] then
			foot += steps[side]
		end
		local upper, lower =
			Body.Reach(side .. "Leg", hips:PointToObjectSpace(foot.Position), Vector3.new(sign * 0.15, 0, -1))
		local ankle = (hips.Rotation * upper.Rotation * lower):Inverse() * foot.Rotation
		blend(body, side .. "Hip", upper, amount or 1)
		blend(body, side .. "Knee", lower, amount or 1)
		blend(body, side .. "Ankle", ankle, amount or 1)
	end
end

-- The arms go around the shoulder, not straight through the body.
local function armOf(track, side)
	if not arms[track] then
		local shoulder, elbow = {}, {}
		for i, key in ipairs(track) do
			local upper, lower =
				Body.Reach(side .. "Arm", key[2], (key[4] or ELBOW) * Vector3.new(SIDES[side], 1, 1), Poses.SHRUG)
			shoulder[i], elbow[i] = { key[1], upper, key[3] }, { key[1], lower, key[3] }
		end
		arms[track] = { shoulder, elbow }
	end
	return arms[track][1], arms[track][2]
end

function BodyMoves.Length(move)
	if not move.length then
		local length = 0
		for _, name in ipairs(TRACKS) do
			length = move[name] and math.max(length, Keyframes.Length(move[name])) or length
		end
		move.length = length
	end
	return move.length
end

-- How much of it is seen at that moment, from 0 to 1.
local function amountAt(move, seconds)
	local left = BodyMoves.Length(move) - seconds
	local amount = math.clamp(math.min(seconds / (move.blendIn or BLEND_IN), left / (move.blendOut or BLEND_OUT)), 0, 1)
	return amount * amount * (3 - 2 * amount)
end

function BodyMoves.Apply(body, move, seconds)
	local amount = amountAt(move, seconds)
	if amount <= 0 then
		return
	end
	local steps = {}
	for side in pairs(SIDES) do
		local track = move[side:lower() .. "Step"]
		steps[side] = track and Keyframes.At(track, seconds) * amount
	end
	BodyMoves.Ground(body, function()
		if move.hips then
			blend(body, "Root", Keyframes.At(move.hips, seconds), amount)
		end
	end, steps, amount)
	if move.waist then
		blend(body, "Waist", Keyframes.At(move.waist, seconds), amount)
	end
	if move.neck then
		blend(body, "Neck", Keyframes.At(move.neck, seconds), amount)
	end
	for side in pairs(SIDES) do
		local name = side:lower()
		if move[name] then
			local shoulder, elbow = armOf(move[name], side)
			blend(body, side .. "Shoulder", Keyframes.At(shoulder, seconds), amount)
			blend(body, side .. "Elbow", Keyframes.At(elbow, seconds), amount)
			local wrist = move[name .. "Wrist"]
			blend(body, side .. "Wrist", wrist and Keyframes.At(wrist, seconds) or CFrame.identity, amount)
		end
	end
end

return BodyMoves
