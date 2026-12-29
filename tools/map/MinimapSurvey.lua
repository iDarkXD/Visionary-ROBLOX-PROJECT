--!optimize 2
-- Read-only terrain survey. Run in Edit after changing the landscape or buildings.
-- require(map.MinimapSurvey).Install(workspace.Map)
local Encoding=game:GetService("EncodingService")
local Survey={}
local terrain=workspace.Terrain
local V=Vector3.new
local ids={Water=12,Ice=13,Glacier=13,Snow=4,Rock=14,Slate=14,Sandstone=15,
	Asphalt=16,Concrete=17,Pavement=17,CrackedLava=6}
local pavement={Carriageway=true,Approach=true,Parking=true,Street=true,Tarmac=true,Apron=true,Runway=true}
local function bake(map,folder,name,x0,z0,width,height,step)
	local lands=map.Lands
	local cf=lands:GetAttribute("Origin")
	local grid,rows,biomes=lands:GetAttribute("Step"),lands:GetAttribute("Rows"),lands.Value
	local q=RaycastParams.new()
	q.FilterType=Enum.RaycastFilterType.Include
	q.FilterDescendantsInstances={terrain,map.Places,map.Wilds,workspace.Town}
	local n=width*height
	local mask,alt=buffer.create(n),buffer.create(n*2)
	local toxic=map.Places.ToxicLake.ToxicWater
	local pool=cf:PointToObjectSpace(toxic.Position)
	local waterline=toxic.Position.Y+toxic.Size.Y/2
	local down=V(0,-1200,0)
	local town=cf:PointToObjectSpace(workspace.Town.Square.Fountain:GetPivot().Position)
	for y=0,height-1 do
		local z=z0+(y+.5)*step
		local row=math.floor(z/grid)
		for x=0,width-1 do
			local u=x0+(x+.5)*step
			local i=y*width+x
			local land=(biomes:byte(math.floor(u/grid)*rows+row+1) or 69)-64
			local hit=workspace:Raycast(cf*V(u,930,z),down,q)
			local id,h=0,0
			if hit then
				local p=hit.Instance
				h=math.round(hit.Position.Y)
				if p==terrain then
					id=ids[hit.Material.Name] or land
					-- ToxicWater is decorative and excluded from raycasts.
					if math.abs(u-pool.X)<toxic.Size.X*.5 and math.abs(z-pool.Z)<toxic.Size.Z*.5
						and hit.Position.Y<waterline then id=21
					elseif id==land and hit.Material==Enum.Material.Mud then id=11
					elseif id==land and hit.Material==Enum.Material.Ground then id=15 end
				elseif p.Name=="Leaves" or p.Name=="Trunk" or p:IsDescendantOf(map.Wilds) then
					id=20
				elseif pavement[p.Name] then id=16
				elseif p.Name=="Pavement" or p.Name=="Curb" then id=17
				elseif p.Name=="Rim" or p.Name=="Basin" or p.Name=="Water" then id=12
				elseif (u-town.X)^2+(z-town.Z)^2<220^2 and h<27 then id=17
				elseif h<=25 and p.Name=="Floor" then id=17
				elseif p.Name=="Plank" or p.Name=="Palisade" or p.Name=="Edge" then id=19
				else id=18 end
			end
			buffer.writeu8(mask,i,id)
			buffer.writei16(alt,i*2,h)
		end
		if y%12==0 then task.wait() end
	end
	-- Leaf meshes often have CanQuery off. Mark actual canopy positions.
	local trees={Oak=10,Pine=8,Acacia=10,Palm=7,DeadTree=5,Cactus=4}
	for _,group in {map.Wilds,workspace.Town} do
		for _,m in group:GetDescendants() do
			local r=trees[m.Name]
			if not r or not m:IsA("Model") then continue end
			local v=cf:PointToObjectSpace(m:GetPivot().Position)
			local col,row=math.floor((v.X-x0)/step),math.floor((v.Z-z0)/step)
			if col<0 or row<0 or col>=width or row>=height then continue end
			local radius=math.min(5,math.floor(r/step))
			for dx=-radius,radius do
				for dy=-radius,radius do
					local x,y=col+dx,row+dy
					if x>=0 and y>=0 and x<width and y<height and dx*dx+dy*dy<=radius*radius then
						buffer.writeu8(mask,y*width+x,20)
					end
				end
			end
		end
	end
	local out=buffer.create(n)
	for i=0,n-1 do
		local id=buffer.readu8(mask,i)
		local shade=5
		if i>=width and i%width~=0 and i<n-width and i%width<width-1 then
			local h=buffer.readi16(alt,i*2)
			local left,up=buffer.readu8(mask,i-1),buffer.readu8(mask,i-width)
			if id==18 or id==19 or id==20 then
				shade=(left~=id or up~=id) and 1 or 7
			elseif id==12 or id==21 then
				shade=(left~=id or up~=id) and 9 or 5
			elseif left==18 or up==18 or left==19 or up==19 then shade=1
			elseif id~=0 and id~=16 and id~=17 then
				local dx=buffer.readi16(alt,(i+1)*2)-buffer.readi16(alt,(i-1)*2)
				local dz=buffer.readi16(alt,(i+width)*2)-buffer.readi16(alt,(i-width)*2)
				shade=math.clamp(5+math.round((dx+dz)*2.7/step),1,10)
				if math.floor(h/32)~=math.floor(buffer.readi16(alt,(i-width)*2)/32) then shade=math.max(0,shade-2) end
			end
		end
		buffer.writeu8(out,i,id*11+shade)
		if i%90000==0 then task.wait() end
	end
	local data=buffer.tostring(Encoding:Base64Encode(Encoding:CompressBuffer(out,Enum.CompressionAlgorithm.Zstd)))
	local layer=Instance.new("Folder")
	layer.Name=name
	for k,v in {X=x0,Z=z0,Width=width,Height=height,Step=step,Chunks=math.ceil(#data/100000)} do layer:SetAttribute(k,v) end
	for j=1,#data,100000 do
		local chunk=Instance.new("StringValue")
		chunk.Name=tostring(1+(j-1)//100000)
		chunk.Value=data:sub(j,j+99999)
		chunk.Parent=layer
	end
	layer.Parent=folder
	return #data
end
function Survey.Install(map)
	local folder=Instance.new("Folder")
	folder.Name="MinimapAtlas"
	local old=map.Lands:FindFirstChild(folder.Name)
	local t=map.Lands:GetAttribute("Origin"):PointToObjectSpace(workspace.Town.Square.Fountain:GetPivot().Position)
	local size=bake(map,folder,"World",0,0,1500,1126,8)
	size+=bake(map,folder,"Town",math.round(t.X)-600,math.round(t.Z)-600,480,480,2.5)
	if old then old:Destroy() end
	folder.Parent=map.Lands
	return size
end
return Survey
