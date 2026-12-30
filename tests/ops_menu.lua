-- Run on Studio client after opening the OPS menu for the first time.
local p=game.Players.LocalPlayer
local data=require(p.PlayerScripts.Client.OpsMenuData)
local gui=p.PlayerGui.Operations
local list=gui.Console.Transcript.Log.Text:split("\n\n")[2]
local available={}
local count=0
for line in list:gmatch("[^\n]+") do
	local key=line:match("^%S+")
	assert(data.byId[key],key)
	available[key]=true
	count+=1
end
local n=0
for _,group in data.groups do
	for _,e in group.entries do
		if p:GetAttribute("StaffRole")=="Studio" then assert(available[e.id],e.id) end
		local v={}
		for i,field in e.fields do v[i]=field.default or "42" end
		local result=data.line(e.id,v)
		assert(result and result:match("^%S+")==e.id and #result<=128,e.id)
		n+=1
	end
end
assert(data.line("vitals",{"View"})=="vitals")
assert(data.line("horde",{"50"})=="horde Town 50")
assert(data.line("clear",{"20"})=="clear mobs 20")
assert(data.line("mutation",{"3","12"})=="mutation 3 12")
assert(data.line("mutation",{"5","Auto"})=="mutation 5")
assert(data.line("setpoint",{"two names"})==nil)
assert(data.line("kick",{"","Spam"})==nil)
for _,id in data.items do
	assert(data.line("item",{id,"max","1"})=="item "..id.." max 1")
end
return ("OPS: %d allowed, %d forms, %d item IDs"):format(count,n,#data.items)
