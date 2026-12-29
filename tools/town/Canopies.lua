-- Clean mesh templates in ServerStorage.TownCanopies. Creator Store:
-- Oak 128707014921507 (Letaij), Pine 5392132809 (GabeQZ).
local Canopies={}
-- The oak mesh is authored sideways. Use the foot of the trunk, not the
-- bounds of the foliage, which extend well below the root in this asset.
function Canopies.Plant(model,cf,depth)
	local trunk=model:FindFirstChild("Trunk")
	local foot=0
	if trunk then
		local localCF=model:GetPivot():ToObjectSpace(trunk.CFrame)
		foot=localCF.Y-trunk.Size.Z*.5
	end
	model:PivotTo(cf*CFrame.new(0,-foot-depth,0))
end

local function surface(tree,cf)
	local bed=tree.Parent
	local soil=bed:FindFirstChild("Soil") or bed:FindFirstChild("Grass")
	if soil and soil:IsA("BasePart") then
		return soil.Position.Y+soil.Size.Y*.5,.36
	end
	local param=RaycastParams.new()
	param.FilterType=Enum.RaycastFilterType.Include
	param.FilterDescendantsInstances={workspace.Terrain}
	local hit=workspace:Raycast(cf.Position+Vector3.yAxis*6,-Vector3.yAxis*20,param)
	return hit and hit.Position.Y or cf.Y,.68
end
function Canopies.Install(town)
	local assets=game.ServerStorage:FindFirstChild("TownCanopies")
	if not assets then
		warn("TownCanopies missing, retaining original trees")
		return 0
	end
	local count=0
	local gardenTrees={}
	for _,m in town:GetDescendants() do
		if m:IsA("Model") and m.Name=="OldOak" then table.insert(gardenTrees,m) end
	end
	for _,tree in town:GetDescendants() do
		if not tree:IsA("Model") or (tree.Name~="Oak" and tree.Name~="Pine") then continue end
		local trunk=tree:FindFirstChild("Trunk")
		local leaves=tree:FindFirstChild("Leaves")
		if not trunk or not leaves then continue end
		local cf=tree:GetPivot()
		local pos=cf.Position
		if tree:IsDescendantOf(town.Outside) and (math.abs(pos.X)>135 or pos.Z<1970 or pos.Z>2260) then continue end
		local model=assets[tree.Name]:Clone()
		model.Name="Canopy"
		local height=tree:GetScale()*(tree.Name=="Oak" and 30 or 20)
		model:ScaleTo(height/model:GetExtentsSize().Y)
		local ground,depth=surface(tree,cf)
		Canopies.Plant(model,cf+Vector3.yAxis*(ground-cf.Y),depth)
		model:SetAttribute("SurfaceHeight",ground)
		for _,v in model:GetChildren() do v:AddTag("TownFineDetail") end
		local old=tree:FindFirstChild("Canopy")
		if old then old:Destroy() end
		local basic={trunk,leaves}
		for _,garden in gardenTrees do
			if (garden:GetPivot().Position-pos).Magnitude<.2 then
				basic=garden:GetChildren()
				break
			end
		end
		for _,v in basic do
			if not v:IsA("BasePart") then continue end
			if not v:HasTag("TownBasicTree") then
				v:SetAttribute("TreeOpacityBase",v.Transparency)
				v:AddTag("TownBasicTree")
			end
			v.Transparency=1
		end
		model.Parent=tree
		count+=1
	end
	return count
end
return Canopies
