--[[
	WeaponLook (ModuleScript, shared)

	How a weapon looks with what it has on it (see WeaponBuild): its accessories, from
	ReplicatedStorage.WeaponAccessories, where they go; without the pieces they take the place of;
	and with its skin: from ReplicatedStorage.WeaponSkins[weapon][skin] if the model has textures of
	its own (its attribute Weapon), and if not from ReplicatedStorage.Skins, whose looks repeat.

		WeaponLook.Dress(model, itemId, build)  -- A copy of the weapon's model, at its own size and
		                                        -- with its origin as its pivot.
		WeaponLook.New(itemId, entry?)          -- A copy of the model of any item, as that entry has it.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local WeaponBuild = require(Shared:WaitForChild("WeaponBuild"))

local WeaponLook = {}

local MAGAZINE = "Magazine" -- What the hand takes out to reload (see ViewModel).
-- Which look of a skin goes on each material.
local SKIN_LOOKS = {
	[Enum.Material.Wood] = "Wood",
	[Enum.Material.WoodPlanks] = "Wood",
	[Enum.Material.Metal] = "Metal",
	[Enum.Material.DiamondPlate] = "Metal",
	[Enum.Material.CorrodedMetal] = "Metal",
	[Enum.Material.Foil] = "Metal",
}
local SKIN_LOOK_ELSE = "Polymer"
-- The glass of sights is seen through (the models bring it solid): parts named so, of these.
local LENS_NAMES = { "Lens$", "Glass$" }
local LENS_TRANSPARENCY = 0.88

-- The skins of a model with textures of its own are painted for it, one look for all its parts. They
-- only go on the parts with a SkinZone (see WeaponSetup), and the rest stay as they were made. The
-- skins that it does not have, like Fabrica, leave it as it was made.
local function applyOwnSkin(model, weapon, skinName)
	local folder = ReplicatedStorage:FindFirstChild("WeaponSkins")
	local looks = folder and folder:FindFirstChild(weapon)
	local look = looks and looks:FindFirstChild(skinName)
	if not look then
		return
	end
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("MeshPart") and part:GetAttribute("SkinZone") then
			local old = part:FindFirstChildOfClass("SurfaceAppearance")
			if old then
				old:Destroy()
			end
			look:Clone().Parent = part
		end
	end
end

local function applySkin(model, folderName)
	local weapon = model:GetAttribute("Weapon")
	if weapon then
		applyOwnSkin(model, weapon, folderName)
		return
	end
	local folder = ReplicatedStorage:FindFirstChild("Skins")
	local skin = folder and folder:FindFirstChild(folderName)
	if not skin then
		return
	end
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("MeshPart") then
			local look = skin:FindFirstChild(SKIN_LOOKS[part.Material] or SKIN_LOOK_ELSE)
			if look then
				local old = part:FindFirstChildOfClass("SurfaceAppearance")
				if old then
					old:Destroy()
				end
				look:Clone().Parent = part
			end
		end
	end
end

function WeaponLook.Dress(model, itemId, build)
	if not WeaponBuild.IsBuildable(itemId) or not ItemCatalog.ITEMS[itemId].attack then
		return model
	end
	local layout = WeaponBuild.Layout(itemId, build)
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") and layout.hidden[part.Name] then
			part:Destroy()
		end
	end
	local skin = build.parts.Skin and ItemCatalog.ITEMS[build.parts.Skin].accessory.skin
	if skin then
		applySkin(model, skin) -- Only the weapon itself.
	end
	local folder = ReplicatedStorage:FindFirstChild("WeaponAccessories")
	local origin = model:GetPivot()
	for slot, cframe in pairs(layout.places) do
		local accessory = ItemCatalog.ITEMS[build.parts[slot]].accessory
		local template = folder and accessory.id and folder:FindFirstChild(accessory.id)
		if template then
			local copy = template:Clone()
			copy:PivotTo(origin * cframe)
			local isSight = slot == "Optic" or accessory.addZoom ~= nil
			for _, part in ipairs(copy:GetDescendants()) do
				if part:IsA("BasePart") and slot == "Magazine" then
					part.Name = MAGAZINE
				elseif part:IsA("BasePart") and isSight then
					local isLens = false
					for _, pattern in ipairs(LENS_NAMES) do
						isLens = isLens or part.Name:find(pattern) ~= nil
					end
					if isLens then
						part.Transparency = LENS_TRANSPARENCY
						part.CastShadow = false
						if slot == "Optic" then
							part:SetAttribute("OpticLens", true) -- Where its reticle is seen (see ViewModel).
						end
					elseif accessory.closed then
						part:SetAttribute("FadeAimed", true) -- See ViewModel.
					end
				end
			end
			copy.Name = slot
			copy.Parent = model
		end
	end
	return model
end

function WeaponLook.New(itemId, entry)
	local item = ItemCatalog.ITEMS[itemId]
	local where = item and item.model
	local folder = ReplicatedStorage:FindFirstChild(where and where.folder or "ItemModels")
	local template = folder and folder:FindFirstChild(where and where.name or itemId)
	if not (template and template:IsA("Model")) then
		return nil
	end
	local model = template:Clone()
	if where and where.skin then
		applySkin(model, where.skin)
	end
	if item.attack then
		WeaponLook.Dress(model, itemId, WeaponBuild.Of(entry or { id = itemId }))
	end
	return model
end

return WeaponLook
