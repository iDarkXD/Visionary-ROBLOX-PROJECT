local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local DayCycle = require(Shared:WaitForChild("DayCycle"))
local Perks = require(Shared:WaitForChild("Perks"))
local HIDDEN = { Crouch = 0.5, Prone = 0.35 } -- Times the sight, for who is in those stances.
local EYES = Vector3.new(0, 1.5, 0)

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

-- The one to go after: the one it was after, or the nearest it sees.
local function chooseTarget(data, prey, params, now, revealed)
	local position, kind = data.root.Position, data.kind
	local current = data.target and prey[data.target]
	local patience = 1 - Perks.Share(current and Players:GetPlayerFromCharacter(data.target), "Lost Trail")
	if current and (current.Position - position).Magnitude < kind.lose * patience then
		if canSee(data, current, params) then
			data.seenAt = now
		end
		if now - data.seenAt < kind.loseAfter * patience then
			return data.target, current
		end
	end
	local sight = DayCycle.IsNight() and kind.nightSight or kind.sight
	local best, bestRoot, bestDistance
	for character, root in pairs(prey) do
		local distance = (root.Position - position).Magnitude
		if distance < math.min(sight, bestDistance or math.huge) and distance < noticeDistance(data, character, root, sight, revealed) and canSee(data, root, params) then
			best, bestRoot, bestDistance = character, root, distance
		end
	end
	if best then
		data.seenAt = now
	end
	return best, bestRoot
end

return {
	canSee = canSee,
	chooseTarget = chooseTarget,
	EYES = EYES,
}
