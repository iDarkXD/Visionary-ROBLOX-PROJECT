-- Studio-only, visual wear. Leave all traffic and pedestrian collision surfaces intact.
local Paving={}
local C,A,V=CFrame.new,CFrame.Angles,Vector3.new
local M=Enum.Material
local name,original="PavementWear","NV_PreWearTint"
local function edit()
	local rs=game:GetService("RunService")
	assert(rs:IsStudio() and not rs:IsRunning(),"Studio Edit only")
	local old=workspace.Town:FindFirstChild(name)
	assert(not old or old:GetAttribute("NV_Paved"),"Unmanaged PavementWear")
end

local function build(t,root)
	local rng=Random.new(97204)
	local function between(a,b) return rng:NextNumber(a,b) end
	local maker=game.StarterPlayer.StarterPlayerScripts.Client.GroundCover:Clone()
	local cover=require(maker)
	maker:Destroy()
	local decals={}
	for _,p in t.Reclamation:GetDescendants() do
		if p:IsA("Decal") then decals[p.Name]=p.Texture end
	end
	local road=t.EastDistrict:FindFirstChild("East Avenue",true)
	local street=road.Carriageway
	local layer
	local function group(label)
		layer=Instance.new("Folder")
		layer.Name,layer.Parent=label,root
	end
	local function tier(p,n,opacity)
		p:SetAttribute("NV_Tier",n)
		if opacity then
			p:SetAttribute("NV_Opacity",opacity)
			p.Transparency=1-opacity
		end
		p:AddTag("NV_UrbanDetail")
	end
	local function part(label,cf,size,mat,color,n,class)
		local p=Instance.new(class or "Part")
		p.Name,p.CFrame,p.Size=label,cf,size
		p.Material,p.Color=mat,Color3.fromHex(color)
		p.Anchored,p.CanCollide,p.CanQuery,p.CanTouch,p.CastShadow=true,false,false,false,false
		if n then tier(p,n) end
		p.Parent=layer
		return p
	end
	local function printAt(kind,cf,w,d,color,alpha,n)
		local p=part("Imprint",cf,V(w,.01,d),M.SmoothPlastic,"FFFFFF")
		p.Transparency=1
		local decal=Instance.new("Decal")
		decal.Face=Enum.NormalId.Top
		decal.Texture=assert(decals[kind],kind)
		decal.Color3=Color3.fromHex(color)
		tier(decal,n,alpha)
		decal.Parent=p
	end
	local function top(p,x,z,yaw)
		return p.CFrame*C(x,p.Size.Y/2,z)*A(0,yaw or 0,0)
	end
	local function disc(label,cf,w,d,mat,color,n)
		local p=part(label,cf*A(0,0,math.pi/2),V(.022,w,d),mat,color,n)
		p.Shape=Enum.PartType.Cylinder
		return p
	end
	local function growth(cf,scale)
		local m=cover.make("Plains","Grass",2,rng:NextInteger(1,3))
		m:ScaleTo(scale)
		m:PivotTo(cf)
		for i,p in m:GetChildren() do tier(p,i<=3 and 2 or 3) end
		m.Parent=layer
	end
	local function split(cf,length,plant)
		local x,z=0,-length/2
		for i=1,6 do
			local u,v=x+between(-.33,.33),z+length/6
			local yaw=math.atan2(u-x,v-z)
			local s=math.sqrt((u-x)^2+(v-z)^2)
			local q=cf*C((x+u)/2,.013+i*.001,(v+z)/2)*A(0,yaw,0)
			part("Open joint",q,V(i==3 and .11 or .061,.022,s+.036),M.Slate,"302B25",i==1 and 3 or 2)
			if i==3 and plant then growth(cf*C(u,.014,v),between(.34,.62)) end
			if i==4 then
				local arm=cf*C(u,.016,v)*A(0,yaw+1,0)
				part("Hairline",arm*C(0,0,.4),V(.039,.02,.82),M.Slate,"453D33",3)
			end
			x,z=u,v
		end
		printAt("crack",cf*C(0,.024,0),length*.91,length*1.14,"2F2921",.79,1)
	end
	local function pothole(cf,s,wet)
		printAt("ash",cf*C(0,.015,0),6*s,5*s,"302B24",.84,1)
		printAt("split",cf*C(.3,.022,.1)*A(0,.48,0),5.7*s,5.4*s,"241E19",.84,2)
		-- Overlapping lobes and chipped edges break the silhouette of the depression.
		for i,v in {{0,0,3.24,2.28},{.97,.26,1.96,1.5},{-.93,-.45,1.68,1.27},{-.54,.66,1.43,.84}} do
			local q=cf*C(v[1]*s,.016+i*.002,v[2]*s)*A(0,between(-.59,.56),0)
			local w,d=v[3]*s*between(.87,1.12),v[4]*s
			disc("Ravelled rim",q,w,d,M.Ground,"433C32",1)
			disc("Exposed base",q*C(.054,.011,.043),w*.86,d*.9,M.Ground,"272420",1)
		end
		if wet then
			for i,v in {{0,0,1.85,.87},{.74,.17,1.18,.71},{-.55,-.22,1.09,.56}} do
				local p=disc("Rainwater",cf*C(v[1]*s,.039+i*.003,v[2]*s)*A(0,.41-.3*i,0),v[3]*s,v[4]*s,M.SmoothPlastic,"242523",2)
				p.Reflectance=.024
				tier(p,2,.74)
			end
		end
		for i=1,14 do
			local angle=i*2.4
			local r=between(.89,1.35)*s
			local q=cf*C(math.cos(angle)*r*1.55,.041,math.sin(angle)*r)*A(0,angle+.6,0)
			local size=between(.12,.42)*s
			part("Spalled asphalt",q,V(size,.07+size*.12,size*.74),M.Slate,
				i%3==0 and "57524B" or "393832",i<6 and 2 or 3,"WedgePart")
		end
	end
	local function patch(cf,w,d)
		part("Bitumen seal",cf*C(0,.012,0),V(w+.2,.024,d+.22),M.Asphalt,"353433",1)
		local mat=part("Resurfaced",cf*C(0,.024,0),V(w,.028,d),M.Asphalt,"64625C",1)
		if game.MaterialService:FindFirstChild("Town_Asphalt") then
			mat.MaterialVariant="Town_Asphalt"
			mat:SetAttribute("NV_Surface","Town_Asphalt")
			mat:AddTag("NV_TownSurface")
		end
		printAt("ash",cf*C(.2,.041,0),w*.84,d*.9,"1D1915",.48,2)
		for i=1,5 do
			local side=i%2==0 and 1 or -1
			part("Seal bleed",cf*C(side*w*.5,.022,(i-3)*d*.165)*A(0,between(-.1,.1),0),
				V(between(.14,.42),.028,d*.21),M.Asphalt,"373533",3)
		end
	end

	group("Wheel tracks")
	for _,q in {{5.8,4,.94},{-5.5,-37,1.15},{-3.7,34,.72},{6.3,-22,.67},{-6,15,.78},{4.7,57,.61}} do
		pothole(top(street,q[1],q[2],between(-1,1)),q[3],q[3]>.8)
	end
	patch(top(street,-5,-1,.04),4.3,6.33)
	patch(top(street,5,-54,-.06),5.58,3.13)
	for _,p in road:GetChildren() do
		if p.Name=="Approach" then
			local side=math.sign(street.CFrame:PointToObjectSpace(p.Position).Z)
			pothole(top(p,side*5,-side*6,.54),.83,false)
			patch(top(p,-side*5,side*3,.06),4.5,6.37)
			split(top(p,side*7,side*9,.36),4.37,false)
		end
	end
	group("Parking lot")
	local lot=road.Parking
	for _,z in {-17,1,14} do pothole(top(lot,between(3,9),z,.2),between(.87,1.26),z==1) end
	patch(top(lot,12,-8,-.14),5.62,4.26)
	for _,z in {-20,-11,-1,9,19} do split(top(lot,-12,z,1.45),5.9,true) end

	group("Drainage")
	local paving={}
	for _,p in road:GetChildren() do
		if p.Name=="StormDrain" then
			local v=street.CFrame:PointToObjectSpace(p.Position)
			local side=math.sign(v.X)
			local offset=v.Z>40 and -3.72 or 3.72
			split(top(street,side*9.68,v.Z+offset,-side*.27),3.16,true)
			local cf=top(street,side*8.89,v.Z,.07)
			disc("Silting",cf*C(0,.015,0),.69,3.52,M.Ground,"544C39",2)
			for i=1,6 do
				part("Grit",cf*C(between(-.28,.28),.05,between(-1.48,1.48))*A(0,i,0),
					V(.13,.094,.22),M.Pebble,"756957",3,"WedgePart")
			end
		elseif p.Name=="Pavement" then table.insert(paving,p) end
	end
	table.sort(paving,function(a,b)
		local x,y=street.CFrame:PointToObjectSpace(a.Position),street.CFrame:PointToObjectSpace(b.Position)
		if math.abs(x.X-y.X)<.1 then return x.Z<y.Z end
		return x.X<y.X
	end)
	group("Sidewalks")
	for i,p in paving do
		local v=street.CFrame:PointToObjectSpace(p.Position)
		if i%2==0 and math.abs(v.Z-49)>4 and math.abs(v.Z-3)>3 and math.abs(v.Z-57)>3 then
			split(top(p,-math.sign(v.X)*1.27,0,between(-.53,.53)),3.15,i%4==0)
		end
	end

	group("Plaza")
	local params=RaycastParams.new()
	params.FilterType=Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances={t}
	params.RespectCanCollide=true
	local center=t.Square.Floor.Position
	local surface=center.Y+t.Square.Floor.Size.X/2
	for _,p in t.Square:GetChildren() do
		if p.Name=="Flagstones" then surface=math.max(surface,p.Position.Y+p.Size.X/2) end
	end
	for j=1,48 do
		local a=j*2.4
		local radius=between(61,196)
		local pos=V(center.X+radius*math.cos(a),surface,center.Z+radius*math.sin(a))
		local cf=C(pos)*A(0,a+.62,0)
		local clear=true
		for _,z in {-3,0,3} do
			local hit=workspace:Raycast((cf*C(0,6,z)).Position,-V(0,7,0),params)
			if not hit or hit.Instance~=t.Square.Floor then clear=false break end
		end
		if clear then
			if j%3==0 then split(cf,between(3.4,5.7),true)
			else printAt("split",cf*C(0,.016,0),5,7,"463F33",.67,2) end
		end
	end
end

local function asphalt()
	local parts={}
	for _,p in workspace.Town.EastDistrict:FindFirstChild("East Avenue",true):GetChildren() do
		if p.Name=="Carriageway" or p.Name=="Parking" or p.Name=="Approach" then table.insert(parts,p) end
	end
	return parts
end
function Paving.remove()
	edit()
	local old=workspace.Town:FindFirstChild(name)
	if old then old:Destroy() end
	for _,p in asphalt() do
		local color=p:GetAttribute(original)
		if color then p.Color=color p:SetAttribute(original,nil) end
	end
end
function Paving.install()
	edit()
	local root=Instance.new("Folder")
	root.Name=name
	root:SetAttribute("NV_Paved",true)
	local ok,err=pcall(build,workspace.Town,root)
	if not ok then root:Destroy() error(err) end
	Paving.remove()
	for _,p in asphalt() do
		p:SetAttribute(original,p.Color)
		p.Color=Color3.fromHex(p.Name=="Parking" and "999991" or "85847F")
	end
	root.Parent=workspace.Town
	return #root:GetDescendants()
end
return Paving
