-- One digit per completed stage. A pending stage cannot be skipped or bought twice.
local Tree = {}
Tree.Interval = 600
Tree.Stages = { "Initial", "Progression", "Midpoint", "Advanced", "Mutant" }
Tree.Branches = { "Strength", "Agility", "Adaptation" }
Tree.Nodes = {
	{ "Grip   +10% melee", "Reflexes   -15% sway", "Immunity   -50% bite infection" },
	{ "Impact   +15% melee", "Stride   +8% sprint", "Repair   +25% recovery" },
	{ "Hide   -10% hit damage", "Leap   +20% jump height", "Night vision" },
	{ "Rage   +25% melee below half HP", "Momentum   -25% sprint cost", "Filter   -50% radiation intake" },
	{ "Titan   +20% max HP", "Hunter   +15% sprint", "Regrowth   +60% recovery" },
}

function Tree.Has(player, stage, branch)
	local path = player:GetAttribute("MutationPath") or ""
	return path:sub(stage, stage) == tostring(branch)
end

function Tree.Valid(state)
	if type(state) ~= "table" or type(state.path) ~= "string" or state.path:find("[^123]") then return false end
	local n = #state.path
	return type(state.stage) == "number" and state.stage >= 1 and state.stage <= #Tree.Stages
		and (state.stage == n or state.stage == n + 1)
		and type(state.seconds) == "number" and state.seconds >= 0 and state.seconds < Tree.Interval
end

function Tree.Bitten(bloodMoon, bite, roll)
	return bloodMoon == true and bite == true and roll >= 0 and roll < 0.01
end

function Tree.Choose(state, stage, branch)
	if not Tree.Valid(state) or stage ~= state.stage or #state.path ~= stage - 1 then return false end
	if branch ~= 1 and branch ~= 2 and branch ~= 3 then return false end
	state.path ..= tostring(branch)
	return true
end

function Tree.Advance(state, seconds)
	if not Tree.Valid(state) or state.stage == #Tree.Stages or #state.path < state.stage then return false end
	state.seconds += seconds
	if state.seconds < Tree.Interval then return false end
	state.seconds = 0
	state.stage += 1
	return true
end

return Tree
