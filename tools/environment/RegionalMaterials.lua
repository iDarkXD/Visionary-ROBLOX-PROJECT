-- Edit-time pass. Keep backups on the server and preserve physics and authored decals.
local registry=require(script.Parent.MaterialRegistry)
local damage=require(script.Parent.StructuralDamage)
local regions=require(script.Parent.RegionalProfiles).regions
local storage=game:GetService("ServerStorage")
local pass={}
local tag="NV_RegionalPBR"
local backup="NV_RegionalOriginals"
local beams={Oak="AgedOak",Charred="Charred",Pine="VarnishPine",Cedar="Cedar",Walnut="Walnut",Driftwood="WetWood",SaltWood="Rotten"}
local boards={OiledOak="Salvaged",DarkWalnut="Mahogany",ArmyCrate="Pallet",OldPine="Splinter"}
local steels={OliveSteel="Olive",ReinforcedSteel="Reinforced",Gunmetal="Blued",Galvanized="Galvanized",SunBleached="Dented",PaintedTeal="Welded"}
local concrete={Damp="Seepage",Reinforced="ExposedRebar",Soot="Patched",Ash="Patched",Apron="Precast",Frost="Precast",Patched="Patched"}
local conditions={PowerPlant="Contaminated",ToxicLake="Contaminated",City="Ruined",Junkyard="Ruined",Bunker="Pristine",Airfield="Worn",Outpost="Worn",RadioTower="Worn"}
local function choose(p,zone,r)
	local m,n=p.Material.Name,p.Name:lower()
	if m=="Wood" then return "Timber_"..(n=="board" and "Rotten" or beams[r.Beam]) end
	if m=="WoodPlanks" then
		return "Timber_"..(n=="box" and "Pallet" or n=="counter" and "Mahogany" or n=="deck" and "SunBleach" or boards[r.Panel])
	end
	if m=="Metal" then return "Metals_"..(zone=="RadioTower" and "Frost" or n=="grille" and "Galvanized" or steels[r.Metal]) end
	if m=="CorrodedMetal" then return "Metals_"..(n=="roof" and "Corrugated" or conditions[zone]=="Contaminated" and "Chemical" or "Rust") end
	if m=="Concrete" then return "Urban_"..(n=="step" and "Precast" or n=="plinth" and "MossSlab" or concrete[r.Structure] or "Precast") end
	if m=="Plaster" then return r.Wall=="Smoke" and "Urban_DampPlaster" or n=="office" and "Interior_Wallcloth" or "Urban_Stucco" end
	if m=="Brick" then return (n=="chimney" or n:find("broken")) and "Urban_BurntBrick" or "Urban_ErodedBrick" end
	if m=="Fabric" then
		if n:find("curtain") then return p:FindFirstAncestor("Infirmary") and "Interior_Ward" or "Interior_Curtain" end
		local fabrics={pillow="Cotton",blanket="Linen",mattress="Mattress",seat="Upholstery",torncanvas="Mildew",awning="Rainproof"}
		return "Interior_"..(fabrics[n] or (r.Textile=="Khaki" and "Rainproof" or "Canvas"))
	end
	if m=="Asphalt" and n=="tarmac" then return "Urban_WetRoad" end
	if m=="Ground" then return n=="field" and "Nature_CrackedEarth" or n=="row" and "Nature_Roots" or "Nature_Loam" end
	if m=="Sand" then return "Nature_RockSand" end
	if m=="Limestone" then return "Urban_Limestone" end
	if m=="Marble" then return n=="altar" and "Special_Onyx" or "Special_IvoryMarble" end
	if m=="Rubber" then return "Special_Rubber" end
	if m=="Cobblestone" and n~="wall" then return "Urban_Pavers" end
end
local function eligible(p,root)
	if p.ClassName~="Part" or not p.Anchored or p.Transparency>.1 or p.Size.Magnitude<2.6 or p:HasTag(tag) then return false end
	if p.MaterialVariant~="" and not p:HasTag("NV_TownSurface") then return false end
	if p:FindFirstChildOfClass("SpecialMesh") or p:FindFirstChildWhichIsA("Decal") or p:FindFirstChildOfClass("SurfaceGui") then return false end
	local q=p
	while q~=root do
		if q:GetAttribute("GeneratedAngeles") or q.Name=="NV_Canopy" or q.Name=="StreetSurface" or q.Name:lower():find("sign") or q:IsA("Tool")
			or q:HasTag("NV_Botany") or q:HasTag("NV_Print") or q:HasTag("NV_UrbanDetail")
			or q:FindFirstChildWhichIsA("BaseScript") or q:FindFirstChildOfClass("Humanoid")
			or q:FindFirstChildOfClass("ProximityPrompt") or q:FindFirstChildOfClass("ClickDetector") then return false end
		q=q.Parent
	end
	return true
end
local function edit()
	local run=game:GetService("RunService")
	assert(run:IsStudio() and not run:IsRunning(),"Edit only")
end
function pass.apply()
	edit()
	local folder=storage:FindFirstChild(backup) or Instance.new("Folder")
	assert(not folder.Parent or folder:GetAttribute("Managed"))
	folder.Name=backup
	folder:SetAttribute("Managed",true)
	folder.Parent=storage
	local counts,used={},{}
	local roots=workspace.Map.Places:GetChildren()
	table.insert(roots,workspace.Town)
	for _,root in roots do
		local zone=root.Name
		if not regions[zone] then continue end
		counts[zone]=0
		for _,p in root:GetDescendants() do
			if not eligible(p,root) then continue end
			local id=choose(p,zone,regions[zone].roles)
			if not id then continue end
			local e=assert(registry.items[id],id)
			assert(e.base==p.Material and game.MaterialService:FindFirstChild(e.name),id)
			local b=Instance.new("ObjectValue")
			b.Name=id
			b.Value=p
			b:SetAttribute("Original",p.Color)
			b:SetAttribute("Variant",p.MaterialVariant)
			b:SetAttribute("Surface",p:GetAttribute("NV_Surface"))
			b:SetAttribute("State",p:GetAttribute("NV_Condition"))
			b:SetAttribute("Tagged",p:HasTag("NV_TownSurface"))
			b.Parent=folder
			local state=damage.condition(p,root,conditions[zone] or "Abandoned")
			b.Name=registry.paint(p,id,state,state=="Devastated" and .82 or e.group=="Interior" and .28 or .52)
			b:SetAttribute("Applied",p.Color)
			b:SetAttribute("Condition",state)
			p:AddTag(tag)
			damage.build(p,state)
			counts[zone]+=1
			used[b.Name]=true
		end
	end
	local k=0
	for _ in used do k+=1 end
	return {zones=counts,distinct=k,backups=#folder:GetChildren()}
end
function pass.restore()
	edit()
	local folder=storage:FindFirstChild(backup)
	if not folder then return 0 end
	assert(folder:GetAttribute("Managed"))
	for _,b in folder:GetChildren() do
		local p=b.Value
		if p then
			if not p:HasTag(tag) or p.MaterialVariant~="NV_"..b.Name or p:GetAttribute("NV_Surface")~=p.MaterialVariant
				or p:GetAttribute("NV_Condition")~=b:GetAttribute("Condition") or p.Color:ToHex()~=b:GetAttribute("Applied"):ToHex() then continue end
			p.Color=b:GetAttribute("Original")
			p.MaterialVariant=b:GetAttribute("Variant")
			p:SetAttribute("NV_Surface",b:GetAttribute("Surface"))
			p:SetAttribute("NV_Condition",b:GetAttribute("State"))
			if not b:GetAttribute("Tagged") then p:RemoveTag("NV_TownSurface") end
			p:RemoveTag(tag)
			local relief=p:FindFirstChild("NV_Fractures")
			if relief and relief:GetAttribute("GeneratedRelief") then relief:Destroy() end
		end
		b:Destroy()
	end
	local conflicts=#folder:GetChildren()
	if conflicts==0 then folder:Destroy() end
	return conflicts
end
return pass
