--[[
	Perception (ModuleScript, server only)

	What a zombie notices (see Zombies). It sees ahead of it, in a cone, and hears around it: more
	whoever runs, less whoever crouches. Seeing somebody is not enough: it has to keep them in sight
	for a moment (less the nearer they are, and at night) before it goes after them. Meanwhile it is
	"noticing" them, and stops to look (see Zombies).

	TODO: decision pending. All these numbers are a first proposal for the team to balance.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local DayCycle = require(Shared:WaitForChild("DayCycle"))
local Perks = require(Shared:WaitForChild("Perks"))

local HIDDEN = { Crouch = 0.5, Prone = 0.35 } -- Times the sight, for who is in those stances.
local EYES = Vector3.new(0, 1.5, 0)
local VIEW_COS = math.cos(math.rad(60)) -- Half of the cone it sees in.
-- Studs it hears from: walking, running (faster than RUN_SPEED), and in those stances.
local HEAR_WALK, HEAR_RUN, HEAR_HIDDEN, RUN_SPEED = 9, 24, 4, 20
-- Seconds it has to keep somebody in sight to go after them, far away, by day and by night. Near
-- them, NEAR_SHARE of that.
local NOTICE_SECONDS, NOTICE_NIGHT_SECONDS, NEAR_SHARE = 1.6, 1.0, 0.25
local FORGETS = 0.5 -- How fast what it noticed goes away out of sight, a share of how it came.

local function canSee(data, root, params)
	local from = data.root.Position + EYES
	return workspace:Raycast(from, root.Position - from, params) == nil
end

-- From how far it sees that character: `sight`, or less. Skills make some harder to notice.
local function noticeDistance(data, character, root, sight, revealed)
	local player = Players:GetPlayerFromCharacter(character)
	if DayCycle.IsNight() and Perks.Has(player, "Nightmare") and not data.hunters[player] and os.clock() > (revealed[player] or 0) then
		return 0
	end
	local stance = character:GetAttribute("Stance")
	local distance = sight * (HIDDEN[stance] or 1) * (1 - Perks.Share(player, "Quiet"))
	if HIDDEN[stance] then
		distance *= 1 - Perks.Share(player, "Shadow")
	end
	if data.root.CFrame.LookVector:Dot(root.Position - data.root.Position) < 0 then
		distance *= 1 - Perks.Share(player, "Blind Side")
	end
	return distance
end

-- From how far it hears them.
local function hearDistance(character, root)
	local player = Players:GetPlayerFromCharacter(character)
	local velocity = root.AssemblyLinearVelocity
	local speed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
	local hear = HIDDEN[character:GetAttribute("Stance")] and HEAR_HIDDEN or speed > RUN_SPEED and HEAR_RUN or HEAR_WALK
	return hear * (1 - Perks.Share(player, "Quiet"))
end

-- Whether it is in the cone it sees in.
local function isAhead(data, offset)
	local flat = Vector3.new(offset.X, 0, offset.Z)
	return flat.Magnitude < 0.1 or data.root.CFrame.LookVector:Dot(flat.Unit) > VIEW_COS
end

-- The one to go after: the one it was after, or one it has noticed for long enough. Also leaves
-- in data.noticing = { character, root, amount (from 0 to 1) } who it is noticing, or nil.
local function chooseTarget(data, prey, params, now, revealed)
	local position, kind = data.root.Position, data.kind
	local deltaTime = math.min(now - (data.perceivedAt or now), 1)
	data.perceivedAt = now
	local current = data.target and prey[data.target]
	local patience = 1 - Perks.Share(current and Players:GetPlayerFromCharacter(data.target), "Lost Trail")
	if current and (current.Position - position).Magnitude < kind.lose * patience then
		if canSee(data, current, params) then
			data.seenAt = now
		end
		if now - data.seenAt < kind.loseAfter * patience then
			data.noticing = nil
			return data.target, current
		end
	end

	-- Who it perceives now: the nearest heard or seen.
	local isNight = DayCycle.IsNight()
	local sight = isNight and kind.nightSight * (workspace:GetAttribute("BloodMoon") and 1.25 or 1) or kind.sight
	local best, bestRoot, bestDistance, heard
	for character, root in pairs(prey) do
		local offset = root.Position - position
		local distance = offset.Magnitude
		if distance < math.max(sight, HEAR_RUN) and distance < (bestDistance or math.huge) then
			local hears = distance < hearDistance(character, root)
			local sees = not hears and distance < sight and isAhead(data, offset)
				and distance < noticeDistance(data, character, root, sight, revealed)
			if (hears or sees) and canSee(data, root, params) then
				best, bestRoot, bestDistance, heard = character, root, distance, hears
			end
		end
	end

	local noticing = data.noticing
	if noticing and noticing.character ~= best then
		-- Out of sight: it forgets, slowly.
		noticing.amount -= deltaTime * FORGETS / (isNight and NOTICE_NIGHT_SECONDS or NOTICE_SECONDS)
		if noticing.amount <= 0 or not prey[noticing.character] then
			data.noticing = nil
		end
	end
	if not best then
		return nil
	end
	if heard then
		data.noticing, data.seenAt = nil, now -- Close enough to hear them: at once.
		return best, bestRoot
	end
	noticing = data.noticing
	if not noticing or noticing.character ~= best then
		noticing = { character = best, amount = 0 }
		data.noticing = noticing
	end
	noticing.root = bestRoot
	local seconds = isNight and NOTICE_NIGHT_SECONDS or NOTICE_SECONDS
	local share = NEAR_SHARE + (1 - NEAR_SHARE) * math.clamp(bestDistance / sight, 0, 1)
	noticing.amount += deltaTime / (seconds * share)
	if noticing.amount < 1 then
		return nil
	end
	data.noticing, data.seenAt = nil, now
	return best, bestRoot
end

return {
	canSee = canSee,
	chooseTarget = chooseTarget,
	EYES = EYES,
}
