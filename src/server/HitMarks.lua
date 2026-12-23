--[[
	HitMarks (ModuleScript, server only)

	Tells the clients where and how somebody has been hit, for their body to show it (see HitReactions
	and HurtEffect, on the client).

		HitMarks.Mark(character, direction, kind, damage, part?)  -- Before taking the health away.
			-- direction: where it pushes them. kind: "Shot", "Blow" or "Blast". part: the one of
			-- their body that was hit, or its name; the chest if nil.

	Attributes of the character. HitAt is the last one to change:
		HitDirection, HitKind, HitDamage, HitPart    of the last hit. The damage is that of all of
		                                             them, if there have been several at once
		HitAt                                        when, in time of the server
]]

local AT_ONCE = 0.005 -- Seconds between hits that are all of the same shot: the pellets of a shotgun.

local HitMarks = {}

function HitMarks.Mark(character, direction, kind, damage, part)
	local now = workspace:GetServerTimeNow()
	if now - (character:GetAttribute("HitAt") or 0) < AT_ONCE then
		damage += character:GetAttribute("HitDamage") or 0
	end
	character:SetAttribute("HitDirection", direction.Magnitude > 0.01 and direction.Unit or Vector3.zero)
	character:SetAttribute("HitKind", kind)
	character:SetAttribute("HitDamage", damage)
	character:SetAttribute("HitPart", typeof(part) == "Instance" and part.Name or part or "UpperTorso")
	character:SetAttribute("HitAt", now)
end

return HitMarks
