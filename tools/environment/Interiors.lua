-- Studio-only. Build decorative furniture details without moving existing props.
local Interiors={}
local V,C,A=Vector3.new,CFrame.new,CFrame.Angles
local name="TownInteriorDetails"
local metal,cloth,wood=Enum.Material.Metal,Enum.Material.Fabric,Enum.Material.Wood
local function edit()
	local run=game:GetService("RunService")
	assert(run:IsStudio() and not run:IsRunning(),"Use Studio Edit mode")
end

local function part(folder,label,cf,size,mat,tint,tier,variant)
	local p=Instance.new("Part")
	p.Name,p.CFrame,p.Size=label,cf,size
	p.Anchored,p.CanCollide,p.CanQuery,p.CanTouch,p.CastShadow=true,false,false,false,false
	p.Material,p.Color=mat,Color3.fromHex(tint)
	p:SetAttribute("NV_Tier",tier)
	p:AddTag("NV_UrbanDetail")
	if variant and game.MaterialService:FindFirstChild(variant) then
		p.MaterialVariant=variant
		p:SetAttribute("NV_Surface",variant)
		p:AddTag("NV_TownSurface")
	end
	p.Parent=folder
	return p
end

local function cylinder(folder,label,cf,height,width,mat,color,tier)
	local p=part(folder,label,cf*A(0,0,math.pi/2),V(height,width,width),mat,color,tier)
	p.Shape=Enum.PartType.Cylinder
	return p
end

local function bed(folder,b)
	local medical=b:FindFirstAncestor("Clinic")
	local pillow=b.Parent.Pillow
	local w,h,d=b.Size.X,b.Size.Y,b.Size.Z
	local shade=b.Color:Lerp(Color3.new(0,0,0),.22):ToHex()
	local edge=medical and "BCCFC4" or "C5AF8E"
	local fold=b.CFrame*C(0,h/2,-d/2+.29)
	part(folder,"Turned sheet",fold*C(0,.054,0),V(w+.035,.125,.61),cloth,edge,1,"NV_Linen")
	part(folder,"Hem",fold*C(0,.119,.21),V(w,.034,.047),cloth,shade,3)
	for _,s in {-1,1} do
		part(folder,"Blanket binding",b.CFrame*C(s*w/2,-.17,0),V(.045,.09,d),cloth,shade,2)
		part(folder,"Pillow piping",pillow.CFrame*C(0,0,s*pillow.Size.Z/2),V(pillow.Size.X,.048,.049),cloth,edge,3)
	end
	local offset=medical and .07 or -.16
	part(folder,"Fold",b.CFrame*C(.06,h/2+.017,.85)*A(0,offset,0),V(w*.92,.09,.28),
		cloth,b.Color:ToHex(),2,"NV_Sheet")
	local frame=b.Parent.Frame
	for _,s in {-1,1} do
		part(folder,"Bed foot",frame.CFrame*C(s*1.61,-.59,3.24),V(.22,.64,.24),metal,"4B4943",2)
	end
end

local function curtain(folder,p)
	local w,h=p.Size.X,p.Size.Y
	local stride=w/12
	local depth=.185
	local angle=math.atan(depth/stride)
	local length=math.sqrt(stride^2+depth^2)
	for i=1,12 do
		local x=-w/2+(i-.5)*stride
		for _,side in {-1,1} do
			local cf=p.CFrame*C(x,0,side*(p.Size.Z/2+depth/2))*A(0,side*(i%2==0 and angle or -angle),0)
			part(folder,"Pleat",cf,V(length+.008,h-.06,.032),cloth,
				i%2==0 and "88AFA8" or "A7C4BC",2,"NV_Sheet")
		end
		if i%2==1 then
			part(folder,"Carrier",p.CFrame*C(x,h/2+.07,0),V(.088,.39,.31),metal,"777D77",3)
		end
	end
	part(folder,"Weighted hem",p.CFrame*C(0,-h/2+.065,0),V(w+.02,.14,.61),cloth,"638F87",2)
	part(folder,"Heading tape",p.CFrame*C(0,h/2-.155,0),V(w+.02,.28,.61),cloth,"D6D5BF",2)
end

local function tabletop(folder,p,prints)
	local round=p.Parent.Name=="RoundTable"
	local cf=round and p.CFrame*C(p.Size.X/2,0,0)*A(0,0,-math.pi/2) or p.CFrame*C(0,p.Size.Y/2,0)
	local rng=Random.new(math.round(p.Position.X*71+p.Position.Z*19))
	local side=rng:NextInteger(0,1)==1 and 1 or -1
	local paper=cf*C(-side*.66,.018,.28)*A(0,rng:NextNumber(-.5,.5),0)
	if round or rng:NextNumber()<.55 then
		part(folder,"Carbon copy",paper*A(0,.17,0)*C(.09,0,.03),V(1.02,.025,1.36),Enum.Material.Cardboard,"AC9067",2)
		prints[part(folder,"Daily record",paper*C(0,.029,0),V(1.02,.027,1.36),Enum.Material.Cardboard,"DEC99D",2)]="Note"
	end
	if rng:NextNumber()>.78 and not round then return end
	local cup=cf*C(side*1.08,0,rng:NextNumber(-.62,.55))*A(0,rng:NextNumber(-1,1),0)
	cylinder(folder,"Enamel mug",cup*C(0,.28,0),.56,.54,metal,side==1 and "A29D80" or "456568",2)
	cylinder(folder,"Rolled lip",cup*C(0,.564,0),.049,.569,metal,"C3B698",2)
	cylinder(folder,"Coffee",cup*C(0,.59,0),.021,.48,Enum.Material.SmoothPlastic,"342317",2)
	for _,y in {.16,.44} do
		part(folder,"Loop",cup*C(.35,y,0),V(.23,.055,.065),metal,"918876",3)
	end
	part(folder,"Grip",cup*C(.44,.30,0),V(.055,.29,.065),metal,"918876",3)
end

local function shelf(folder,b)
	local w,h=b.Size.X,b.Size.Y
	for _,s in {-1,1} do
		local lip=b.CFrame*C(s*(w/2-.155),h/2-.39,1.825)
		part(folder,"Corner guard",lip,V(.305,.74,.08),metal,"625642",2)
		for _,y in {-.22,.22} do
			local pin=part(folder,"Shelf screw",lip*C(0,y,.046)*A(0,math.pi/2,0),V(.038,.083,.083),metal,"B2A58D",3)
			pin.Shape=Enum.PartType.Cylinder
		end
	end
end

local function crate(folder,b)
	local size=b.Size
	for _,s in {-1,1} do
		local cf=b.CFrame*C(s*size.X*.355,size.Y*.5+.018,0)
		part(folder,"Packing strap",cf,V(.115,.045,size.Z+.18),metal,"554D3F",2)
		for _,z in {-1,1} do
			part(folder,"Strap return",cf*C(0,-.19,z*(size.Z/2+.09)),V(.115,.415,.05),metal,"554D3F",3)
		end
	end
end

local function build(root)
	local folders,prints={},{}
	for _,key in {"Beds","Curtains","Shelves","Tables","Crates"} do
		local f=Instance.new("Folder")
		f.Name,f.Parent=key,root
		folders[key]=f
	end
	for _,p in workspace.Town:GetDescendants() do
		if not p:IsA("Part") or not p.Anchored or p.Transparency>=1 then continue end
		local parent=p.Parent.Name
		if parent=="Bed" and p.Name=="Blanket" and p.Parent:FindFirstChild("Pillow") and p.Parent:FindFirstChild("Frame") then
			bed(folders.Beds,p)
		elseif parent=="Inside" and p.Name=="Curtain" and p:FindFirstAncestor("Clinic") then
			curtain(folders.Curtains,p)
		elseif parent=="Shelves" and p.Name=="Back" then
			shelf(folders.Shelves,p)
		elseif parent=="Shelves" and p.Name=="Goods" then
			local region=p.Parent.Parent.Parent.Name
			prints[p]=(region=="Library" or region=="House") and "Book" or region=="Clinic" and "Medical" or "Food"
		elseif parent=="Counter" and p.Name=="Books" then
			prints[p]="Ledger"
		elseif parent=="Crate" and p.Name=="Box" and p.Material==Enum.Material.WoodPlanks then
			prints[p]="Crate"
			if not p:FindFirstAncestor("Containers") and not p:FindFirstAncestor("Missions") then crate(folders.Crates,p) end
		elseif p.Name=="Top" and (parent=="RoundTable" or parent=="Table") and not p:FindFirstAncestor("ShootingRange") then
			tabletop(folders.Tables,p,prints)
		end
	end
	return prints
end

function Interiors.remove()
	edit()
	local town=workspace.Town
	local old=town:FindFirstChild(name)
	if not old then return end
	assert(old:GetAttribute("NV_GeneratedInterior"),"Unmanaged folder")
	for _,p in game.CollectionService:GetTagged("NV_Print") do
		if p:IsDescendantOf(town) and p:GetAttribute("NV_PrintKind") and not p:FindFirstAncestor("PublicRooms")
			and not p:FindFirstAncestor("InteriorDamage") and not p:FindFirstAncestor("TownStories") then
			p:RemoveTag("NV_Print")
			p:SetAttribute("NV_PrintKind",nil)
		end
	end
	old:Destroy()
end

function Interiors.install()
	edit()
	local root=Instance.new("Folder")
	root.Name=name
	root:SetAttribute("NV_GeneratedInterior",true)
	local ok,prints=pcall(build,root)
	if not ok then root:Destroy() error(prints) end
	Interiors.remove()
	root.Parent=workspace.Town
	for p,kind in prints do
		p:SetAttribute("NV_PrintKind",kind)
		p:AddTag("NV_Print")
	end
	return root
end
return Interiors
