--[[
	WeaponParts (ModuleScript, client only)

	What the parts of a weapon do while an animation plays with it (WeaponMotions, made with the
	animations): the magazine comes out and goes in, the bolt goes back... A weapon that the
	animation was not made with moves its parts of the same names. The lids of the first aid kits
	open here too, with the animations that use them (see LIDS).

		local motion = WeaponParts.Of("Arma_Fusil_Recargar")  -- nil if its parts do not move
		local pose = WeaponParts.Pose(motion, held, seconds)
			pose.moved[part name] = CFrame, from the handle, to put before where the part is in it
			pose.inHand[part name] = "Left" or "Right" while that hand has it out of the weapon
		WeaponParts.Sounds(motion) -> { { seconds, a name of Effects }... }, those that there are

	On the bodies (see BodyAnimator):
		WeaponParts.Apply(held, pose, hands)  -- hands: { Left = part, Right = part }
		WeaponParts.Rest(held)                -- Every part back in its place.
]]

local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local HeldItem = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("HeldItem"))

local WeaponParts = {}

local folder = script.Parent:WaitForChild("WeaponMotions")
local SOUNDS = { MagOut = true, MagIn = true, Bolt = true, Shell = true, Slide = true }

-- How open the lid is, from 0 to 1, in the animations of what has one: { seconds, open }. They follow
-- the hands of each: when they lift its edge, and when they push it down or let go of it.
local LIDS = {
	Jugador_Botiquin = { { 0.5, 0 }, { 0.7, 0.45 }, { 0.82, 0.85 }, { 0.92, 1 }, { 3.45, 1 }, { 3.6, 0.6 }, { 3.75, 0 } },
	Jugador_Botiquin_Pesado = { { 0.98, 0 }, { 1.13, 0.32 }, { 1.3, 0.85 }, { 1.42, 1 }, { 4.55, 1 }, { 4.65, 0.75 }, { 4.78, 0.32 }, { 4.93, 0 } },
}

local motions = {} -- [name] = the module's table, or false

function WeaponParts.Of(name)
	if not name then
		return nil
	elseif motions[name] == nil then
		local module = folder:FindFirstChild(name)
		motions[name] = module and require(module) or LIDS[name] and { lid = LIDS[name] } or false
	end
	return motions[name] or nil
end

-- Value of a channel at that time.
local function valueAt(keys, seconds)
	if seconds <= keys[1][1] then
		return keys[1][2]
	end
	for i = 2, #keys do
		local key = keys[i]
		if seconds <= key[1] then
			local before = keys[i - 1]
			local span = key[1] - before[1]
			return before[2] + (key[2] - before[2]) * (span > 0 and (seconds - before[1]) / span or 1)
		end
	end
	return keys[#keys][2]
end

local function vector(list)
	return Vector3.new(list[1], list[2], list[3])
end

-- Only the clips with a MagOut cue and a matching hand interval exchange
-- props. Other clips (including single-round animations) keep their own keys.
local function exchangeWindow(motion)
	local eject
	for _, cue in ipairs(motion.sounds or {}) do
		if cue[2] == "MagOut" then eject = cue[1] end
	end
	if not eject then return nil end
	for _, interval in ipairs(motion.held or {}) do
		if interval.part == HeldItem.MAGAZINE then
			local start, finish = interval.from, interval.to
			local release = start + (finish - start) * 0.3
			local replacement = start + (finish - start) * 0.62
			for _, key in ipairs(motion.left or {}) do
				if key[1] > start and key[1] < finish then
					if key[2] == "Free" then release = key[1] end
					if key[2] == "Magazine" then replacement = key[1] end
				end
			end
			-- The Free key marks the hand already below the camera. Let go
			-- on the way down, while the discarded prop is still in frame.
			return start, start + (release - start) * 0.55, replacement, finish
		end
	end
	return nil
end

-- Turns the lid of what is held about its hinge, into `moved`.
local function openLid(held, open, moved)
	local point, axis = held:GetAttribute("HingePoint"), held:GetAttribute("HingeAxis")
	if open <= 0 or not (point and axis) then
		return
	end
	local angle = math.rad((held:GetAttribute("OpenAngle") or 0) * open)
	local turn = CFrame.new(point) * CFrame.fromAxisAngle(axis, angle) * CFrame.new(-point)
	for _, part in ipairs(held:GetDescendants()) do
		if part:IsA("BasePart") and part:GetAttribute("Lid") then
			moved[part.Name] = turn
		end
	end
end

function WeaponParts.Pose(motion, held, seconds)
	local scale = held:GetAttribute("Scale") or 1
	local grip = held:GetAttribute("Grip") or Vector3.zero
	local aim = HeldItem.AIM
	local moved = {}
	for channel, keys in pairs(motion.pieces or {}) do
		local value = valueAt(keys, seconds)
		for _, move in ipairs(motion.moves and motion.moves[channel] or {}) do
			local amount = value
			if move.range then
				local from, to = move.range[1], move.range[2]
				amount = math.clamp((value - from) / math.max(to - from, 1e-3), 0, 1)
			end
			if math.abs(amount) > 1e-4 then
				local axis = aim:VectorToWorldSpace(vector(move.axis).Unit)
				local offset
				if move.degrees then
					local pivot = aim * ((move.pivot and vector(move.pivot) or Vector3.zero) * scale - grip)
					offset = CFrame.new(pivot) * CFrame.fromAxisAngle(axis, math.rad(move.degrees * amount)) * CFrame.new(-pivot)
				else
					offset = CFrame.new(axis * (move.studs or 0) * amount * scale)
				end
				moved[move.part] = offset * (moved[move.part] or CFrame.identity)
			end
		end
	end
	if motion.lid then
		openLid(held, valueAt(motion.lid, seconds), moved)
	end
	local inHand = {}
	for _, out in ipairs(motion.held or {}) do
		if seconds >= out.from and seconds < out.to then
			inHand[out.part] = out.hand
		end
	end
	local pose = { moved = moved, inHand = inHand }
	local start, release, replacement, finish = exchangeWindow(motion)
	if start and seconds >= start and seconds < finish then
		inHand[HeldItem.MAGAZINE] = nil
		pose.exchange = { time = seconds, start = start, release = release, replacement = replacement, finish = finish }
	end
	return pose
end

-- Keep all meshes in the same visual prop together. Only the discarded copy
-- simulates locally. The mounted meshes are reused for the incoming prop.
local exchanges = setmetatable({}, { __mode = "k" })

local function discard(state, frame)
	local model = Instance.new("Model")
	model.Name = "DiscardedMagazine"
	local root
	for part, alpha in pairs(state.parts) do
		local copy = part:Clone()
		for _, child in ipairs(copy:GetChildren()) do
			if not child:IsA("SurfaceAppearance") and not child:IsA("DataModelMesh") then
				child:Destroy()
			end
		end
		copy.Anchored, copy.Massless = false, false
		copy.CanCollide, copy.CanQuery, copy.CanTouch = false, false, false
		copy.Transparency, copy.LocalTransparencyModifier = alpha, 0
		copy.Parent = model
		if root then
			local weld = Instance.new("WeldConstraint")
			weld.Part0, weld.Part1, weld.Parent = root, copy, copy
		else
			root = copy
		end
	end
	if not root then model:Destroy() return end
	model.Parent = workspace
	root.AssemblyLinearVelocity = frame:VectorToWorldSpace(Vector3.new(-2, -2, 0))
	root.AssemblyAngularVelocity = frame.RightVector * 6
	-- The close camera covers very little world space. Keep the fall
	-- readable over several frames even at 30 fps.
	local attachment = Instance.new("Attachment")
	attachment.Parent = root
	local lift = Instance.new("VectorForce")
	lift.Attachment0 = attachment
	lift.ApplyAtCenterOfMass = true
	lift.RelativeTo = Enum.ActuatorRelativeTo.World
	lift.Force = Vector3.yAxis * (root.AssemblyMass * workspace.Gravity * 0.75)
	lift.Parent = root
	Debris:AddItem(model, 0.8)
end

local function restore(held)
	local state = exchanges[held]
	if state then
		for part, alpha in pairs(state.parts) do
			if part.Parent then part.Transparency = alpha end
		end
		exchanges[held] = nil
	end
end

function WeaponParts.Exchange(held, pose, frame, palm, visible)
	local window = pose and pose.exchange
	local state = exchanges[held]
	if not window or not frame then
		restore(held)
		return
	end
	local t = window.time
	if state and t < state.time then
		restore(held)
		state = nil
	end
	if not state then
		state = { parts = {}, time = t }
		for _, part in ipairs(held:GetDescendants()) do
			if part:IsA("BasePart") and part.Name == HeldItem.MAGAZINE then
				state.parts[part] = part.Transparency
			end
		end
		exchanges[held] = state
	end
	local name = HeldItem.MAGAZINE
	local socket = held:GetAttribute("Feed") or Vector3.zero
	local grip = palm and frame:PointToObjectSpace(palm) - socket or Vector3.new(0, -0.7, 0)
	local offset = pose.moved[name] or CFrame.identity
	if t < window.release then
		local progress = (t - window.start) / (window.release - window.start)
		pose.moved[name] = offset:Lerp(CFrame.new(grip), progress * 0.52)
	else
		if not state.dropped then
			if visible and state.time < window.release then discard(state, frame) end
			state.dropped = true
		end
		local hidden = t < window.replacement
		for part, alpha in pairs(state.parts) do
			part.Transparency = hidden and 1 or alpha
		end
		if not hidden then
			local progress = (t - window.replacement) / (window.finish - window.replacement)
			local incoming = grip + Vector3.new(0, -0.55 * (1 - progress), 0)
			pose.moved[name] = CFrame.new(incoming):Lerp(offset, progress * progress)
		end
	end
	state.time = t
end

function WeaponParts.Sounds(motion)
	local list = {}
	for _, sound in ipairs(motion.sounds or {}) do
		if SOUNDS[sound[2]] then
			table.insert(list, sound)
		end
	end
	return list
end

------------------------------------------------------------------------------- On the bodies

-- [held model] = { [part] = { weld, rest, grab? } }: the parts that have moved, joined by a Weld of
-- this client instead of their WeldConstraint.
local joined = setmetatable({}, { __mode = "k" })

local function jointOf(held, part)
	local parts = joined[held]
	if not parts then
		parts = {}
		joined[held] = parts
	end
	local joint = parts[part]
	if not joint then
		local handle = held.PrimaryPart
		local constraint = part:FindFirstChildOfClass("WeldConstraint")
		if not handle or not constraint then
			return nil
		end
		local weld = Instance.new("Weld")
		weld.Name = "Moving"
		weld.Part0, weld.Part1 = handle, part
		weld.C0 = handle.CFrame:ToObjectSpace(part.CFrame)
		constraint.Enabled = false
		weld.Parent = part
		joint = { weld = weld, rest = weld.C0 }
		parts[part] = joint
	end
	return joint
end

function WeaponParts.Apply(held, pose, hands)
	local handle = held.PrimaryPart
	if not handle then
		return
	end
	local seen = {}
	for _, part in ipairs(held:GetDescendants()) do
		if part:IsA("BasePart") and (pose.moved[part.Name] or pose.inHand[part.Name]) then
			local joint = jointOf(held, part)
			if joint then
				seen[part] = true
				local place = (pose.moved[part.Name] or CFrame.identity) * joint.rest
				local hand = hands[pose.inHand[part.Name]]
				if hand then
					-- It stays in the hand as it was taken.
					joint.grab = joint.grab or hand.CFrame:ToObjectSpace(handle.CFrame * place)
					place = handle.CFrame:ToObjectSpace(hand.CFrame * joint.grab)
				else
					joint.grab = nil
				end
				joint.weld.C0 = place
			end
		end
	end
	for part, joint in pairs(joined[held] or {}) do
		if not seen[part] then
			joint.weld.C0, joint.grab = joint.rest, nil
		end
	end
end

function WeaponParts.Rest(held)
	restore(held)
	for _, joint in pairs(joined[held] or {}) do
		joint.weld.C0, joint.grab = joint.rest, nil
	end
end

return WeaponParts
