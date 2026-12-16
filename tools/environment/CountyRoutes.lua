local kit=require(script.Parent.DeadCity)
local streets=require(script.Parent.MetroRoads)
local urban=require(script.Parent.MetroBlocks)
local C,V,A=CFrame.new,Vector3.new,CFrame.Angles
local routes={}
local function curve(keys)
	local pts={}
	for i=1,#keys-1 do
		local a,b=keys[i],keys[i+1]
		local m=(b-(keys[i-1] or a))*.5
		local n=((keys[i+2] or b)-a)*.5
		local steps=math.ceil((a-b).Magnitude/58)
		for j=0,steps-1 do
			local t=j/steps
			table.insert(pts,a+(b-a)*(t*t*(3-2*t))+m*(t*(1-t)^2)+n*(t*t*(t-1)))
		end
	end
	table.insert(pts,keys[#keys])
	return pts
end
local entry=urban.node(1,-5)
local highway={
	curve({entry-V(0,.39,0),V(entry.X,1,-1070),V(117,3,-1300),V(86,4.2,-1520),V(152,5,-1770),V(152,5,-1881)}),
	curve({V(152,5,-1959),V(152,5,-2120),V(237,5,-2370),V(250,5,-2610),V(266,5.1,-2734),V(266,5.1,-2848)}),
	curve({V(113,5,-1920),V(-106,5,-1920),V(-353,5,-2030),V(-564,5,-2130),V(-874,5,-2162),V(-1196,5,-2275),V(-1435,5.5,-2366),V(-1467,5.8,-2450),V(-1467,5.8,-2526)}),
}
local function zone(points,first,last)
	local x0,z0,x1,z1=1e5,1e5,-1e5,-1e5
	for i=first,last do
		local v=points[i]
		x0=math.min(x0,v.X) z0=math.min(z0,v.Z)
		x1=math.max(x1,v.X) z1=math.max(z1,v.Z)
	end
	return {x0-27,x1+27,z0-27,z1+27,function(x,z)
		local min,level=1e10,0
		for i=first,last-1 do
			local a,b=points[i],points[i+1]
			local dx,dz=b.X-a.X,b.Z-a.Z
			local u=math.clamp(((x-a.X)*dx+(z-a.Z)*dz)/(dx*dx+dz*dz),0,1)
			local dist=(x-a.X-dx*u)^2+(z-a.Z-dz*u)^2
			if dist<min then min,level=dist,a.Y+(b.Y-a.Y)*u end
		end
		return math.sqrt(min)-16,level-.36
	end}
end
function routes.areas()
	local list={{-1245,-985,-202,452,function(x,z) return math.max(-1245-x,x+985,-202-z,z-452),4.8 end},
		{249,1195,-3321,-2375,function(x,z)
			local r=math.sqrt((x-722)^2+(z+2848)^2)
			return math.max(r-461,164-r),4.9
		end}}
	for _,line in highway do
		for i=1,#line-1,6 do table.insert(list,zone(line,i,math.min(#line,i+6))) end
	end
	table.insert(list,{88,216,-1984,-1856,function(x,z) return math.sqrt((x-152)^2+(z+1920)^2)-47,4.7 end})
	return list
end
function routes.build(parent,origin)
	local m=kit.model(parent,"County Highway",origin)
	local r=streets.new(m,origin)
	for _,points in highway do r.route(points,51,"Express") end
	local hub=V(152,5,-1920)
	r.circle("Roundabout",hub-V(0,.57,0),57,1.1,"road","747470",true)
	r.circle("Kerb",hub-V(0,.1,0),27,.6,"stone","C1B9A3",true)
	r.circle("Island",hub+V(0,.13,0),25,.25,"soil","656446",true)
	for i=1,26 do
		local ang=i*math.pi/13
		local x,z=41*math.sin(ang),41*math.cos(ang)
		local b=kit.factory(m,origin*C(hub+V(x,0,z))*A(0,ang,0),"Worn")
		b("Guide",0,.006,0,5,.036,.31,"plain","CFCAB5",false,2)
	end
	local function board(point,angle,title)
		local b,sign=kit.factory(m,origin*C(point)*A(0,angle,0),"Worn")
		for _,s in {-1,1} do b("Post",s*10,10,0,.48,20,.48,"iron","848980",true) end
		sign(title,0,17,0,27,6,"285548")
	end
	board(V(195,5,-1770),0,"← AIRFIELD    ↑ REACTOR")
	board(V(300,5,-2626),0,"CINDER   DISTRICT")
	board(V(-1060,5,-2162),math.pi/2,"AIRFIELD    01")
	board(V(entry.X-41,1,-1070),math.pi,"DEAD CITY")
end
return routes
