-- Local understory. The same plant builders are used for Town's authored beds in Edit.
local Cover = {}
local V,C,A = Vector3.new,CFrame.new,CFrame.Angles
local yAxis = Vector3.yAxis
local rgb = Color3.fromHex
local presets = {
	-- density, height, base, tips, main plant, alternate plant
	Meadow={.88,1.38,"506131","A29A51","Grass","Oats"},
	Plains={.71,1.55,"796C3C","C3AC6E","Oats","Grass"},
	Forest={.85,1.56,"344929","779347","Fern","Grass"},
	Jungle={.96,2.02,"26442D","638E48","Fern","Rush"},
	Swamp={.88,2.24,"474D27","909548","Rush","Fern"},
	Toxic={.55,1.39,"54542D","9B9844","Rush","Dry"},
	Burnt={.38,1.07,"302D27","695440","Dry","Dry"},
	Desert={.24,.83,"856B41","BEA46D","Dry","Oats"},
	Canyon={.36,1.12,"795033","B89155","Dry","Grass"},
	Savanna={.77,1.83,"776034","C6A05C","Oats","Dry"},
	Snow={.22,.82,"777460","BEC2B5","Dry","Grass"},
}
local function piece(model,cf,size,color,blade)
	local p=Instance.new("Part")
	p.Name=blade and "Blade" or "Culm"
	p.Anchored,p.CanCollide,p.CanTouch,p.CanQuery,p.CastShadow=true,false,false,false,false
	p.CFrame,p.Size,p.Color=cf,size,color
	p.Material=Enum.Material.SmoothPlastic
	if blade then
		-- The same tapered leaf mesh as EastDistrict.IvyLeaf, long axis X.
		local mesh=Instance.new("SpecialMesh")
		mesh.MeshType=Enum.MeshType.FileMesh
		mesh.MeshId="rbxassetid://113414083592277"
		mesh.Scale=size/V(7.3561163,3.607523,3.2)
		mesh.Parent=p
	else
		p.Shape=Enum.PartType.Cylinder
	end
	p.Parent=model
	return p
end

local function stalk(model,a,b,width,color)
	local axis=(b-a).Unit
	local side=axis:Cross(Vector3.zAxis).Unit
	return piece(model,CFrame.fromMatrix((a+b)*.5,axis,side),V((b-a).Magnitude+.015,width,width),color,false)
end

function Cover.make(land,kind,quality,variant)
	local info=presets[land]
	local rng=Random.new(631*variant+93)
	local base,tip=rgb(info[3]),rgb(info[4])
	local model=Instance.new("Model")
	model.Name=kind
	model.WorldPivot=C()
	model:SetAttribute("Biome",land)
	local n=quality==3 and 11 or quality==2 and 7 or 4
	local h=info[2]*(.84+variant*.08)
	if kind=="Fern" then
		local count=quality==3 and 4 or quality==2 and 3 or 2
		for i=1,count do
			local len=h*rng:NextNumber(.86,1.21)
			local angle=(i-1)*2.4
			local stem=A(0,angle,0)*A(0,0,rng:NextNumber(.52,1.04))
			local a=stem:PointToWorldSpace(V(-.08,0,0))
			local b=stem:PointToWorldSpace(V(len*.61,0,0))
			local endCF=stem*C(len*.61,0,0)*A(0,0,-.73)
			stalk(model,a,b,.032,base)
			stalk(model,b,endCF:PointToWorldSpace(V(.45*len,0,0)),.025,base)
			local pairs=quality==3 and 5 or quality==2 and 3 or 1
			for j=1,pairs do
				local t=.18+.76*j/(pairs+1)
				local origin=t<.61 and stem*C(t*len,0,0) or endCF*C((t-.61)*len,0,0)
				local w=(.39-.21*t)*len
				for _,sign in {-1,1} do
					local q=origin*A(.1*sign,1.03*sign,.13)*C(w*.43,0,0)
					piece(model,q,V(w,.047,len*.39/pairs),base:Lerp(tip,t*.9),true)
				end
			end
			piece(model,endCF*C(.45*len,0,0),V(len*.39,.055,len*.118),tip,true)
		end
	else
		for j=1,n do
			local angle=2.4*j
			local length=h*rng:NextNumber(.59,1.28)
			local tilt=rng:NextNumber(.56,1.46)+(kind=="Rush" and .11 or 0)
			local root=A(0,angle,0)*C(rng:NextNumber(.015,.24)*h,-.08,0)
			local q=root*A(0,0,tilt)
			local width=(kind=="Dry" and .052 or kind=="Rush" and .085 or .11)*h
			local color=base:Lerp(tip,rng:NextNumber(.06,.9))
			piece(model,q*C(length*.43,0,0)*A(rng:NextNumber(-.8,.8),0,0),V(length,.032,width),color,true)
			if j<=2 and (kind=="Oats" or kind=="Rush") then
				local head=root*A(0,0,1.26+j*.09)
				local apex=head:PointToWorldSpace(V(length*1.32,0,0))
				stalk(model,root.Position,apex,.03,base)
				piece(model,head*C(length*1.35,0,0),V(.25*h,.083,.083),kind=="Rush" and rgb("63442D") or tip,false)
			end
		end
	end
	return model
end

local soils={Grass=true,LeafyGrass=true,Ground=true,Mud=true,Sand=true,Snow=true}
local cell=5.5
local limits={8,21,41}
local radii={14,21,29}
local running=false

function Cover.Start(paused,landAt,graphics)
	if running then return end
	running=true
	local folder=Instance.new("Folder")
	folder.Name="LocalGroundCover"
	folder.Parent=workspace
	local active,cache={},{}
	local params=RaycastParams.new()
	params.RespectCanCollide=true
	local last,previous,refresh=nil,0,0
	local function update()
		local camera=workspace.CurrentCamera
		local quality=(paused() or not camera) and 0 or graphics.IsLow() and 1 or graphics.HasFineDetail() and 3 or 2
		local pos=camera and camera.CFrame.Position or Vector3.zero
		if quality==previous and last and (pos-last).Magnitude<2.8 and os.clock()<refresh then return end
		last,refresh=pos,os.clock()+2
		if quality~=previous then
			folder:ClearAllChildren()
			table.clear(active)
			for _,model in cache do model:Destroy() end
			table.clear(cache)
			previous=quality
		end
		if quality==0 then return end
		local player=game.Players.LocalPlayer
		params.FilterDescendantsInstances=player.Character and {player.Character} or {}
		local range=radii[quality]
		local candidates,keep={},{}
		local town=workspace:FindFirstChild("Town")
		local square=town and town:FindFirstChild("Square")
		local floor=square and square:FindFirstChild("Floor")
		for x=math.floor((pos.X-range)/cell),math.floor((pos.X+range)/cell) do
			for z=math.floor((pos.Z-range)/cell),math.floor((pos.Z+range)/cell) do
				local rng=Random.new(bit32.bxor(x*73856093,z*19349663))
				local sample=V((x+rng:NextNumber())*cell,pos.Y,(z+rng:NextNumber())*cell)
				local d=(sample-pos).Magnitude
				if d>range then continue end
				local land=landAt(sample)
				if floor and (sample-floor.Position).Magnitude<420 then land="Meadow" end
				local info=presets[land]
				if not info or rng:NextNumber()>info[1]+.47*math.noise(sample.X/19,sample.Z/19,.7) then continue end
				local hit=workspace:Raycast(sample+yAxis*13,-yAxis*45,params)
				if not hit or hit.Instance~=workspace.Terrain or not soils[hit.Material.Name] or hit.Normal.Y<.82 then continue end
				if hit.Material==Enum.Material.Snow then land="Snow"
				elseif land=="Meadow" and hit.Material==Enum.Material.LeafyGrass and floor and (hit.Position-floor.Position).Magnitude<420 then land="Forest" end
				info=presets[land]
				local kind=rng:NextNumber()<.65 and info[5] or info[6]
				local variant=rng:NextInteger(1,3)
				local id=x..","..z
				table.insert(candidates,{id,d-(active[id] and 2 or 0),land,kind,variant,hit.Position,rng:NextNumber(0,6.28)})
			end
		end
		table.sort(candidates,function(a,b) return a[2]<b[2] end)
		local budget=({75,225,580})[quality]
		for i,item in candidates do
			if i>limits[quality] then break end
			local id,_,land,kind,variant,point,yaw=table.unpack(item)
			local key=land..kind..variant
			local template=cache[key]
			if not template then
				template=Cover.make(land,kind,quality,variant)
				cache[key]=template
			end
			local cost=#template:GetChildren()
			if cost>budget then continue end
			budget-=cost
			keep[id]=true
			if not active[id] then
				local plant=template:Clone()
				plant:PivotTo(C(point)*A(0,yaw,0))
				plant.Parent=folder
				active[id]=plant
			end
		end
		for id,plant in active do
			if not keep[id] then plant:Destroy() active[id]=nil end
		end
	end
	task.spawn(function()
		while folder.Parent do
			update()
			task.wait(.36)
		end
	end)
end
return Cover
