-- Edit-mode tool. Explicit roots only. Backups stay in ServerStorage.
local library = require(script.Parent.MaterialLibrary)
local profiles = require(script.Parent.RegionalProfiles)
local service = game:GetService("MaterialService")
local storage = game:GetService("ServerStorage")
local Finishes = {}
local roles = {
	Wood="Beam", WoodPlanks="Panel", Concrete="Structure", Metal="Metal",
	DiamondPlate="Plate", CorrodedMetal="Corrosion", Asphalt="Road", Plaster="Wall", Fabric="Textile",
}
local town = {
	House = { Door="OiledOak", Frame="Walnut", Sill="Oak", Post="Cedar", Ridge="Driftwood",
		Corner="Oak", Gable="Aged", Chimney="Chimney", ChimneyTop="Soot", Handle="Gunmetal" },
	Refuge = { Board="Driftwood", Frame="Pine", Post="Cedar", Beam="Oak", Bricks="Kiln", Walls="Aged" },
	Clinic = { Curtain="Medical", Rail="Stainless", Walls="Clinic", Frame="PaintedTeal" },
	Shelves = { Board="Oak", Side="Walnut", Back="DarkWalnut", Block="Pine" },
	Stall = { Post="Cedar", Board="Pine", CounterTop="Oak", Counter="OldPine", Shelf="OiledOak" },
	Tent = { Roof="Canvas" },
}
local function selectRecipe(p, region, profile)
	local parent = p.Parent.Name
	local species = parent == "Pine" and (region=="Snow" or region=="RadioTower") and "FrozenPine" or parent
	if profiles.trees[species] then
		if table.find(profile.trees, species) then return profiles.trees[species][p.Name] end
		return nil
	end
	if region == "Town" then
		if parent == "Inside" and p:FindFirstAncestor("Clinic") then
			return town.Clinic[p.Name]
		end
		if parent == "Bed" then
			if p.Name=="Blanket" then return p:FindFirstAncestor("Clinic") and "Medical" or "FadedBlue" end
			if p.Name=="Pillow" or p.Name=="Mattress" then return "Linen" end
			if p.Name=="Head" or p.Name=="Frame" then return p:FindFirstAncestor("Clinic") and "Stainless" or "Gunmetal" end
		end
		return town[parent] and town[parent][p.Name]
	end
	-- Keep unrelated props, vehicles and gameplay assets out of structural passes.
	if not table.find({"Wall","Walls","Floor","Ceiling","Frame","Rib","Pipe","Leaf","Tarmac",
		"Roof","Gable","Shell","Front","Column","Pillar","Apron","Beam","Truss","ConcreteWall",
		"Curb","Eave","Post","Foot","Helipad","Facade","Foundation","Railing","Panel"},p.Name) then
		return nil
	end
	return profile.roles[roles[p.Material.Name]]
end

local function eligible(p)
	return p:IsA("BasePart") and p.Anchored and p.Transparency == 0
		and not p:IsA("MeshPart") and not p:FindFirstChildOfClass("SpecialMesh")
		and not p:FindFirstChildOfClass("SurfaceAppearance") and not p:FindFirstChildOfClass("Decal")
		and not p:FindFirstChildOfClass("Texture") and not p:FindFirstAncestorWhichIsA("Tool")
end

function Finishes.plan(root, region)
	local profile = assert(profiles.regions[region], "Unknown region")
	local list = {}
	for _, p in root:GetDescendants() do
		if not eligible(p) then continue end
		local id = selectRecipe(p, region, profile)
		local recipe = library[id]
		if not recipe or recipe.material ~= p.Material then continue end
		if p.MaterialVariant ~= "" and p.MaterialVariant ~= recipe.variant then continue end
		local variant = p.MaterialVariant
		if recipe.variant then
			local v = service:FindFirstChild(recipe.variant)
			if v and v:IsA("MaterialVariant") and v.BaseMaterial == p.Material and not v.CustomPhysicalProperties then
				variant = v.Name
			end
		end
		local pos = p.Position
		local grain = math.noise(pos.X*.41, pos.Z*.41, pos.Y*.41)*.09
		local color = p.Color:Lerp(recipe.tint, recipe.mix)
		color = Color3.new(math.min(1,color.R*(1+grain)),math.min(1,color.G*(1+grain)),math.min(1,color.B*(1+grain)))
		table.insert(list, { part=p, id=id, color=color, variant=variant })
	end
	return list
end

local function checkEdit()
	local run = game:GetService("RunService")
	assert(run:IsStudio() and not run:IsRunning(), "Use Studio Edit mode")
end

function Finishes.restore(backup)
	checkEdit()
	assert(backup.Name ~= "TownFinishesOriginals" or not storage:FindFirstChild("TownTextureOriginals"),
		"Restore TownTextures first")
	assert(backup.Parent == storage and backup:GetAttribute("VisionaryFinishes"), "Invalid backup")
	local count = 0
	for _, ref in backup:GetChildren() do
		local p = ref.Value
		if not p or p.Material.Name ~= ref:GetAttribute("Base") then continue end
		if p.Color ~= ref:GetAttribute("Applied") or p.MaterialVariant ~= ref:GetAttribute("AppliedVariant") then continue end
		p.Color = ref:GetAttribute("Original")
		p.MaterialVariant = ref:GetAttribute("Variant")
		ref:Destroy()
		count += 1
	end
	local skipped = #backup:GetChildren()
	if skipped == 0 then backup:Destroy() end
	return count, skipped
end

function Finishes.apply(roots, region, name)
	checkEdit()
	assert(not storage:FindFirstChild(name), "Backup exists. Restore it before reapplying.")
	local pending, seen = {}, {}
	for _, root in roots do
		for _, item in Finishes.plan(root, region) do
			if not seen[item.part] then
				seen[item.part] = item
				table.insert(pending, item)
			end
		end
	end
	for _, folder in storage:GetChildren() do
		if folder:GetAttribute("VisionaryFinishes") then
			for _, ref in folder:GetChildren() do assert(not seen[ref.Value], "Overlapping backup") end
		end
	end
	assert(#pending > 0, "No eligible surfaces")
	local backup = Instance.new("Folder")
	backup.Name = name
	backup:SetAttribute("VisionaryFinishes", true)
	backup.Parent = storage
	for _, item in pending do
		local p = item.part
		local ref = Instance.new("ObjectValue")
		ref.Name, ref.Value = item.id, p
		ref:SetAttribute("Base", p.Material.Name)
		ref:SetAttribute("Original", p.Color)
		ref:SetAttribute("Variant", p.MaterialVariant)
		ref.Parent = backup
	end
	for _, ref in backup:GetChildren() do
		local p = ref.Value
		local item = seen[p]
		p.Color, p.MaterialVariant = item.color, item.variant
		ref:SetAttribute("Applied", p.Color)
		ref:SetAttribute("AppliedVariant", p.MaterialVariant)
	end
	return backup, #pending
end

function Finishes.townPilot()
	local roots = {workspace.Town.Square.Market}
	for _, model in workspace.Town:GetChildren() do
		if model.Name=="House" or model.Name=="Refuge" or model.Name=="Clinic" then table.insert(roots, model) end
	end
	return Finishes.apply(roots, "Town", "TownFinishesOriginals")
end
return Finishes
