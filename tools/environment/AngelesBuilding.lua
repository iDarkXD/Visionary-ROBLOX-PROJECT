local damage=require(script.Parent.StructuralDamage)
local C,A=CFrame.new,CFrame.Angles
local dark,glass,trim="343838","354B55","C6BFA9"
local names={Garage="WESTSIDE  AUTO",Bank="UNION  TRUST",Mall="ARCADIA  GALLERIA",Museum="MUSEUM  OF  MODERN  ART",Hotel="HOTEL   VISTA",Motel="SUNSET   MOTEL",Market="QUICK   MART",Pharmacy="PALM   RX",Hostel="THE  DRIFTER",Round="ORBIT",Crown="PACIFIC  LIFE",Tower="WILSHIRE",Frame="SITE  07",Apartments="LAS  PALMAS"}
return function(kind,b,base,parent,w,d,accent,wall,floors,rng,sign,exteriorOnly)
	local f=d/2
	local house=kind=="House"
	local tower=floors>=8
	local width=kind=="Garage" and 22 or house and 7 or 12
	local facade=house and "plaster" or tower and "stone" or "brick"
	b("Foundation",0,-.32,0,w+.8,.64,d+.8,house and "wood" or "tile","B8AF98",true)
	for _,s in {-1,1} do
		b("Party wall",s*(w/2-.5),6,0,1,12,d,facade,wall,true)
		b("Rear",s*(w+9)/4,6,-f+.5,(w-9)/2,12,1,facade,wall,true)
		local span=(w-width)/2
		local center=s*(w+width)/4
		b("Sill",center,1,f-.5,span,2,1,facade,wall,true)
		for _,edge in {width/2+.55,w/2-1} do b("Pier",edge*s,6,f-.6,1.3,12,1.45,"stone",trim,true) end
		b("Mullion",center,6,f-.5,.32,8,.48,"iron",dark)
		if s==1 then b("Window",center,6,f-.52,span-2,8,.2,"plain","647D80",true).Transparency=.66
		else
			for j=1,2 do b("Barricade",center,3+j*1.7,f+.1,span,.77,.26,"wood","907552",false,2,A(0,0,.13*j-.21)) end
		end
	end
	b("Lintel",0,11,f-.5,w,2,1,facade,wall,true)
	b("Ceiling",0,12.4,0,w+.8,.8,d+.8,"stone",trim,true)
	local top=12.8
	if house then
		for _,s in {-1,1} do
			b("Clay roof",s*w/4,15,0,w*.51+2,.8,d+3,"brick",accent,true,nil,A(0,0,-s*math.atan(9/w)))
			b("Gable",s*w/4,15,0,d,4.5,w/2,"plaster",wall,true,nil,A(0,-s*math.pi/2,0),"WedgePart")
		end
		b("Chimney",w*.3,16,-8,3,9,3,"brick","874F39",true)
		for _,s in {-1,1} do b("Porch post",s*8,5,f+4,.55,10,.55,"wood",trim,true) end
		b("Porch",0,10,f+2,19,.6,6,"wood",accent,true)
	else
		b("Canopy",0,9.96,f+2,w*.89,.38,5,"iron",accent,true)
		b("Fascia",0,10.08,f+4.45,w*.89,.85,.23,"iron",trim)
		sign(names[kind],0,12.5,f+.54,math.min(w*.78,kind=="Museum" and 61 or 33),4,accent)
		if kind=="Museum" or kind=="Bank" then
			for _,s in {-1,1} do for i=1,4 do b("Colonnade",s*(w*.08+i*w*.074),5,f+3.6,1.8,10,1.8,"stone",trim,true) end end
			b("Portico",0,15.2,f+1,w,1,6,"stone",trim,true)
		end
		if kind=="Round" then
			local function disc(name,y,h,r,color)
				b(name,0,y,0,h,r,r,"plain",color,true,nil,A(0,0,math.pi/2)).Shape=Enum.PartType.Cylinder
			end
			local h=floors*11
			disc("Curtain wall",top+h/2,h,w*.88,glass)
			for i=1,floors do disc("Ring",top+i*11,1.4,w*.9,trim) end
			for i=1,14 do local a=i*math.pi/7
				b("Fin",math.sin(a)*w*.44,top+h/2,math.cos(a)*w*.44,.69,h,.83,"iron","889898",false,nil,A(0,a,0))
			end
			top+=h
			disc("Helipad",top+3,2,w*.99,trim)
			disc("Drum",top+1.5,3,w*.62,dark)
		else
			local function stack(count,x,z)
				local height=count*11
				if count==0 then return end
				local open=kind=="Frame"
				local broken=not open and kind~="Crown" and count>=3 and (parent:GetAttribute("Decay")~="Abandoned" or kind=="Hotel")
				local intact=broken and count-math.min(3,math.floor(count/2)) or count
				if not open then
					local p=b("Walls",0,top+intact*5.5,0,x,intact*11,z,facade,wall,true)
					if tower or kind=="Apartments" then damage.build(p,parent:GetAttribute("Decay")) end
				end
				for i=1,count do
					local y=top+i*11
					if open or i==intact or kind=="Motel" then b("Floor",0,y,0,x+1,.79,z+1,"stone",trim,true) end
					if i>intact then
						local fraction=.72-(i-intact)*.102
						local left=x*(fraction-1)/2
						b("Burnt core",left,y-5.5,0,x*fraction,11,z,"stone","595047",true)
						b("Ruptured slab",left,y,0,x*fraction+.9,.98,z+.83,"stone","898578",true)
						b("Charred windows",left,y-6,0,x*fraction*.86,6,z+.32,"plain","201F20")
						b("Collapsed floor",x*(fraction-.38),y-3,0,x*.28,1.1,z*.86,"stone","7A7369",true,nil,A(0,0,-.39))
						for k=-1,1 do
							b("Buckled strut",x*.28,y-5.6,k*z*.32,.72,11.8,.7,"rust","664637",false,nil,A(.12,k,.23*k))
						end
					elseif not open then
						local tint=rng:NextNumber()<.22 and "253033" or glass
						local h=tower and 7.9 or 5.6
						b("Glazing",0,y-5.7,0,x*.9,h,z+.28,"plain",tint)
						b("Glazing",0,y-5.7,0,x+.25,h,z*.87,"plain",tint)
						if (kind=="Apartments" or kind=="Motel" or kind=="Hostel") and i<=5 then
							b("Balcony",0,y-10,z/2+1.55,x*.83,.55,3.5,"stone",trim,true)
							b("Rail",0,y-7.4,z/2+3.18,x*.83,.27,.26,"iron",dark)
							for j=-3,3 do b("Stanchion",j*x*.135,y-8.6,z/2+3.18,.19,2.6,.19,"iron",dark,false,2) end
						end
						if rng:NextNumber()<.59 then
							b("Burnout",x*.21,y-5.9,z/2+.19,x*.13,h,.17,"plain","131B1A")
							b("Broken frame",x*.21,y-6,z/2+.45,.32,h+.7,.28,"iron","847764",false,2,A(0,0,.36))
						end
					end
				end
				for _,s in {-1,1} do
					for j=-3,3 do
						local thickness=open and 1.4 or tower and 1 or 2.6
						local finH=broken and j>0 and intact*11+3+j or height
						b("Fin",x*.148*j,top+finH/2,s*z/2,thickness,finH,.83,open and "rust" or facade,wall,true)
						local sideH=broken and s==1 and intact*11 or height
						if j%2==0 then b("Pilaster",s*x/2,top+sideH/2,z*.2*j,1,sideH,thickness,facade,wall,true) end
					end
				end
				top+=height
			end
			if kind=="Crown" then
				stack(11,w,d) stack(6,w*.78,d*.78) stack(4,w*.53,d*.53) stack(2,w*.3,d*.3)
				b("Spire",0,top+16,0,1.2,33,1.2,"iron",trim)
			else stack(floors,w,d) end
		end
		if kind=="Hotel" or kind=="Motel" then
			local offset=kind=="Hotel" and -w*.27 or 0
			for _,s in {-1,1} do b("Gantry",offset+s*8,top+4,f-2,.64,8,.6,"rust",dark) end
			sign(kind:upper(),offset,top+8,f-2,27,7,"74362D")
		elseif kind=="Frame" then
			local orange="BE7933"
			local x=w*.27
			for _,s in {-1,1} do
				b("Crane mast",x+s*2,top/2+17,0,.7,top+34,1,"iron",orange)
				b("Boom",x+13,top+29+s*2,0,72,.62,1,"iron",orange)
			end
			for i=1,14 do b("Truss",x-25+i*5,top+29,0,.46,6.4,.64,"iron",orange,false,nil,A(0,0,(-1)^i*.89)) end
			for i=1,math.floor((top+34)/6) do b("Brace",x,i*6-3,0,.5,7,.5,"iron",orange,false,nil,A(0,0,(-1)^i*.59)) end
			b("Cab",x+5,top+25,0,6,6,5,"plain",glass)
			b("Counterweight",x-19,top+25,0,7,6,5,"stone",dark)
			b("Cable",x+43,top+10,0,.15,34,.15,"iron",dark)
			b("Block",x+43,top-7,0,1.6,2,1.8,"iron",orange)
		elseif kind~="Crown" and kind~="Round" then
			b("Mechanical",-w*.26,top+2.1,-6,10,4.2,8,"iron","696C63",true)
			if floors>=3 then
				for _,s in {-1,1} do b("Tank support",-10+s*3,top+3,5,.55,6,1,"rust",dark) end
				b("Water tank",-10,top+9,5,9,9,9,"rust","86634B",true,nil,A(0,0,math.pi/2)).Shape=Enum.PartType.Cylinder
			end
		end
	end
	if not exteriorOnly then require(script.Parent.AngelesRooms)(kind,b,base,parent,w,d,accent) end
end
