-- Editor builder. East gate faces -Z. Datum is the carriageway surface.
local S=require(script.Parent.StreetKit)
local Interiors=require(script.Parent.EastInteriors)
local V,C,R=Vector3.new,CFrame.new,S.rotate
local M=Enum.Material
local East={}
local function brush(root,name,base)
	local m=Instance.new("Model")
	m.Name,m.WorldPivot,m.Parent=name,base,root
	local function block(label,cf,w,h,d,material,color,solid,fine)
		local p=Instance.new("Part")
		p.Name=label
		p.Anchored,p.CanCollide,p.CanTouch,p.CanQuery=true,solid==true,false,solid==true
		p.CastShadow=solid==true and h>.45
		p.Size,p.CFrame=V(w,h,d),base*cf
		p.Material,p.Color=material,Color3.fromHex(color)
		if material==M.Asphalt or material==M.Concrete or material==M.Brick or material==M.Plaster then
			p:SetAttribute("StreetSurface",true)
		end
		if fine then p:AddTag("TownFineDetail") end
		p.Parent=m
		return p
	end
	local function line(label,a,b,width,material,color,fine)
		return block(label,CFrame.lookAt((a+b)/2,b),width,width,(a-b).Magnitude+.02,material,color,false,fine)
	end
	return block,line,m
end

local function street(root,base)
	local b,line=brush(root,"East Avenue",base)
	b("Carriageway",C(0,-4,0),22,8,124,M.Asphalt,"484744",true)
	for _,s in {-1,1} do
		local depth,drop=44,4.75
		local angle=math.atan(drop/depth)*s
		local ramp=C(0,-drop/2,s*(62+depth/2))*CFrame.Angles(angle,0,0)
		b("Approach",ramp*C(0,-2,0),22,4,math.sqrt(depth^2+drop^2)+.08,M.Asphalt,"484744",true)
		for i=-2,2 do
			b("WornStripe",ramp*C(0,.014,i*8),.21,.027,4.7,M.SmoothPlastic,"C3AF78")
		end
		for i=1,20 do
			local z=-62+(i-.5)*6.2
			local drive=s==-1 and i>=4 and i<=6
			b("Pavement",C(s*14,-3.8,z),6,drive and 7.61 or 8.32,6.195,drive and M.Asphalt or M.Concrete,"96938B",true)
			if not drive then
				b("Curb",C(s*11.23,.23,z),.54,.54,6.16,M.Concrete,"827E74",true)
			end
		end
		for j=-1,1 do
			local z=36*j+s*8
			b("StormDrain",C(s*10.1,.024,z),1.42,.046,3.65,M.Metal,"232725")
			for i=-5,5 do b("Grate",C(s*10.1,.071,z+i*.303),1.37,.07,.103,M.Metal,"575C57",false,true) end
		end
	end
	for i=-7,7 do
		b("FadedLine",C(0,.013,i*8),.21,.026,4.1+i%3*.33,M.SmoothPlastic,"C1A56B")
	end
	for i=-3,3 do
		b("Crossing",C(i*2.7,.018,49),1.56,.034,5.6,M.Concrete,"CECAC0")
	end
	-- The lot opens onto the dropped curb, west of the old road.
	b("Parking",C(-36,-4,-34),38,8,52,M.Asphalt,"484744",true)
	for j=-2,2 do
		local z=-34+j*9.4
		b("StallStripe",C(-45,.017,z),15,.031,.22,M.SmoothPlastic,"BDB8A1")
		if j<2 then
			b("WheelStop",C(-51,.29,z+4.7),.86,.58,6,M.Concrete,"85827B",true)
			for _,offset in {-1.9,1.9} do b("Reflector",C(-50.54,.32,z+4.7+offset),.06,.21,.76,M.Metal,"D3A144") end
		end
	end
	for _,z in {-59,-9} do b("LotEdge",C(-36,.29,z),37,.58,.84,M.Concrete,"99968A",true) end
	local rng=Random.new(814)
	for i=1,16 do
		local v=V(i<11 and rng:NextNumber(-6,6) or -39,.013,rng:NextNumber(-47,i<11 and 43 or -18))
		local drift=rng:NextNumber(-.54,.54)
		for j=1,5 do
			local nextV=v+V(drift+rng:NextNumber(-.42,.42),0,rng:NextNumber(.46,1.28))
			line("Tar",v,nextV,.046-.005*j,M.SmoothPlastic,"504E49",true)
			v=nextV
		end
	end
	for _,site in {{13,57},{-13,3},{13,-58},{-53,-10}} do
		local cf=C(site[1],0,site[2])*R(0,site[1]>0 and 180 or 0,0)
		b("Base",cf*C(0,.85,0),1.28,1.7,1.28,M.Concrete,"807D74",true)
		b("Streetlight",cf*C(0,9,0),.34,17,.34,M.Metal,"43443E",true)
		b("Arm",cf*C(1.96,17,0)*R(0,0,10),4.34,.21,.22,M.Metal,"43443E")
		b("Hood",cf*C(4,17.24,0),2.8,.4,1.4,M.Metal,"373A39")
		S.light(b("Diffuser",cf*C(4,16.98,0),2.56,.17,1.16,M.SmoothPlastic,"B9B4A1"),32,1.38)
	end
end

local function building(root,base,count,title,vine)
	local b,line,m=brush(root,title,base)
	local wall=count==3 and M.Brick or M.Plaster
	local tint=count==3 and "925F4A" or "B7B3A2"
	local function window(cf,broken)
		for _,side in {-1,1} do
			b("Reveal",cf*C(side*3.42,0,0),.18,5.72,1.15,M.Metal,"373D39")
			b("Lintel",cf*C(0,side*2.82,0),7.22,.19,1.25,M.Metal,"444742")
		end
		b("Sill",cf*C(0,-3,.23),7.72,.24,1.73,M.Concrete,"787771")
		b("Mullion",cf,.15,5.51,.21,M.Metal,"3A403B")
		b("Transom",cf*C(0,1.26,0),6.9,.14,.19,M.Metal,"3A403B")
		local glass=b("Pane",cf*C(broken and -1.68 or 0,0,0),broken and 3.26 or 6.73,5.5,.09,M.Glass,"92A5A4")
		glass.Transparency=.64
		if broken then
			b("Remnant",cf*C(1.68,2,0),3.26,1.39,.08,M.Glass,"9AACAC").Transparency=.51
			for i=1,5 do
				local shard=b("GlassEdge",cf*C(.38+(i-1)*.653,1.05,0)*R(0,0,180),.59,.24+(i*7%5)*.18,.055,M.Glass,"B7C7CA",false,true)
				shard.Shape=Enum.PartType.Wedge
				shard.CFrame=base*cf*C(.38+(i-1)*.653,1.23-shard.Size.Y/2,0)*R(0,90,180)
				shard.Size=V(.055,shard.Size.Y,.59)
				shard.Transparency=.42
			end
			for _,x in {.82,1.74,2.82} do
				b("Splinter",cf*C(x,-2.68,.15)*R(0,x*45,0),.52,.04,.25,M.Glass,"C7D3CC",false,true).Transparency=.32
			end
		end
	end
	b("Foundation",C(0,-4,0),42,9,32,M.Concrete,"777469",true)
	for level=0,count-1 do
		local y=level*12+.5
		if level>0 then
			local side=level==1 and -1 or 1
			b("Floor",C(-side*4.5,y-.38,0),33,.76,32,M.Concrete,"978E7C",true)
			for _,z in {-13,13} do b("Landing",C(side*16.5,y-.38,z),9,.76,6,M.Concrete,"958F81",true) end
			b("Guard",C(side*11.94,y+1.45,0),.22,2.9,20,M.Metal,"393D39",true).Transparency=1
			for _,h in {1.35,2.89} do b("Handrail",C(side*11.94,y+h,0),.17,.15,20,M.Metal,"514C41") end
			for j=-2,2 do b("Post",C(side*11.94,y+1.46,j*5),.16,2.92,.16,M.Metal,"514C41") end
		end
		if level<count-1 then
			local side=level==0 and -1 or 1
			for i=1,20 do
				b("Step",C(side*16,y+i*.6-.31,10.5-i),7.7,.62,1.02,M.Concrete,"948D80",true)
				b("Nosing",C(side*16,y+i*.6+.012,10.9-i),7.67,.023,.13,M.Metal,"ACA18A",false,true)
			end
			line("Rail",V(side*12.38,y+3,10),V(side*12.38,y+15,-10),.16,M.Metal,"685744")
			for i=0,4 do b("Support",C(side*12.38,y+i*3+1.5,10-i*5),.14,3,.14,M.Metal,"685744") end
		end
		for _,s in {-1,1} do
			local face=C(0,y,s*15.5)*R(0,s==1 and 0 or 180,0)
			for j=-2,2 do
				local x=j*8.4
				if level==0 and j==0 then
					b("DoorHead",face*C(0,10,0),8.4,4,1,wall,tint,true)
					for _,k in {-1,1} do b("Jamb",face*C(k*3.92,4,0),.55,8,1.22,M.Metal,"434440",true) end
				else
					b("Spandrel",face*C(x,1.54,0),8.4,3.08,1,wall,tint,true)
					b("Header",face*C(x,10.36,0),8.4,3.28,1,wall,tint,true)
					for _,k in {-1,1} do b("Pier",face*C(x+k*3.84,5.9,0),.72,5.65,1,wall,tint,true) end
					window(face*C(x,5.9,0),(j+level+s)%4==0)
				end
			end
			b("Course",face*C(0,11.39,.58),42.4,.53,.44,M.Concrete,"7C796D")
			local side=C(s*20.5,y,0)*R(0,s*90,0)
			if level==0 and s==1 then
				-- A collapsed bay with a standing lintel and uneven masonry returns.
				b("CrackedLintel",side*C(0,10.6,0),30,2.8,1,wall,tint,true)
				for _,edge in {-1,1} do
					b("Return",side*C(edge*9.75,4.6,0),10.5,9.2,1,wall,tint,true)
					for j=1,9 do
						local width=.38+((j*7+edge)%5)*.24
						b("ExposedBrick",side*C(edge*(4.52-width/2),j-.42,0),width,.93,.87,M.Brick,"764C3A",true)
					end
				end
				for j=1,8 do
					b("BrokenCourse",side*C(0,-.43-j*.64,.54+j*1.02),8,.66,1.06,M.Concrete,"837D71",true)
				end
			else
				b("Side",side*C(0,6,0),30,12,1,wall,tint,true)
			end
			b("Band",side*C(0,11.39,.56),32,.53,.44,M.Concrete,"7D7B74")
			for _,x in {-10,10} do
				b("Recess",side*C(x,8.2,.54),3.46,1.92,.14,M.Metal,"252926")
				for j=-2,2 do b("Louver",side*C(x,8.2+j*.34,.69)*R(19,0,0),3.52,.14,.28,M.Metal,"64645B",false,true) end
			end
			for i=1,2 do
				local start=V(4.3+i*1.3,11.15,.52)
				for j=1,5 do
					local tip=start+V((j%2==0 and -.39 or .83)*i*.6,-.72,0)
					line("Fracture",side*start,side*tip,.074,M.SmoothPlastic,"35312B",true)
					start=tip
				end
			end
		end
		-- Offices across the middle bay, with a clear aisle at each end.
		local mid=C(0,y,-1)
		for _,s in {-1,1} do
			b("Office",mid*C(s*6,5.6,0),5.5,11.2,.55,M.Plaster,"AAA699",true)
			b("Skirting",mid*C(s*6,.34,.3),5.5,.68,.1,M.Wood,"514439")
		end
		b("OfficeLintel",mid*C(0,9.6,0),6.5,3.2,.55,M.Plaster,"B1A893",true)
		local plate=b("OfficeLabel",mid*C(0,8.89,.38),4.45,1.16,.15,M.Metal,"393D34")
		S.label(plate,("LEVEL  /  0%d"):format(level+1))
		Interiors.Furnish(b,y,level,count==2)
		for _,z in {-7,7} do
			b("Fixture",C(0,y+10.99,z),4.2,.33,1.14,M.Metal,"494B47")
			local panel=b("Light",C(0,y+10.78,z),3.93,.11,.89,M.SmoothPlastic,"D0CBBF")
			local light=Instance.new("SurfaceLight")
			light.Face,light.Angle,light.Range=Enum.NormalId.Bottom,126,17
			light.Color=Color3.fromHex(count==2 and "FFE4BA" or "D9E7ED")
			light.Shadows=false
			light.Brightness=z<0 and .82 or 1.22
			light.Enabled=z<0 or level==0
			light.Parent=panel
			if light.Enabled then
				panel.Material,panel.Color=M.Neon,light.Color
			else
				panel:SetAttribute("NightColor",light.Color)
				panel:AddTag("NightLight")
			end
		end
	end
	local roof=count*12+.5
	for i=1,9 do
		b("BackStep",C(0,.18-i*.63,-15.48-i),8,.67,1.03,M.Concrete,"867F70",true)
	end
	for _,x in {-19.96,19.96} do
		b("RainPipe",C(x,roof*.5,16.61)*R(0,0,90),roof,.38,.38,M.Metal,"464B44").Shape=Enum.PartType.Cylinder
		for j=0,count*2 do
			b("Bracket",C(x,j*5.95+1,16.36),.71,.19,.95,M.Metal,"625547",false,true)
		end
	end
	local leaf=game.ReplicatedStorage:FindFirstChild("ItemModels")
	leaf=leaf and leaf:FindFirstChild("Apple")
	leaf=leaf and leaf:FindFirstChild("Leaf")
	for i,x in {-19,-12.6,4.2,12.6,18.4} do
		local k=.66+i%3*.26
		local anchor=base*C(x,roof+1.35,16.17)
		S.place(vine,m,anchor,k)
		if leaf and leaf:IsA("MeshPart") then
			for j=1,14 do
				local q=leaf:Clone()
				q:ClearAllChildren()
				for _,tag in q:GetTags() do q:RemoveTag(tag) end
				q.Name="IvyLeaf"
				q.CanCollide,q.CanTouch,q.CanQuery,q.CastShadow,q.Anchored=false,false,false,false,true
				q.Size=V(.72,.19,.42)*k
				q.Transparency=.08
				q.Color=Color3.fromHex(j%2==0 and "475032" or "646D41")
				q.CFrame=anchor*C(math.sin(j*2)*.62*k,-.33*j*k,.31*k)*R(54,j*137,28)
				q:AddTag("TownFineDetail")
				q.Parent=m
			end
		end
	end
	b("Roof",C(0,roof-.29,0),43,.58,33,M.Concrete,"79776F",true)
	for _,s in {-1,1} do
		b("Parapet",C(0,roof+.86,s*15.65),42,1.72,.74,wall,tint,true)
		b("Coping",C(0,roof+1.77,s*15.65),42.4,.21,1.04,M.Metal,"50534F")
		b("Parapet",C(s*20.62,roof+.86,0),.76,1.72,30.6,wall,tint,true)
	end
	b("Awning",C(0,10.9,17.91),13,.44,4.6,M.Metal,"525A50",true)
	local sign=b("Directory",C(0,10.09,20.13),12.96,1.93,.24,M.Metal,"343830")
	S.label(sign,title)
	b("Accent",C(0,9.08,20.17),13,.14,.27,M.Metal,"D99C37")
	return m
end

function East.Install(town)
	local old=town:FindFirstChild("EastDistrict")
	assert(not old or old:GetAttribute("Builder")=="EastDistrict")
	local root=Instance.new("Model")
	local origin=C(0,28.65,2124)
	root.Name,root.WorldPivot="EastDistrict",origin
	root:SetAttribute("Builder","EastDistrict")
	street(root,origin)
	local vine=town.Weathering:FindFirstChild("Creeper",true)
	building(root,origin*C(-33,.02,25)*R(0,90,0),2,"CIVIC ARCHIVE",vine)
	building(root,origin*C(33,.02,-20)*R(0,-90,0),3,"EAST EXCHANGE",vine)
	-- Clear just the three landscape plants and rock intersecting the new plots.
	for _,obj in town.Outside:GetDescendants() do
		if not obj:IsA("Model") then continue end
		local pt=obj:GetPivot().Position
		local offset
		if obj.Name=="Pine" and math.abs(pt.X+60)<5 and math.abs(pt.Z-2161)<11 then
			offset=V(-18,1,0)
		elseif obj.Name=="Oak" and math.abs(pt.X+56)<1 and math.abs(pt.Z-2178)<1 then
			offset=V(-13,.3,7)
		elseif obj.Name=="Rock" and math.abs(pt.X+51)<1 and math.abs(pt.Z-2113)<1 then
			offset=V(-13,.5,0)
		end
		if offset then obj:PivotTo(obj:GetPivot()+offset) end
	end
	if old then old:Destroy() end
	root.Parent=town
	return root
end
return East

