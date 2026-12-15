-- Studio authoring pass. Preserve planted models and gameplay colliders.
local Botany={}
local storage=game:GetService("ServerStorage")
local wood=require(script.Parent.MaterialLibrary)
local source=storage.TownCanopies
local C,A,V=CFrame.new,CFrame.Angles,Vector3.new
local key="NV_BotanyHidden"
local marker="NV_Botany"
local species={Oak=true,Pine=true,Acacia=true,DeadTree=true,Palm=true}
local function check()
	local run=game:GetService("RunService")
	assert(run:IsStudio() and not run:IsRunning(),"Studio Edit only")
end

local function detail(p,n)
	p:SetAttribute("NV_Tier",n)
	p:AddTag("NV_UrbanDetail")
end

local function add(parent,p,label,cf,size,color)
	p.Name=label
	p.Anchored,p.CanCollide,p.CanQuery,p.CanTouch=true,false,false,false
	p.Size,p.CFrame,p.Color=size,cf,color
	p.Parent=parent
	return p
end

local function tint(id,color)
	local recipe=assert(wood[id],id)
	return color:Lerp(recipe.tint,recipe.mix)
end

local function scale(v,x,y)
	return V(v.X*x,v.Y*y,v.Z*x)
end

local function mesh(root,p,cf,x,y,id)
	local rel=p.Parent:GetPivot():ToObjectSpace(p.CFrame)
	local size=p.Size
	-- Oak is imported Z up, pine Y up.
	local dims=p.Parent.Name=="Oak" and V(size.X*x,size.Y*x,size.Z*y) or scale(size,x,y)
	local q=add(root,p:Clone(),p.Name,cf*C(scale(rel.Position,x,y))*rel.Rotation,dims,p.Color)
	if id then
		q.Material=Enum.Material.Wood
		local sa=q:FindFirstChildOfClass("SurfaceAppearance")
		if sa then sa.Color=tint(id,sa.Color) else q.Color=tint(id,Color3.fromRGB(234,220,198)) end
	end
	return q
end

local function oak(root,cf,kind)
	local tree=source.Oak
	local x,y=1,1
	if kind=="Acacia" then x,y=1.08,.68
	elseif kind=="DeadTree" then x,y=.60,.68 end
	local foot=cf*C(0,-3.42*y,0)
	local bark=root:GetAttribute("Wood")
	mesh(root,tree.Trunk,foot,x,y,bark)
	mesh(root,tree.Branches,foot,x,y,bark)
	if kind=="DeadTree" then return end
	local leaf=mesh(root,tree.Leaves,foot,x,y,nil)
	local sa=leaf:FindFirstChildOfClass("SurfaceAppearance")
	if kind=="Acacia" then
		leaf.Size*=V(1.09,1.04,.53)
		leaf.CFrame+=Vector3.yAxis*2.6
		if sa then sa.Color=Color3.fromRGB(255,223,137) end
	elseif sa then
		sa.Color=sa.Color:Lerp(wood.OakLeaf.tint,.12)
	end
end

local function pine(root,cf,frozen)
	local base=cf*C(0,-.62,0)
	for _,p in source.Pine:GetChildren() do
		local trunk=p.Size.X<5
		local q=mesh(root,p,base,.42,.35,trunk and root:GetAttribute("Wood") or nil)
		q.Name=trunk and "Trunk" or "Needles"
		if not trunk then
			q.Color=frozen and Color3.fromRGB(201,220,232) or tint("PineNeedle",Color3.fromRGB(190,206,177))
			q.CastShadow=p.MeshId:find("739619496")~=nil
			if frozen then
				local crown=add(root,Instance.new("Part"),"Frost",q.CFrame,q.Size,Color3.new(1,1,1))
				crown.Transparency=.1
				crown.CastShadow=q.CastShadow
				local file=Instance.new("SpecialMesh")
				file.MeshType=Enum.MeshType.FileMesh
				file.MeshId,file.TextureId=p.MeshId,p.TextureID
				file.Scale=q.Size/p.MeshSize
				file.VertexColor=V(3.7,3.11,3.56)
				file.Parent=crown
				q:Destroy()
			end
		end
	end
end

local function leaflet()
	local original=workspace.Town.EastDistrict:FindFirstChild("IvyLeaf",true)
	local p=assert(original,"Missing leaf mesh"):Clone()
	for _,tag in p:GetTags() do p:RemoveTag(tag) end
	for attr in p:GetAttributes() do p:SetAttribute(attr,nil) end
	p:ClearAllChildren()
	p.Material=Enum.Material.Grass
	return p
end

local function palm(root,cf,leaf)
	local top=cf*C(0,-.82,0)
	for i=1,3 do
		local length=6.12
		local w=1.58-.22*i
		top=top*A(0,0,-.057)
		local trunk=add(root,Instance.new("Part"),"Trunk",top*C(0,length*.5,0)*A(0,0,math.pi/2),V(length+.18,w,w),tint("PalmBark",Color3.fromHex("665343")))
		trunk.Shape=Enum.PartType.Cylinder
		trunk.Material=Enum.Material.Wood
		trunk.MaterialVariant="NV_Oak"
		top=top*C(0,length,0)
	end
	top=top*A(0,0,.171)
	for i=1,10 do
		local lower=i%2==0
		local angle=lower and .07 or .39
		local q=top*A(0,math.pi*i/5,0)*A(0,0,angle)
		local color=tint("PalmLeaf",Color3.fromHex(lower and "405A29" or "8CA556"))
		local p=add(root,leaf:Clone(),"Frond",q*C(2.14,0,0),V(5.85,.77,2.31),color)
		p.CastShadow=lower
		local tip=q*C(3.96,0,0)*A(.12,0,-.85)
		local blade=add(root,leaf:Clone(),"Tip",tip*C(1.49,0,0),V(4.96,.62,1.68),color)
		blade.CastShadow=false
	end
end

local function template(kind,bark,leaf)
	local root=Instance.new("Model")
	root.Name="NV_Canopy"
	root:SetAttribute(marker,true)
	root:SetAttribute("Wood",bark)
	root:SetAttribute("Species",kind)
	root.WorldPivot=C()
	if kind=="Palm" then palm(root,C(),leaf)
	elseif kind=="Pine" or kind=="FrozenPine" then pine(root,C(),kind=="FrozenPine")
	else oak(root,C(),kind) end
	return root
end

local shades={"E6D9B7","C78F41","A04D37","AA93A0","D3BE83"}
local function flower(v,leaf)
	local old=v.Petals
	local rng=Random.new(math.abs(math.floor(old.Position.X*123+old.Position.Z*541)))
	local style=rng:NextInteger(1,#shades)
	local color=Color3.fromHex(shades[style])
	local root=Instance.new("Model")
	root.Name="NV_Bloom"
	root:SetAttribute(marker,true)
	local cf=old.CFrame*A(0,rng:NextNumber(0,6.28),rng:NextNumber(-.24,.24))
	root.WorldPivot=cf
	local function petal(name,frame,size,tone,tier)
		local p=add(root,Instance.new("Part"),name,frame,size,tone)
		Instance.new("SpecialMesh",p).MeshType=Enum.MeshType.Sphere
		p.Material=Enum.Material.SmoothPlastic
		p.CastShadow=false
		if tier then detail(p,tier) end
	end
	local w=rng:NextNumber(.66,.96)
	local foot=v.Stem.Position-Vector3.yAxis*(v.Stem.Size.Y/2)
	local tip=cf.Position
	local stem=add(root,Instance.new("Part"),"Stalk",CFrame.lookAt((foot+tip)/2,tip,Vector3.xAxis)*A(0,math.pi/2,0),
		V((foot-tip).Magnitude+.08,.054,.054),v.Stem.Color)
	stem.Shape=Enum.PartType.Cylinder
	stem.CastShadow=false
	petal("Calyx",cf,V(w*.6,.16,w*.6),color)
	petal("Pollen",cf*C(0,.091,0),V(.21,.125,.21),Color3.fromHex(style==2 and "713E22" or "B98633"),2)
	local count=style==3 and 5 or 7
	for j=1,count do
		local tilt=style==3 and .55 or rng:NextNumber(.04,.37)
		local q=cf*A(0,j*math.pi*2/count,0)*A(0,0,tilt)*C(w*.33,0,0)
		petal("Petal",q,V(w*.58,.085,style==3 and .29 or .157),color,2)
	end
	for j=1,2 do
		local q=C(foot:Lerp(tip,j*.27))*v.Stem.CFrame.Rotation*A(0,rng:NextNumber(-.36,.36)+j*math.pi,.58)
		local p=add(root,leaf:Clone(),"Blade",q*C(.27,0,0),V(.64,.085,.195),Color3.fromHex(j==1 and "4B5A30" or "6A783C"))
		p.CastShadow=false
		detail(p,3)
	end
	return root
end

local function selectTree(v,hit)
	local kind=v.Name
	local mat=hit.Material
	local frozen=mat==Enum.Material.Snow or mat==Enum.Material.Ice or mat==Enum.Material.Glacier or v.Parent.Name=="Snow"
	if kind=="Pine" then
		if frozen or v.Leaves.Color.B>v.Leaves.Color.G*.85 then return "FrozenPine","FrozenBark" end
		return kind,"PineBark"
	end
	if kind=="DeadTree" then
		if frozen then return kind,"FrozenBark" end
		if mat==Enum.Material.Mud then return kind,"Driftwood" end
		if mat==Enum.Material.Sandstone then return kind,"SaltWood" end
		return kind,v.Leaves.Color.R<.28 and "Charred" or "DeadBark"
	end
	if kind=="Palm" then return kind,"PalmBark" end
	if kind=="Acacia" then return kind,"Cedar" end
	return kind,mat==Enum.Material.Mud and "Driftwood" or "OakBark"
end

local function hide(p)
	if not p then return end
	if p:GetAttribute(key)==nil then p:SetAttribute(key,p.Transparency) end
	p.Transparency=1
end

local function managed(v)
	return v:IsA("Model") and ((species[v.Name] and v:FindFirstChild("Leaves") and not v:FindFirstChild("Canopy"))
		or (v.Name=="Flower" and v:FindFirstChild("Stem") and v:FindFirstChild("Petals")))
end

local function visit(scope,callback)
	check()
	assert(scope==workspace.Map or scope==workspace.Town or scope:IsDescendantOf(workspace.Map) or scope:IsDescendantOf(workspace.Town))
	local n=0
	for _,v in scope:GetDescendants() do
		if not managed(v) then continue end
		local old=v:FindFirstChild("NV_Canopy") or v:FindFirstChild("NV_Bloom")
		assert(not old or old:GetAttribute(marker),"Unmanaged layer")
		callback(v,old)
		n+=1
		if n%180==0 then task.wait() end
	end
	return n
end

function Botany.remove(scope)
	return visit(scope,function(v,old)
		if old then old:Destroy() end
		for _,p in v:GetChildren() do
			local saved=p:GetAttribute(key)
			if saved~=nil then p.Transparency=saved p:SetAttribute(key,nil) end
		end
	end)
end

function Botany.install(scope)
	check()
	local cache={}
	local leaf=leaflet()
	local rp=RaycastParams.new()
	rp.FilterType=Enum.RaycastFilterType.Include
	rp.FilterDescendantsInstances={workspace.Terrain}
	rp.IgnoreWater=true
	local total=visit(scope,function(v,old)
		local replacement
		if v.Name=="Flower" then
			replacement=flower(v,leaf)
			hide(v.Petals)
			hide(v.Stem)
		else
			local pivot=v:GetPivot()
			local hit=assert(workspace:Raycast(pivot.Position+V(0,12,0),V(0,-42,0),rp),"Missing terrain at "..v:GetFullName())
			local kind,bark=selectTree(v,hit)
			local id=kind..bark
			if not cache[id] then cache[id]=template(kind,bark,leaf) end
			replacement=cache[id]:Clone()
			replacement:ScaleTo(v:GetScale())
			replacement:PivotTo(C(hit.Position)*pivot.Rotation)
			hide(v:FindFirstChild("Trunk"))
			hide(v.Leaves)
		end
		if old then old:Destroy() end
		replacement.Parent=v
	end)
	for _,m in cache do m:Destroy() end
	leaf:Destroy()
	return total
end
return Botany
