-- Studio-only finishing pass. All geometry is relative to existing architectural parts.
local Architecture = {}
local NAME = "TownArchitectureWear"
local V, C, A = Vector3.new, CFrame.new, CFrame.Angles
local metal, rust, timber = Enum.Material.Metal, Enum.Material.CorrodedMetal, Enum.Material.Wood

local function checkEdit()
	local run = game:GetService("RunService")
	assert(run:IsStudio() and not run:IsRunning(), "Use Studio Edit mode")
end

local function detail(item, tier, opacity)
	item:SetAttribute("NV_Tier", tier)
	item:SetAttribute("NV_Opacity", opacity)
	item:AddTag("NV_UrbanDetail")
end

local function piece(folder, name, cf, size, material, color, tier)
	local p = Instance.new("Part")
	p.Name, p.CFrame, p.Size = name, cf, size
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Material, p.Color = material, Color3.fromHex(color)
	if tier then detail(p, tier, 1) end
	p.Parent = folder
	return p
end

local function mark(folder, name, texture, cf, w, h, color, opacity, tier)
	local plane = piece(folder,name,cf,V(w,h,.02),Enum.Material.SmoothPlastic,"FFFFFF")
	plane.Transparency = 1
	local d = Instance.new("Decal")
	d.Face, d.Texture = Enum.NormalId.Back, texture
	d.Color3, d.Transparency = Color3.fromHex(color), 1-opacity
	detail(d,tier,opacity)
	d.Parent = plane
end

local function fastener(folder, cf)
	local p = piece(folder,"Rivet",cf*A(0,math.pi/2,0),V(.04,.102,.102),metal,"A3967F",3)
	p.Shape = Enum.PartType.Cylinder
end

local function door(folder, p, texture)
	local handle = p.Parent:FindFirstChild("Handle")
	if not handle or not handle:IsA("BasePart") then return end
	local q = p.CFrame:PointToObjectSpace(handle.Position)
	if math.abs(q.X) > p.Size.X/2 or math.abs(q.Z) > .55 then return end
	local hand = math.sign(q.X)
	if hand == 0 then return end
	local w,h = p.Size.X,p.Size.Y
	-- The existing handle usually passes through both faces of the door.
	for _,side in {1,-1} do
		if math.abs(q.Z)>.15 and side*q.Z<0 then continue end
		local face = p.CFrame*C(0,0,side*p.Size.Z/2)*A(0,side==1 and 0 or math.pi,0)
		local lock = face*C(q.X*side,q.Y,.055)
		piece(folder,"Escutcheon",lock,V(.54,1.38,.12),metal,"5D5648",2)
		piece(folder,"Key slot",lock*C(0,-.50,.07),V(.065,.185,.035),metal,"1F1B19",3)
		for _,y in {-.56,.56} do fastener(folder,lock*C(.19,y,.073)) end
		mark(folder,"Hand wear",texture.ash,face*C(q.X*side*.85,q.Y,.023),1.6,2.35,"3F301B",.48,2)
	end
	local face = p.CFrame*C(0,0,p.Size.Z/2)
	local length = math.min(w*.42,2.4)
	for _,y in {-.325*h,.325*h} do
		local strap = face*C(-hand*(w/2-length/2-.035),y,.086)
		piece(folder,"Strap hinge",strap,V(length,.28,.18),metal,"463F36",2)
		local pin=piece(folder,"Hinge barrel",strap*C(-hand*(length/2-.04),0,.04)*A(0,0,math.pi/2),
			V(.62,.19,.19),rust,"73604B",2)
		pin.Shape=Enum.PartType.Cylinder
		for _,x in {-.31,.30} do fastener(folder,strap*C(x*length,0,.1)) end
	end
end

local function exterior(p)
	local delta = p.Position-p.Parent:GetPivot().Position
	local sign = p.CFrame.ZVector:Dot(delta)>=0 and 1 or -1
	return p.CFrame*A(0,sign==1 and 0 or math.pi,0)
end

local function window(folder,p,texture,rng)
	local w,h=p.Size.X,p.Size.Y
	local face=exterior(p)*C(0,0,p.Size.Z/2+.025)
	local side=rng:NextInteger(0,1)==0 and 1 or -1
	if p.Transparency<.98 then
		mark(folder,"Dust at sill",texture.ash,face*C(0,-h*.32,0),w*.94,h*.345,"776C4E",.4,2)
		if p.Parent.Name~="Clinic" and rng:NextNumber()<.46 then
			mark(folder,"Hairline fracture",texture.crack,face*C(side*w*.31,h*.22,.008),
				w*.30,h*.47,"C4C5B9",.58,3)
		end
		return
	end
	-- Board only a few upper-floor empty frames. Leave the ground-floor paths clear.
	if p.Position.Y<40 or w<5 or rng:NextNumber()>.40 then return end
	for j=1,rng:NextInteger(1,2) do
		local angle = side*(j==1 and .19 or -.12)
		local board=face*C(0,j==1 and -h*.23 or h*.10,.56)*A(0,0,angle)
		local length=(w+.94)/math.cos(angle)
		piece(folder,"Salvaged shutter",board,V(length,.66,.135),timber,j==1 and "795840" or "665342",1)
		for _,x in {-1,1} do fastener(folder,board*C(x*(length/2-.28),0,.08)) end
	end
end

local function chimney(folder,p,texture)
	local w,h=p.Size.X,p.Size.Y
	for i=0,3 do
		local side=p.CFrame*A(0,i*math.pi/2,0)*C(0,h/2-1.63,w/2+.018)
		mark(folder,"Soot wash",texture.ash,side,w*.97,3.2,"241F1B",.79,2)
	end
	-- Two stacks lost their capstones. Re-seat the existing metal hoods on broken courses.
	if not p.Parent:FindFirstChild("ChimneyTop") then
		for i=0,3 do
			local course=p.CFrame*C(0,h/2+.11,0)*A(0,i*math.pi/2,0)*C(0,0,w/2-.17)
			piece(folder,"Broken coping",course,V(w-(i==1 and 1.15 or .38),.24,.37),
				Enum.Material.Brick,"76503D",1)
		end
	end
	for _,offset in {1.32,2.87} do
		local band=p.CFrame*C(0,h/2-offset,0)
		piece(folder,"Stack binding",band,V(w+.09,.14,p.Size.Z+.09),rust,"66503E",2)
	end
end

local function roof(folder,p,texture,rng,stacks)
	local size=p.Size
	local pitch=math.sign(p.CFrame.XVector.Y)
	-- Bridge the original isolated shingles over the exposed rafters.
	if p.Parent.Name=="House" and size.Z<17 and p.Parent:FindFirstChild("Ridge") then
		local side=math.sign(p.CFrame:PointToObjectSpace(p.Parent.Ridge.Position).Z)
		for i=-1,1 do
			local cf=p.CFrame*C(-1.15,-.16,side*(14.45+i*1.18))
			piece(folder,"Backing plank",cf,V(i==1 and 5.4 or 6.85,.42,1.14),timber,"594333",1)
		end
		piece(folder,"Remnant underlay",p.CFrame*C(-1.15,.18,side*14.45),V(4.85,.28,3.42),
			Enum.Material.RoofShingles,p.Color:ToHex(),1)
		return
	end
	if pitch==0 or size.Z<17 or size.Y>1 then return end
	local surface=p.CFrame*C(0,size.Y/2,0)
	local x,z=-pitch*size.X*.24,size.Z*rng:NextNumber(-.27,.27)
	for _,s in stacks do
		local q=surface:PointToObjectSpace(s.Position)
		if math.abs(q.X-x)<5 and math.abs(q.Z-z)<6 then z=q.Z>0 and -size.Z*.24 or size.Z*.24 end
	end
	local base=surface*C(x,0,z)*A(0,rng:NextNumber(-.05,.05),0)
	-- A short sheet tucked beneath a higher course. The folds run down the pitch.
	local w,h=rng:NextNumber(3.5,5.5),rng:NextNumber(3.2,4.6)
	local shade=rng:NextNumber()>.5 and "625B50" or "4F5956"
	piece(folder,"Salvaged flashing",base*C(0,.045,0),V(w,.095,h),rust,shade,1)
	for i=-2,2 do
		piece(folder,"Raised seam",base*C(0,.117,i*h*.213),V(w,.058,.073),metal,"79756A",3)
	end
	piece(folder,"Roof batten",base*C(pitch*w*.39,.19,0),V(.29,.16,h+.56),timber,"70503A",2)
	mark(folder,"Runoff",texture.ash,surface*C(x-pitch*w*.58,.022,z)*A(-math.pi/2,0,0),3.5,h,"31372B",.55,2)
end

local function build(root)
	local town=workspace.Town
	local texture={}
	for _,d in town.Reclamation:GetDescendants() do
		if d:IsA("Decal") then texture[d.Name]=d.Texture end
	end
	assert(texture.crack and texture.ash,"Town weathering textures missing")
	local folders={}
	for _,key in {"Door","Pane","Chimney","Roof"} do
		local f=Instance.new("Folder")
		f.Name,f.Parent=key,root
		folders[key]=f
	end
	local stacks,parts={},{}
	for _,p in town:GetDescendants() do
		if not folders[p.Name] or not p:IsA("Part") or not p.Anchored or not p.Parent:IsA("Model") then continue end
		if p.Name=="Chimney" and p.Material==Enum.Material.Brick then table.insert(stacks,p) end
		table.insert(parts,p)
	end
	for _,p in parts do
		local f=folders[p.Name]
		local rng=Random.new(math.round(p.Position.X*431+p.Position.Z*101+p.Position.Y*23))
		if p.Name=="Door" and p.Material==Enum.Material.WoodPlanks and p.Size.X>3.8 and p.Size.Y>=7 then
			door(f,p,texture)
		elseif p.Name=="Pane" and p.Size.Z<.4 and p.Size.Y>=3 and p.Parent.Name~="Greenhouse" then
			window(f,p,texture,rng)
		elseif p.Name=="Chimney" and p.Material==Enum.Material.Brick then
			chimney(f,p,texture)
		elseif p.Name=="Roof" and p.Material==Enum.Material.RoofShingles and p.Size.X>=15 and p.Transparency==0 then
			roof(f,p,texture,rng,stacks)
		end
	end
end

function Architecture.remove()
	checkEdit()
	local old=workspace.Town:FindFirstChild(NAME)
	if old then
		assert(old:GetAttribute("NV_GeneratedArchitecture"),"Unmanaged folder")
		old:Destroy()
	end
end

function Architecture.install()
	checkEdit()
	local root=Instance.new("Folder")
	root.Name=NAME
	root:SetAttribute("NV_GeneratedArchitecture",true)
	local ok,err=pcall(build,root)
	if not ok then root:Destroy() error(err) end
	Architecture.remove()
	root.Parent=workspace.Town
	return root
end
return Architecture
