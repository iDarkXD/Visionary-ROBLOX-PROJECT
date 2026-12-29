local S=require(script.Parent.StreetKit)
local C,V,R=CFrame.new,Vector3.new,S.rotate
local names={House="RESIDENCE",GeneralStore="GENERAL STORE",TownHall="TOWN HALL",Clinic="CLINIC",
	Canteen="CANTEEN",Workshop="WORKSHOP",Library="LIBRARY",Arcade="ARCADE",Missions="MISSIONS",
	Refuge="REFUGE",Gym="GYM",Chapel="CHAPEL",Armory="ARMORY",Farm="FARM",WaterTower="WATER"}
local walls={Walls=true,Sheet=true,Wall=true,Plinth=true,Parapet=true}
local function facades(town,parent,change)
	local center=town.Square.Fountain:GetPivot().Position
	local box=S.template("Utility",function(p,bar)
		p("steel",C(0,0,.29),1.73,2.47,.65)
		p("patina",C(0,0,.65),1.53,2.26,.11)
		p("iron",C(0,1.27,.33),1.93,.13,.83)
		for i=1,4 do p("ink",C(0,.15+i*.15,.72),1.12,.062,.045) end
		p("amber",C(-.38,-.64,.73),.44,.28,.05)
		p("zinc",C(.54,-.51,.75),.09,.39,.13)
		for _,x in {-.49,.49} do
			bar("steel",V(x,1,.25),V(x,3.4,.25),.14)
			bar("steel",V(x,3.4,.25),V(x,3.4,-.2),.14)
			p("iron",C(x,2.36,.22),.31,.14,.49)
		end
	end)
	local pipe=S.template("Drainpipe",function(p)
		p("patina",C(0,0,.41)*R(0,0,90),8,.48,.48).Shape=Enum.PartType.Cylinder
		for _,y in {-3.72,-1,1.7,3.84} do
			p("iron",C(0,y,.41)*R(0,0,90),.18,.59,.59).Shape=Enum.PartType.Cylinder
			p("steel",C(0,y,.11),.9,.18,.38)
		end
		p("patina",C(0,-4.18,.68)*R(0,0,0)*R(0,90,0),.99,.47,.47).Shape=Enum.PartType.Cylinder
		p("ink",C(0,-4.18,1.18)*R(0,90,0),.04,.36,.36).Shape=Enum.PartType.Cylinder
	end)
	local plate=S.template("DistrictPlate",function(p)
		p("enamel",C(0,0,.18),4.28,1.32,.35,true).Name="Address"
		p("amber",C(-2.09,0,.39),.15,1.31,.09)
	end)
	for _,building in town:GetChildren() do
		if not names[building.Name] then continue end
		local best,frame,width=math.huge,nil,nil
		for _,w in building:GetDescendants() do
			if not w:IsA("BasePart") or w.Transparency>.1 then continue end
			if walls[w.Name] and w.Size.X>=5.8 and w.Size.Z<3.5 and w.CFrame.UpVector.Y>.99 then
				local delta=center-w.Position
				local dot=w.CFrame.ZVector:Dot(delta.Unit)
				if math.abs(dot)<.88 or w.Position.Y-w.Size.Y/2>center.Y+1 then continue end
				local score=delta.Magnitude-w.Size.Y*.32-w.Size.X*.08
				if score<best then
					best,width=score,w.Size.X
					frame=w.CFrame*R(0,dot>0 and 0 or 180,0)*C(0,center.Y-w.Position.Y,w.Size.Z/2)
				end
			end
			if (walls[w.Name] or w.Name=="RoofPaint" or w.Name=="Awning" or w.Name=="Trim") and not w:FindFirstChildOfClass("SurfaceGui") then
				local h,s,v=(w:GetAttribute("UrbanOriginalColor") or w.Color):ToHSV()
				if s>.21 then change(w,"Color",Color3.fromHSV(h,s*.64,v*.9)) end
			end
		end
		local symbol
		for _,item in building:GetDescendants() do
			if item.Name=="Board" and item.Parent.Name=="Emblem" and (not symbol or item.Size.X>symbol.Size.X) then
				symbol=item
			end
		end
		if frame then
			local x=width*.5
			-- The residential downpipes now follow the eaves in TownArchitecture.
			if building.Name~="House" then S.place(pipe,parent,frame*C(.69-x,4.88,0)) end
			if width>8 then S.place(box,parent,frame*C(x-1.33,3.17,0)) end
			if symbol then
				local mount=symbol.CFrame*C(0,-symbol.Size.Y/2-.88,.1)
				if building.Name=="Clinic" then
					local canopy=building:FindFirstChild("Canopy",true)
					mount=canopy.CFrame*C(0,.42,canopy.Size.Z/2)
				end
				local badge=S.place(plate,parent,mount,1.95)
				S.label(badge.Address,names[building.Name])
			else
				local badge=S.place(plate,parent,frame*C(0,1.19,.08))
				local angle=math.deg(math.atan2(center.Z-frame.Z,center.X-frame.X))%360
				S.label(badge.Address,string.format("%s  /  %03d",names[building.Name],math.round(angle)))
			end
		end
	end
end

local gates={NorthGate="NORTH",WestGate="WEST",EastGate="EAST",MainGate="SOUTH"}
local function routes(town,parent,change)
	local sign=S.template("GatePanel",function(p)
		p("steel",C(0,0,0),13.1,2.85,.35)
		p("enamel",C(0,0,.23),10.62,2.61,.17,true).Name="Title"
		for _,x in {-5.92,5.92} do
			for i=-1,1 do p("amber",C(x,i*.79,.24)*R(0,0,-24),.94,.36,.09) end
		end
		p("steel",C(0,1.53,.56),3.7,.23,1.5)
		S.light(p("bone",C(0,1.39,1.02),3,.14,.38,true),11,.68)
	end)
	local center=town.Square.Fountain:GetPivot().Position
	for name,title in pairs(gates) do
		local beam,dist=nil,math.huge
		for _,p in town[name]:GetDescendants() do
			if p.Name=="Beam" and p.Size.X>=11 then
				local d=(p.Position-center).Magnitude
				if d<dist then beam,dist=p,d end
			end
		end
		assert(beam,name)
		local m=S.place(sign,parent,beam.CFrame*C(0,name=="MainGate" and 0 or 1.08,.88))
		S.label(m.Title,title.."   /   GATE")
		m.Title.SurfaceGui.MaxDistance=205
	end
	local crest=S.template("Pennant",function(p)
		for _,side in {-1,1} do
			p(side==1 and "amber" or "bone",C(side*.49,0,.127)*R(0,0,-side*23),.47,2.68,.065)
			p("hem",C(side*1.81,0,.092),.075,7.93,.05)
		end
		p("hem",C(0,-3.66,.102),3.74,.14,.04)
	end)
	for _,flag in town.Square.Flags:GetChildren() do
		local cloth=flag.Cloth:GetAttribute("UrbanOriginalColor") or flag.Cloth.Color
		local dark=cloth.R>cloth.G
		for _,p in flag:GetChildren() do
			if p.Name=="Tail" or p.Name=="Cloth" then change(p,"Color",Color3.fromHex(dark and "343831" or "53593B"))
			elseif p.Name=="Mark" then change(p,"Transparency",1)
			elseif p.Name=="Band" then change(p,"Color",Color3.fromHex("BD914A")) end
		end
		S.place(crest,parent,flag.Cloth.CFrame)
	end
	for _,group in town:GetChildren() do
		if not gates[group.Name] and not names[group.Name] then continue end
		for _,p in group:GetDescendants() do
			if p:IsA("BasePart") and p.Name=="Banner" and p.Material==Enum.Material.Fabric then
				change(p,"Color",Color3.fromHex("4B5233"))
				if p.Size.Y>=7 then S.place(crest,parent,p.CFrame,p.Size.X/3.8) end
			elseif p:IsA("BasePart") and p.Name=="Emblem" and p.Material==Enum.Material.Fabric then
				change(p,"Transparency",1)
			elseif p.Name=="Stripe" and p:IsA("BasePart") and p.Material==Enum.Material.Fabric then
				change(p,"Color",Color3.fromHex("BD914A"))
			end
		end
	end
end

local function lighting(square,parent,change)
	local unit=S.template("LampControl",function(p,bar)
		p("iron",C(0,1.04,0),.63,.93,.63)
		p("enamel",C(0,2.78,.37),.91,1.39,.51)
		p("patina",C(0,2.78,.645),.75,1.21,.08)
		p("amber",C(0,2.95,.7),.45,.18,.048)
		for i=1,3 do p("ink",C(0,2.44+i*.087,.695),.45,.04,.045) end
		bar("rubber",V(0,3.42,.34),V(0,4.35,.25),.086)
		for _,y in {4.36,10.54} do p("steel",C(0,y,0),.61,.21,.61) end
		p("steel",C(0,13.23,3),1.7,.22,2.53)
		for _,x in {-.64,.64} do p("iron",C(x,12.87,3),.11,.46,1.94) end
	end)
	for _,lamp in square.Lamps:GetChildren() do
		S.place(unit,parent,lamp.Base.CFrame)
	end
	for _,obj in square:GetDescendants() do
		if obj:IsA("BasePart") and obj:HasTag("NightLight") then
			local tone=Color3.fromHex(obj:IsDescendantOf(square.Lamps) and "FFC27A" or "FFB45C")
			change(obj,"NightColor",tone)
			local l=obj:FindFirstChildOfClass("PointLight")
			if l then change(l,"Color",tone) end
		end
	end
	local stalls=square.Market:GetChildren()
	table.sort(stalls,function(a,b) return a.Counter.Position.X<b.Counter.Position.X end)
	for i,st in stalls do
		if i%2==1 then
			local p=st.Lantern
			local lamp=S.template("TaskLight",function(make)
				make("steel",C(0,.47,0),.93,.15,.93)
				S.light(make("bone",C(0,-.42,0),.53,.08,.53,true),13,.9)
			end)
			S.place(lamp,parent,p.CFrame)
		end
	end
end
return {Facades=facades,Routes=routes,Lighting=lighting}

