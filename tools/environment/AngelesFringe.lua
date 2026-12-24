-- Additional districts share their boundary roads with the 9 x 8 centre.
local kit=require(script.Parent.DeadCity)
local expansion=require(script.Parent.AngelesExpansion)
local site=require(script.Parent.AngelesSite)
local wear=require(script.Parent.AngelesWear)
local facade=require(script.Parent.AngelesFacades)
local C,A=CFrame.new,CFrame.Angles
local storage=game.ServerStorage
local fringe={}
-- Ranges are in block coordinates, upper bounds excluded.
local bands={{-4,4,-5,-4},{-3,5,4,5},{5,6,-2,5},{6,7,-1,4}}
local function build(origin)
	local root=kit.model(nil,"Fringe",origin)
	root:SetAttribute("NV_Fringe",true)
	local roads=kit.model(root,"Avenues",origin)
	local rng=Random.new(9202)
	local seen={}
	local palm=workspace.Map.Wilds:FindFirstChild("Palm",true)
	local function edge(x,z,dx,dz)
		local id=x.."/"..z.."/"..dx.."/"..dz
		if seen[id] then return end
		seen[id]=true
		if x>=-4 and x+dx<=5 and z>=-4 and z+dz<=4 then return end
		local cf=origin*C((x+dx*.5)*183,-.31,(z+dz*.5)*190)*A(0,dx*math.pi/2,0)
		local b=kit.factory(roads,cf,"Worn")
		if dx+dz==0 then
			b("Intersection",0,-.62,0,29,1,29,"road","86837D",true)
			return
		end
		b("Asphalt",0,-.62,0,29,1,dx==1 and 154 or 161,"road","86837D",true)
		for j=-4,4 do
			b("Lane",0,-.106,j*15,.31,.025,7,"plain","B19B66",false,2)
		end
		if (x+z)%3==0 then
			for j=-4,4 do b("Crossing",j*3,-.104,68,1.35,.027,6,"plain","B0AB96",false,2) end
		end
	end
	for _,band in bands do
		local x0,x1,z0,z1=table.unpack(band)
		for x=x0,x1-1 do for z=z0,z1-1 do
			expansion.buildBlock(root,origin,x,z,rng)
			local cf=origin*C((x+.5)*183,0,(z+.5)*190)
			local b,sign=kit.factory(roads,cf,"Ruined")
			for _,s in {-1,1} do
				b("Kerb",s*76.5,.065,0,.9,.14,160,"stone","B3A993")
				if palm and (x==5 or z==-5 or (x+z)%2==0) then
					local tree=palm:Clone()
					tree:ScaleTo(palm:GetScale()*rng:NextNumber(1.03,1.55))
					tree:PivotTo(cf*C(-s*71,-.32,s*48)*A(0,rng:NextNumber(0,6.28),0))
					tree.Parent=roads
				end
			end
			if z==-5 and x%2==0 then
				for _,s in {-1,1} do b("Pylon",s*4,10,72,.46,20,.48,"rust","574A42",true) end
				sign("MOTOR   ROW",0,19,72,19,4.8,"773A2B")
				sign("SERVICE   •   24 HRS",0,15.3,72,17,2.2,"375350")
			end
			for j=0,1 do
				edge(x+j,z,0,1)
				edge(x,z+j,1,0)
				for k=0,1 do edge(x+j,z+k,0,0) end
			end
		end end
	end
	wear(root)
	for _,m in root:GetDescendants() do
		if m:GetAttribute("Entrance") then facade(m,rng) end
	end
	return root
end
local function check()
	local run=game:GetService("RunService")
	assert(run:IsStudio() and not run:IsRunning(),"Studio Edit only")
	return workspace.Map.Places.City.Angeles.OuterDistricts
end
local function undo(archive)
	-- The feathered edges overlap. Restore the last strip first.
	for i=#bands,1,-1 do
		local band=archive:FindFirstChild("Band"..i)
		if band then site.restore(band) end
	end
	archive:Destroy()
end
function fringe.install()
	local outer=check()
	assert(not outer:FindFirstChild("Fringe") and not storage:FindFirstChild("AngelesFringeBackup"),"Already installed")
	local origin=outer:GetPivot()
	local built=build(origin)
	local archive=Instance.new("Folder")
	archive.Name="AngelesFringeBackup"
	archive:SetAttribute("NV_Fringe",true)
	archive.Parent=storage
	local ok,err=pcall(function()
		for i,band in bands do
			local saved=Instance.new("Folder")
			saved.Name="Band"..i
			saved.Parent=archive
			site.grade(saved,origin,band[1]*183,band[2]*183,band[3]*190,band[4]*190,false)
		end
	end)
	if not ok then undo(archive) built:Destroy() error(err) end
	built.Parent=outer
	return #built:GetDescendants()
end
function fringe.restore()
	assert(not storage:FindFirstChild("MetroOriginal"),"Restore MetroPlan first")
	local outer=check()
	local archive=storage.AngelesFringeBackup
	assert(archive:GetAttribute("NV_Fringe") and outer.Fringe:GetAttribute("NV_Fringe"))
	undo(archive)
	outer.Fringe:Destroy()
end
return fringe
