-- Studio authoring tool. All dimensions are in studs. No runtime generation.
local Wear = {}
local NAME = "TownUrbanWear"
local function checkEdit()
	local run = game:GetService("RunService")
	assert(run:IsStudio() and not run:IsRunning(), "Use Studio Edit mode")
end

local function build(town, root)
	local rng = Random.new(173842)
	local function range(a,b) return rng:NextNumber(a,b) end
	local function group(name)
		local f = Instance.new("Folder")
		f.Name, f.Parent = name, root
		return f
	end
	local road, plaza, walls = group("EastAvenue"), group("Square"), group("Facades")
	local sources, greenery = {}, {}
	for _, p in town.Reclamation:GetDescendants() do
		if p:IsA("Decal") then sources[p.Name] = p.Texture end
		if p:IsA("MeshPart") and (p.Name=="Climber" or p.Name=="Ivy") then
			greenery[p.Name] = p
		end
	end
	local function add(p, parent, name, size, cf, tier)
		p.Name, p.Size, p.CFrame = name, size, cf
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true,false,false,false,false
		p.Parent = parent
		if tier then
			p:SetAttribute("NV_Tier",tier)
			p:AddTag("NV_UrbanDetail")
		end
		return p
	end
	local function stain(parent, kind, cf, width, height, tint, opacity, tier)
		local p = add(Instance.new("Part"),parent,kind,Vector3.new(width,height,.02),cf)
		p.Transparency = 1
		local d = Instance.new("Decal")
		d.Name = kind
		d.Texture = assert(sources[kind],kind)
		d.Color3, d.Transparency = Color3.fromHex(tint), 1-opacity
		d.Face = Enum.NormalId.Back
		d:SetAttribute("NV_Opacity",opacity)
		d:SetAttribute("NV_Tier",tier)
		d:AddTag("NV_UrbanDetail")
		d.Parent = p
	end
	local function ground(parent, kind, cf, w,h,angle,tint,alpha,tier)
		stain(parent,kind,cf*CFrame.Angles(-math.pi/2,0,angle),w,h,tint,alpha,tier)
	end
	local avenue = town.EastDistrict:FindFirstChild("East Avenue",true)
	local street = avenue.Carriageway
	local function top(p,x,z,lift)
		return p.CFrame*CFrame.new(x,p.Size.Y/2+(lift or .012),z)
	end
	-- Drainage collects grit at the edges. Keep the crossing and road markings readable.
	for _,p in avenue:GetChildren() do
		if p.Name=="StormDrain" then
			local q = street.CFrame:PointToObjectSpace(p.Position)
			local inward = -math.sign(q.X)
			ground(road,"ash",top(street,q.X+inward*1.3,q.Z),4.25,8.4,0,"353B2D",.62,2)
			ground(road,"crack",top(street,q.X+inward*2.2,q.Z+2,.02),3.7,4.1,.18,"342F27",.57,3)
		elseif p.Name=="Approach" or p.Name=="Parking" then
			for i=1,4 do
				local x,z = range(-.3,.3)*p.Size.X,(i-2.5)*p.Size.Z*.19
				ground(road,i==3 and "split" or "crack",top(p,x,z),range(4,7),range(3,7),range(-2,2),"24211D",.65,2)
			end
		end
	end
	for i=1,13 do
		local x,z = (i%2==0 and 1 or -1)*range(3,6), (i-7)*9.4
		local cf = top(street,x,z)
		ground(road,"ash",cf,range(4,8),range(6,11),.1,"302B23",.34,3)
		ground(road,i%3==0 and "split" or "crack",cf*CFrame.new(0,.006,0),range(4,8),range(4,8),range(-1.8,1.8),"27221E",.78,2)
	end
	for _,q in {{4.7,28,5.3,7.6},{-5,-16,6.1,4.7},{4,-42,4.4,6.3}} do
		local x,z,w,h=table.unpack(q)
		local cf=top(street,x,z,.014)*CFrame.Angles(0,range(-.09,.09),0)
		local p=add(Instance.new("Part"),road,"Cold patch",Vector3.new(w,.027,h),cf,2)
		p.Material,p.Color=Enum.Material.Asphalt,Color3.fromHex("514E48")
		ground(road,"split",cf*CFrame.new(w*.26,.018,0),w*.64,h*.89,.21,"1C1915",.63,3)
	end

	-- Town plaza is circular. Stay within the raised flagstones and off the centrepiece.
	local center=town.Square.Floor.Position
	local y=center.Y+town.Square.Floor.Size.X/2
	for _,p in town.Square:GetChildren() do
		if p.Name=="Flagstones" then y=math.max(y,p.Position.Y+p.Size.X/2) end
	end
	local params=RaycastParams.new()
	params.FilterType=Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances={town}
	local rings={}
	for _,p in town.PlazaPaving:GetChildren() do
		local key=p.Name
		if key~="StandingWater" and key~="Repair" and key~="AccessRing" and key~="Fissure" then continue end
		local pos=Vector3.new(p.Position.X,y+.015,p.Position.Z)
		if key=="AccessRing" then
			if rings[pos] then continue end
			rings[pos]=true
		end
		local cf=CFrame.new(pos)
		local wet=key=="StandingWater"
		ground(plaza,"ash",cf,wet and 10 or 8,wet and 6 or 5,.4,wet and "424831" or "493B2F",.60,1)
		if key=="Fissure" then
			ground(plaza,"split",cf*CFrame.new(1,.006,-1),6,5,.3,"433A30",.55,2)
		end
	end
	for ring,radius in {56,94,128,163,199} do
		local steps=math.ceil(radius*.145)
		for i=1,steps do
			local a=(i+range(-.33,.33))*math.pi*2/steps+ring
			local pos=Vector3.new(center.X,y,center.Z)+Vector3.new(math.cos(a),0,math.sin(a))*(radius+range(-9,9))
			local hit=workspace:Raycast(pos+Vector3.yAxis*5,-Vector3.yAxis*6,params)
			if not hit or hit.Instance~=town.Square.Floor then continue end
			local cf=CFrame.new(pos+Vector3.yAxis*.009)
			local tint=i%4==0 and "555536" or "574633"
			ground(plaza,"ash",cf,range(12,22),range(7,14),a,tint,range(.32,.50),3)
			if i%3~=0 then
				ground(plaza,i%5==0 and "split" or "crack",cf*CFrame.new(0,.009,0),range(4,9),range(4,9),a,"413B30",range(.47,.75),2)
			end
		end
	end

	-- Fit each layer to the solid wall section, never across an opening.
	local panels={}
	for _,p in town:GetDescendants() do
		if p.Name=="Walls" and p:IsA("Part") and p.Transparency==0 and p.Size.X>=4 and p.Size.Y>=3
			and p.Size.Z<3 and p.Position.Y-p.Size.Y/2<30 and p.Parent:IsA("Model") then
			table.insert(panels,p)
		end
	end
	table.sort(panels,function(a,b)
		local u,v=a.Position,b.Position
		if u.X~=v.X then return u.X<v.X end
		if u.Z~=v.Z then return u.Z<v.Z end
		return u.Y<v.Y
	end)
	local vines={}
	for _,p in town.Reclamation:GetChildren() do
		if greenery[p.Name] then table.insert(vines,p.Position) end
	end
	for i,p in panels do
		local size=p.Size
		local outward=p.Position-p.Parent:GetPivot().Position
		local dir=outward:Dot(p.CFrame.ZVector)>=0 and 1 or -1
		local face=p.CFrame*CFrame.new(0,-size.Y/2,dir*size.Z/2)*CFrame.Angles(0,dir==1 and 0 or math.pi,0)
		local w=math.min(size.X*.93,13)
		local x=(size.X-w)*range(-.43,.43)
		local h=math.min(size.Y*.75,range(2.7,4.8))
		stain(walls,"ash",face*CFrame.new(x,h*.52,.016),w,h,"4E4930",range(.37,.63),2)
		if size.Y>=6 and i%3==0 then
			stain(walls,"crack",face*CFrame.new(x,size.Y*.65,.02),w*.62,size.Y*.64,"473B31",.53,3)
		end
		if size.Y<6 or size.X<5 or i%2==0 then continue end
		local offset=math.min(2.6,(size.X-4)*.46)*(i%3==0 and -1 or 1)
		local base=face*CFrame.new(offset,0,0)
		local crowded=false
		for _,q in vines do if (q-base.Position).Magnitude<10 then crowded=true break end end
		if crowded then continue end
		local length=math.min(size.Y*.89,range(4.6,8.5))
		local source=greenery[i%3==1 and "Climber" or "Ivy"]
		local vine=source:Clone()
		for _,child in vine:GetChildren() do if not child:IsA("SurfaceAppearance") then child:Destroy() end end
		local thickness=source.Size.Z*.69
		add(vine,walls,"Climbing ivy",Vector3.new(math.min(size.X*.71,range(3.1,4.7)),length,thickness),
			base*CFrame.new(0,length*.5+.1,thickness*.34),3)
		table.insert(vines,base.Position)
	end
end

function Wear.remove()
	checkEdit()
	local old=workspace.Town:FindFirstChild(NAME)
	if old then
		assert(old:GetAttribute("NV_GeneratedWear"),"Unmanaged folder")
		old:Destroy()
	end
end

function Wear.install()
	checkEdit()
	local root=Instance.new("Folder")
	root.Name=NAME
	root:SetAttribute("NV_GeneratedWear",true)
	local ok,err=pcall(build,workspace.Town,root)
	if not ok then root:Destroy() error(err) end
	Wear.remove()
	root.Parent=workspace.Town
	return root
end
return Wear
