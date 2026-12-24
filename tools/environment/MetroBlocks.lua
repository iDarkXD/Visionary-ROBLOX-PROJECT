local kit=require(script.Parent.DeadCity)
local roads=require(script.Parent.MetroRoads)
local C,A,V=CFrame.new,CFrame.Angles,Vector3.new
local pi=math.pi
local Urban={}
local function node(x,z)
	local dx=math.clamp(math.min(x+4,7-x),0,1)
	local dz=math.clamp(math.min(z+5,5-z),0,1)
	local sx=math.sin(z*.95)*32+math.sin(z*.62+x*.55)*12
	local sz=math.sin(x*1.2)*29+math.sin(x*.55+z*.91)*11
	if x==5 and z<=-2 or x==4 and z<=-4 or x==6 and (z<=-1 or z>=4) or x==-3 and z>=4 then dx=0 end
	if z==-4 and x>=4 or z==-2 and x>=5 or z==-1 and x>=6 or z==4 and (x<=-3 or x>=6) then dz=0 end
	return V(x*183+dx*sx,0,z*190+dz*sz)
end
Urban.node=node
local function width(i)
	return i==1 and 40 or i==-2 and 32 or i%2==0 and 22 or 26
end
local function cross(j)
	return j==0 and 40 or j==3 and 32 or j%2==0 and 26 or 21
end
local function inset(pt,a,b,d1,d2)
	local u,v=(a-pt).Unit,(b-pt).Unit
	local sin=u:Cross(v).Magnitude
	return pt+u*(d1/sin)+v*(d2/sin)
end
local function fit(polygon,center,angle,w,d)
	local rot=A(0,angle,0)
	local right,front=rot.XVector,rot.ZVector
	local point=center
	for iter=1,4 do
		for i,a in polygon do
			local edge=polygon[i%4+1]-a
			local normal=edge:Cross(Vector3.yAxis).Unit
			local gap=(point-a):Dot(normal)-math.abs(normal:Dot(right))*w/2-math.abs(normal:Dot(front))*d/2
			if gap<2.8 then point+=normal*(2.8-gap) end
		end
	end
	return C(point)*rot
end
local function conflict(a,b)
	for _,axis in {a.cf.XVector,a.cf.ZVector,b.cf.XVector,b.cf.ZVector} do
		local function span(t) return (math.abs(t.cf.XVector:Dot(axis))*t.w+math.abs(t.cf.ZVector:Dot(axis))*t.d)*.5 end
		if math.abs((a.cf.Position-b.cf.Position):Dot(axis))>span(a)+span(b)+6.5 then return false end
	end
	return true
end
local function layout(m,polygon,idx,n,mode,rng,placed)
	local w,d=m.Foundation.Size.X,m.Foundation.Size.Z
	local face,slot
	if n==3 and idx==1 then face,slot=mode,.5
	else
		local j=idx-(n==3 and 2 or 1)
		local corner=(mode+(n==3 and 3-j or j))%4
		local nextSide=(n==3 and j==0) or (n==4 and mode%2==0)
		face=nextSide and corner or (corner+3)%4
		slot=nextSide and .25 or .75
	end
	local a,b=polygon[face+1],polygon[(face+1)%4+1]
	local along=(b-a).Unit
	local inward=along:Cross(Vector3.yAxis)
	local angle=math.atan2(-inward.X,-inward.Z)
	local base=a:Lerp(b,slot)
	for _,scale in {1,.94,.86,.78} do
		for _,adjust in {0,6,-6,12,-12} do
			local depth=math.max(7,(idx==1 and n==3) and 9 or 6)+d*scale*.5
			local target=base+inward*(depth+rng:NextNumber(0,4))+along*adjust
			local cf=fit(polygon,target,angle,w*scale,d*scale)
			local candidate={cf=cf,w=w*scale,d=d*scale}
			local clear=true
			for _,other in placed do if conflict(candidate,other) then clear=false break end end
			if clear then table.insert(placed,candidate) return cf,scale end
		end
	end
end
function Urban.build(old,origin)
	local city=kit.model(nil,"Angeles",origin)
	city:SetAttribute("GeneratedAngeles",true)
	city:SetAttribute("Expanded",true)
	city:SetAttribute("StreetPlan",true)
	local outer=kit.model(city,"OuterDistricts",origin)
	local fringe=kit.model(outer,"Fringe",origin)
	local network=roads.new(city,origin)
	local planted=workspace.Map.Wilds:FindFirstChild("Palm",true)
	local blocks={}
	for _,b in old:GetDescendants() do
		if not b:FindFirstChild("Sidewalk") then continue end
		local point=origin:PointToObjectSpace(b:GetPivot().Position)
		table.insert(blocks,{source=b,x=math.floor(point.X/183),z=math.floor(point.Z/190)})
	end
	assert(#blocks==100,#blocks)
	table.sort(blocks,function(a,b) return a.x*20+a.z<b.x*20+b.z end)
	local seen={}
	local carSpots={}
	local function street(x,z,dx,dz)
		local id=x.."/"..z.."/"..dx.."/"..dz
		if seen[id] then return end
		seen[id]=true
		local p=node(x,z)-V(0,.39,0)
		local q=node(x+dx,z+dz)-V(0,.39,0)
		local w=dx==1 and cross(z) or width(x)
		if dx+dz==0 then
			network.circle("Junction",p-V(0,.575,0),math.max(width(x),cross(z))*.5,1.1,"road","7D7A72",true)
			return
		end
		local major=w>=32
		if w<=22 and (x+z*3)%5==0 then
			network.line("Greenway",p:Lerp(q,.13),p:Lerp(q,.87),w-1,.48,"soil","686A48",true)
			network.line("Footpath",p:Lerp(q,.117)+V(0,.24,0),p:Lerp(q,.883)+V(0,.24,0),6,.16,"stone","ACA492",true)
			if planted then for i=1,4 do
				local tree=planted:Clone()
				tree:PivotTo(origin*C(p:Lerp(q,i*.18+.05)+(q-p).Unit:Cross(Vector3.yAxis)*6*(-1)^i))
				tree.Parent=city
			end end
			return
		end
		network.segment(p,q,w,major and "Arterial" or "Street",major and 23 or 8)
		if not major and (x+z+dx)%3==0 then
			table.insert(carSpots,CFrame.lookAt(p:Lerp(q,.43),q)*C(w*.24,2.2,0)*A(0,pi/2+.16,0))
		end
	end
	for _,item in blocks do
		local x,z,b=item.x,item.z,item.source
		for j=0,1 do
			street(x+j,z,0,1)
			street(x,z+j,1,0)
			for k=0,1 do street(x+j,z+k,0,0) end
		end
		local a,e,f,g=node(x,z),node(x+1,z),node(x+1,z+1),node(x,z+1)
		local mid=(a+e+f+g)/4
		local poly={inset(a,e,g,width(x)/2,cross(z)/2),inset(e,a,f,width(x+1)/2,cross(z)/2),
			inset(f,g,e,width(x+1)/2,cross(z+1)/2),inset(g,f,a,width(x)/2,cross(z+1)/2)}
		local color=(x+z)%2==0 and "A49B8D" or "948E82"
		network.triangle(poly[1],poly[2],poly[3],0,color)
		network.triangle(poly[1],poly[3],poly[4],0,color)
		local parent=b:IsDescendantOf(old.OuterDistricts.Fringe) and fringe or b:IsDescendantOf(old.OuterDistricts) and outer or city
		local block=kit.model(parent,b.Name,origin*C(mid))
		block:SetAttribute("District",b:GetAttribute("District"))
		local list={}
		for _,m in b:GetChildren() do
			if m:GetAttribute("Entrance") then table.insert(list,m) end
		end
		if #list==0 then
			local plaza=b:Clone()
			for _,v in plaza:GetChildren() do if v.Name=="Sidewalk" or v.Name=="Curb" then v:Destroy() end end
			plaza:PivotTo(origin*C(mid))
			plaza.Parent=block
			continue
		end
		table.sort(list,function(u,v) return u.Foundation.Size.X>v.Foundation.Size.X end)
		local rng=Random.new(5412+x*71+z*17)
		local assignments
		for trial=0,7 do
			local placed,plan={},{}
			local mode=(x+z*3+trial)%4
			for i,m in list do
				local cf,scale=layout(m,poly,i,#list,mode,rng,placed)
				if not cf then break end
				table.insert(plan,{cf,scale})
			end
			if #plan==#list then assignments=plan break end
		end
		assert(assignments,b.Name)
		for i,m in list do
			local copy=m:Clone()
			local cf=origin*assignments[i][1]*C(0,.12,0)
			local scale=assignments[i][2]
			if scale~=1 then copy:ScaleTo(m:GetScale()*scale) end
			copy:PivotTo(cf)
			copy:SetAttribute("Entrance",cf:PointToWorldSpace(V(0,0,copy.Foundation.Size.Z/2+6)))
			copy.Parent=block
		end
		local bx=kit.factory(block,origin*C(mid),"Abandoned")
		if #list==4 then
			bx("Court",0,.02,0,17,.1,16,"soil","66694D",true)
			if planted then local tree=planted:Clone() tree:PivotTo(origin*C(mid)) tree.Parent=block end
		else
			bx("Motor court",0,.02,0,26,.09,22,"road","78766A",true)
			for i=-2,2 do bx("Bay",i*5,.083,0,.16,.026,14,"plain","B9B59F",false,2) end
		end
		for i,v in poly do
			local endpt=poly[i%4+1]
			local along=(endpt-v).Unit
			local normal=along:Cross(Vector3.yAxis)
			local side=math.atan2(-along.Z,along.X)
			local major=(i==1 and cross(z)>=32) or (i==3 and cross(z+1)>=32) or (i==2 and width(x+1)>=32) or (i==4 and width(x)>=32)
			local edge=kit.factory(block,origin*C(v:Lerp(endpt,.5)+normal*2.45)*A(0,side,0),"Abandoned")
			if major or #list==4 then
				for _,k in {-1,1} do
					edge("Verge",k*50,.035,0,21,.12,3.65,"soil","6A764F",false,2)
				end
			end
			if major and planted then
				local tree=planted:Clone()
				tree:PivotTo(origin*C(v:Lerp(endpt,.5)+normal*2.45+along*50))
				tree.Parent=block
			end
			network.line("Kerb",v+V(0,.03,0),endpt+V(0,.03,0),.59,.18,"stone","CDC4AC",true)
			if i==1 or i==3 then
				local pos=v:Lerp(mid,.063)
				local pole=kit.factory(block,origin*C(pos),"Abandoned")
				pole("Lamp",0,8,0,.34,16,.34,"iron","4A4841",true)
				pole("Lantern",0,16,0,2.3,.55,1.25,"iron","BFB7A4")
				if major then
					local signal=kit.factory(block,origin*C(pos)*A(0,side,0),"Worn")
					signal("Mast",0,15,-8,.41,.45,16,"iron","484740")
					signal("Traffic signal",0,13,-15,1.3,4.7,1.9,"plain","484035")
					for k=-1,1 do
						signal("Lens",.68,13+k*1.34,-15,.2,1.14,1.14,"plain",({"29453C","675233","67352B"})[k+2],false,2).Shape=Enum.PartType.Cylinder
					end
				end
			end
		end
	end
	return city,carSpots
end
return Urban
