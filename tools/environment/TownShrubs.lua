-- Town outdoor shrub layer. Run in Studio Edit mode, never on the server.
local Shrubs={}
local V,C,A=Vector3.new,CFrame.new,CFrame.Angles
local key="NV_ShrubOriginal"
local name="TownShrubs"
local palettes={
	Meadow=V(2.27,2.34,3.08), Woods=V(1.95,2.14,2.52), Jungle=V(1.81,2.21,2.42),
	Garden=V(2.25,2.33,2.94), Planter=V(2.27,2.36,3.11), Library=V(2.25,2.31,2.9),
	Refuge=V(2.17,2.31,2.92), Main=V(2.09,2.26,2.71),
}
local function check()
	local run=game:GetService("RunService")
	assert(run:IsStudio() and not run:IsRunning(),"Studio Edit only")
	local old=workspace.Town:FindFirstChild(name)
	assert(not old or old:GetAttribute("NV_ShrubLayer"),"Unmanaged TownShrubs")
end

-- Some beds use non-queryable soil above a solid curb. Test their local bounds first.
local function ground(host,point)
	local y
	for _,p in host:GetChildren() do
		if (p.Name=="Grass" or p.Name=="Soil") and p:IsA("BasePart") then
			local q=p.CFrame:PointToObjectSpace(point)
			if math.abs(q.X)<=p.Size.X/2 and math.abs(q.Z)<=p.Size.Z/2 then
				y=math.max(y or -math.huge,p.Position.Y+p.Size.Y/2)
			end
		end
	end
	if y then return V(point.X,y,point.Z) end
	local params=RaycastParams.new()
	params.RespectCanCollide=true
	params.FilterType=Enum.RaycastFilterType.Include
	if host.Name=="Main" or host.Name=="Refuge" then
		params.FilterDescendantsInstances={host}
	else
		params.FilterDescendantsInstances={workspace.Terrain,workspace.Town.Square}
	end
	local hit=workspace:Raycast(point+V(0,1.5,0),V(0,-12,0),params)
	return hit and hit.Position
end

local function grow(root,src,old)
	local host=old.Parent.Parent
	local kind=host.Name
	local origin=ground(host,old.Position)
	assert(origin,"No ground below "..old:GetFullName())
	local seed=math.abs(math.round(old.Position.X*71+old.Position.Z*517))
	local rng=Random.new(seed)
	local model=Instance.new("Model")
	model.Name=kind.."_"..seed
	model.WorldPivot=C(origin)*A(0,rng:NextNumber(0,6.28),0)
	model.Parent=root
	local scale=math.clamp(old.Size.X/6.4,.46,1.54)
	local tint=palettes[kind]*V(.94,.93,.86)*rng:NextNumber(.93,1.04)
	local wild=kind=="Meadow" or kind=="Woods" or kind=="Jungle"
	local function crown(tier,x,z,width,height,depth,turn,tilt,shade,soft)
		local cf=model.WorldPivot*C(x*scale,0,z*scale)
		local foot=origin.Y
		if wild and tier>1 then
			local hit=ground(host,cf.Position+V(0,1.5,0))
			if hit then foot=hit.Y end
		end
		local p=Instance.new("Part")
		p.Name=({"Heart","Bough","Tips"})[tier]
		p.Anchored,p.CanCollide,p.CanQuery,p.CanTouch=true,false,false,false
		p.CastShadow=tier==1
		p.Size=V(width,height,depth)*scale
		p.CFrame=(cf+V(0,foot-origin.Y+height*scale*.31,0))*A(.27,turn,tilt)
		p.Color=Color3.new(1,1,1)
		p.Transparency=soft and .012 or 0
		if soft then p:SetAttribute("NV_Opacity",.988) end
		p:SetAttribute("NV_Tier",tier)
		p:AddTag("NV_UrbanDetail")
		local mesh=Instance.new("SpecialMesh")
		mesh.MeshType=Enum.MeshType.FileMesh
		mesh.MeshId,mesh.TextureId=src.MeshId,src.TextureID
		mesh.Scale=p.Size/src.MeshSize
		mesh.VertexColor=tint*shade
		mesh.Parent=p
		p.Parent=model
	end
	local h=rng:NextNumber(3.1,3.75)
	crown(1,0,0,5.55,h,4.34,0,.06,.91,false)
	for _,side in {-1,1} do
		crown(2,2.06*side,.29*side,3.89,rng:NextNumber(2.42,3.16),3.37,.21*side,-.26*side,1,false)
	end
	for j=1,6 do
		local theta=j*math.pi/3+rng:NextNumber(-.19,.19)
		crown(3,math.cos(theta)*2.52,math.sin(theta)*1.68,3.26,rng:NextNumber(2.24,2.95),2.95,-theta,.51,1.14,j%3==0)
	end
end

function Shrubs.remove()
	check()
	local t=workspace.Town
	local old=t:FindFirstChild(name)
	if old then old:Destroy() end
	for _,v in t:GetDescendants() do
		local original=v:GetAttribute(key)
		if original~=nil then
			v.Transparency=original
			v:SetAttribute(key,nil)
		end
	end
end

function Shrubs.install()
	check()
	local t=workspace.Town
	local src=t.Reclamation:FindFirstChild("Leaves")
	assert(src and src:IsA("MeshPart") and src.TextureID~="","Missing foliage source")
	local root=Instance.new("Folder")
	root.Name=name
	root:SetAttribute("NV_ShrubLayer",true)
	local originals={}
	local ok,err=pcall(function()
		for _,b in t:GetDescendants() do
			if b.Name~="Bush" or not palettes[b.Parent.Name] then continue end
			local p=b:FindFirstChild("Leaves")
			if p and p:IsA("UnionOperation") and not p.CanCollide and (p.Transparency==0 or p:GetAttribute(key)~=nil) then
				grow(root,src,p)
				table.insert(originals,p)
			end
		end
	end)
	if not ok then root:Destroy() error(err) end
	Shrubs.remove()
	for _,p in originals do
		p:SetAttribute(key,p.Transparency)
		p.Transparency=1
	end
	root.Parent=t
	return #originals
end
return Shrubs
