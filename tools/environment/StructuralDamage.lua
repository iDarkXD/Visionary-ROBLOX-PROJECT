-- Edit-time relief. All offsets are measured in the local plane of the host.
local damage={}
local V,C,A=Vector3.new,CFrame.new,CFrame.Angles
local function seed(p)
	local v=p.Position
	return math.abs(math.floor(v.X*137+v.Y*53+v.Z*293))
end

function damage.condition(p,root,base)
	local n=p.Name
	if root.Name=="PowerPlant" then
		if n=="Reactor" or n=="Leg" then return "Devastated" end
		if n=="Shell" then
			local mouth=p.Parent:FindFirstChild("Mouth")
			if not mouth then return base end
			local center=mouth.Position
			local outward=(p.Position-center)*V(1,0,1)
			local toward=(root.Reactor.Position-center)*V(1,0,1)
			if outward.Unit:Dot(toward.Unit)>.55 then return "Devastated" end
		end
	elseif root.Name=="Town" and p:FindFirstAncestor("Reclamation") then
		if n:match("^Burnt") or n=="Broken masonry" or n=="Spalled upper wall" then return "Devastated" end
	elseif root.Name=="City" and n=="Walls" and seed(p)%4==0 then
		return "Devastated"
	end
	return base
end

local function face(p,folder,frame,w,h,rng,state)
	local severe=state=="Devastated"
	local s=math.min(w,h,31)
	local scale=s/20
	local function piece(name,cf,x,y,z,hex,material,tier,wedge)
		local part=Instance.new(wedge and "WedgePart" or "Part")
		part.Name=name
		part.Anchored,part.CanCollide,part.CanTouch,part.CanQuery,part.CastShadow=true,false,false,false,false
		part.Size=V(x,y,z)
		part.CFrame=frame*cf
		part.Color=Color3.fromHex(hex)
		part.Material=material
		part:SetAttribute("NV_Tier",tier)
		part:AddTag("NV_UrbanDetail")
		part.Parent=folder
	end
	local function line(name,a,b,width,z,color,mat,tier)
		local d=b-a
		local m=(a+b)*.5
		piece(name,C(m.X,m.Y,z)*A(0,0,math.atan2(d.Y,d.X)),d.Magnitude+width*.5,width,.035,color,mat,tier)
	end
	local stone,iron=Enum.Material.Slate,Enum.Material.CorrodedMetal
	local x=rng:NextNumber(-.26,.26)*w
	local top=h*.5
	local a=V(x,top-.05,0)
	local steps=severe and rng:NextInteger(6,9) or 5
	local split=rng:NextInteger(2,4)
	for i=1,steps do
		local b=V(x+rng:NextNumber(-.088,.088)*s,top-i*s*.098,0)
		local width=(.22-i*.019)*scale
		line("Fissure",a,b,width,.012,"26231F",stone,2)
		if i%3==0 then
			local branch=a+V((i==3 and 1 or -1)*s*.13,-s*.09,0)
			line("Hairline",a,branch,width*.45,.017,"423E36",stone,3)
		end
		if severe and i==split then
			local origin=C(b.X,b.Y,0)
			for j=1,5 do
				local angle=j*math.pi*.4
				local length=rng:NextNumber(1.8,3.2)*scale
				local rot=origin*A(0,0,angle)
				piece("Exposed core",rot*C(0,length*.23,.023+j*.006)*A(0,math.pi/2,0),.06,length,length*.73,"39332C",stone,2,true)
				piece("Spalled edge",rot*C(0,length*.63,.04)*A(.23,math.pi/2,0),.32*scale,.6*scale,1.4*scale,
					j%2==0 and "81776A" or "655E54",Enum.Material.Concrete,3,true)
			end
			for j=-1,rng:NextInteger(0,1) do
				local bar=origin*C(j*.59*scale,0,0)*A(0,0,j*.11+rng:NextNumber(-.09,.09))
				for _,sign in {-1,1} do
					piece("Bent reinforcement",bar*C(0,sign*.8*scale,.095*scale)*A(-sign*.16,0,0),.108*scale,1.68*scale,.11*scale,"815038",iron,3)
				end
			end
		end
		a=b
	end
	if (severe and rng:NextNumber()<.55) or state=="Abandoned" or state=="Contaminated" then
		local start=x+(x>0 and -1 or 1)*s*.23
		local prev=V(start,top-.04,0)
		for i=1,rng:NextInteger(4,10) do
			local nextPoint=V(start+math.sin(i*1.4)*scale*.53,top-i*.92*scale,0)
			line("Creeper",prev,nextPoint,.095*scale,.037,"47462B",Enum.Material.Wood,3)
			for side=-1,1,2 do
				piece("Ivy",C(nextPoint.X+side*.32*scale,nextPoint.Y,.085)*A(.08,math.pi/2,side*.72),
					.13*scale,rng:NextNumber(.63,1.19)*scale,.7*scale,i%3==0 and "5C6338" or "374731",Enum.Material.Grass,3,true)
			end
			prev=nextPoint
		end
	end
end

function damage.build(p,state)
	if p.Material~=Enum.Material.Concrete and p.Material~=Enum.Material.Plaster and p.Material~=Enum.Material.Brick then return end
	if p.Shape~=Enum.PartType.Block or p.CFrame.UpVector.Y<.9 then return end
	local n=p.Name
	if n~="Walls" and n~="Shell" and n~="Reactor" and n~="Annex" then return end
	local size=p.Size
	if math.min(math.max(size.X,size.Z),size.Y)<8 then return end
	local key=seed(p)
	if n=="Shell" and (not p.Parent:FindFirstChild("Mouth") or key%3~=0) then return end
	if state=="Pristine" or state=="Worn" or (state~="Devastated" and key%13~=0 and n~="Annex") then return end
	local folder=Instance.new("Folder")
	folder.Name="NV_Fractures"
	folder:SetAttribute("GeneratedRelief",true)
	local rng=Random.new(key)
	local sides=n=="Reactor" and {0,1,2,3} or {0,2}
	if n=="Shell" then
		local radial=(p.Position-p.Parent.Mouth.Position)*V(1,0,1)
		sides={p.CFrame.ZVector:Dot(radial)>0 and 0 or 2}
	end
	for _,i in sides do
		local side=(i+(size.X<size.Z and 1 or 0))%4
		local width=side%2==0 and size.X or size.Z
		local depth=side%2==0 and size.Z or size.X
		local cf=p.CFrame*A(0,side*math.pi/2,0)*C(0,0,depth/2)
		face(p,folder,cf,width,size.Y,rng,state)
	end
	folder.Parent=p
end
return damage
