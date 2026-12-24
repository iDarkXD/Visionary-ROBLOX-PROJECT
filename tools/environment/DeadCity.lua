-- Studio authoring pass. City uses the existing 90-degree map rotation.
local construct=require(script.Parent.AngelesBuilding)
local weather=require(script.Parent.AngelesWear)
local registry=require(script.Parent.MaterialRegistry)
local City={}
local C,V,A=CFrame.new,Vector3.new,CFrame.Angles
local pi=math.pi
local palette={
	stone="Urban_Precast",brick="Urban_ErodedBrick",plaster="Urban_Stucco",tile="Urban_Terrazzo",
	wood="Timber_Salvaged",iron="Metals_Galvanized",rust="Metals_Rust",soil="Nature_Loam",road="Urban_WetRoad",
}
local function model(parent,name,cf)
	local m=Instance.new("Model")
	m.Name=name
	m.WorldPivot=cf
	m.Parent=parent
	return m
end
local function factory(parent,base,state)
	local function box(name,x,y,z,w,h,d,mat,color,solid,tier,rotation,class)
		local p=Instance.new(class or "Part")
		p.Name=name
		p.Size=V(w,h,d)
		p.CFrame=base*C(x,y,z)*(rotation or CFrame.identity)
		p.Anchored=true
		p.CanTouch=false
		p.CanCollide=solid==true
		p.CanQuery=p.CanCollide
		p.CastShadow=p.CanCollide or h>12
		p.Color=Color3.fromHex(color)
		local id=palette[mat]
		if id then
			p.Material=registry.items[id].base
			if math.min(w*d,w*h,h*d)>3 or mat=="rust" then
				registry.paint(p,id,state,.33)
			end
		else p.Material=Enum.Material.SmoothPlastic end
		if tier then
			assert(not solid)
			p:SetAttribute("NV_Tier",tier)
			p:AddTag("NV_UrbanDetail")
		end
		p.Parent=parent
		return p
	end
	local function sign(text,x,y,z,w,h,color)
		local p=box("Sign",x,y,z,w,h,.55,"plain",color)
		local g=Instance.new("SurfaceGui")
		g.Face=Enum.NormalId.Back
		g.CanvasSize=Vector2.new(1024,1024*h/w)
		g.MaxDistance=340
		g.LightInfluence=.52
		g.Parent=p
		local l=Instance.new("TextLabel")
		l.Size=UDim2.fromScale(.92,.78)
		l.Position=UDim2.fromScale(.04,.11)
		l.BackgroundTransparency=1
		l.TextColor3=Color3.fromHex("EFE1BD")
		l.Font=Enum.Font.GothamBold
		l.TextScaled=true
		l.Text=text
		l.Parent=g
	end
	return box,sign
end
local blocks={
	{"House House House Garage","Motel Hostel Market","Hotel Apartments Garage","Tower Bank Market","Apartments Hostel House House","Garage House House Market"},
	{"Garage Motel House","Museum Market Hostel","Plaza","Crown Tower Bank","Round Hotel Pharmacy","Market Apartments House"},
	{"House House Garage Market","Mall Garage Market","Bank Hotel Tower","Civic","Frame Garage Apartments","Hostel Apartments Motel"},
	{"Garage House House","Hostel Market Motel","Apartments Hotel Market","Garage Apartments Hostel","Motel Pharmacy House","House House Garage House"},
}
local heights={House=0,Garage=0,Market=0,Bank=2,Museum=1,Mall=2,Motel=1,Pharmacy=1,Hostel=3,Hotel=7,Apartments=4,Crown=23,Round=16,Tower=13,Frame=11}
local accents={"884B37","355759","884D45","9D6F39","394F63","607462"}
local walls={"B89973","C1B9A3","B5785B","B1A289","8C8580","966957"}
City.factory=factory
City.model=model
local function make(origin)
	local rng=Random.new(917)
	local city=model(nil,"Angeles",origin)
	city:SetAttribute("GeneratedAngeles",true)
	local palm=workspace.Map.Wilds:FindFirstChild("Palm",true)
	local function plant(parent,base,x,z,scale)
		if not palm then return end
		local tree=palm:Clone()
		tree:ScaleTo(palm:GetScale()*scale)
		tree:PivotTo(base*C(x,-.32,z)*A(0,rng:NextNumber(0,6.28),0))
		tree.Parent=parent
	end
	local function plaza(m,cf,b,civic)
		b("Court",0,.08,0,110,.16,112,"tile","BCAC91",true)
		for i=0,11 do
			local a=i*pi/6
			b("Dry fountain",math.sin(a)*17,1.2,math.cos(a)*17,9.25,2.3,1.5,"stone","A3977E",true,nil,A(0,a,0))
		end
		b("Basin",0,.31,0,.32,33,33,"plain","535749",true,nil,A(0,0,pi/2)).Shape=Enum.PartType.Cylinder
		for i=-1,1 do b("Memorial",i*4,10-i*2,0,2.6,24-i*4,3.4,"rust","6D6752",true,nil,A(0,i,.24*i)) end
		for _,s in {-1,1} do
			for _,t in {-1,1} do
				b("Garden",s*38,.6,t*38,22,1.2,20,"soil","797154",true)
				plant(m,cf,s*38,t*38,1.6)
				b("Bench",s*30,1.5,t*23,13,1,3,"wood","896440",true)
				b("Back",s*30,2.8,t*24.3,13,2,.53,"wood","876045",true)
			end
		end
		local _,sign=factory(m,cf,"Abandoned")
		sign(civic and "CIVIC   GREEN" or "PLAZA   DEL   SOL",0,2.5,50,34,5,"4D6055")
	end
	for row,list in blocks do for col,recipe in list do
		local cf=origin*C((col-3.5)*183,0,(row-2.5)*190)
		local block=model(city,("Block_%d_%d"):format(row,col),cf)
		local b=factory(block,cf,"Abandoned")
		b("Sidewalk",0,-.66,0,151,1.32,158,"stone","A59E90",true)
		for _,s in {-1,1} do
			b("Curb",s*75,.04,0,1,.14,158,"stone","C0BAA5",true)
			b("Curb",0,.04,s*78.5,148,.14,1,"stone","C0BAA5",true)
			plant(block,cf,68*s,61*s,rng:NextNumber(1.05,1.65))
			local x,z=-69*s,65*s
			b("Light pole",x,10,z,.5,20,.5,"rust","514F45",true)
			b("Arm",x,20,z+s*4,.38,.38,8,"iron","6C6A5B")
			b("Streetlight",x,19.72,z+s*8,1.65,.55,3.8,"plain","C3BA95")
			for i=1,5 do
				b("Crumbled curb",x+rng:NextNumber(-4,4),.26,z+rng:NextNumber(-5,5),rng:NextNumber(.55,2.4),.55,1.3,"stone","726956",false,2,A(.15,i,.25),"WedgePart")
			end
		end
		if recipe=="Plaza" or recipe=="Civic" then plaza(block,cf,b,recipe=="Civic") continue end
		local kinds=string.split(recipe," ")
		for i,kind in kinds do
			local wide=#kinds==3 and i==1
			local south=i>#kinds-2
			local x=wide and 0 or ((i==#kinds or (#kinds==4 and i==2)) and 35 or -35)
			local depth=kind=="House" and 40 or kind=="Garage" and 48 or 54
			local width=wide and (kind=="Museum" or kind=="Mall") and 114 or kind=="House" and 42 or wide and 74 or 56
			local localCF=cf*C(x,.12,south and 35 or -35)*A(0,south and 0 or pi,0)
			local house=model(block,kind,localCF)
			local state=(kind=="Frame" or (row*5+col+i)%7==0) and "Devastated" or (row+i)%3==0 and "Ruined" or "Abandoned"
			house:SetAttribute("Decay",state)
			house:SetAttribute("Entrance",localCF:PointToWorldSpace(V(0,0,depth/2+6)))
			local box,sign=factory(house,localCF,state)
			local floors=heights[kind]
			if kind=="Tower" or kind=="Hotel" or kind=="Apartments" then floors+=rng:NextInteger(0,4) end
			construct(kind,box,localCF,house,width,depth,accents[rng:NextInteger(1,6)],walls[rng:NextInteger(1,6)],floors,rng,sign)
		end
	end end
	local streetLevel=origin*C(0,-.31,0)
	local streets=model(city,"Boulevards",streetLevel)
	local road=factory(streets,streetLevel,"Worn")
	for i=-2,2 do for j=-1,1 do
		local x,z=i*183,j*190
		road("Intersection",x,-.62,z,29,1,29,"road","86837D",true)
		for _,s in {-1,1} do
			local px,pz=x+19*s,z-19*s
			road("Signal post",px,9,pz,.48,18,.48,"iron","494C48",true)
			road("Mast arm",px-7*s,17.6,pz,14,.38,.42,"iron","565B53")
			road("Signal",px-13*s,15.5,pz,1.65,4.6,1.24,"plain","514332")
			for k=1,3 do
				road("Lens",px-13*s,18.1-1.3*k,pz-.64*s,.27,1,1,"plain",({"542F28","55472A","243B35"})[k],false,2,A(0,math.pi/2,0)).Shape=Enum.PartType.Cylinder
			end
		end
	end end
	local function avenue(base,count,step)
		local b=factory(streets,base,"Worn")
		for j=1,count do
			local z=(j-(count+1)/2)*step
			b("Asphalt",0,-.62,z,29,1,step-29,"road","86837D",true)
			for i=-4,4 do b("Faded lane",0,-.103,z+i*15,.36,.024,8,"plain","BFA46A") end
			for _,s in {-1,1} do
				if j==1 and s==-1 or j==count and s==1 then continue end
				for i=-4,4 do b("Crosswalk",i*3,-.096,z+s*(step/2-20),1.5,.03,6,"plain","ADA993",false,2) end
			end
		end
	end
	for i=-2,2 do avenue(streetLevel*C(i*183,0,0),4,190) end
	for i=-1,1 do avenue(streetLevel*C(0,0,i*190)*A(0,pi/2,0),6,183) end
	weather(city)
	return city
end
local function prepare()
	local run=game:GetService("RunService")
	assert(run:IsStudio() and not run:IsRunning(),"Edit only")
	return workspace.Map.Places.City,game.ServerStorage
end
function City.install()
	local root,storage=prepare()
	assert(not storage:FindFirstChild("AngelesOriginal"),"Restore the expansion before rebuilding the core")
	local lo,hi=V(1,1,1)*1e5,V(1,1,1)*-1e5
	for _,p in root:GetChildren() do if p.Name=="Wall" then lo=lo:Min(p.Position) hi=hi:Max(p.Position) end end
	assert(math.abs(hi.Z-lo.Z-1116)<1 and math.abs(hi.X-lo.X-776)<1,"Check street grid")
	local origin=C((lo+hi)/2-V(0,4.85,0))*A(0,pi/2,0)
	local old=root:FindFirstChild("Angeles")
	local archive=storage:FindFirstChild("DeadCityArchive")
	assert(not old or old:GetAttribute("GeneratedAngeles"))
	assert(not archive or archive:GetAttribute("GeneratedAngeles"))
	local built=make(origin)
	if not archive then
		archive=Instance.new("Folder")
		archive.Name="DeadCityArchive"
		archive:SetAttribute("GeneratedAngeles",true)
		archive.Parent=storage
		for _,m in root:GetChildren() do
			if m.Name=="Building" or m.Name=="Bus" or m.Name=="Rubble" then m.Parent=archive end
		end
	end
	if old then old:Destroy() end
	built.Parent=root
	return #built:GetDescendants()
end
function City.restore()
	local root,storage=prepare()
	assert(not storage:FindFirstChild("AngelesOriginal"),"Restore the expansion first")
	local archive=storage.DeadCityArchive
	assert(archive:GetAttribute("GeneratedAngeles") and root.Angeles:GetAttribute("GeneratedAngeles"))
	root.Angeles:Destroy()
	for _,item in archive:GetChildren() do item.Parent=root end
	archive:Destroy()
end
return City
