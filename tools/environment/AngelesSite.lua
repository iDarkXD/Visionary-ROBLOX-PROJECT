-- Local X runs north. Preserve the river and the centre; blend at the outskirts.
local site={}
local terrain=workspace.Terrain
local V=Vector3.new
local function cell(v)
	return Vector3int16.new(v.X,v.Y,v.Z)
end
local function move(obj,archive)
	local saved=Instance.new("ObjectValue")
	saved.Name="ParentRef"
	saved.Value=obj.Parent
	saved.Parent=archive
	obj.Parent=saved
end
function site.grade(archive,origin,x0,x1,z0,z1,keepCore,profile,low,high)
	local lo=origin:PointToWorldSpace(V(x0-68,low or -15,z0-67))
	local hi=origin:PointToWorldSpace(V(x1+67,high or (keepCore and 82 or 46),z1+67))
	local region=Region3.new(lo:Min(hi),lo:Max(hi)):ExpandToGrid(4)
	local first=(region.CFrame.Position-region.Size/2)/4
	local last=first+region.Size/4-Vector3.one
	local snapshot=terrain:CopyRegion(Region3int16.new(cell(first),cell(last)))
	snapshot.Name="Ground"
	snapshot:SetAttribute("Start",first)
	snapshot.Parent=archive
	-- Work in narrow strips to keep the voxel tables small.
	for ix=first.X,last.X,16 do
		local block=Region3.new(V(ix,first.Y,first.Z)*4,V(math.min(ix+16,last.X+1),last.Y+1,last.Z+1)*4)
		local materials,fill=terrain:ReadVoxels(block,4)
		for x=1,fill.Size.X do for z=1,fill.Size.Z do
			local point=origin:PointToObjectSpace(V((ix+x-0.5)*4,0,(first.Z+z-0.5)*4))
			local distance=math.max(x0-point.X,point.X-x1,z0-point.Z,point.Z-z1)
			local level=0
			if profile then distance,level=profile(point.X,point.Z) end
			if (keepCore and math.abs(point.X)<543 and math.abs(point.Z)<374) or distance>65 then continue end
			local blend=math.clamp((distance-15)/50,0,1)
			blend=blend*blend*(3-2*blend)
			-- Smooth terrain interpolates the edge between voxel centres.
			local top=origin.Y-3.3+level
			for y=1,fill.Size.Y do
				local mat=materials[x][y][z]
				if mat==Enum.Material.Water then continue end
				local target=math.clamp((top-(first.Y+y-1)*4)/4,0,1)
				local value=target*(1-blend)+fill[x][y][z]*blend
				fill[x][y][z]=value
				if value==0 then materials[x][y][z]=Enum.Material.Air
				elseif mat==Enum.Material.Air or (blend==0 and target<1) then materials[x][y][z]=Enum.Material.Ground end
			end
		end end
		terrain:WriteVoxels(block,4,materials,fill)
	end
	for _,group in workspace.Map.Wilds:GetChildren() do
		for _,m in group:GetChildren() do
			if m:IsA("PVInstance") then
				local v=origin:PointToObjectSpace(m:GetPivot().Position)
				if v.X>x0-22 and v.X<x1+22 and v.Z>z0-22 and v.Z<z1+22
					and (not profile or profile(v.X,v.Z)<22) then move(m,archive) end
			end
		end
	end
end
function site.prepare(root,archive,origin)
	site.grade(archive,origin,-732,915,-760,760,true)
	for _,m in root:GetChildren() do
		if m.Name=="Wall" or m.Name=="Foot" or m.Name=="Sign" then move(m,archive) end
	end
end
function site.restore(archive)
	local snap=archive:FindFirstChild("Ground")
	if snap then terrain:PasteRegion(snap,cell(snap:GetAttribute("Start")),true) end
	for _,ref in archive:GetChildren() do
		if ref:IsA("ObjectValue") then
			assert(ref.Value,"Missing original parent")
			for _,m in ref:GetChildren() do m.Parent=ref.Value end
		end
	end
end
return site
