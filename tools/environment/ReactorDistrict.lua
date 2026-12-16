local kit=require(script.Parent.DeadCity)
local roads=require(script.Parent.MetroRoads)
local C,V,A=CFrame.new,Vector3.new,CFrame.Angles
local tau=math.pi*2
local function ruinedBlock(parent,cf,band,index,rng)
	local m=kit.model(parent,({"Ash foundations","Burnt flats","Evacuation quarter"})[band],cf)
	m:SetAttribute("DamageRing",band)
	local b,sign=kit.factory(m,cf,band==3 and "Ruined" or "Devastated")
	local floors=({1,3,4})[band]+rng:NextInteger(0,1)
	if band>1 and index%4==0 then floors=1 end
	if band==3 and index%5==0 then floors=7 end
	local tone=({"514941","746356","9C8369"})[band]
	local width=band==1 and 42 or 52
	b("Scorched yard",0,-1.08,0,width+9,2.2,47,"road","534F48",true)
	b("Footing",0,.24,0,width,.7,35,"stone",tone,true)
	local bays=5
	for j=1,bays do
		local x=(j-3)*width/bays
		local n=math.max(0,floors-rng:NextInteger(0,4-band)-(j==1 and 1 or 0))
		if band==1 then n=j==4 and 1 or 0 end
		local h=n*10+rng:NextNumber(1.7,6)
		b("Burnt wall",x,h/2,-16,width/bays-.1,h,1.7,"brick",tone,true)
		for _,s in {-1,1} do
			local height=math.max(1,h-(s==1 and 4 or 0))
			b("Column",x-width/10,height/2,15*s,1.4,height,1.6,"stone","504940",true)
			b("Rebar",x-width/10,height+.89,s*15,.18,2.7,.18,"rust","724E31",false,2,A(0,0,rng:NextNumber(-.36,.36)))
		end
		for level=1,n do
			local y=level*10
			b("Spandrel",x,y-1.3,15,width/5,2.5,1.2,"stone",tone,true)
			if level==n and (j%2==0 or band<3) then
				b("Slipped slab",x,y-1,2,width/5-.2,.7,24,"stone","675D53",true,nil,A(.16,0,.09))
			end
			if band>1 and rng:NextNumber()<.26*band then
				local glass=b("Smoke glass",x,y-5.9,15,width/5-1.2,6.4,.15,"plain","394747")
				glass.Material=Enum.Material.Glass
				glass.Transparency=.47
				glass.Reflectance=.055
				b("Muntin",x,y-5.9,15.1,.25,6.4,.28,"iron","352F2B",false,2,A(0,0,j==3 and .26 or 0))
			end
		end
		if n==0 or j==1 then
			b("Broken shell",x,2.4,4,width/5,5.8,17,"stone",tone,true,nil,A(0,j*.31,.18),"WedgePart")
		end
	end
	for s=-1,1,2 do
		local height=rng:NextNumber(.29,.8)*floors*10
		b("Gable remnant",s*(width/2-.5),height*.5,0,1.6,height,32,"brick",tone,true,nil,A(0,math.pi,0),"WedgePart")
	end
	for i=1,14 do
		local scale=rng:NextNumber(1,4)
		b("Debris",rng:NextNumber(-24,24),scale*.21,rng:NextNumber(-13,22),scale,scale*.52,scale*1.4,
			i%3==1 and "brick" or "stone",tone,false,2,A(.18,i,.24),"WedgePart")
	end
	if band==3 and index%3==0 then
		b("Canopy",0,7.6,18,30,.54,6,"rust","665046",true,nil,A(.08,0,.055))
		sign(({"DISTRICT  7","COMMISSARY","CLINIC","TRANSIT"})[index%4+1],0,9,16.2,21,3.4,"483E36")
	elseif band==2 and index%4==0 then
		b("Stack",-17,15,-12,32,5,5,"brick","543A32",true,nil,A(0,0,math.pi/2+.09)).Shape=Enum.PartType.Cylinder
	end
	return m
end
local districtPass={}
districtPass.ruin=ruinedBlock
function districtPass.scorch(origin)
	local base=origin*C(722,5.1,-2848)
	local terrain=workspace.Terrain
	local v=V(494,12,494)
	local region=Region3.new(base.Position-v,base.Position+v):ExpandToGrid(4)
	local corner=region.CFrame.Position-region.Size/2
	local mats,fill=terrain:ReadVoxels(region,4)
	for x=1,fill.Size.X do for z=1,fill.Size.Z do
		local point=base:PointToObjectSpace(corner+V(x*4-2,0,z*4-2))
		local r=math.sqrt(point.X^2+point.Z^2)
		local noise=math.noise(x*.053,z*.053,8)*89+math.noise(x*.18,z*.18,5)*30
		if r+noise>462 then continue end
		local mat=if r+noise<218 then Enum.Material.Basalt elseif r+noise<337 then Enum.Material.Slate else Enum.Material.Ground
		for y=fill.Size.Y,1,-1 do
			if fill[x][y][z]>0 and mats[x][y][z]~=Enum.Material.Water then mats[x][y][z]=mat end
		end
	end end
	terrain:WriteVoxels(region,4,mats,fill)
end
function districtPass.build(parent,origin)
	local base=origin*C(722,5.1,-2848)
	local district=kit.model(parent,"Cinder Borough",base)
	local r=roads.new(district,base)
	local rng=Random.new(1987)
	for band,radius in {224,342,456} do
		local points={}
		for i=0,48 do
			local a=i*tau/48
			table.insert(points,V(math.cos(a)*radius,0,math.sin(a)*radius))
		end
		r.route(points,band==3 and 27 or 21,"Street")
	end
	for j=0,7 do
		local a=j*tau/8
		local dir=V(math.cos(a),0,math.sin(a))
		r.segment(dir*190,dir*466,23,"Street",12)
	end
	for band,radius in {178,281,398} do
		local count=band==1 and 16 or band==2 and 24 or 32
		for i=1,count do
			local a=(i-.5)*tau/count
			local x,z=math.cos(a)*radius,math.sin(a)*radius
			if band==1 and math.abs(x)<134 and math.abs(z)<145 then continue end
			local cf=base*C(x,.04,z)*A(0,math.pi/2-a+rng:NextNumber(-.035,.035),0)
			ruinedBlock(district,cf,band,i,rng)
		end
	end
	return district
end
return districtPass
