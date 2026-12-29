local S=game.ServerScriptService.Server
local console=require(S.StaffConsole)
local ops=require(S.OpsSpawn)
local catalog=require(game.ReplicatedStorage.Shared.ItemCatalog)
for _,cmd in {"item","drop","airdrop","mob","boss","catalog","cap","resist","vitals"} do
	for _,role in {"Admin","Developer","Studio","Tester","Player"} do
		assert(console.Allowed(role,cmd,false)==(role=="Admin" or role=="Developer"))
		assert(console.Allowed(role,cmd,true)==(role~="Tester" and role~="Player"))
	end
end
local count=0
for id,item in pairs(catalog.ITEMS) do
	local entry=ops.Entry(id,"max",tostring(item.stack or 1))
	if item.unused or (item.accessory and item.accessory.unused) then
		assert(not entry)
	else
		assert(entry and entry.id==id,id)
		assert((entry.amount or 1)==(item.stack or 1))
		if catalog.HasTiers(id) then assert(entry.tier==catalog.MostTier(id)) else assert(entry.tier==nil) end
		count+=1
	end
end
assert(ops.Entry("ak47","T2").tier==2)
assert(not ops.Entry("AK47","999"))
assert(not ops.Entry("RedDot","2"))
assert(not ops.Entry("TacticalVest","1","2"))
assert(not ops.Entry("M203"))
for _,n in {"0","-1","inf","2.5","99999999999","1e3"} do assert(not ops.Entry("Bandage","max",n)) end
assert(ops.Run(nil,"catalog",{"catalog","AK47"},""):find("AK47"))
local vitals=require(S.OpsVitals)
local c=Instance.new("Model")
local h=Instance.new("Humanoid")
h.Parent=c
local actor={Character=c}
for _,bad in {"99","1001","1.1","nan","1e3","-1"} do
	assert(vitals.Run(actor,"cap",{"cap","stamina",bad},"invalid")=="invalid")
end
assert(vitals.Run(actor,"resist",{"resist","damage","96"},"invalid")=="invalid")
vitals.Run(actor,"resist",{"resist","heat","75"})
assert(c:GetAttribute("OpsHeat")==75)
c:Destroy()
return "OPS checks passed: "..count.." available items"
