-- Studio only. Layer over Finishes.townPilot. Restore this layer first.
local maps = require(script.Parent.TextureMaps)
local storage = game:GetService("ServerStorage")
local service = game:GetService("MaterialService")
local tag = "NV_TownSurface"
local backupName = "TownTextureOriginals"
local module = {}
-- Albedo correction for the diffuse maps, which multiply the part tint.
local calibration = {
	NV_Concrete = {"827E74", .80}, NV_Pine = {"D1C7B7", .47},
	NV_Boards = {"E3C89F", .42}, NV_Iron = {"B2ACA2", .58},
	NV_Steel = {"D0D4CE", .55}, NV_Chimney = {"BAAEA0", .42},
}
local finishes = {
	Oak="Oak", Walnut="Oak", Driftwood="Oak", Cedar="Pine", Pine="Pine",
	OiledOak="Boards", DarkWalnut="Boards", OldPine="Boards",
	Stainless="Steel", Gunmetal="Iron", Medical="Sheet", FadedBlue="Sheet", Linen="Linen",
	Chimney="Chimney", Kiln="Brick", Soot="Concrete", Aged="Render", Clinic="Render",
}

local function checkEdit()
	local run = game:GetService("RunService")
	assert(run:IsStudio() and not run:IsRunning(), "Use Studio Edit mode")
end

local function url(id)
	return id and "rbxassetid://" .. id or ""
end

local function installMaps()
	for id, row in maps do
		local name = "NV_" .. id
		local variant = service:FindFirstChild(name)
		if variant then
			assert(variant:GetAttribute("NV_Managed") and variant.BaseMaterial.Name == row[1], name)
		else
			variant = Instance.new("MaterialVariant")
			variant.Name = name
			variant.BaseMaterial = Enum.Material[row[1]]
			variant:SetAttribute("NV_Managed", true)
		end
		variant.StudsPerTile = row[2]
		variant.ColorMap = url(row[3])
		variant.NormalMap = url(row[4])
		variant.RoughnessMap = url(row[5])
		variant.MetalnessMap = url(row[6])
		variant.Parent = service
	end
end

function module.apply()
	checkEdit()
	assert(not storage:FindFirstChild(backupName), "Restore Town textures before reapplying")
	local pilot = assert(storage:FindFirstChild("TownFinishesOriginals"), "Apply the Town pilot first")
	local town = workspace.Town
	local selected = {}
	for _, ref in pilot:GetChildren() do
		local p = ref.Value
		if p and p:IsDescendantOf(town) and p.MaterialVariant == ref:GetAttribute("AppliedVariant") then
			selected[p] = finishes[ref.Name]
		end
	end
	local plan = {}
	for _, p in town:GetDescendants() do
		if not p:IsA("BasePart") or p.Transparency == 1 or p:IsA("MeshPart") then continue end
		local id = selected[p]
		local original = p.MaterialVariant
		if original == "Town_Asphalt" and p.Parent.Name == "East Avenue" then id="Road" end
		if original == "Town_Concrete" and p.Name == "Flagstones" then id="Concrete" end
		if not id and not original:match("^Town_") then continue end
		assert(not p:HasTag(tag) and not p:GetAttribute("NV_Surface"), p:GetFullName())
		if id then assert(maps[id][1] == p.Material.Name, p:GetFullName()) end
		plan[p] = id and "NV_" .. id or original
	end
	installMaps()
	local backup = Instance.new("Folder")
	backup.Name = backupName
	backup.Parent = storage
	local changed = 0
	for p, variant in plan do
		local ref = Instance.new("ObjectValue")
		ref.Name = variant
		ref.Value = p
		ref:SetAttribute("Original", p.MaterialVariant)
		ref:SetAttribute("OriginalTint", p.Color)
		ref:SetAttribute("Base", p.Material.Name)
		ref.Parent = backup
		if variant ~= p.MaterialVariant then changed += 1 end
		p.MaterialVariant = variant
		local adjust = calibration[variant]
		if adjust then p.Color = p.Color:Lerp(Color3.fromHex(adjust[1]),adjust[2]) end
		ref:SetAttribute("AppliedTint", p.Color)
		p:SetAttribute("NV_Surface", variant)
		p:AddTag(tag)
	end
	return changed, #backup:GetChildren()
end

function module.restore()
	checkEdit()
	local backup = storage[backupName]
	for _, ref in backup:GetChildren() do
		local p = ref.Value
		if not p or p.Material.Name ~= ref:GetAttribute("Base") or p.MaterialVariant ~= ref.Name then continue end
		if ref:GetAttribute("AppliedTint") and p.Color ~= ref:GetAttribute("AppliedTint") then continue end
		p:RemoveTag(tag)
		p:SetAttribute("NV_Surface", nil)
		p.MaterialVariant = ref:GetAttribute("Original")
		if ref:GetAttribute("OriginalTint") then p.Color = ref:GetAttribute("OriginalTint") end
		ref:Destroy()
	end
	local conflicts = #backup:GetChildren()
	if conflicts == 0 then backup:Destroy() end
	return conflicts
end
return module
