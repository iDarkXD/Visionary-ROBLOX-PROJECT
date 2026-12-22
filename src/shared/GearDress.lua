--[[
	GearDress (ModuleScript, shared)

	How a piece of gear looks with the upgrades that are on it (see WeaponBuild), and how what is
	worn makes room for the rest. The models are those of ReplicatedStorage.WornModels, in rest
	space (see WornModels), and the upgrades those of ReplicatedStorage.GearUpgrades.

		GearDress.Upgrades(model, build?)  -- Puts them on, and leaves only what goes with them.
		GearDress.FitOf(itemIds)           -> { bulk, tuck }, of what is worn together
		GearDress.Fit(model, fit)          -- Makes room for it: a vest over a thick jacket goes
		                                   -- further out, and the waist of the pants under the shirt.
		GearDress.Paint(model, variant)    -- In one of its colours. The model is still named as its item:
		                                   -- those with a pattern have it in ReplicatedStorage.GearSkinMaps.

	What the models say, in attributes that GearSetup writes when they are imported:
		of a mount (an Attachment named as the slot of the build): Type, Limb
		of a part: ShowWith, HideWith   a mount: the part is seen only with something there, or
		                                only with nothing (a plate carrier is flat without a plate)
		of either: ShiftWith, Shift     moved that much with something in that mount
		of a part: Color_<variant>      its colour in that variant
		of a shirt: Bulk, Tuck          see Fit
		of any gear: Slot, Variant
		of an upgrade: Replaces         the names of the parts that it hides
	Models without them are left as they are.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GearDress = {}

local NOTHING = {}

local function mountOf(model, name)
	for _, thing in ipairs(model:GetDescendants()) do
		if thing:IsA("Attachment") and thing.Name == name and thing:GetAttribute("Type") then
			return thing
		end
	end
	return nil
end

local function shiftOf(thing, parts)
	local mount = thing:GetAttribute("ShiftWith")
	return mount and parts[mount] and thing:GetAttribute("Shift") or Vector3.zero
end

function GearDress.Paint(model, variant)
	if not variant then
		return
	end
	-- The maps of a SurfaceAppearance cannot be written in the game, but one with others can be cloned.
	local skins = ReplicatedStorage:FindFirstChild("GearSkinMaps")
	skins = skins and skins:FindFirstChild(model.Name)
	local skin = skins and (skins:FindFirstChild(variant) or skins:FindFirstChild("Base"))
	for _, part in ipairs(model:GetDescendants()) do
		local color = part:IsA("BasePart") and part:GetAttribute("Color_" .. variant)
		if color then
			part.Color = color
			local surface = part:FindFirstChildOfClass("SurfaceAppearance")
			if surface and skin then
				surface:Destroy()
				surface = skin:Clone()
				surface.Parent = part
			end
			if surface then
				surface.Color = color
			end
		end
	end
	model:SetAttribute("Variant", variant)
end

function GearDress.Upgrades(model, build)
	local parts = build and build.parts or NOTHING
	local folder = ReplicatedStorage:FindFirstChild("GearUpgrades")

	-- Before anything moves or goes away: a mount may be on a part that does.
	local places = {}
	for name, id in pairs(parts) do
		local template = folder and folder:FindFirstChild(id)
		local mount = template and mountOf(model, name)
		if mount then
			table.insert(places, {
				name = name,
				template = template,
				at = mount.Parent.CFrame * mount.CFrame + shiftOf(mount, parts),
				limb = mount:GetAttribute("Limb") or mount.Parent:GetAttribute("Limb"),
			})
		end
	end

	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			local with, without = part:GetAttribute("ShowWith"), part:GetAttribute("HideWith")
			if (with and not parts[with]) or (without and parts[without]) then
				part:Destroy()
			else
				part.CFrame += shiftOf(part, parts)
			end
		end
	end

	for _, place in ipairs(places) do
		local upgrade = place.template:Clone()
		upgrade:PivotTo(place.at)
		GearDress.Paint(upgrade, model:GetAttribute("Variant"))
		upgrade.Name = place.name
		for _, part in ipairs(upgrade:GetDescendants()) do
			if part:IsA("BasePart") then
				part:SetAttribute("Limb", place.limb)
			end
		end
		for name in string.gmatch(upgrade:GetAttribute("Replaces") or "", "[^,%s]+") do
			local part = model:FindFirstChild(name, true)
			if part then
				part:Destroy()
			end
		end
		upgrade.Parent = model
	end
end

function GearDress.FitOf(itemIds)
	local folder = ReplicatedStorage:FindFirstChild("WornModels")
	local fit = { bulk = 0, tuck = 1 }
	for _, id in ipairs(itemIds) do
		local template = folder and folder:FindFirstChild(id)
		if template then
			fit.bulk = math.max(fit.bulk, template:GetAttribute("Bulk") or 0)
			fit.tuck = math.min(fit.tuck, template:GetAttribute("Tuck") or 1)
		end
	end
	return fit
end

-- Around the middle of the body: `share` times as wide and as deep. Shares are along the body's axes.
local function scaleAround(part, share)
	local frame = part.CFrame
	local wide, tall, deep = frame.XVector:Abs(), frame.YVector:Abs(), frame.ZVector:Abs()
	part.Size *= Vector3.new(wide:Dot(share) / wide:Dot(Vector3.one), tall:Dot(share) / tall:Dot(Vector3.one),
		deep:Dot(share) / deep:Dot(Vector3.one))
	part.CFrame = frame.Rotation + frame.Position * share
end

-- bulk: how much deeper a vest has to be to go over that shirt, 0.05 being 5 %.
-- tuck: how many times as wide and deep the waist of the pants can be to stay under it.
function GearDress.Fit(model, fit)
	local slot = fit and model:GetAttribute("Slot")
	local limb, share
	if slot == "Vest" and fit.bulk > 0 then
		share = Vector3.new(1, 1, 1 + fit.bulk)
	elseif slot == "Pants" and fit.tuck < 1 then
		limb, share = "LowerTorso", Vector3.new(fit.tuck, 1, fit.tuck)
	else
		return
	end
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") and (not limb or part:GetAttribute("Limb") == limb) then
			scaleAround(part, share)
		end
	end
end

return GearDress
