local kit=require(script.Parent.DeadCity)
local roads=require(script.Parent.MetroRoads)
local shells=require(script.Parent.AvenueShells)
local C,A,V=CFrame.new,CFrame.Angles,Vector3.new
local api={}
local function key(x,z) return tostring(x).."/"..tostring(z) end
local function plant(root,tree,cf,scale)
	local p=tree:Clone()
	p:ScaleTo(tree:GetScale()*scale)
	p:PivotTo(cf)
	p.Parent=root
end
function api.courts(city,small)
	local plan=require(small and script.Parent.CinderLayout or script.Parent.AngelesLayout)
	local base=city:GetAttribute("MapOrigin")
	local grove=city.Roads.Grove
	grove:RemoveTag("NV_TownSurface")
	grove:SetAttribute("NV_Surface",nil)
	grove.MaterialVariant=""
	grove.Material=Enum.Material.Grass
	grove.Color=Color3.fromHex(small and "6E7045" or "617B46")
	local oak=workspace.Map.Wilds:FindFirstChild("Oak",true)
	local folder=kit.model(city,"Shared yards",base)
	local rng=Random.new(3852)
	for i,row in plan.yards do
		local x,z,radius=table.unpack(row)
		local cf=base*C(x,0,z)
		local b=kit.factory(folder,cf,small and "Ruined" or "Abandoned")
		if i%3~=0 then
			local garden=b("Garden",0,.085,0,radius*1.44,.17,radius*1.26,"plain","657747",true)
			garden.Material=Enum.Material.Grass
			for k=1,math.max(2,math.floor(radius/8)) do
				local a=k*2.4
				plant(folder,oak,cf*C(math.sin(a)*radius*.4,-.29,math.cos(a)*radius*.42)*A(0,a,0),rng:NextNumber(.5,.91))
			end
			b("Path",0,.14,0,4,.18,radius*1.47,"stone","AE9E86",true)
		else
			b("Loading court",0,.07,0,radius*1.46,.14,radius*1.28,"road","655E56",true)
			for k=-1,1 do
				local y=2.4+math.abs(k)
				b("Cargo",k*8,y,-4,7,y*2,14,"rust",k==0 and "4D665F" or "825A42",true)
				for j=-2,2 do b("Corrugation",k*8+j*1.4,y,3.08,.18,y*2,.25,"iron","594C41",false,2) end
			end
		end
	end
end
function api.build(original,origin,small)
	local plan=require(small and script.Parent.CinderLayout or script.Parent.AngelesLayout)
	local base=small and origin*C(1140,5.1,-3300) or origin*C(-610,0,-950)
	local city=kit.model(nil,small and "Cinder Borough" or "Angeles",small and base or origin)
	city:SetAttribute("AvenuePlan",true)
	city:SetAttribute("MapOrigin",base)
	local lots=kit.model(city,"Frontages",base)
	local green=kit.model(city,"Parkland",base)
	local b=kit.factory(city,base,"Worn")
	local r=roads.new(city,base)
	local rng=Random.new(small and 743 or 801)
	local oak=workspace.Map.Wilds:FindFirstChild("Oak",true)
	local palm=workspace.Map.Wilds:FindFirstChild("Palm",true)
	local saved,plazas,moves,spots={},{},{},{}
	if not small then
		for _,m in original:GetDescendants() do
			if m:GetAttribute("Entrance") then
				local v=m:GetPivot().Position
				saved[key(math.round(v.X*10),math.round(v.Z*10))]=m
			elseif m:FindFirstChild("Memorial") and m:FindFirstChild("Court") then table.insert(plazas,m) end
		end
	end
	for _,t in plan.paving do
		r.triangle(V(t[1],0,t[2]),V(t[3],0,t[4]),V(t[5],0,t[6]),0,small and "7F776A" or "AEA696")
	end
	local joints={}
	for _,s in plan.roads do
		local a=V(s[1],-.35,s[2])
		local d=V(s[3],-.35,s[4])
		local w=s[5]
		local len=(d-a).Magnitude
		local major=w>=33
		local axis=(d-a).Unit
		local side=axis:Cross(Vector3.yAxis)
		local cls=len<32 and "Lane" or major and "Arterial" or "Street"
		local trim=math.min(len*.27,major and 23 or 8)
		r.segment(a,d,w,cls,trim)
		for _,v in {a,d} do
			local id=key(math.round(v.X),math.round(v.Z))
			if not joints[id] or joints[id][2]<w then joints[id]={v,w} end
		end
		if len>80 then
			for _,sign in {-1,1} do
				local offset=side*sign*(w/2+.73)+V(0,.365,0)
				r.line("Kerb",a+axis*21+offset,d-axis*21+offset,.72,.19,"stone","B2AB99",true)
				local p=a:Lerp(d,sign==1 and .28 or .72)+side*(w/2+2)*sign
				local post=kit.factory(city,base*CFrame.lookAt(p,p+axis),"Ruined")
				post("Lamp",0,8,0,.39,16,.39,"iron","464943",true)
				post("Arm",-sign*2,16,0,4.2,.35,.38,"iron","565451")
				post("Housing",-sign*4,15.8,0,1.6,.52,2,"plain","C3B790")
			end
			if not small and not major and len>135 then
				table.insert(spots,base*CFrame.lookAt(a:Lerp(d,.54),d)*C(w*.28,2.12,0)*A(0,math.pi/2+.07,0))
			end
		end
	end
	for _,j in joints do r.circle("Junction",j[1]-V(0,1.2,0),j[2]/2,2.37,"road","827F79",true) end
	local cx,cz,rad=1933.2,1936.8,347.4
	if small then cx,cz,rad=684,1310,232 end
	r.circle("Ring apron",V(cx,-1.1,cz),rad-16,2.2,"stone","A0957F",true)
	r.circle("Grove",V(cx,-.65,cz),rad-95,1.54,"soil",small and "6A664E" or "687846",true)
	for _,t in plan.trees do
		local inPark=(t[1]-cx)^2+(t[2]-cz)^2<(rad-84)^2
		local tree=if inPark or small or rng:NextNumber()<.64 then oak else palm
		plant(green,tree,base*C(t[1],-.29,t[2])*A(0,rng:NextNumber(0,6.28),0),t[3]*(inPark and 1.12 or .74))
	end
	for i,q in plan.courts do
		assert(plazas[i],"Missing plaza")
		local m=plazas[i]:Clone()
		m:PivotTo(base*C(q[1],0,q[2]))
		m.Parent=green
	end
	for _,q in plan.parking do
		local box=kit.factory(city,base*C(q[1],0,q[2]),"Worn")
		box("Motor court",0,.025,0,46,.1,40,"road","6F6A60",true)
		for k=-3,3 do box("Bay",k*6,.095,0,.22,.03,18,"plain","C6BFA5",false,2) end
	end
	for i,lot in plan.lots do
		local x,z,yaw,w,d,sx,sz=table.unpack(lot)
		local cf=base*C(x,.12,z)*A(0,yaw,0)
		if sx~=0 then
			local m=assert(saved[key(sx,sz)],key(sx,sz))
			saved[key(sx,sz)]=nil
			table.insert(moves,{m,cf,lots})
		else
			local distance=(cf.Position-workspace.Map.Places.PowerPlant:GetPivot().Position).Magnitude
			local band=distance<790 and 1 or distance<1220 and 2 or 3
			shells(lots,cf,w,d,i,small,sz,rng,band)
		end
	end
	assert(not next(saved),"Unassigned buildings")
	city:SetAttribute("BuildingCount",#plan.lots)
	api.courts(city,small)
	return city,moves,spots
end
return api
