-- Authoring library for Studio. Only the MaterialVariants replicate to clients.
local root=script.Parent
local service=game:GetService("MaterialService")
local storage=game:GetService("ServerStorage")
local Registry={items={},order={},groups={"Urban","Timber","Metals","Nature","Interior","Special"}}
local effects={}
for _,child in root.Weathering:GetChildren() do
	if child:IsA("ModuleScript") then effects[child.Name]=require(child) end
end
local states={
	Pristine={}, Worn={{"Dust",.65}},
	Abandoned={{"Dust",1},{"Moisture",.5},{"Vegetation",.35}},
	Ruined={{"FireDamage",.8},{"Dust",.4},{"Corrosion",.7}},
	Contaminated={{"Moisture",1},{"Vegetation",.84},{"Corrosion",1}},
}
Registry.states=states
local function edit()
	local rs=game:GetService("RunService")
	assert(rs:IsStudio() and not rs:IsRunning(),"Studio Edit only")
end
for _,group in Registry.groups do
	local rows=require(root.Materials[group])
	assert(#rows==18,group)
	for _,r in rows do
		local id=group.."_"..r[1]
		assert(not Registry.items[id] and r[6] and r[7] and r[8],id)
		local entry={id=id,name="NV_"..id,base=Enum.Material[r[2]],group=group,
			tint=Color3.fromHex(r[4]),tile=r[3],label=r[5],maps={r[6],r[7],r[8],r[9]},pack=r[10],source=r[11]}
		Registry.items[id]=entry
		table.insert(Registry.order,entry)
	end
end

function Registry.color(entry,state)
	local color=entry.tint
	for _,step in assert(states[state],state) do
		if step[1]~="Corrosion" or entry.group=="Metals" then
			color=effects[step[1]](color,step[2])
		end
	end
	return color
end

function Registry.paint(p,id,state,blend)
	edit()
	local e=assert(Registry.items[id],id)
	assert(p.Material==e.base,"Physical material mismatch: "..id)
	assert(service:FindFirstChild(e.name),e.name)
	p.Color=p.Color:Lerp(Registry.color(e,state),blend or 1)
	p.MaterialVariant=e.name
	p:SetAttribute("NV_Surface",e.name)
	p:SetAttribute("NV_Condition",state)
	p:AddTag("NV_TownSurface")
end

local function url(n) return n and "rbxassetid://"..n or "" end
function Registry.install()
	edit()
	local old=storage:FindFirstChild("VisionaryMaterials")
	assert(not old or old:GetAttribute("NV_Catalog"),"Existing gallery")
	for _,e in Registry.order do
		local v=service:FindFirstChild(e.name)
		assert(not v or v:GetAttribute("NV_Library"),e.name)
	end
	local gallery=Instance.new("Folder")
	gallery.Name="VisionaryMaterials"
	gallery:SetAttribute("NV_Catalog",true)
	for _,group in Registry.groups do
		local model=Instance.new("Model")
		model.Name=group
		model.WorldPivot=CFrame.identity
		model.Parent=gallery
	end
	for index,e in Registry.order do
		local v=service:FindFirstChild(e.name) or Instance.new("MaterialVariant")
		v.Name=e.name
		v.BaseMaterial=e.base
		assert(v.BaseMaterial==e.base,"Unsupported base for "..e.name)
		v.StudsPerTile=e.tile
		v.ColorMap=url(e.maps[1])
		v.NormalMap=url(e.maps[2])
		v.RoughnessMap=url(e.maps[3])
		v.MetalnessMap=url(e.maps[4])
		v:SetAttribute("NV_Library",true)
		v:SetAttribute("NV_Label",e.label)
		v:SetAttribute("SourceAsset",tostring(e.pack))
		v:SetAttribute("SourceVariant",e.source)
		v.Parent=service
		local p=Instance.new("Part")
		local i=(index-1)%18
		p.Name=e.id
		p.Size=Vector3.new(6,6,.35)
		p.CFrame=CFrame.new((i%6-2.5)*6.45,3+(2-math.floor(i/6))*6.45,0)
		p.Anchored,p.CanCollide,p.CanQuery,p.CanTouch=true,false,false,false
		p.Material=e.base
		Registry.paint(p,e.id,"Pristine")
		p.Parent=gallery[e.group]
		local gui=Instance.new("SurfaceGui")
		gui.Face=Enum.NormalId.Back
		gui.CanvasSize=Vector2.new(512,512)
		gui.LightInfluence=0
		gui.Parent=p
		local label=Instance.new("TextLabel")
		label.Position=UDim2.fromScale(0,.86)
		label.Size=UDim2.fromScale(1,.14)
		label.BackgroundColor3=Color3.fromHex("1D2223")
		label.TextColor3=Color3.fromHex("ECE5D4")
		label.Font=Enum.Font.GothamMedium
		label.TextSize=30
		label.Text=e.label
		label.Parent=gui
	end
	if old then old:Destroy() end
	gallery.Parent=storage
	return #Registry.order
end
return Registry
