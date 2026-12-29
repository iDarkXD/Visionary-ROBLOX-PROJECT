-- Edit-only, after TownMaterials. Local +Z points away from each facade.
-- TownGrowth mesh sources: 11333953219 vice_devv, 13632050947 1lemonade_man26,
-- 5433144379 citrinee (gazebo_ivy only). No marketplace scripts.
local S=require(script.Parent.StreetKit)
local Canopies=require(script.Parent.Canopies)
local District=require(script.Parent.DistrictDecay)
local Aftermath=require(script.Parent.ReactorAftermath)
local V,C,R,M=Vector3.new,CFrame.new,S.rotate,Enum.Material
local Ruin={}
local keys={"Color","Transparency","Enabled","CFrame","Size"}
function Ruin.Remove(town)
	local root=town:FindFirstChild("Reclamation")
	if not root then return end
	assert(root:GetAttribute("TownPass"))
	for _,v in town:GetDescendants() do
		if v:GetAttribute("RuinSource") then
			for _,k in keys do
				local a="Ruin_"..k
				if v:GetAttribute(a)~=nil then v[k]=v:GetAttribute(a) v:SetAttribute(a,nil) end
			end
			v:SetAttribute("RuinSource",nil)
		end
	end
	root:Destroy()
end
function Ruin.Install(town)
	local plants=game.ServerStorage:FindFirstChild("TownGrowth")
	if not plants then warn("TownGrowth templates required for reclamation") return end
	Ruin.Remove(town)
	local root=Instance.new("Model")
	root.Name="Reclamation"
	root:SetAttribute("TownPass",true)
	local changes={}
	local function change(p,k,v) table.insert(changes,{p,k,v}) end
	local rng=Random.new(3908)
	local function rnd(a,b) return rng:NextNumber(a,b) end
	local function put(p,fine)
		p.Anchored=true
		p.CanCollide,p.CanTouch,p.CanQuery=false,false,false
		if fine then p.CastShadow=false p:AddTag("TownFineDetail") end
		p.Parent=root
		return p
	end
	local function block(name,cf,size,mat,color,fine,kind)
		local p=Instance.new(kind or "Part")
		p.Name,p.Size,p.CFrame=name,size,cf
		p.Material,p.Color=mat,Color3.fromHex(color)
		return put(p,fine)
	end
	local function vine(at,w,h,kind,fine)
		local p=plants[kind or "Ivy"]:Clone()
		p.Size=V(w,h,kind=="Tendril" and w*.63 or kind=="Climber" and .32 or .86)
		p.CFrame=at*C(0,-h/2,0)*R(0,rng:NextInteger(0,1)*180,rnd(-3,3))
		return put(p,fine)
	end
	local function wild(at,scale)
		local model=S.place(town.UrbanDetail.Gardens.Understory,root,at*R(0,rnd(0,360),0),scale)
		for _,v in model:GetChildren() do if v:IsA("BasePart") then put(v,true) end end
		model:Destroy()
	end
	local function sapling(at,height)
		local templates=game.ServerStorage:FindFirstChild("TownCanopies")
		if not templates then return end
		local tree=templates.Oak:Clone()
		tree:ScaleTo(height/tree:GetExtentsSize().Y)
		Canopies.Plant(tree,at*R(0,rnd(-180,180),rnd(-12,12)),.22)
		for _,v in tree:GetChildren() do put(v,true) end
		tree:Destroy()
	end
	local function fall(at,n,width)
		for i=1,n do
			local t=i/n
			local k=(1.1-t)*rnd(.65,1.35)+.16
			local x,z=rnd(-width,width)*(.45+t*.6),rnd(.1,1.6)+t*t*5
			local h=k*rnd(.48,1.25)
			block("Spall",at*C(x,h*.32,z)*R(rnd(-20,20),rnd(-80,80),rnd(-15,15)),
				V(k*rnd(1,2.8),h,k*rnd(.8,1.7)),i%3==0 and M.Brick or M.Concrete,
				({"69645B","918778","784D39","494843","A29A8C"})[i%5+1],t>.55,i%4==0 and "WedgePart" or nil)
		end
		for i=-1,1 do wild(at*C(width*i*.68,0,rnd(.3,2.4)),rnd(.7,1.22)) end
	end
	local function seam(at,n)
		local x=0
		for i=1,n do
			local dx,dz=rnd(-1.25,1.25),rnd(1.4,3.2)
			local tilt=rnd(-16,16)
			local len=math.sqrt(dx^2+dz^2)
			local cf=at*C(x+dx/2,0,dz/2)*R(0,math.deg(math.atan2(dx,dz)),0)
			local distance=V(cf.X,0,cf.Z-2500).Magnitude
			cf=cf+V(0,(distance<225 and 24.36 or 23.98)-cf.Y,0)
			block("Fissure",cf*C(0,.023,0),V(rnd(.11,.23),.05,len+.18),M.Slate,"353531",true)
			if i%3~=0 then
				block("Heave",cf*C(.77,-.076,0)*R(0,0,-math.abs(tilt)),V(1.37,.45,len-.07),M.Concrete,"817E74")
				wild(cf,.55)
			end
			at=at*C(0,0,dz)
			x+=dx
		end
	end
	-- Town Hall. The right wing lost its roof. Keep the central stairs and clock legible.
	local hall=C(-220,24.32,2500)*R(0,90,0)
	for _,p in town.TownHall:GetDescendants() do
		if not p:IsA("BasePart") then continue end
		local pt=hall:PointToObjectSpace(p.Position)
		if p.Name=="Column" and math.abs(pt.X-14.3)<.2 and pt.Z>-4 and not p.CanCollide then
			change(p,"Transparency",1)
			local stump=hall*C(14.3,2,-2.8)
			block("Drum",stump*C(0,2,0)*R(0,0,90),V(4,2.2,2.2),M.Concrete,"A69F8E").Shape=Enum.PartType.Cylinder
			for j=1,5 do
				block("Core",stump*R(0,j*72,0)*C(.7,4,0)*R(0,0,-9),V(.09,rnd(1.2,3),.09),M.CorrodedMetal,"6D4530",true)
			end
			block("Drum",hall*C(16.5,1.14,3.9)*R(0,-61,6),V(9,2.24,2.24),M.Concrete,"A49B87").Shape=Enum.PartType.Cylinder
		end
	end
	for _,d in {{14.2,21.6,-.78,7,14},{9,21.6,-.78,5,6},{-14,21.6,-.8,6,8},{-7.8,21.6,-.78,5,12},{21,19.6,.18,6,10},{38.8,18,.2,6,13},{-35,22,.14,9,14}} do
		vine(hall*C(d[1],d[2],d[3]),d[4],d[5])
		vine(hall*C(d[1]+1,d[2],d[3]),3.4,d[5]+3,"Tendril",true)
	end
	for _,x in {14.3,-7.8} do vine(hall*C(x,13,-1.85),3.6,11,"Climber") end
	fall(hall*C(20,0,1),32,6)
	fall(hall*C(33,0,.3),22,6)
	seam(hall*C(21,0,3)*R(0,26,0),8)
	for i=1,4 do
		local x=21+i*3.4
		block("Rafter",hall*C(x,15.55,rnd(-2.5,-1))*R(rnd(-30,30),0,rnd(-30,30)),V(.46,rnd(6,8),.68),M.Wood,"514034")
	end
	block("FallenLintel",hall*C(27,2.62,1.9)*R(0,13,-21),V(12,1.14,1.2),M.Concrete,"847D70")
	for i=1,6 do
		local p=hall*C(20+i*2.9,0,.27)
		vine(p*C(0,rnd(6,8),0),rnd(4,7),8,"Climber",true)
	end
	-- Fallen courses support the tilted lintel at the foot of the breach.
	for i=0,3 do
		local x=22+i*.42
		block("Slab",hall*C(x,.51+i*.95,3)*R(2,i*17,3-i*4),
			V(6-i*.65,1.12,4.5-i*.37),i%2==0 and M.Brick or M.Concrete,i%2==0 and "825442" or "827968")
	end
	for i=1,6 do
		block("SplinteredTimber",hall*C(24+i*1.5,rnd(.34,1.1),rnd(2.7,5))*R(7,rnd(-36,36),-11),
			V(rnd(3,7),.25,.4),M.Wood,"453631",true)
	end
	sapling(hall*C(31,11,-4),19)
	sapling(hall*C(37,-.28,3),10)
	sapling(hall*C(19,0,4),7)
	vine(hall*C(27,13.6,.99),13,8)
	vine(hall*C(33,13.65,1.06),9,12)
	vine(hall*C(25,13.62,1.04),4,11,"Tendril")
	for _,x in {-34,-31,-18,-13,7,12,16} do
		vine(hall*C(x,21.62,x< -17 and .15 or -.71),rnd(5,8),rnd(4,8),nil,true)
	end
	-- Softer planter silhouettes, with weeds surviving in the joints.
	local sequence=rng:Clone()
	local runoff=town.Weathering:FindFirstChild("Runoff",true)
	for _,p in town.TownHall:GetDescendants() do
		if p.Name=="Leaves" and p:IsA("BasePart") and math.abs(p.Position.X+217.4)<.4 then
			change(p,"Transparency",1)
			local bed=C(p.Position-Vector3.yAxis*.85)*R(0,90,0)
			vine(bed*C(0,1.95,0),5,2.5,"Climber")
			vine(bed*C(.8,1.28,1.1),3.2,2.9)
			wild(bed,1.33)
			sapling(bed*C(-.6,-.15,0),p.Position.Z>2500 and 6.8 or 4.4)
		end
	end
	if runoff then
		for _,d in {{-38,21,.08},{-32,21,.08},{-19,21,.08},{19,12.1,.08},{32,12.1,.08},{38,12.1,.08},{-11,20.8,-1.25},{9,20.8,-1.25}} do
			local stain=S.place(runoff,root,hall*C(d[1],d[2],d[3]),1.5)
			for _,p in stain:GetChildren() do
				if p:IsA("BasePart") then p.Transparency=.68 put(p,true) end
			end
			stain:Destroy()
		end
	end
	rng=sequence
	-- The pump stopped. Leave the lower pool and the beacon, break two capstones.
	local fountain=town.Square.Fountain
	local center=C(0,24.04,2500)
	for _,p in fountain:GetDescendants() do
		if p.Name=="Stream" and p:IsA("BasePart") then change(p,"Transparency",1) change(p,"Size",V(.03,.03,.03))
		elseif p:IsA("ParticleEmitter") then change(p,"Enabled",false)
		elseif p.Name=="Water" and p:IsA("BasePart") then
			change(p,"Color",Color3.fromHex("495642"))
			change(p,"Transparency",p.Position.Y>35 and 1 or .23)
		elseif p.Name=="RimTop" then
			local cf=p.CFrame
			local broken=cf.X>18 or cf.Z<2482
			if broken and not p.CanCollide then
				change(p,"Transparency",1)
				for _,x in {-4.2,4.2} do
					block("CopingRemnant",cf*C(x,0,0)*R(0,x,0),V(2.92,1.03,4.6),M.Slate,"746F62")
				end
				block("Displaced",cf*C(.22,-3.42,4.51)*R(12,19,-9),V(5,1.05,3.9),M.Slate,"756E62")
				fall(C(cf.X,24.34,cf.Z)*cf.Rotation*C(0,0,4.8),18,4)
				seam(C(cf.X,24.05,cf.Z)*cf.Rotation*C(0,0,6),7)
			elseif math.abs(cf.X)>5 then
				vine(cf*C(-1, .48,2.2),rnd(5,8),rnd(3,5))
				wild(cf*C(-1,.48,0),.86)
			end
		end
	end
	wild(center*C(3.4,18.05,1),1.26)
	sapling(center*C(10,1.6,-6),13)
	sapling(center*C(-6,1.6,10),9)
	for i=1,11 do
		local cf=center*R(0,i*32.727,0)
		if i%3==0 then vine(cf*C(0,18.14,8.48),5,12,"Tendril",true) end
		if i%4~=0 then vine(cf*C(0,18,8.28),6,rnd(4,10),nil,i%2==0) end
		vine(cf*C(0,5.24,15.9),5.6,rnd(2.2,4),"Climber",true)
		wild(cf*C(0,3.45,14),1.3)
	end
	-- Torn canvas and volunteer growth along the market row.
	for _,stall in town.Square.Market:GetChildren() do
		local base=stall.CounterTop.CFrame
		local sign=base.X>0 and 1 or -1
		for _,p in stall:GetChildren() do
			if p.Name~="Awning" then continue end
			local x=base:PointToObjectSpace(p.Position).X*sign
			if x>4 and not p.CanCollide then
				change(p,"Transparency",1)
				if p.Size.Z>4 then
					for i=-1,1 do
						local len=rnd(3.2,6.4)
						local tf=p.CFrame*C(i*.86,0,-4.9)*R(rnd(6,19),0,0)*C(0,0,len/2)
						block("TornCanvas",tf,V(.84,.15,len),M.Fabric,"78624A")
						block("Flap",tf*C(0,0,len/2)*R(61,0,0)*C(0,0,.86),V(.81,.12,1.75),M.Fabric,"71624E",true)
					end
				end
			elseif p.Size.Z>4 and x< -4 then
				vine(p.CFrame*C(0,.14,4.96)*R(-13,0,0),4.9,rnd(2.6,5.5))
			end
		end
		wild(base*C(sign*6,-3.21,1.22),1)
	end
	-- Follow existing paving joints, with occasional roots and tilted pavers.
	for _,d in {{-43,2479,65},{-100,2512,104},{57,2531,31},{-33,2555,-32},{41,2435,45},{-74,2361,116},{71,2309,-29},{-123,2684,23}} do
		local at=C(d[1],24.17,d[2])*R(0,d[3],0)
		seam(at,8)
		sapling(at*C(.6,-.41,3),rnd(4,7))
		wild(at*C(.6,0,3),1.5)
	end
	local eligible={House=true,Library=true,Clinic=true,Refuge=true,Chapel=true,GeneralStore=true,
		Canteen=true,Gym=true,Arcade=true,Missions=true,Workshop=true,EastDistrict=true}
	local function dress(m)
		local glass={}
		for _,p in m:GetDescendants() do
			if p:IsA("BasePart") and (p.Name=="Glass" or p.Name=="Pane" and p.Size.X>6) and p.Size.Z<.25 and p.Size.Y>=3
				and math.abs(p.CFrame.YVector.Y)>.99 then table.insert(glass,p) end
		end
		table.sort(glass,function(a,b) return a.Position.X+a.Position.Z*3+a.Position.Y*7 < b.Position.X+b.Position.Z*3+b.Position.Y*7 end)
		local origin=m:GetBoundingBox().Position
		for i,p in glass do
			if i%3==2 then continue end
			local cf=p.CFrame
			if cf.ZVector:Dot(cf.Position-origin)<0 then cf=cf*R(0,180,0) end
			local w,h=p.Size.X,p.Size.Y
			local side=i%2==0 and -1 or 1
			local edge=cf*C(side*w*.54,h/2+.45,.49)
			vine(edge,math.min(w+2,6),rnd(.85,1.53)*h,nil,i%4==0)
			if i%3==1 then
				vine(edge*C(0,.03,0),2.8,h*1.56,"Tendril",true)
				vine(cf*C(-side*w*.39,-h*.05,.58),3,h*.66,"Climber")
			end
			if i%4==1 and not p.CanCollide then
				change(p,"Transparency",1)
				for j=1,4 do
					local len=rnd(.11,.53)*h
					local a=cf*C((j-2.5)*w*.25,(h-len)*.5,0)*R(0,90,180)
					block("Shards",a,V(.07,len,w*.249),M.Glass,"839D99",true,"WedgePart").Transparency=.56
				end
			end
		end
	end
	for _,m in town:GetChildren() do
		if m.Name=="EastDistrict" then
			for _,b in m:GetChildren() do dress(b) end
		elseif eligible[m.Name] then dress(m) end
	end
	District.Install(town,{block=block,vine=vine,wild=wild,fall=fall,change=change,sapling=sapling})
	local function commit(p,k,value)
		p:SetAttribute("RuinSource",true)
		if p:GetAttribute("Ruin_"..k)==nil then p:SetAttribute("Ruin_"..k,p[k]) end
		p[k]=value
	end
	root.Parent=town
	for _,obj in changes do commit(table.unpack(obj)) end
	Aftermath.Install(town,root,block,commit)
	return #root:GetDescendants(),#changes
end
return Ruin
