-- Furniture sits outside the central passage and both stair lanes.
local S=require(script.Parent.StreetKit)
local C,R,M=CFrame.new,S.rotate,Enum.Material
local Room={}
local steel,oak,paper="383F40","77503B","CDC3A8"
local colors={"876C48","475954","755044","B19267","545658","8C885C"}
function Room.Furnish(b,y,level,archive)
	local accent=archive and "3B574F" or "374D5C"
	local floor=C(0,y,0)
	local function piece(name,at,x,h,z,mat,color,solid,detail)
		return b(name,floor*at,x,h,z,mat,color,solid,detail)
	end
	local function sheet(at)
		piece("Form",at,.84,.018,1.08,M.SmoothPlastic,paper,false,true)
		piece("Heading",at*C(-.11,.013,-.34),.48,.01,.1,M.SmoothPlastic,accent,false,true)
	end
	local function bench(at)
		for _,x in {-2.25,2.25} do
			piece("Foot",at*C(x,.86,0),.24,1.72,1.58,M.Metal,steel)
		end
		piece("Seat",at*C(0,1.7,0),6,.36,1.94,M.Fabric,accent,true)
		piece("Back",at*C(0,2.82,-.9)*R(-7,0,0),6,2.05,.31,M.Fabric,accent,true)
		for _,x in {-1,1} do
			piece("Divider",at*C(x,2.06,0),.1,.37,1.86,M.Metal,steel,false,true)
		end
	end
	local function shelves(at)
		piece("Cabinet",at*C(0,3.45,0),5.4,6.9,1.27,M.Wood,"44362D",true)
		for j=0,3 do
			local h=.32+1.6*j
			piece("Shelf",at*C(0,h,.89),5.45,.14,1.04,M.Wood,oak)
			for i=-2,2 do
				if (j*3+i+level)%7==0 then continue end
				local size=1.02+((i+j)%3)*.12
				local p=at*C(i,h+.07+size/2,.96)
				piece("Records",p,.92,size,.76,M.Fabric,colors[(i*3+j+level)%6+1],false,true)
				piece("Index",p*C(0,.14,.39),.54,.22,.025,M.SmoothPlastic,paper,false,true)
			end
		end
	end
	local function rack(at)
		piece("Switchboard",at*C(0,3.7,0),3.2,7.4,2.3,M.Metal,"292F33",true)
		for i=1,7 do
			local bay=at*C(0,i-.3,1.18)
			piece("Module",bay,2.83,.85,.12,M.DiamondPlate,"495253")
			piece("Intake",bay*C(-.34,0,.08),1.76,.42,.05,M.Metal,"1F2525",false,true)
			piece("Status",bay*C(1.09,.09,.08),.16,.09,.05,M.Neon,i%4==0 and "E5A255" or "76B99F",false,true)
		end
	end
	local function desk(at,front)
		piece("Plinth",at*C(0,.2,0),6.96,.4,2.18,M.Metal,steel,true)
		piece("Counter",at*C(0,1.78,0),7,2.82,2.26,M.WoodPlanks,oak,true)
		piece("Top",at*C(0,3.29,0),7.4,.22,2.7,M.Wood,"483732",true)
		piece("Trim",at*C(0,2.9,1.15),7,.08,.05,M.Metal,"BE995B")
		if front then
			local plaque=piece("Service",at*C(0,1.86,1.17),4.61,1.03,.13,M.Metal,accent)
			S.label(plaque,archive and "PUBLIC RECORDS" or "CUSTOMER SERVICE")
			for _,x in {-3.43,3.43} do
				piece("Frame",at*C(x,5.23,.9),.12,3.7,.12,M.Metal,steel)
			end
			piece("Frame",at*C(0,7,.9),7,.13,.12,M.Metal,steel)
			piece("Partition",at*C(0,5.77,.9),6.72,2.33,.07,M.Glass,"ACC1C0",false,true).Transparency=.73
		end
		sheet(at*C(1.7,3.42,0)*R(0,-14,0))
		piece("Stand",at*C(-1.34,3.91,-.23),.36,1.04,.37,M.Metal,steel)
		piece("Terminal",at*C(-1.34,4.73,-.23)*R(-6,0,0),2.4,1.54,.29,M.Metal,"29292A")
	end
	local title=archive and ({"REGISTRY","READING ROOM"})[level+1] or ({"RECEPTION","OPERATIONS","TRANSMISSION"})[level+1]
	local board=piece("Department",C(6,6.5,-.62),5.15,1.24,.16,M.Metal,accent)
	S.label(board,title)
	if level==0 then
		desk(C(7.55,0,4.6),true)
		bench(C(-7.5,0,1.96))
		bench(C(-7.5,0,13.6)*R(0,180,0))
	elseif archive then
		desk(C(-7.55,0,5),false)
		bench(C(-7.55,0,9)*R(0,180,0))
		shelves(C(7,0,.02))
	elseif level==1 then
		for _,x in {-7.55,7.55} do desk(C(x,0,5),false) end
	else
		for _,x in {-8,8} do rack(C(x,0,4)) end
	end
	for _,s in {-1,1} do
		if archive then
			shelves(C(s*6.6,0,-2.04)*R(0,180,0))
		else
			rack(C(s*6.45,0,-2.6)*R(0,180,0))
		end
	end
	local rng=Random.new((archive and 130 or 247)+level)
	for i=1,9 do
		sheet(C(rng:NextNumber(2,9),.02+i*.002,rng:NextNumber(6.5,10.8))*R(0,rng:NextNumber(-85,85),0))
	end
end
return Room
