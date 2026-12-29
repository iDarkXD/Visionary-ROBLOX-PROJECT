-- Studio server, synthetic profiles. No live accounts or moderation writes.
local S=game.ServerScriptService.Server
local L=require(S.Legion)
local Console=require(S.StaffConsole)
local a,b,c={UserId=1,Name="Founder"},{UserId=2,Name="Second"},{UserId=3,Name="Third"}
local function change(r,p,action,target,inviter)
	return L.Change(r,1,p,"Legion"..action,target,inviter)
end
local old={id=1,members={["1"]="Founder",["2"]="Second"},rep=15}
assert(L.Rank(old,1)=="Founder" and L.Rank(old,2)=="Member")
local r=assert(change(old,a,"Promote",b))
assert(L.CanInvite(r,2) and not L.CanInvite(old,2))
assert(not change(r,b,"Kick",a) and not change(r,b,"Promote",b))
local demoted=assert(change(r,a,"Demote",b))
assert(not change(demoted,c,"Join",nil,2))
r=assert(change(r,c,"Join",nil,2))
assert(L.Rank(r,3)=="Recruit" and not L.CanInvite(r,3))
r=assert(change(r,b,"Promote",c))
assert(L.Rank(r,3)=="Member" and not change(r,b,"Promote",c))
assert(not change(r,c,"Kick",b))
for _=1,3 do r=L.Standing(r,1,2,5) end
assert(r.rep==30 and r.defenses==3)
for _=1,6 do r=assert(L.Salvage(r,3)) end
assert(not L.Salvage(r,3) and not L.Salvage(old,3))
assert(L.Bonus(r)==9 and L.Payout(L.Bonus(r),100)==109)
for _=1,34 do r=L.Standing(r,1,2,5) end
assert(#r.history==30 and L.Bonus(r)==15)
for _=1,6 do r=L.Standing(r,1,2,-15) end
assert(L.Bonus(r)==0 and L.Payout(L.Bonus(r),100)==100)
assert(not Console.Allowed("Player","status",true))
assert(Console.Allowed("Tester","bug",false))
for _,cmd in {"issues","kick","server","weather","event","assets","history","suspend"} do
	assert(not Console.Allowed("Tester",cmd,true),cmd)
end
assert(Console.Allowed("Admin","suspend",false))
assert(not Console.Allowed("Admin","event",true))
assert(Console.Allowed("Developer","assets",false))
assert(Console.Allowed("Developer","event",true))
assert(not Console.Allowed("Developer","weather",false))
assert(not Console.Allowed("Developer","kick",true))
assert(not Console.Allowed("Studio","event",false))
assert(not Console.Allowed("Studio","unknown",true))
return "Legion ranks, stale invites, milestones, history, payout and console role checks OK"
