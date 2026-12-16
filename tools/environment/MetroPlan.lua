local urban=require(script.Parent.MetroBlocks)
local site=require(script.Parent.AngelesSite)
local routes=require(script.Parent.CountyRoutes)
local works=require(script.Parent.RiverWorks)
local borough=require(script.Parent.ReactorDistrict)
local kit=require(script.Parent.DeadCity)
local storage=game.ServerStorage
local plan={}
local function check()
	local run=game:GetService("RunService")
	assert(run:IsStudio() and not run:IsRunning(),"Studio Edit only")
	return workspace.Map.Places.City
end
local function revert(archive)
	for i=archive:GetAttribute("Count"),1,-1 do site.restore(archive["Patch"..i]) end
	for _,obj in archive:GetChildren() do
		if obj:IsA("ObjectValue") and obj.Value then obj.Value:PivotTo(obj:GetAttribute("Position")) end
	end
end
function plan.install()
	local root=check()
	assert(not storage:FindFirstChild("MetroOriginal") and not workspace.Map:FindFirstChild("County"),"Plan already installed")
	local old=root.Angeles
	local origin=old:GetPivot()
	local city,spots=urban.build(old,origin)
	local county=kit.model(nil,"County",origin)
	county:SetAttribute("NV_Metro",true)
	routes.build(county,origin)
	works(county,origin)
	borough.build(county,origin)
	local archive=Instance.new("Folder")
	archive.Name="MetroOriginal"
	archive:SetAttribute("Count",0)
	archive.Parent=storage
	local ok,why=pcall(function()
		for i,area in routes.areas() do
			local patch=Instance.new("Folder")
			patch.Name="Patch"..i
			patch.Parent=archive
			archive:SetAttribute("Count",i)
			site.grade(patch,origin,area[1],area[2],area[3],area[4],false,area[5])
		end
		borough.scorch(origin)
		local i=0
		for _,v in root:GetChildren() do
			if v.Name~="Car" then continue end
			i+=1
			local ref=Instance.new("ObjectValue")
			ref.Value=v
			ref:SetAttribute("Position",v:GetPivot())
			ref.Parent=archive
			v:PivotTo(origin*spots[i])
		end
	end)
	if not ok then revert(archive) archive:Destroy() error(why) end
	old.Parent=archive
	city.Parent=root
	county.Parent=workspace.Map
	return {city=#city:GetDescendants(),county=#county:GetDescendants(),patches=archive:GetAttribute("Count")}
end
function plan.restore()
	local root=check()
	assert(not storage:FindFirstChild("AvenuesOriginal"),"Restore Avenues first")
	local archive=storage.MetroOriginal
	assert(root.Angeles:GetAttribute("StreetPlan") and workspace.Map.County:GetAttribute("NV_Metro") and archive:FindFirstChild("Angeles"))
	revert(archive)
	root.Angeles:Destroy()
	workspace.Map.County:Destroy()
	archive.Angeles.Parent=root
	archive:Destroy()
end
return plan
