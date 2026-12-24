-- Studio only. Each scene is independent of the public furniture catalog.
local Damage = {}
local C,V,A=CFrame.new,Vector3.new,CFrame.Angles
local M=Enum.Material
local key="NV_InteriorDamage"
local function edit()
	local run=game:GetService("RunService")
	assert(run:IsStudio() and not run:IsRunning(),"Edit mode only")
end

local function build(root,town)
	local rng=Random.new(7018)
	local sources={}
	for _,p in town.Reclamation:GetDescendants() do
		if p:IsA("Decal") or p:IsA("MeshPart") then sources[p.Name]=p end
	end
	local scene,base
	local function at(name,f,x,y,z,yaw)
		scene=Instance.new("Model")
		scene.Name=name
		base=f.CFrame*C(0,f.Size.Y/2,0)*C(x,y,z)*A(0,math.rad(yaw),0)
		scene.WorldPivot=base
		scene.Parent=root
	end
	local function detail(p,tier)
		p:SetAttribute("NV_Tier",tier)
		p:AddTag("NV_UrbanDetail")
	end
	local function place(p,name,cf,size,tier)
		p.Anchored,p.CanCollide,p.CanTouch,p.CanQuery,p.CastShadow=true,false,false,false,false
		p.Name,p.Size,p.CFrame=name,size,base*cf
		if tier then detail(p,tier) end
		p.Parent=scene
		return p
	end
	local function part(name,cf,w,h,d,mat,tint,tier,class)
		local p=Instance.new(class or "Part")
		p.Color=Color3.fromHex(tint)
		p.Material=mat
		local id=({[M.Metal]="NV_Iron",[M.Plaster]="Town_Plaster",[M.Wood]="NV_Oak"})[mat]
		if id and game.MaterialService:FindFirstChild(id) then
			p.MaterialVariant=id
			p:SetAttribute("NV_Surface",id)
			p:AddTag("NV_TownSurface")
		end
		return place(p,name,cf,V(w,h,d),tier or 2)
	end
	local function mark(kind,cf,w,h,color,opacity,tier)
		local p=place(Instance.new("Part"),"Weathering",cf,V(w,h,.015))
		p.Transparency=1
		local d=Instance.new("Decal")
		d.Texture=sources[kind].Texture
		d.Face=Enum.NormalId.Back
		d.Color3=Color3.fromHex(color)
		d.Transparency=1-opacity
		d:SetAttribute("NV_Opacity",opacity)
		detail(d,tier or 2)
		d.Parent=p
	end
	local function ivy(x,y,z,len,w)
		for i,kind in {"Ivy","Climber"} do
			local p=sources[kind]:Clone()
			for _,c in p:GetChildren() do if not c:IsA("SurfaceAppearance") then c:Destroy() end end
			local h=i==1 and len or len*.66
			place(p,kind,C(x+(i-1)*w*.42,y-h/2,z+.12*i),V(w,h,p.Size.Z*.65),i+1)
		end
	end
	local function cable(a,b,color,width,tier)
		local cf=CFrame.lookAt((a+b)/2,b)*A(0,math.pi/2,0)
		local p=part("Conduit",cf,(a-b).Magnitude+.03,width,width,M.Metal,color,tier)
		p.Shape=Enum.PartType.Cylinder
	end
	local function spill(books)
		mark("ash",C(0,.016,0)*A(-math.pi/2,0,.41),6,4,"463930",.72)
		for i=1,10 do
			local s=rng:NextNumber(.28,1.12)
			local x,z=rng:NextNumber(-2.1,2.1),rng:NextNumber(-1,1)
			local cf=C(x,.01,z)*A(0,rng:NextNumber(-3,3),0)
			local tier=i<=4 and 2 or 3
			if books then
				local tint=({"6C3230","35413C","A88B52","584233"})[i%4+1]
				part("Cloth binding",cf*C(0,.1,0),.78,.19,1.03,M.Fabric,tint,tier)
				part("Pages",cf*C(.035,.1,0),.75,.13,.96,M.Cardboard,"CBBE9F",tier)
			else
				part("Spalled plaster",cf*C(0,s*.14,0),s,.28*s,s*.74,M.Concrete,
					i%2==0 and "938474" or "C1B49B",tier,"WedgePart")
			end
		end
	end
	local function breach(h,plants)
		local top=C(0,h,0)
		mark("soot",top*C(0,-.019,0)*A(math.pi/2,0,.23),10,7,"251F19",.85)
		mark("split",top*C(3,-.03,1)*A(math.pi/2,0,1.7),6,6,"211E19",.9)
		part("Open plenum",top*C(0,-.08,0),6,.13,4,M.Concrete,"27241F",1)
		for i=-1,1 do
			part("Suspension rail",top*C(0,-.33,i*1.98),6.25,.12,.09,M.Metal,"716A5C",1)
			part("Cross tee",top*C(i*2,-.31,0),.085,.09,4,M.Metal,"827969")
		end
		for i=1,2 do
			local z=-1.5+i*.54
			cable(V(-3,h-.21,z),V(3,h-.21,z),i==1 and "845032" or "585B52",.19,1)
		end
		local side=rng:NextInteger(0,1)==1 and 2 or -2
		local tiles={{-side,-1,.04},{0,-1,rng:NextNumber(.12,.62)},{side,1,rng:NextNumber(.74,1.49)}}
		if plants then table.insert(tiles,{side,-1,.09}) end
		for _,v in tiles do
			local cf=top*C(v[1],-.36,v[2]-1)*A(v[3],0,0)*C(0,0,1)
			part("Loose acoustic tile",cf,1.95,.12,1.98,M.Plaster,"B6AD95",1)
		end
		local drop=rng:NextNumber(1.6,3.25)
		local prev=V(-1,h-.24,-.4)
		for i=1,7 do
			local t=i/7
			local nextPoint=V(-1+2.5*t,h-.24-drop*math.sin(t*math.pi),-.4+t)
			cable(prev,nextPoint,"271F1C",.068,2)
			prev=nextPoint
		end
		if plants then ivy(-1.22,h-.25,.85,4.1,2.26) end
	end
	local function fallen()
		-- A file chest on its back, with the centre drawer pulled out.
		local cf=C(0,0,0)*A(0,.19,0)
		part("Overturned file chest",cf*C(0,.77,0),4.2,1.53,1.83,M.Metal,"464E47",1)
		for i=-1,1 do
			local rise=i==0 and .55 or 0
			local f=cf*C(i*1.38,1.57+rise,0)
			if rise>0 then part("Drawer",f*C(0,-.33,0),1.23,.6,1.59,M.Metal,"232825",1) end
			part("Drawer front",f,1.32,.1,1.76,M.Metal,"686F62",1)
			part("Brass pull",f*C(0,.103,.47),.54,.12,.12,M.Metal,"AB8755")
			part("Index",f*C(0,.056,-.22),.54,.02,.29,M.Cardboard,"D4C9AF")
		end
		for i=1,7 do
			local cf2=C(rng:NextNumber(-2,2),.017+i*.003,rng:NextNumber(1.32,2.3))*A(0,i*.88,0)
			local p=part("Lost records",cf2,.83,.02,1.14,M.Cardboard,i%2==0 and "B99D69" or "D7CDB6",2)
			p:SetAttribute("NV_PrintKind","Note")
			p:AddTag("NV_Print")
		end
	end

	local archive=town.EastDistrict:FindFirstChild("CIVIC ARCHIVE",true).Foundation
	local exchange=town.EastDistrict:FindFirstChild("EAST EXCHANGE",true).Foundation
	at("Registry leak",archive,8.05,0,9.1,-9)
	breach(11.24,true)
	spill(false)
	at("Scattered deeds",archive,7,12,12.96,180)
	fallen()
	at("Water damage",archive,13.5,12,-11,0)
	breach(11.42,true)
	spill(false)
	at("Customer service short",exchange,8,0,8,8)
	breach(11.24,false)
	spill(false)
	at("Operations collapse",exchange,-7.8,12,9.45,180)
	breach(11.24,false)
	fallen()
	at("Transmission leak",exchange,-7.3,24,-8.2,0)
	breach(11.42,true)
	spill(false)
	at("Periodicals",town.Library.Floor,-12.3,0,-9,0)
	breach(14.1,true)
	spill(true)
	at("Burst return",town.Clinic.Floor,9.7,0,8.1,0)
	local h=11.1
	mark("ash",C(0,h-.02,0)*A(math.pi/2,0,.32),8,5,"454228",.89)
	mark("crack",C(1,h-.03,0)*A(math.pi/2,0,.72),5,5,"282419",.87)
	cable(V(-5,h-.3,0),V(-.33,h-.3,0),"76664D",.39,1)
	cable(V(0,h-1.68,.37),V(5,h-.3,0),"76664D",.39,1)
	for _,x in {-4,-1,3,4.7} do
		local y=h-.3+(x>0 and (x-5)*.276 or 0)
		local z=x>0 and (5-x)*.074 or 0
		part("Hanger",C(x,(y+h)/2,z),.12,h-y,.16,M.Metal,"62523F",1)
		cable(V(x-.1,y,z),V(x+.1,y,z),"473B2E",.51,1)
	end
	mark("ash",C(0,.022,0)*A(-math.pi/2,0,.2),5,3.7,"413E2D",.78)
	spill(false)
	at("Overgrown awning",town.Refuge.Floor,5.6,0,12,90)
	ivy(0,11.66,.18,11.21,3.5)
	ivy(2.6,11.64,.14,4.1,2.7)
	at("Council gallery",town.TownHall.Middle.Floor,-8,0,8,0)
	breach(24.1,true)
	spill(false)
end

function Damage.remove()
	edit()
	local old=workspace.Town:FindFirstChild("InteriorDamage")
	if old then
		assert(old:GetAttribute(key),"Unmanaged InteriorDamage")
		old:Destroy()
	end
end

function Damage.install()
	edit()
	local root=Instance.new("Folder")
	root.Name="InteriorDamage"
	root:SetAttribute(key,true)
	local ok,err=pcall(build,root,workspace.Town)
	if not ok then root:Destroy() error(err) end
	Damage.remove()
	root.Parent=workspace.Town
	return #root:GetChildren()
end
return Damage
