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
module:Destroy()

return "Squad invites, FF permissions, ally classification and leadership OK"
