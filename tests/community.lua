-- Studio only. Use a detached copy and synthetic participants.
assert(game:GetService("RunService"):IsStudio())
local S=game.ServerScriptService.Server
local module=S.Community:Clone()
module.Parent=S
local C=require(module)
local function player(id)
	local p={UserId=id,Name="Test"..id,attributes={}}
	function p:SetAttribute(k,v) self.attributes[k]=v end
	function p:GetAttribute(k) return self.attributes[k] end
	return p
end
local a,b,c=player(-123),player(-124),player(-125)
C.Squad(a,"SquadInvite",b)
assert(not C.Friendly(a,b))
C.Squad(b,"SquadJoin")
assert(C.Friendly(a,b) and not C.Friendly(a,c))
C.Squad(b,"SquadFire")
assert(C.Friendly(a,b))
C.Squad(a,"SquadFire")
assert(not C.Friendly(a,b))
C.Squad(a,"SquadFire")
C.Squad(a,"SquadLeave")
assert(b:GetAttribute("Squad")==b.UserId and not C.Friendly(a,b))
C.Squad(b,"SquadLeave")
local l=C.ChangeRoster(nil,a.UserId,a,"LegionCreate")
assert(l and not C.ChangeRoster(nil,a.UserId,b,"LegionCreate"))
local joined=C.ChangeRoster(l,a.UserId,b,"LegionJoin")
assert(joined.members[tostring(b.UserId)] and not l.members[tostring(b.UserId)])
assert(not C.ChangeRoster(joined,a.UserId,b,"LegionKick",a))
assert(not C.ChangeRoster(joined,a.UserId,a,"LegionLeave"))
local left=C.ChangeRoster(joined,a.UserId,a,"LegionKick",b)
assert(not left.members[tostring(b.UserId)])
assert(not next(C.ChangeRoster(left,a.UserId,a,"LegionLeave").members))
local suspension=C.ApplySanction(nil,"Suspend","Spam","Admin",100)
assert(suspension.untilTime==86500)
local record=C.ApplySanction(suspension,"Revoke","Spam","Admin",200)
assert(not record.untilTime and #record.log==2 and suspension.untilTime==86500)
for i=1,35 do record=C.ApplySanction(record,"Warn","Spam","Admin",200+i) end
assert(#record.log==30 and record.log[1].at==235)
module:Destroy()

return "Squad invites, FF permissions, ally classification leadership, Legion roster and sanction history OK"
