-- Run via Studio's server command bar during Play. No live saves or sanctions.
assert(game:GetService("RunService"):IsStudio())
local S=game.ServerScriptService.Server
local R=require(S.Regions)
local Guard=require(S.Guard)
local Condition=require(S.Condition)
local Codec=require(S.Inventory.SaveCodec)
local V=Vector3.new
assert(R.Dose(R.core)>R.Dose(R.core+V(70,0,0)))
assert(R.Dose(R.core+V(130,0,0))==0 and R.Dose(workspace.Map.Places.ToxicLake:GetPivot().Position)==0)
assert(R.In("Airfield",workspace.Map.Places.Airfield:GetBoundingBox().Position))
assert(not R.In("Airfield",workspace.Map.Places.Pyramid:GetBoundingBox().Position))
assert(R.In("Pyramid",workspace.Map.Places.Pyramid:GetBoundingBox().Position))
assert(not Guard.Valid(0/0) and not Guard.Valid({a=math.huge}) and Guard.Valid({V(0,2,4),42,"Shoot"}))
local p={}
assert(Guard.Allow(p,"test",0,1) and not Guard.Allow(p,"test",0,1))
local record=Codec.fromSaved({Bag={{id="Machete",condition=99},{id="Flashlight",condition=-10}}})
assert(record.Bag[1].condition==99 and record.Bag[2].condition==0)
Condition.Wear(record.Bag[1],50)
assert(Codec.fromSaved(Codec.toSave(record)).Bag[1].condition==49)
local F=require(S.Facilities)
for level=1,5 do
	assert(not F.Authorized(level-1,level,true))
	assert(not F.Authorized(level,level,false))
	assert(F.Authorized(level,level,true))
end
assert(not F.Authorized(5,5.1,true) and not F.Authorized(5.1,5.1,false))
assert(F.Authorized(5.1,5.1,true) and F.Authorized(5.1,5,true))
assert(workspace.FieldNetwork["Juggernaut Black-Ops"].ArmorMount:GetAttribute("AssetKey")=="JuggernautBlackOps")
local AI=require(S.NPC.FrontierAI)
local fake={}
AI.Alert(fake,"Military",1)
assert(AI.Hostile(fake,"Military",30) and not AI.Hostile(fake,"Visionaries",30))
assert(not AI.Hostile(fake,"Military",121))
local tower=workspace.Map.Places.RadioTower
assert(tower:HasTag("RadioTower") and tower.Console:FindFirstChild("CallAirdrop"))
assert(workspace.FieldNetwork:FindFirstChild("Airlock"))
for _,name in {"Soldier","BlackOps","Medic","Scientist","Farmer","Miner","Mercenary"} do
	assert(workspace.Frontier:FindFirstChild(name),name)
end
return "Region limits, guards, condition codec, access points and population OK"
