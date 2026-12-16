local kit=require(script.Parent.CityKit)
return function(kind,box,base,parent,w,d,accent)
	local function room(key,x,z,turn,title)
		local model=kit.make(key,"LosAngeles",title)
		model:PivotTo(base*CFrame.new(x,0,z)*CFrame.Angles(0,math.rad(turn or 0),0))
		model.Parent=parent
	end
	local function rack(x,z)
		for _,s in {-1,1} do box("Upright",x+s*5,3,z,.32,6,2,"iron","544D43",true) end
		for i=0,3 do
			box("Shelf",x,.5+i*1.7,z,10,.17,2,"iron","9A9789")
			if i~=2 then box("Cartons",x+i-2,1.15+i*1.7,z,3+i,1.1,1.54,"wood",i==0 and "AA8D63" or accent,false,2) end
		end
	end
	local left,right=-w*.25,w*.25
	local rear=-d*.5+4
	if kind=="Garage" then
		for _,s in {-1,1} do
			box("Hydraulic post",left+s*5,5,0,1.1,10,1.6,"iron",accent,true)
			box("Lift",left+s*3.6,1.3,0,3.5,.65,10,"iron","BB8E3C",true)
		end
		rack(right,rear)
		box("Tool chest",right,2,4,9,4,3,"iron","843C31",true)
		for i=1,4 do box("Handle",right,i*.8,5.55,7,.12,.12,"iron","ABAD9C") end
	elseif kind=="Museum" then
		for j=-1,1 do
			for _,x in {left,right} do
				box("Plinth",x,1.3,j*12,6,2.6,6,"stone","B7AE97",true)
				box("Sculpture",x,5.6,j*12,2.5,5,2.5,"iron",j==0 and "936240" or "507569",false,nil,CFrame.Angles(.5,j,.6))
			end
		end
		room("Reception",-10,10,0,"ADMISSIONS")
	elseif kind=="Market" or kind=="Mall" or kind=="Pharmacy" then
		for _,x in {left,right} do for _,z in {-10,0,10} do rack(x,z) end end
		room("Reception",-8,12,0,kind=="Pharmacy" and "PRESCRIPTIONS" or "CHECKOUT")
		if kind=="Mall" then
			for _,s in {-1,1} do
				box("Arcade",s*17,6,0,1.4,12,1.4,"stone","BDB9AC",true)
				room("Waiting",s*12,-12,90*s)
				room("Marquee",s*26,16,0,s==1 and "PACIFIC RECORDS" or "SOL SHOES")
			end
		end
	elseif kind=="House" or kind=="Apartments" or kind=="Hostel" or kind=="Motel" then
		room("HotelBed",left,rear+4)
		room("BreakRoom",right,rear)
		box("Partition",left,5.7,1,w*.5-6,11.4,.7,"plaster","B1A187",true)
		room("Waiting",left,5)
		if kind=="Hostel" or kind=="Motel" then room("HotelBed",right,10) else room("Workstation",right,9) end
	elseif kind=="Bank" then
		for i=-1,1 do room("Reception",left+i*8,0,0,"TELLER 0"..(i+2)) end
		room("Files",left,rear,0,"RECORDS")
		room("Waiting",right,9)
		box("Vault",right,5,rear,12,10,2,"iron","515C5B",true)
		local wheel=box("Safe",right,5,rear+1.3,.6,8,8,"iron","A39D85",false,nil,CFrame.Angles(0,math.pi/2,0))
		wheel.Shape=Enum.PartType.Cylinder
		for i=0,2 do box("Spokes",right,5,rear+1.7,5,.32,.25,"iron","383932",false,nil,CFrame.Angles(0,0,i*math.pi/3)) end
	else
		room("Reception",left,5,0,kind=="Hotel" and "CONCIERGE" or "FRONT DESK")
		room("LiftLobby",right,rear,0,"OUT OF SERVICE")
		room("Waiting",right,8)
		room(kind=="Hotel" and "HotelBed" or "Workstation",left,rear+6)
	end
	for _,x in {left,right} do
		box("Fixture",x,11.55,0,6,.4,2,"iron","4E504C")
		box("Diffuser",x,11.3,0,5.5,.14,1.7,"plain","C8C4A5")
	end
end
