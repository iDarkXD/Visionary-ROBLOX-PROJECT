local S=game.ServerScriptService.Server
local console=require(S.StaffConsole)
local rules=require(S.OpsTools).Rules
local count=0
for name,rule in pairs(rules) do
	count+=1
	assert(console.Allowed("Owner",name,false),name)
	for _,role in {"Player","Tester","Studio","unknown"} do assert(not console.Allowed(role,name,false),name) end
	for _,role in {"Developer","Admin"} do assert(console.Allowed(role,name,false)==(rule[1]~="owner"),name) end
	assert(console.Allowed("Moderator",name,false)==(rule[1]=="observe"),name)
end
assert(not console.Allowed("Moderator","suspend",false))
assert(console.Allowed("Moderator","warn",false))
assert(not console.Allowed("Admin","role",false))
local clock=require(game.ReplicatedStorage.Shared.DayCycle)
local offset,frozen=workspace:GetAttribute("DayOffset"),workspace:GetAttribute("OpsClock")
clock.Freeze(true)
local ok,problem=pcall(function()
	for h=0,23 do
		clock.SetHour(h)
		assert(math.abs(clock.GetHour()-h)<0.01,h)
	end
	clock.SetHour(20,true)
	assert(clock.IsBloodMoon())
end)
workspace:SetAttribute("DayOffset",offset)
workspace:SetAttribute("OpsClock",frozen)
assert(ok,problem)
return "Passed "..count.." OPS policies and 24h clock"
