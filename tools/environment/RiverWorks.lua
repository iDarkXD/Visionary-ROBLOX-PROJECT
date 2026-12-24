local kit=require(script.Parent.DeadCity)
local roads=require(script.Parent.MetroRoads)
local C,A,V=CFrame.new,CFrame.Angles,Vector3.new
local function mill(root,base,id)
	local m=kit.model(root,"Mill_"..id,base)
	m:SetAttribute("ShellOnly",true)
	local b,sign=kit.factory(m,base,"Devastated")
	local tint=id%2==0 and "8A5840" or "70665A"
	local tall=({24,32,39,22,37,26,21,34,24,43})[id]
	b("Foundation",0,-.95,0,117,2.4,76,"stone","84796D",true)
	b("Rear",0,tall/2,-32,110,tall,1.2,"brick",tint,true)
	for _,s in {-1,1} do
		b("Side",s*54,8,0,1.4,16,65,"brick",tint,true)
		b("Cladding",s*54,tall*.5+8,0,1.1,tall-16,65,"rust","786B59",true)
	end
	for j=-3,3 do
		local x=j*15
		local torn=(id+j)%4==0 or (id%3==0 and math.abs(j)<=1)
		b("Pier",x-7.5,tall/2,32,1.25,tall,1.6,"brick",tint,true)
		if math.abs(j)>1 then b("Dado",x,5,32,14,10,1.1,"brick",tint,true)
		elseif j~=0 then
			local h=torn and 3 or 11
			b("Roller",x,12-h/2,32,14,h,.48,"rust","676D63",true)
			for i=1,h do b("Ridge",x,12-i,32.38,14,.12,.16,"iron","494435",false,2) end
		end
		b("Header",x,13,32,15,2,1.25,"stone","8B7D67",true)
		b("Eave",x,tall-1,32,15,2,1.25,"iron","524F49",true)
		for k=-1,1 do
			if not torn or k==1 then
				local p=b("Dirty pane",x+k*4.6,(tall+12)/2,32,4.38,tall-16,.18,"plain","637470")
				p.Material=Enum.Material.Glass
				p.Transparency=.43
				p.Reflectance=.09
			end
			b("Frame",x+k*4.6-2.25,(tall+12)/2,32.2,.22,tall-16,.33,"iron","413C34",false,2)
		end
		b("Truss",x-7.5,tall,0,.95,.9,66,"rust","513F37",true)
		if torn then
			b("Buckled sheet",x,tall-4,-15,13,.55,36,"rust","685142",true,nil,A(.24,0,-.09))
			b("Bent rail",x,tall-2,22,.34,.6,23,"rust","75513B",false,2,A(-.31,0,.26))
		elseif id%3==1 then
			b("Deck",x,tall+.25,0,14.8,.58,66,"rust","7A6958",true)
			if j%2==0 then b("Roof vent",x,tall+2,4,9,3.6,12,"iron","606157",true) end
		else
			b("Sawtooth",x,tall+3,0,66,6,14.9,"rust","6B6052",true,nil,A(0,math.pi/2,0),"WedgePart")
		end
	end
	sign(({"WEST MILL","COLD STORAGE","UNION GLASS","FOUNDRY","RIVER PACKING","DYE WORKS","CENTRAL STEEL","MACHINE SHOP","FREIGHT","TURBINE HALL"})[id],0,16.3,33,32,4,"493D32")
	if id%3~=0 then
		b("Loading canopy",-10,12.4,37,53,.62,11,"rust","704F33",true,nil,A(.13,0,.025))
		for _,x in {-34,14} do b("Support",x,5.9,41,.64,11.8,.68,"iron","72614A",true) end
	else
		for j=-2,2 do
			b("Fallen cladding",j*5,4.8,37,4.7,12,.5,"rust","71533E",true,nil,A(-.8,.17,j*.13))
		end
	end
	for j=-1,1 do
		local p=b("Soot",j*31,tall*.58,32.7,23,tall*.78,.03,"plain","251E18")
		p.Transparency=1
		local decal=Instance.new("Decal")
		decal.Face=Enum.NormalId.Back
		decal.Texture="rbxassetid://486848095"
		decal.Color3=Color3.fromHex("211910")
		decal.Transparency=.22
		decal.Parent=p
	end
	local function cylinder(name,x,y,z,h,r,mat,col)
		b(name,x,y,z,h,r,r,mat,col,true,nil,A(0,0,math.pi/2)).Shape=Enum.PartType.Cylinder
	end
	if id%2==0 then
		local h=58+id*3
		cylinder("Stack",-41,h/2,-22,h,9,"brick","744734")
		for i=1,4 do cylinder("Band",-41,h-i*4,-22,1.5,9.5,"rust","493A32") end
	else
		for j=0,1 do
			cylinder("Silo",-33+j*21,19,-17,38,17,"rust","837769")
			cylinder("Cap",-33+j*21,38,-17,1,18,"iron","5E574D")
		end
	end
	for i=1,10 do
		b("Spall",25+math.cos(i)*12,.5,38+math.sin(i)*3,2+i%4,1.4,3,"stone","675948",false,2,A(.1,i,.3),"WedgePart")
	end
	if id%3~=0 then m:ScaleTo(id%2==0 and .78 or .9) end
end
return function(parent,origin)
	local base=origin*C(-1115,5,125)
	local district=kit.model(parent,"River Works",base)
	local r=roads.new(district,base)
	r.segment(V(0,0,-314),V(0,0,314),29,"Street",15)
	for i=-2,2 do
		for _,s in {-1,1} do
			local id=i*2+5+(s==1 and 1 or 0)
			mill(district,base*C((id%2==0 and 76 or 67)*s,0,i*130)*A(0,-s*math.pi/2,0),id)
			if id%3~=0 then
				local b=kit.factory(district,base*C(25*s,0,i*130),"Ruined")
				for j=1,2 do
					local z=36-j*13
					b("Scrap skip",0,2.3,z,9,4.8,10,"rust",j==1 and "834933" or "4E6360",true)
					for k=-2,2 do b("Rib",-4.55*s,2.4,z+k*2,.16,4.7,.24,"iron","584838",false,2) end
				end
			end
		end
		if i<2 then r.segment(V(-111,0,i*130+65),V(111,0,i*130+65),16,"Lane") end
	end
	for _,s in {-1,1} do
		r.segment(V(s*119,0,-320),V(s*119,0,320),16,"Lane")
		r.segment(V(-119,0,320*s),V(119,0,320*s),16,"Lane")
	end
end
