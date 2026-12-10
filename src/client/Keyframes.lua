--[[
	Keyframes (ModuleScript, client only)

	Movements made of positions (CFrames, or Vector3s) and when each one is reached.

		local track = {
			{ 0, start },
			{ 0.4, raised },                    -- Reached softly...
			{ 0.5, struck, Keyframes.HARD },    -- ...or speeding up until it hits.
		}
		local cframe = Keyframes.At(track, seconds)
]]

local TweenService = game:GetService("TweenService")

local Keyframes = {}

Keyframes.SOFT = { Enum.EasingStyle.Sine, Enum.EasingDirection.InOut }
Keyframes.HARD = { Enum.EasingStyle.Quad, Enum.EasingDirection.In }
Keyframes.QUICK = { Enum.EasingStyle.Quart, Enum.EasingDirection.Out }

-- The positions it goes between at that moment, and how far along it is, from 0 to 1.
function Keyframes.Between(track, seconds)
	local previous = track[1]
	for i = 2, #track do
		local frame = track[i]
		if seconds < frame[1] then
			local progress = math.max(0, (seconds - previous[1]) / (frame[1] - previous[1]))
			local style = frame[3] or Keyframes.SOFT
			return previous[2], frame[2], TweenService:GetValue(progress, style[1], style[2])
		end
		previous = frame
	end
	return previous[2], previous[2], 1
end

function Keyframes.At(track, seconds)
	local from, to, progress = Keyframes.Between(track, seconds)
	return from:Lerp(to, progress)
end

-- When the last position is reached.
function Keyframes.Length(track)
	return track[#track][1]
end

return Keyframes
