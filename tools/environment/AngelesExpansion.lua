local kit=require(script.Parent.DeadCity)
local build=require(script.Parent.AngelesBuilding)
local wear=require(script.Parent.AngelesWear)
local facade=require(script.Parent.AngelesFacades)
local site=require(script.Parent.AngelesSite)
local expansion={}
local C,A=CFrame.new,CFrame.Angles
local pi=math.pi
local walls={"BEAF95","9A7053","A18365","828C88","CEC2A8","896056","887E72"}
local accents={"9B573B","5F433C","35605E","835031","485765","966745"}
local districts={
	Coast={{"House","House","Motel"},{"Motel","Market","House"},{"Apartments","House","House","Hostel"}},
	Arts={{"Museum","Hostel","Market"},{"Hotel","Apartments","Pharmacy"},{"Hostel","Garage","Apartments"}},
	Financial={{"Tower","Bank","Hotel"},{"Apartments","Tower","Pharmacy"},{"Round","Hotel","Market"}},
	Industrial={{"Garage","Garage","Market"},{"Frame","Garage","Garage"},{"Mall","Market","Garage"}},
	Residential={{"House","House","House","House"},{"Apartments","House","House"},{"House","House","Market","House"}},
	MotorRow={{"Garage","Motel","Market"},{"Motel","Garage","Pharmacy"},{"Hostel","Garage","House"}},
	Midtown={{"Hotel","Apartments","Bank"},{"Tower","Motel","Market"},{"Museum","Hotel","Hostel"}},
	Hills={{"House","House","House","Apartments"},{"Apartments","House","House"},{"House","House","Market","House"}},
}
local function district(x,z)
	if x==6 or z==4 then return "Hills" end
	if x==5 then return "Midtown" end
	if z==-5 then return "MotorRow" end
	if x==-4 then return "Coast" end
	if x==4 or z==3 then return "Residential" end
	if z==-4 or (x==3 and z<0) then return "Industrial" end
	if (x==3 or z==-3) and math.abs(x+z)%3~=0 then return "Financial" end
	return "Arts"
end
local floors={House=0,Motel=1,Market=0,Garage=0,Museum=1,Hostel=2,Hotel=6,Pharmacy=0,Tower=13,Round=12,Frame=7,Apartments=3,Bank=2,Mall=2}
local function outside(x,z)
	return x< -3 or x>=3 or z< -2 or z>=2
end
local function streets(parent,origin)
	local base=origin*C(0,-.31,0)
	local m=kit.model(parent,"Outer avenues",base)
	local function road(cf,d)
		local b=kit.factory(m,cf,"Worn")
		b("Asphalt",0,-.62,0,29,1,d-29,"road","86837D",true)
		for i=-4,4 do b("Faded lane",0,-.105,i*15,.32,.027,7,"plain","AC9062",false,2) end
	end
	local b=kit.factory(m,base,"Worn")
	for x=-4,5 do for z=-4,4 do
		if math.abs(x)>=3 or math.abs(z)>=2 then
			b("Intersection",x*183,-.62,z*190,29,1,29,"road","86837D",true)
		end
		if z<4 and (math.abs(x)>=3 or z< -2 or z>=2) then road(base*C(x*183,0,(z+.5)*190),190) end
		if x<5 and (math.abs(z)>=2 or x< -3 or x>=3) then road(base*C((x+.5)*183,0,z*190)*A(0,pi/2,0),183) end
	end end
end
local function suburb(parent,origin,x,z,rng)
	local cf=origin*C((x+.5)*183,0,(z+.5)*190)
	local name=district(x,z)
	local block=kit.model(parent,name.."_"..x.."_"..z,cf)
	block:SetAttribute("District",name)
	local b=kit.factory(block,cf,"Abandoned")
	b("Sidewalk",0,-.78,0,154,1.56,161,"stone","B4A996",true)
	local pool=districts[name]
	local plan=pool[rng:NextInteger(1,#pool)]
	for i,kind in plan do
		local wide=i==1 and #plan==3
		local south=i>#plan-2
		local dx=wide and 0 or ((i==#plan or (#plan==4 and i==2)) and 35 or -35)
		local width=kind=="House" and rng:NextInteger(36,48) or wide and (kind=="Museum" or kind=="Mall" or kind=="Garage") and 109 or wide and 65 or 54
		local depth=kind=="House" and 39 or kind=="Round" and 58 or rng:NextInteger(46,54)
		local base=cf*C(dx,.12,(south and 1 or -1)*rng:NextInteger(34,38))*A(0,south and 0 or pi,0)
		local m=kit.model(block,kind,base)
		local state=rng:NextNumber()<.29 and "Devastated" or rng:NextNumber()<.6 and "Ruined" or "Abandoned"
		m:SetAttribute("Decay",state)
		m:SetAttribute("ShellOnly",true)
		m:SetAttribute("Entrance",base:PointToWorldSpace(Vector3.new(0,0,depth/2+6)))
		local box,sign=kit.factory(m,base,state)
		local n=floors[kind]
		if n>1 then n+=rng:NextInteger(0,n>6 and 5 or 2) end
		build(kind,box,base,m,width,depth,accents[rng:NextInteger(1,#accents)],walls[rng:NextInteger(1,#walls)],n,rng,sign,true)
		if kind=="Garage" then
			for j=-2,2 do
				box("Sawtooth",j*width*.17,14.8,0,depth*.88,4,width*.17,"rust","68554A",true,nil,A(0,pi/2,0),"WedgePart")
			end
		end
	end
	for _,s in {-1,1} do
		local x1,z1=70*s,60*s
		b("Post",x1,8.5,z1,.46,17,.46,"rust","665746",true)
		b("Lamp",x1+3*s,17,z1,6.5,.42,.76,"iron","594F43")
	end
end
local function generate(root)
	local original=root.Angeles
	local cf=original:GetPivot()
	local core=original:Clone()
	local outer=kit.model(core,"OuterDistricts",cf)
	local rng=Random.new(84591)
	for x=-4,4 do for z=-4,3 do
		if outside(x,z) then suburb(outer,cf,x,z,rng) end
	end end
	streets(outer,cf)
	wear(outer)
	for _,m in core:GetDescendants() do if m:GetAttribute("Entrance") then facade(m,rng) end end
	core:SetAttribute("Expanded",true)
	return core
end
expansion.buildBlock=suburb
local function check()
	local run=game:GetService("RunService")
	assert(run:IsStudio() and not run:IsRunning(),"Edit only")
	return workspace.Map.Places.City,game.ServerStorage
end
function expansion.install()
	local root,storage=check()
	assert(not storage:FindFirstChild("AngelesOriginal") and not root.Angeles:GetAttribute("Expanded"),"Restore first")
	local enlarged=generate(root)
	local backup=Instance.new("Folder")
	backup.Name="AngelesOriginal"
	backup:SetAttribute("NV_Extension",true)
	backup.Parent=storage
	local ok,err=pcall(site.prepare,root,backup,root.Angeles:GetPivot())
	if not ok then
		site.restore(backup)
		backup:Destroy()
		enlarged:Destroy()
		error(err)
	end
	root.Angeles.Parent=backup
	enlarged.Parent=root
	return #enlarged:GetDescendants()
end
function expansion.restore()
	local root,storage=check()
	assert(not storage:FindFirstChild("AngelesFringeBackup"),"Restore AngelesFringe before the first expansion")
	local backup=storage.AngelesOriginal
	assert(backup:GetAttribute("NV_Extension") and backup:FindFirstChild("Angeles") and root.Angeles:GetAttribute("Expanded"))
	site.restore(backup)
	root.Angeles:Destroy()
	backup.Angeles.Parent=root
	backup:Destroy()
end
return expansion
