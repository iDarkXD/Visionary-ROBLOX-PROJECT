-- Studio pass. require(town.TownArchitecture).Install(workspace.Town) is independent
-- of the market, props and interaction systems. The source structures stay intact.
local S=require(script.Parent.StreetKit)
local C,V,R=CFrame.new,Vector3.new,S.rotate
local Architecture={}
local buildings={
	House=true,Library=true,Chapel=true,TownHall=true,Canteen=true,GeneralStore=true,
	Clinic=true,Armory=true,Missions=true,Gym=true,Arcade=true,MainGate=true,
	Workshop=true,Farm=true,Refuge=true,
}

-- Local X rises toward the ridge. Both sides use the same reusable eaves.
local function pitched(p,bar,w,h,d)
	local top=h/2
	for _,side in {-1,1} do
		local endZ=side*(d/2+.065)
		p("oak",C(0,-.13,endZ),w+.1,1,.24)
		p("patina",C(0,top+.048,endZ),w+.18,.12,.46)
		p("ridge",C(0,-.38,endZ+side*.13),w,.12,.074)
	end
	local n=math.floor(d/2.4)
	for i=0,n do
		local z=d*(i/n-.5)
		p("timber",C(-w/2+1.45,-top-.14,z),3.04,.37,.25)
		if i%2==0 then p("iron",C(-w/2-.05,-.09,z),.18,.68,.14) end
	end
	p("oak",C(-w/2+.03,-.19,0),.23,.84,d+.3)
	-- Galvanized flashing laps the shingles at the gable ends.
	-- Short, staggered runs of replacement shingles instead of continuous seams.
	for _,patch in {{-.27,.19,4},{.14,-.32,3},{.08,-.28,2},{-.21,.22,2}} do
		for j=1,patch[3] do
			local tile=p("grout",C(w*patch[1],top+.013,d*patch[2]+(j-2)*.89)*R(0,0,2),.96,.057,.85)
			tile.Material=Enum.Material.RoofShingles
		end
	end
end

local function porch(p,bar)
	p("oak",C(0,-.22,2.14),8.54,.48,.22)
	p("patina",C(0,.14,2.18),8.64,.14,.26)
	for _,s in {-1,1} do
		p("timber",C(s*4.12,-.18,0),.23,.38,4.4)
		local x=s*3.6
		bar("oak",V(x,-.26,1.72),V(x,-.22,-2.1),.29)
		bar("timber",V(x,-1.86,1.38),V(x,-.43,-.44),.21)
		p("iron",C(x,-.57,1.72),.54,.38,.61)
		p("zinc",C(x,-.59,2.04),.11,.11,.09)
	end
end

local function chimney(p,bar,w)
	p("grout",C(0,-.21,0),w+.22,.24,w+.22)
	p("ink",C(0,.49,0),w*.69,.76,w*.69)
	for _,s in {-1,1} do
		for _,z in {-1,1} do
			p("iron",C(w*.38*s,.73,w*.38*z),.11,1.43,.11)
		end
		p("steel",C(w*.26*s,1.42,0)*R(0,0,-s*14),w*.59,.14,w+.34)
	end
end

local function houseTrim(p,bar)
	-- Horizontal interior lining stops short of both door jambs.
	local function lining(cf,width)
		p("oak",cf*C(0,.83,0),width,.48,.17)
		p("timber",cf*C(0,2.81,0),width,.17,.21)
		local count=math.ceil(width/3.4)
		for i=0,count do
			p("oak",cf*C((i/count-.5)*(width-.2),1.87,0),.12,1.79,.13)
		end
	end
	lining(C(0,0,-10.75),23.42)
	lining(C(-9.94,0,10.75),3.52)
	lining(C(4.98,0,10.75),13.42)
	for _,s in {-1,1} do
		lining(C(11.75*s,0,0)*R(0,90,0),21.6)
		-- Knee braces framing the attic opening.
		bar("timber",V(8.9*s,11.32,12.09),V(4.27*s,15.41,12.09),.31,.4)
		p("oak",C(s*4.27,13.47,12.06),.29,4.47,.26)
		p("iron",C(s*4.27,11.68,12.23),.44,.51,.1)
	end
	p("oak",C(0,11.48,12.05),23.86,.31,.41)
end

local function sheet(p,bar,w,h)
	for _,side in {-1,1} do
		p("steel",C(0,side*(h/2-.22),0),w,.36,.59)
		for i=-2,2 do
			p("zinc",C(i*w*.19,side*(h/2-.22),0),.105,.105,.71)
		end
	end
end

local function broken(p,bar)
	for i=1,5 do
		local x=(i-3)*.54
		p("brick",C(x,.04,0)*R(2,i*4,i%2*9),.54,i%3*.15+.27,1.82)
	end
	bar("iron",V(-.42,-.15,.51),V(-.62,1.22,.53),.075)
	bar("iron",V(-.62,1.22,.53),V(-1.19,1.39,.43),.075)
end

local function greenhouse(p,bar,w,h)
	local count=math.ceil(w/3.6)
	for j=1,count-1 do
		p("patina",C(w*(j/count-.5),0,0),.11,h,.38)
	end
	for _,s in {-1,1} do
		p("steel",C(0,s*h*.27,0),w,.095,.36)
	end
end

local function drainage(p,bar,d,drop,reach)
	p("patina",C(0,-.19,0),.69,.1,d)
	for _,side in {-1,1} do
		p("patina",C(.31*side,0,0),.09,.45,d)
		p("steel",C(0,0,side*d/2),.68,.48,.12)
	end
	for i=1,math.floor(d/3) do
		p("iron",C(0,-.066,-d/2+1.5+(i-1)*3),.81,.46,.115)
	end
	local z=d/2-2.86
	local function pipe(a,b)
		p("patina",CFrame.lookAt((a+b)/2,b)*R(0,90,0),(b-a).Magnitude+.12,.39,.39).Shape=Enum.PartType.Cylinder
	end
	pipe(V(0,-.12,z),V(0,-.69,z))
	pipe(V(0,-.69,z),V(reach,-1.85,z))
	pipe(V(reach,-1.85,z),V(reach,-drop+.43,z))
	pipe(V(reach,-drop+.43,z),V(reach-.64,-drop+.14,z))
	for _,y in {-2.24,-drop*.6,-drop+.8} do
		p("iron",C(reach,y,z)*R(0,0,90),.2,.51,.51).Shape=Enum.PartType.Cylinder
		p("steel",C(reach+.24,y,z),.55,.13,.19)
	end
end

local function window(p,bar,w,h,home)
	local trim=home and "timber" or "steel"
	local lip=h/2+.28
	p("patina",C(0,lip+.06,1.04)*R(8,0,0),w+1.44,.13,.71)
	p("steel",C(0,lip-.035,1.37),w+1.46,.17,.09)
	p("mortar",C(0,-lip-.052,.89),w+1.54,.19,.92)
	for _,s in {-1,1} do
		p(trim,C((w/2-.21)*s,0,.19),.112,h,.29)
		p(trim,C(0,s*(h/2-.21),.19),w-.32,.13,.29)
		p("iron",C(s*(w/2+.08),-h*.29,.87),.33,.16,.09)
		if w>=5.8 then p(trim,C(w*.25*s,0,.14),.106,h,.22) end
		-- Interior reveal and sash stops.
		p(trim,C(s*(w/2-.15),0,-.76),.18,h+.14,.24)
	end
	p("oak",C(0,-lip,-.97),w+1,.16,.62)
	if home then
		-- Folded curtains fixed behind the glass.
		for _,s in {-1,1} do
			for j=1,4 do
				local x=(w/2-.12-j*.23)*s
				p(j%2==0 and "hem" or "canvas",C(x,.16,-.59+.1*(j%2))*R(0,0,s*2),.29,h-.31,.16)
			end
		end
	end
end

local function interior(p,bar,w,d,wood)
	local main=wood and "oak" or "steel"
	local trim=wood and "timber" or "patina"
	local span=w-2.08
	local length=d-2.08
	local bays=math.max(2,math.round(length/6))
	for i=0,bays do
		local z=(i/bays-.5)*length
		p(main,C(0,-.22,z),span,.46,.32)
		if not wood then p(trim,C(0,-.44,z),span,.08,.55) end
		for _,s in {-1,1} do
			local x=s*(span/2-.18)
			if wood then
				bar(trim,V(x,-1.29,z),V(x-s*1.48,-.28,z),.23,.25)
			else
				p("iron",C(x,-.36,z),.46,.78,.46)
			end
		end
	end
	for _,s in {-1,1} do
		p(main,C(s*(span/2-.13),-.34,0),.36,.71,length+.21)
		p(trim,C(s*(span/2-.24),-.69,0),.32,.12,length+.22)
	end
end

local function parapet(p,bar,w,d)
	-- Folded coping with drip lips, expansion joints and rain marks.
	p("patina",C(0,.15,0),w,.09,d+.08)
	for _,s in {-1,1} do
		p("steel",C(0,.051,s*d/2),w,.2,.084)
		local n=math.max(2,math.ceil(w/5.4))
		for i=1,n-1 do
			local x=w*(i/n-.5)
			p("iron",C(x,.14,0),.12,.18,d+.16)
			if i%3==1 then
				p("grout",C(x,-.46,s*.508),.12,1.04,.04)
				p("grout",C(x+.17,-.29,s*.508),.067,.72,.04)
			end
		end
	end
end

local function door(p,bar,w,h)
	for _,s in {-1,1} do
		local z=s*.202
		for _,x in {-1,1} do
			p("oak",C(x*(w/2-.23),0,z),.27,h-.04,.11)
		end
		for _,y in {-h/2+.25,-.32,h/2-.25} do
			p("oak",C(0,y,z),w-.44,.35,.11)
		end
		p("patina",C(0,-h/2+.53,s*.271),w-.25,.83,.09)
		for _,x in {-1,1} do
			p("zinc",C(x*(w/2-.33),-h/2+.49,s*.335),.095,.095,.05)
		end
	end
end

function Architecture.Install(town)
	local old=town:FindFirstChild("Architecture")
	assert(not old or old:GetAttribute("Builder")=="TownArchitecture","Unmanaged architecture")
	local root=Instance.new("Model")
	root.Name="Architecture"
	root:SetAttribute("Builder","TownArchitecture")
	root.WorldPivot=town.Square.Fountain:GetPivot()
	local cache={}
	local function attach(group,name,cf,fn,...)
		local args={...}
		local key=name
		for _,v in args do
			key..="/"..(type(v)=="number" and string.format("%.2f",v) or tostring(v))
		end
		if not cache[key] then
			cache[key]=S.template(name,function(p,bar) fn(p,bar,unpack(args)) end)
		end
		return S.place(cache[key],group,cf)
	end
	for _,m in town:GetChildren() do
		if not buildings[m.Name] then continue end
		local group=Instance.new("Folder")
		group.Name=m.Name
		local house=m.Name=="House"
		local wood=house or m.Name=="Library" or m.Name=="Canteen" or m.Name=="Chapel"
		local floor=m:FindFirstChild("Floor",true)
		if house and floor then attach(group,"Lining",floor.CFrame,houseTrim) end
		for _,p in m:GetDescendants() do
			if not p:IsA("Part") or p.Transparency>=1 then continue end
			local cf,w,h,d=p.CFrame,p.Size.X,p.Size.Y,p.Size.Z
			if p.Name=="Roof" and w>12 and h<1 and math.abs(cf.RightVector.Y)>.18 and floor then
				if cf.RightVector.Y<0 then cf*=R(0,180,0) end
				attach(group,"Eaves",cf,pitched,w,h,d)
				local lip=cf*V(-w/2-.39,-.06,0)
				local flat=CFrame.lookAt(lip,lip-cf.ZVector)
				local reach=math.abs(floor.CFrame:PointToObjectSpace(lip).X)-floor.Size.X/2-.46
				if reach>.7 and reach<5 then
					attach(group,"Rainwater",flat,drainage,d,lip.Y-floor.Position.Y-.43,reach)
				end
			elseif house and p.Name=="Canopy" then
				attach(group,"Porch",cf,porch)
			elseif p.Name=="Chimney" and (house or m.Name=="Canteen") then
				attach(group,"Flue",cf*C(0,h/2,0),chimney,w)
			elseif m.Name=="Workshop" and p.Name=="Sheet" then
				attach(group,"SheetJoint",cf,sheet,w,h)
			elseif m.Name=="Refuge" and p.Name=="Walls" and h>6 and w>=5 and d>=1.9 then
				attach(group,"BrokenCourse",cf*C(0,h/2,0),broken)
			elseif m.Name=="Farm" and p.Name=="Pane" and cf.UpVector.Y>.99 then
				if w<d then cf*=R(0,90,0) w,d=d,w end
				attach(group,"Glazing",cf,greenhouse,w,h)
			elseif p.Name=="Pane" and d<.26 and w>=3 and h>=3 and cf.UpVector.Y>.99 then
				attach(group,"Casement",cf,window,w,h,house)
			elseif p.Name=="Ceiling" and w>12 and d>12 and cf.UpVector.Y>.99 then
				attach(group,"Joists",cf*C(0,-h/2,0),interior,w,d,wood)
			elseif p.Name=="Coping" and math.abs(h-.35)<.02 and math.min(w,d)<1.6 then
				if w<d then cf*=R(0,90,0) w,d=d,w end
				attach(group,"Flashing",cf,parapet,w,d)
			elseif p.Name=="Door" and w>4 and h>6 and math.abs(d-.35)<.02 then
				attach(group,"Joinery",cf,door,w,h)
			end
		end
		if #group:GetChildren()>0 then group.Parent=root else group:Destroy() end
	end
	assert(#root:GetChildren()>0 and town:FindFirstChild("Architecture")==old,"Check Town geometry")
	if old then old:Destroy() end
	root.Parent=town
	return root
end
return Architecture
