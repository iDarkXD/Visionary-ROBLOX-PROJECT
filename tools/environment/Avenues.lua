-- Install on top of MetroPlan in Edit. Phase archives keep hand-edited shells intact.
local mapBuilder=require(script.Parent.AvenueMap)
local site=require(script.Parent.AngelesSite)
local kit=require(script.Parent.DeadCity)
local roads=require(script.Parent.MetroRoads)
local storage=game.ServerStorage
local C,V,A=CFrame.new,Vector3.new,CFrame.Angles
local pass={}
local function check()
	local rs=game:GetService("RunService")
	assert(rs:IsStudio() and not rs:IsRunning(),"Edit only")
	return workspace.Map
end
local function reserve(o)
	local root=kit.model(nil,"Plant Approach",o)
	local r=roads.new(root,o)
	local h=5.1
	r.route({V(266,h,-2848),V(266,h,-3110),V(279,h,-3180),V(307,h,-3221),V(365,h,-3247),V(450,h,-3255),V(927,h,-3255),
		V(984,h,-3246),V(1026,h,-3213),V(1070,h,-3124),V(1106,h,-3090),V(1140,h,-3090)},37,"Arterial")
	r.segment(V(266,h,-2848),V(534,h,-2848),24,"Street",15)
	local box,sign=kit.factory(root,o*C(373,h,-2871),"Ruined")
	for _,s in {-1,1} do box("Post",s*9,5,0,.42,10,.42,"rust","504B41",true) end
	sign("POWER STATION",0,9,0,24,4,"4B5145")
	local _,name=kit.factory(root,o*C(1111,h+7,-3066)*A(0,-math.pi/2,0),"Worn")
	name("CINDER BOROUGH",0,0,0,29,4,"3A514A")
	root:SetAttribute("ReservedCenter",o:PointToWorldSpace(V(715,h,-2830)))
	root:SetAttribute("ReservedSize",V(690,0,640))
	return root
end
local areas={}
local function strips(x0,x1,z0,z1,h,low,high)
	for start=x0,x1-1,320 do
		table.insert(areas,{start,math.min(x1,start+320),z0,z1,h,low,high})
	end
end
strips(-610,1730,-950,1390,0,-22,91)
strips(1140,2190,-3300,-1570,5.1,-40,67)
strips(246,1140,-3280,-3070,5.1,-14,47)
strips(243,544,-3100,-2820,5.1,-14,47)
local function move(archive,m,cf,destination)
	local ref=Instance.new("ObjectValue")
	ref.Value=m
	ref.Name="Relocation"
	ref:SetAttribute("Initial",m:GetPivot())
	ref:SetAttribute("Entrance",m:GetAttribute("Entrance"))
	local owner=Instance.new("ObjectValue")
	owner.Name="Owner"
	owner.Value=m.Parent
	owner.Parent=ref
	ref.Parent=archive
	m:PivotTo(cf)
	if destination then
		m.Parent=destination
		m:SetAttribute("Entrance",cf:PointToWorldSpace(V(0,0,m.Foundation.Size.Z/2+6)))
	end
end
function pass.prepare()
	local map=check()
	local old=map.Places.City.Angeles
	assert(not storage:FindFirstChild("AvenuesOriginal") and old:GetAttribute("StreetPlan"))
	local o=old:GetPivot()
	local c,moves,spots=mapBuilder.build(old,o,false)
	local borough=mapBuilder.build(old,o,true)
	local link=reserve(o)
	local archive=Instance.new("Folder")
	archive.Name="AvenuesOriginal"
	archive:SetAttribute("Patched",0)
	archive:SetAttribute("Origin",o)
	archive.Parent=storage
	local stage=Instance.new("Folder")
	stage.Name="Staging"
	stage.Parent=archive
	c.Parent=stage
	borough.Parent=stage
	link.Parent=stage
	assert(#moves==321)
	for _,row in moves do move(archive,row[1],row[2],row[3]) end
	local i=0
	for _,car in map.Places.City:GetChildren() do
		if car.Name=="Car" then
			i+=1
			move(archive,car,spots[1+math.floor((i-1)*#spots/26)])
		end
	end
	old.Parent=archive
	map.County["Cinder Borough"].Parent=archive
	c.Parent=map.Places.City
	borough.Parent=map.County
	link.Parent=map.County
	stage:Destroy()
	return #areas
end
function pass.grade(n)
	check()
	local archive=storage.AvenuesOriginal
	local o=archive:GetAttribute("Origin")
	for i=archive:GetAttribute("Patched")+1,math.min(#areas,archive:GetAttribute("Patched")+n) do
		local a=areas[i]
		local tile=Instance.new("Folder")
		tile.Name="Ground"..i
		tile.Parent=archive
		archive:SetAttribute("Patched",i)
		site.grade(tile,o,a[1],a[2],a[3],a[4],false,function(x,z)
			return math.max(a[1]-x,x-a[2],a[3]-z,z-a[4]),a[5]
		end,a[6],a[7])
	end
	return archive:GetAttribute("Patched")
end
function pass.install()
	return pass.grade(pass.prepare())
end
function pass.restore()
	local map=check()
	local archive=storage.AvenuesOriginal
	local c=map.Places.City.Angeles
	local borough=map.County["Cinder Borough"]
	assert(c:GetAttribute("AvenuePlan") and borough:GetAttribute("AvenuePlan"))
	for _,ref in archive:GetChildren() do
		if ref.Name=="Relocation" then
			ref.Value.Parent=ref.Owner.Value
			ref.Value:PivotTo(ref:GetAttribute("Initial"))
			ref.Value:SetAttribute("Entrance",ref:GetAttribute("Entrance"))
		end
	end
	for i=archive:GetAttribute("Patched"),1,-1 do site.restore(archive["Ground"..i]) end
	c:Destroy()
	borough:Destroy()
	map.County["Plant Approach"]:Destroy()
	archive.Angeles.Parent=map.Places.City
	archive["Cinder Borough"].Parent=map.County
	archive:Destroy()
end
return pass
