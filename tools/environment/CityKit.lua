-- Reusable interiors. Origin = centre at finished floor height, front = local +Z.
local Kit = {}
local C,V,A=CFrame.new,Vector3.new,CFrame.Angles
local colors={
	Town={"375C58","C19953","77533C","CEC4AA"},
	LosAngeles={"364E61","BF7148","765542","CCC5B2"},
	LasVegas={"672F3C","CBA260","51332D","E0CDB2"},
}
local finishes={
	oak={Enum.Material.Wood,"NV_Oak"}, paint={Enum.Material.Plaster,"Town_Plaster"},
	iron={Enum.Material.Metal}, cloth={Enum.Material.Fabric,"NV_Linen"},
	glass={Enum.Material.Glass}, stone={Enum.Material.Concrete,"Town_Concrete"},
	paper={Enum.Material.Cardboard}, light={Enum.Material.Neon},
}
local black,grey,paper="272C2C","626966","E2D5B7"
local builders={}

local function factory(model,style)
	local accent,brass,wood,wall=table.unpack(colors[style])
	local function box(name,x,y,z,w,h,d,mat,color,solid,level,yaw)
		local p=Instance.new("Part")
		p.Name=name
		p.Size=V(w,h,d)
		p.CFrame=C(x,y,z)*A(0,math.rad(yaw or 0),0)
		p.Anchored=true
		p.CanCollide=solid==true
		p.CanQuery=p.CanCollide
		p.CanTouch=false
		p.CastShadow=p.CanCollide
		p.Color=Color3.fromHex(color)
		p.Material=finishes[mat][1]
		local variant=finishes[mat][2]
		if variant and game.MaterialService:FindFirstChild(variant) then
			p.MaterialVariant=variant
			p:SetAttribute("NV_Surface",variant)
			p:AddTag("NV_TownSurface")
		end
		if level then
			assert(not solid,"Collision must remain visible on Low")
			p:SetAttribute("NV_Tier",level)
			p:AddTag("NV_UrbanDetail")
		end
		p.Parent=model
		return p
	end
	local function label(part,title,color,side)
		local g=Instance.new("SurfaceGui")
		g.Name="Lettering"
		g.Face=side or Enum.NormalId.Back
		g.MaxDistance=68
		g.Active=false
		g.LightInfluence=.72
		g.CanvasSize=Vector2.new(520,math.clamp(520*part.Size.Y/part.Size.X,48,480))
		local l=Instance.new("TextLabel")
		l.BackgroundTransparency=1
		l.Position=UDim2.fromScale(.05,.105)
		l.Size=UDim2.fromScale(.90,.79)
		l.Font=Enum.Font.GothamBold
		l.TextScaled=true
		l.TextColor3=Color3.fromHex(color or paper)
		l.Text=title
		l.Parent=g
		g.Parent=part
	end
	local function sign(title,x,y,z,w,h)
		local p=box("Enamel sign",x,y,z,w,h,.13,"iron",accent)
		label(p,title)
		box("Rule",x,y-h/2+.04,z+.08,w,.066,.04,"iron",brass)
	end
	local function chair(x,z,dir)
		box("Seat base",x,.91,z,1.8,1.82,1.64,"iron",black,true)
		box("Seat",x,1.91,z,2,.28,1.92,"cloth",accent)
		box("Seat back",x,2.67,z-dir*.88,2,1.63,.24,"cloth",accent,true)
	end
	local function document(x,y,z,yaw)
		local p=box("Roster",x,y+.025,z,1.04,.045,1.35,"paper",paper,false,2,yaw)
		p:SetAttribute("NV_PrintKind","Note")
		p:AddTag("NV_Print")
	end
	local function terminal(x,z)
		box("Screen base",x,3.32,z,1.31,.12,.82,"iron",black)
		box("Stand",x,3.77,z,.26,.91,.23,"iron",grey)
		box("Monitor",x,4.48,z,2.46,1.57,.24,"iron",black)
		box("Dark display",x,4.50,z+.13,2.19,1.28,.04,"glass","162E30")
		box("Keys",x,3.33,z+.98,1.88,.13,.63,"iron",grey,false,2)
		box("Power",x+.98,3.80,z+.14,.07,.05,.03,"light","E69C45",false,3)
	end
	local function sink(x,z)
		box("Ceramic rim",x,3.42,z,2.44,.21,1.55,"stone","DCD6C8")
		box("Basin",x,3.535,z,2.04,.025,1.20,"iron","66706B")
		box("Faucet",x,3.92,z-.65,.14,.90,.14,"iron","A6A99D",false,2)
		box("Spout",x,4.32,z-.38,.15,.12,.66,"iron","A6A99D",false,2)
	end
	return {box=box,label=label,sign=sign,chair=chair,document=document,terminal=terminal,sink=sink,
		accent=accent,brass=brass,wood=wood,wall=wall}
end

function builders.Portal(k,title)
	local b=k.box
	for _,s in {-1,1} do
		b("Jamb",s*3.96,5.46,0,.48,10.92,.62,"iron",black,true)
		b("Foot guard",s*3.96,.67,0,.56,1.34,.72,"iron",k.brass,false,2)
	end
	b("Transom",0,9.65,0,7.6,2.54,.54,"oak",k.wood,true)
	k.sign(title,0,9.62,.34,6.84,1.33)
	k.label(b("Exit",0,9.6,-.34,3.7,1,.14,"iron",k.accent),"EXIT",paper,Enum.NormalId.Front)
end

function builders.GlazedScreen(k)
	local b=k.box
	b("Dado",0,1.55,0,8,3.1,.37,"paint",k.wall,true)
	b("Kick plate",0,.25,0,8,.5,.42,"iron",grey)
	local pane=b("Safety glass",0,6,0,7.9,5.8,.14,"glass","9CB4B2",true)
	pane.Transparency=.72
	for _,x in {-3.93,0,3.93} do b("Mullion",x,5.5,0,.16,11,.41,"iron",black) end
	for _,y in {3.1,8.9} do b("Cross rail",0,y,0,8,.2,.42,"iron",black) end
	b("Frosted strip",0,5,0,8,.14,.17,"iron",k.brass,false,2)
	b("Bulkhead",0,10,0,8,2,.35,"paint",k.wall,true)
end

function builders.ServiceSpine(k)
	local b=k.box
	b("Air return",0,10.38,0,1.65,.86,18,"iron","747C78")
	for _,z in {-8,-4,0,4,8} do
		b("Duct collar",0,10.38,z,1.74,.94,.12,"iron",black,false,2)
		b("Hanger",0,10.98,z,.14,.52,.15,"iron",grey,false,2)
	end
	for _,x in {1.21,1.62} do
		local line=b("Conduit",x,10.61,0,18,.19,.19,"iron",x>1.4 and "864D35" or grey,false,2)
		line.Shape=Enum.PartType.Cylinder
		line.CFrame*=A(0,math.pi/2,0)
	end
end

function builders.Reception(k,title)
	local b=k.box
	b("Casework",0,1.60,0,7,3.2,2.4,"oak",k.wood,true)
	b("Worktop",0,3.30,0,7.35,.23,2.75,"stone",k.wall)
	b("Toe rail",0,.25,1.23,7,.42,.12,"iron",black)
	k.sign(title,0,2,1.27,5.4,.91)
	for _,s in {-1,1} do b("End trim",s*3.32,1.65,1.24,.1,3.15,.1,"iron",k.brass,false,2) end
	k.document(1.8,3.42,.1,9)
	b("Register",-1.74,3.70,0,1.55,.55,1.15,"iron",grey)
	b("Ticket slot",-1.74,3.80,.58,1.13,.13,.06,"iron",black,false,2)
end

function builders.Workstation(k)
	local b=k.box
	b("Desk",0,3.1,-.72,6.5,.32,2.76,"oak",k.wood,true)
	b("Pedestal",-2.24,1.5,-.75,1.7,3,2.46,"iron",grey,true)
	for i=1,3 do b("Pull",-2.24,i-.34,.51,.86,.13,.17,"iron",black,false,2) end
	b("End panel",2.98,1.5,-.75,.27,3,2.46,"oak",k.wood,true)
	k.terminal(.32,-1.28)
	k.document(-1.92,3.26,-.52,-13)
	k.chair(.43,1.75,-1)
end

function builders.Boardroom(k)
	local b=k.box
	b("Conference slab",0,3.08,0,7.5,.35,3.55,"oak",k.wood,true)
	for _,s in {-1,1} do
		b("Trestle",s*2.52,1.48,0,.42,2.96,3,"iron",black,true)
		k.chair(s*1.85,3.02,-1)
		k.chair(s*1.85,-3.02,1)
		k.document(s*1.91,3.26,s*.63,11*s)
	end
	b("Cable well",0,3.27,0,1.26,.04,.34,"iron",black,false,2)
end

function builders.Waiting(k)
	local b=k.box
	b("Bench",0,1.61,0,7.65,.45,2.1,"iron",grey,true)
	for _,x in {-3.21,3.21} do b("Support",x,.74,0,.27,1.48,1.88,"iron",black,true) end
	for i=-1,1 do
		b("Cushion",i*2.5,1.94,0,2.36,.24,2.18,"cloth",k.accent)
		b("Backrest",i*2.5,2.89,-.91,2.36,1.98,.35,"cloth",k.accent,true)
	end
	for _,x in {-3.69,-1.25,1.25,3.69} do b("Armrest",x,2.51,-.1,.14,.19,1.93,"iron",black,false,2) end
end

function builders.Files(k,title)
	local b=k.box
	b("Steel cabinet",0,3.3,0,6.5,6.6,2.05,"iron",grey,true)
	for col=-1,1 do
		for row=1,4 do
			local y=row*1.46-.44
			local z=col==1 and row==3 and 1.45 or 1.06
			b("File drawer",col*2.1,y,z-.24,2.02,1.36,.53,"iron",k.accent)
			b("Card",col*2.1,y+.23,z+.039,1.04,.26,.047,"paper",paper,false,2)
			b("Pull",col*2.1,y-.2,z+.118,.61,.12,.23,"iron",k.brass,false,3)
		end
	end
	k.sign(title,0,6.26,1.11,5.1,.57)
end

function builders.Network(k,title)
	local b=k.box
	for i=-1,1 do
		local x=i*2.32
		b("Rack",x,4.18,0,2.23,8.36,2.85,"iron",black,true)
		for row=1,7 do
			local y=.22+row*.96
			b("Module",x,y,1.46,2.01,.79,.13,"iron",row%2==1 and "474E50" or "363C3C")
			b("Vent",x-.28,y,1.55,1.07,.24,.06,"iron","15191A",false,2)
			b("Status",x+.62,y,1.56,.13,.1,.07,"light",row%3==0 and "CB7737" or "7FA694",false,3)
		end
	end
	k.sign(title,0,7.88,1.54,6.75,.72)
end

function builders.BreakRoom(k,title)
	local b=k.box
	b("Base cabinets",0,1.56,0,7.48,3.12,2.36,"oak",k.wood,true)
	b("Quartz",0,3.23,0,7.7,.22,2.66,"stone",k.wall)
	b("Splashback",0,5.22,-1.1,7.45,4.3,.25,"paint",k.wall,true)
	for i=-1,1 do
		b("Panel",i*2.46,1.63,1.2,2.34,2.77,.13,"oak",k.wood)
		b("Pull",i*2.46,2.51,1.34,.83,.14,.16,"iron",k.brass,false,2)
	end
	k.sink(-1.97,.11)
	if title=="WASH   /   SCRUB" then
		b("Dispenser",1.7,5.12,-.59,1.5,1.81,.71,"iron",k.accent)
		b("Towels",1.7,4.05,-.49,1.04,.44,.15,"paper",paper,false,2)
		b("Soap",.47,3.8,0,.65,.96,.53,"glass","80B3AB")
		b("Pump",.38,4.36,0,.46,.18,.19,"iron",grey,false,2)
	else
		b("Urn",2,4.27,0,1.57,1.87,1.25,"iron",black)
		b("Drip tray",2,3.51,.68,1.49,.16,.76,"iron",grey,false,2)
	end
	k.sign(title,0,6.53,-.87,6.51,.92)
end

function builders.Washroom(k,title)
	local b=k.box
	b("Tiled partition",0,4.58,-2.7,8,9.16,.32,"stone",k.wall,true)
	b("Divider",.21,4.29,0,.22,8.58,5.46,"iron",k.accent,true)
	b("Privacy door",2.25,4.19,2.62,3.48,7.35,.17,"iron",k.accent,true, nil,-8)
	b("Latch",1.02,4.23,2.55,.42,.36,.22,"iron",k.brass,false,2)
	b("Tank",2.08,2.35,-1.97,2.1,2.55,.8,"stone","D5D4C2",true)
	b("Pedestal",2.08,.9,-.69,1.68,1.8,2.08,"stone","D5D4C2",true)
	b("Seat",2.08,1.86,-.69,1.87,.16,2.19,"iron",grey)
	b("Vanity",-1.92,1.66,-1.34,3.49,3.32,2.22,"stone",k.wall,true)
	k.sink(-1.92,-1.18)
	b("Mirror frame",-1.92,6.02,-2.42,3.1,3.5,.14,"iron",black)
	b("Mirror",-1.92,6.02,-2.31,2.83,3.22,.09,"glass","92ABA8")
	k.sign(title,0,8.55,-2.42,6.8,.78)
end

function builders.Bulletin(k,title)
	local b=k.box
	for _,x in {-2.96,2.96} do
		b("Upright",x,3.46,0,.24,6.92,.28,"iron",black,true)
		b("Shoe",x,.12,0,.65,.24,1.55,"iron",grey)
	end
	b("Cork",0,4.48,0,6,4.56,.23,"oak","89664A",true)
	k.sign(title,0,6.54,.15,6.25,.91)
	for i=1,7 do
		local sheet=b("Notice",-2.13+(i-1)%4*1.39,i<=4 and 5.04 or 3.35,.18+i*.008,1.14,1.45,.025,
			"paper",i%3==0 and "CD9C59" or paper,false,2)
		sheet.CFrame*=A(0,0,math.rad((i*17)%13-6))
		b("Pin",sheet.Position.X,sheet.Position.Y+.57,.27,.09,.09,.08,"iron","813B2C",false,3)
	end
end

function builders.Marquee(k,title)
	k.sign(title,0,0,0,6.1,.94)
	for _,x in {-2.56,2.56} do k.box("Hanger",x,.77,0,.09,.65,.09,"iron",grey) end
end

function builders.Scale(k)
	local b=k.box
	b("Cast base",0,.12,0,1.36,.24,1.25,"iron",black)
	b("Housing",0,.56,0,1.08,.71,1.04,"iron",k.accent)
	k.label(b("Dial",0,.59,.53,.88,.44,.055,"paper",paper),"0.00  kg",black)
	b("Tray",0,1,0,1.49,.17,1.26,"iron",grey)
	for _,x in {-.7,.7} do b("Tray lip",x,1.15,0,.09,.17,1.26,"iron",grey,false,2) end
end

function builders.SalesLedger(k)
	k.box("Bound ledger",0,.11,0,1.35,.22,1.69,"oak",k.wood)
	k.document(0,.22,0,3)
	k.box("Pencil",.54,.26,0,.06,.06,.95,"oak",k.brass,false,3,-5)
end

-- 12-stud floor spacing. The upper floor needs an opening over the flight.
function builders.StairFlight(k)
	local b=k.box
	for i=1,20 do
		local z=10.5-i
		b("Tread",0,i*.6-.3,z,7,.6,1,"stone",k.wall,true)
		b("Nosing",0,i*.6-.04,z+.46,7,.08,.09,"iron",k.brass,false,2)
	end
	for _,side in {-1,1} do
		for i=1,20,3 do b("Baluster",side*3.36,i*.6+1.46,10.5-i,.13,3,.13,"iron",black) end
		for _,h in {-.31,2.96} do
			local rail=b("Stringer",side*3.36,6.3+h,0,.22,h<0 and .62 or .18,23.32,"iron",grey,true)
			rail.CFrame*=A(math.atan(.6),0,0)
		end
	end
	b("Landing",0,11.68,-12.5,7,.64,5,"stone",k.wall,true)
end

function builders.LiftLobby(k,title)
	local b=k.box
	b("Core",0,5.5,0,10,11,1.1,"stone",k.wall,true)
	for _,s in {-1,1} do
		b("Closed leaf",s*1.54,4.31,.64,3.02,8.62,.15,"iron",grey)
		b("Jamb",s*3.27,4.39,.76,.39,8.78,.48,"iron",k.brass)
		b("Inlay",s*4.56,5.5,.59,.14,11,.16,"iron",k.accent,false,2)
	end
	b("Header",0,8.75,.78,6.92,.36,.52,"iron",black)
	k.sign(title or "OUT OF SERVICE",0,9.71,.64,5.65,.86)
	b("Call plate",3.91,4.4,.63,.59,1.34,.12,"iron",black)
	b("Indicator",3.91,4.49,.72,.22,.22,.08,"light","BD6938",false,2)
end

function builders.RoomBay(k)
	local b=k.box
	-- Interior shell with a clear front opening and a rear window.
	b("Slab",0,-.4,0,24,.8,24,"stone",k.wall,true)
	b("Ceiling",0,11.6,0,24,.8,24,"paint",k.wall,true)
	for _,s in {-1,1} do
		b("Side",s*11.75,5.6,0,.5,11.2,24,"paint",k.wall,true)
		b("Entry wall",s*7.75,5.6,11.75,7.5,11.2,.5,"paint",k.wall,true)
		b("Rear wall",s*9.5,5.6,-11.75,4,11.2,.5,"paint",k.wall,true)
		b("Baseboard",s*11.43,.35,0,.15,.7,23,"oak",k.wood)
		b("Pilaster",s*11.23,5.6,0,.54,11.2,.83,"iron",k.accent)
	end
	b("Lintel",0,10,11.75,8,2.4,.5,"paint",k.wall,true)
	b("Window sill",0,1.56,-11.75,15,3.12,.5,"stone",k.wall,true)
	b("Spandrel",0,10.14,-11.75,15,2.12,.5,"paint",k.wall,true)
	b("Glazing",0,6.1,-11.75,15,5.96,.16,"glass","92A3AB",true).Transparency=.66
	for _,x in {-7.45,-2.5,2.5,7.45} do b("Window frame",x,6.1,-11.75,.17,6,.54,"iron",black) end
end

function builders.HotelBed(k)
	local b=k.box
	b("Base",0,.83,0,6.6,1.66,8.2,"oak",k.wood,true)
	b("Mattress",0,2.05,0,6.65,.82,8.18,"cloth",paper,true)
	b("Duvet",0,2.53,.96,6.76,.32,6.26,"cloth",k.wall)
	b("Runner",0,2.73,2.84,6.78,.1,1.52,"cloth",k.accent)
	b("Headboard",0,3,-4.16,7,6,.4,"oak",k.wood,true)
	for _,x in {-1.59,1.59} do
		b("Pillow",x,2.68,-3.05,2.92,.5,1.43,"cloth",paper)
		b("Upholstery",x,4.32,-3.91,3.07,2.66,.14,"cloth",k.accent)
	end
	for _,x in {-4.72,4.72} do
		b("Nightstand",x,1.46,-3,1.97,2.92,2.12,"oak",k.wood,true)
		b("Stem",x,3.75,-3,.18,1.66,.18,"iron",k.brass,false,2)
		b("Shade",x,4.59,-3,1.25,1.07,1.25,"cloth",paper,false,2)
	end
end

function builders.CeilingPanel(k)
	local b=k.box
	b("Housing",0,11.04,0,5.6,.33,2.4,"iron",black)
	local panel=b("Diffuser",0,10.84,0,5.32,.1,2.1,"light","E0D7B9")
	for i=-2,2 do b("Louvre",i,10.78,0,.08,.12,2.11,"iron",grey,false,3) end
	local light=Instance.new("SurfaceLight")
	light.Face=Enum.NormalId.Bottom
	light.Angle=120
	light.Brightness=.83
	light.Range=14
	light.Color=Color3.fromHex("FFE4BC")
	light.Shadows=false
	light.Parent=panel
end

function builders.EvacuationMap(k,title)
	local b=k.box
	b("Glazed frame",0,0,0,4.4,3.25,.13,"iron",black)
	b("Plan",0,0,.08,4.18,3,.04,"paper",paper)
	k.sign(title,0,1.14,.15,4.1,.61)
	for i=-1,1 do
		for _,s in {-1,1} do
			b("Block",i*1.22,-.21+s*.57,.13,1.06,.79,.03,"paper",i==1 and "9C9B81" or "788E7F")
		end
	end
	b("Route",-.61,-.21,.16,2.96,.1,.04,"iron","9E412D")
	b("You are here",.93,-.21,.17,.23,.23,.06,"iron","9E412D")
end

function Kit.make(kind,style,title)
	local model=Instance.new("Model")
	model.Name=kind
	assert(colors[style],"Unknown city palette")
	assert(builders[kind],"Unknown room type")(factory(model,style),title or string.upper(kind))
	model.WorldPivot=CFrame.identity
	model:SetAttribute("CityStyle",style)
	model:SetAttribute("RoomType",kind)
	return model
end

function Kit.catalog(style)
	local folder=Instance.new("Folder")
	folder.Name=style
	for kind in builders do Kit.make(kind,style).Parent=folder end
	local sample=Instance.new("Model")
	sample.Name="Example"
	local function put(kind,x,z,yaw,title)
		local m=Kit.make(kind,style,title)
		m:PivotTo(C(x,0,z)*A(0,math.rad(yaw),0))
		m.Parent=sample
	end
	put("RoomBay",0,0,0)
	put("CeilingPanel",0,1,0)
	put("EvacuationMap",-6.35,5.6,11.40,180,"FLOOR   /   04")
	if style=="LasVegas" then
		put("HotelBed",-5.6,-3,90)
		put("BreakRoom",9.55,-5.9,-90,"MINIBAR")
		put("Waiting",9.73,4,-90)
		put("GlazedScreen",-6.8,4.49,0)
		local k=factory(sample,style)
		k.box("Carpet",.7,.036,.18,5.1,.06,19.7,"cloth","663945")
		for _,s in {-1,1} do
			k.box("Border",.7+s*2.27,.073,.18,.14,.024,19.54,"cloth",k.brass)
			k.box("Pelmet",s*4.4,9.14,-11.1,8.8,.56,.77,"oak",k.wood)
			for i=1,7 do
				k.box("Drape",s*(5.54+i*.44),4.53,-11.22+(i%2)*.19,.48,8.8,.32,"cloth",
					i%2==0 and "5E2E3D" or "804553")
			end
		end
	elseif style=="LosAngeles" then
		put("Workstation",-6,-7.32,0)
		put("Workstation",5.65,-7.32,0)
		put("GlazedScreen",-6,-3.12,0)
		put("Boardroom",-5.7,3.66,0)
		put("Files",9.96,1.9,-90,"CITY PLANNING")
		put("ServiceSpine",0,-5.1,90)
		local k=factory(sample,style)
		for i=1,7 do
			local slat=k.box("Blind",0,8.9-i*.34,-11.38,14.7,.1,.45,"iron","A19D8B",false,2)
			slat.CFrame*=A(.4,0,i>5 and -.045 or 0)
		end
	else
		put("Reception",0,-3,0,"VISITOR SERVICES")
		put("Waiting",-9.52,3,90)
		put("Bulletin",9.8,2,-90,"COMMUNITY")
	end
	sample.WorldPivot=CFrame.identity
	sample.Parent=folder
	return folder
end
return Kit
