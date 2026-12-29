-- Public interface for Wardrobe and NPCs. Build in rest space before attaching.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Body = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Body"))
local GearDress = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GearDress"))
local ItemCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ItemCatalog"))
local WeaponBuild = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("WeaponBuild"))
local WeaponLook = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("WeaponLook"))

local Appearance = script.Parent.Appearance
local ClothingKit = require(Appearance.ClothingKit)
local Outfits = require(Appearance.Outfits)
local EquipmentLayout = require(Appearance.EquipmentLayout)

local PackMounts = require(Appearance.PackMounts)
local Slings = require(Appearance.Slings)
local WornModels = {}
WornModels.Rear = EquipmentLayout.Rear

local ITEM_MODELS = "ItemModels"
local WEAPON_SCALE = 0.62

local function fromItemModel(itemId, scale, limb, cframe, build)
	local folder = ReplicatedStorage:FindFirstChild(ITEM_MODELS)
	local template = folder and folder:FindFirstChild(itemId)
	if not template then
		return nil
	end
	local model = template:Clone()
	if ItemCatalog.ITEMS[itemId] and ItemCatalog.ITEMS[itemId].attack then
		WeaponLook.Dress(model, itemId, build or WeaponBuild.Of({ id = itemId }))
	end
	model:ScaleTo(model:GetScale() * scale) -- Times its own: see HeldItem.
	model:PivotTo(cframe)
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			part:SetAttribute("Limb", limb)
		end
	end
	return model
end

-- build: the upgrades on it (see WeaponBuild). fit: what is worn with it (see GearDress.FitOf).
-- rear: how far back what is under it goes. color: the one it is in, if not its own (see GearColors).
function WornModels.Wear(itemId, withVest, build, fit, rear, color)
	local folder = ReplicatedStorage:FindFirstChild("WornModels")
	local own = folder and folder:FindFirstChild(itemId)
	if own then
		local model = own:Clone()
		GearDress.Paint(model, color)
		GearDress.Upgrades(model, build)
		GearDress.Fit(model, fit)
		EquipmentLayout.FitPack(model, withVest == true, rear)
		model:SetAttribute("SideAnchor", PackMounts.Anchor(model, itemId))
		return model
	end
	local info = EquipmentLayout.Wearables[itemId]
	if info then
		return fromItemModel(itemId, info.scale, info.limb, info.at)
	elseif Outfits[itemId] then
		local model = Instance.new("Model")
		Outfits[itemId](ClothingKit.New(model))
		return model
	end
	return nil
end

-- How much further out what is on the hips has to go, to be over the hem of the shirt.
local function hemOf(worn)
	local hem = 0
	for _, model in ipairs(worn) do
		hem = math.max(hem, model:GetAttribute("Hip") or 0)
	end
	return hem
end

-- worn: the models of what is worn, and of the weapon that is under this one. If any has a holster or a
-- sheath for it, it goes in the first. The sling of a long one goes over all of them.
function WornModels.Stow(itemId, placeName, build, rear, anchor, worn)
	local item = ItemCatalog.ITEMS[itemId]
	local holder = worn and item and GearDress.StowIn(worn, placeName, item.hold)
	local place = holder or EquipmentLayout.Places[placeName]
	local at = place.at
	if place.out and worn then
		at += place.out * hemOf(worn)
	end
	local model = fromItemModel(itemId, WEAPON_SCALE * (item and item.scale or 1), place.limb, at, build)
	if model and not holder and place.limb == "UpperTorso"
		and not PackMounts.Place(model, placeName, anchor, item and item.class)
		and not Slings.Hang(model, itemId, placeName, rear, worn or {}, build) then
		EquipmentLayout.CenterOnBack(model, rear)
	end
	return model
end

local CLOTH = { Shirt = true, Pants = true, ShirtGraphic = true }

function WornModels.Attach(model, character)
	for _, layer in ipairs(model:GetChildren()) do
		if CLOTH[layer.ClassName] then
			local copy = layer:Clone()
			copy.Name = "Worn" .. layer.ClassName
			copy.Parent = character
			model.Destroying:Once(function()
				copy:Destroy()
			end)
		end
	end
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			local name = ClothingKit.Resolve(part:GetAttribute("Limb"), part.Position.Y)
			local limb, rest = character:FindFirstChild(name), Body.REST[name]
			if not limb or not rest then
				part:Destroy()
				continue
			end
			part.Anchored = false
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
			part.Massless = true
			local weld = Instance.new("Weld")
			weld.Part0, weld.Part1 = limb, part
			weld.C0 = CFrame.new(-rest) * part.CFrame
			weld.Parent = part
		end
	end
end

return WornModels
