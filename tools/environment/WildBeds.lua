-- Authored clumps in the plaza. Leave Farm.Weed crops and signs alone.
local Beds={}
local key="NV_BedSource"
local function edit()
	local run=game:GetService("RunService")
	assert(run:IsStudio() and not run:IsRunning(),"Studio Edit only")
end
function Beds.remove()
	edit()
	local square=workspace.Town.Square
	local old=square:FindFirstChild("WildBeds")
	if old then
		assert(old:GetAttribute("NV_Beds"),"Unmanaged WildBeds")
		old:Destroy()
	end
	for _,v in square:GetDescendants() do
		local original=v:GetAttribute(key)
		if original~=nil then v.Transparency=original v:SetAttribute(key,nil) end
	end
end
function Beds.install()
	edit()
	local source=game.StarterPlayer.StarterPlayerScripts.Client.GroundCover:Clone()
	local plants=require(source)
	source:Destroy()
	local square=workspace.Town.Square
	local root=Instance.new("Folder")
	root.Name="WildBeds"
	root:SetAttribute("NV_Beds",true)
	local originals={}
	local params=RaycastParams.new()
	params.RespectCanCollide=true
	for _,v in square:GetDescendants() do
		if v.Name~="Weed" or not v:IsA("Model") then continue end
		local p=v.Leaves
		local pivot=v:GetPivot()
		local point=pivot.Position
		local function support(at)
			local hit=workspace:Raycast(at+Vector3.yAxis*2.5,-Vector3.yAxis*5,params)
			if hit and (hit.Instance==workspace.Terrain or hit.Instance.Name=="Floor") then return hit end
		end
		local hit=support(point)
		if not hit then
			for i=1,32 do
				local radius=1.25*math.ceil(i/8)
				local target=point+Vector3.new(math.sin(i*math.pi/4),0,math.cos(i*math.pi/4))*radius
				hit=support(target)
				if hit then break end
			end
		end
		if not hit then continue end
		local seed=math.floor(math.abs(point.X*219+point.Z*421))
		local pond=v.Parent.Name=="Pond"
		local land=pond and "Swamp" or seed%4==0 and "Plains" or "Meadow"
		local kind=pond and "Rush" or seed%5==0 and "Oats" or "Grass"
		local m=plants.make(land,kind,3,seed%3+1)
		m:ScaleTo(pond and 1.13 or math.clamp(v:GetScale()*.58,.48,.89))
		local count=0
		for _,part in m:GetChildren() do
			count+=1
			local tier=count<=4 and 1 or count<=8 and 2 or 3
			part:SetAttribute("NV_Tier",tier)
			part:AddTag("NV_UrbanDetail")
		end
		m:PivotTo(CFrame.new(hit.Position)*pivot.Rotation)
		m.Parent=root
		table.insert(originals,p)
	end
	Beds.remove()
	for _,p in originals do
		p:SetAttribute(key,p.Transparency)
		p.Transparency=1
	end
	root.Parent=square
	return #originals
end
return Beds
