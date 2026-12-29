--[[
	GearDress (ModuleScript, shared)

	How a piece of gear looks with the upgrades that are on it (see WeaponBuild), and how what is
	worn makes room for the rest. The models are those of ReplicatedStorage.WornModels, in rest
	space (see WornModels), and the upgrades those of ReplicatedStorage.GearUpgrades.

		GearDress.Upgrades(model, build?)  -- Puts them on, and leaves only what goes with them.
		GearDress.FitOf(itemIds)           -> { bulk, side, tuck, over, bib, belt, hip, back, cape }, of what is worn
		GearDress.Fit(model, fit)          -- Makes room for it: a vest over a thick jacket goes
		                                   -- further out, the waist of the pants under the shirt, and
		                                   -- what hangs from their belt over it.
		GearDress.StowIn(models, place, hold) -> { at, limb } of the first holster or sheath on those
		                                   -- models for what goes in that place (see
		                                   -- EquipmentLayout.Places), or nil
		GearDress.Paint(model, variant)    -- In one of its colours. The model is still named as its item:
		                                   -- those with a pattern have it in ReplicatedStorage.GearSkinMaps.

	What the models say, in attributes that GearSetup writes when they are imported:
		of a mount (an Attachment named as the slot of the build): Type, Limb
		of a part: ShowWith, HideWith   a mount: the part is seen only with something there, or
		                                only with nothing (a plate carrier is flat without a plate)
		                                In an upgrade, HideWith is a mount of the gear it is on: the
		                                pouches of a belt give way to those put in their place
		of either: ShiftWith, Shift     moved that much with something in that mount, or in any of
		                                several ("PlateFront,Chest"); Shift_<mount> is for that one
		of a mount: Room                how many times as wide and as deep what goes around that gear
		                                has to be, along the axes of the body
		of a part: Color_<variant>      its colour in that variant
		of a part of a shirt: OverVest  it goes over a vest, as the cape of a ghillie suit: how far back
		                                it starts, in studs from the middle of the body
		of a shirt: Bulk, Tuck, Long, Belt, Hip    see Fit
		of some overalls: Over          see Fit
		of any gear: Slot, Variant, ModColor (the colour of its upgrades, if it has no Variant)
		of an upgrade: Replaces         the names of the parts that it hides
		               UnderVest        it is not seen under a vest
		               Stows, Fits      the place whose weapon it holds, and which: its `hold`
		               Carry, Turn      where in it the origin of that weapon goes, and how many degrees
		                                it leans
		of a part of an upgrade: Limb   the one it goes with, if it is not that of the mount: an upgrade
		                                for both arms has parts on each, and the sheath of a knife hangs
		                                from the belt, though it takes the place of what is on the thigh
	Models without them are left as they are.

	An upgrade may have another model for some gear, named <upgrade>_<gear>: the cover of each helmet.
	It takes the colour of the gear, unless it comes in its own (see GearColors).
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GearColors = require(script.Parent:WaitForChild("GearColors"))

local GearDress = {}

local NOTHING = {}
local OUTSIDE = Vector3.new(1.03, 1, 1.07) -- How much bigger the waist of some overalls is over a shirt.
local BELT_WIDTH, BELT_DEPTH = 1.124, 0.624 -- From the middle of the body to the inside of a belt.
local ARM = 1.5 -- From the middle of the body to that of an arm.
local MOST_WIDTH = 1.1 -- How many times as wide a vest can be to go over a shirt: its front stays between the arms.
local MUZZLE_DOWN = CFrame.fromMatrix(Vector3.zero, -Vector3.yAxis, -Vector3.xAxis) -- The models point to +X.

local function mountOf(model, name)
	for _, thing in ipairs(model:GetDescendants()) do
		if thing:IsA("Attachment") and thing.Name == name and thing:GetAttribute("Type") then
			return thing
		end
	end
	return nil
end

local function shiftOf(thing, parts)
	local shift = Vector3.zero
	for mount in string.gmatch(thing:GetAttribute("ShiftWith") or "", "[^,%s]+") do
		if parts[mount] then
			shift += thing:GetAttribute("Shift_" .. mount) or thing:GetAttribute("Shift") or Vector3.zero
		end
	end
	return shift
end

-- Around that center: `share` times as wide and as deep. Shares are along the body's axes.
local function scaleAround(part, share, center)
	local frame = part.CFrame
	local wide, tall, deep = frame.XVector:Abs(), frame.YVector:Abs(), frame.ZVector:Abs()
	part.Size *= Vector3.new(wide:Dot(share) / wide:Dot(Vector3.one), tall:Dot(share) / tall:Dot(Vector3.one),
		deep:Dot(share) / deep:Dot(Vector3.one))
	part.CFrame = frame.Rotation + center + (frame.Position - center) * share
end

-- What goes around an arm grows from the middle of it, and around the body or the legs, from between them.
local function middleOf(limb)
	if limb:find("Arm") or limb:find("Hand") then
		return limb:find("Right") and ARM or -ARM
	end
	return 0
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
		local template = folder and (folder:FindFirstChild(id .. "_" .. model.Name) or folder:FindFirstChild(id))
		local mount = template and mountOf(model, name)
		if mount then
			local color = model:GetAttribute("Variant") or model:GetAttribute("ModColor")
			if GearColors.LIST[id] then
				color = build.colors and build.colors[name]
			end
			table.insert(places, {
				name = name,
				template = template,
				color = color,
				at = mount.Parent.CFrame * mount.CFrame + shiftOf(mount, parts),
				limb = mount:GetAttribute("Limb") or mount.Parent:GetAttribute("Limb"),
				room = mount:GetAttribute("Room"),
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
		GearDress.Paint(upgrade, place.color)
		upgrade.Name = place.name
		upgrade:SetAttribute("MountFrame", place.at)
		upgrade:SetAttribute("MountLimb", place.limb)
		upgrade:SetAttribute("MountRoom", place.room)
		for _, part in ipairs(upgrade:GetDescendants()) do
			if part:IsA("BasePart") then
				local without = part:GetAttribute("HideWith")
				if without and parts[without] then
					part:Destroy() -- A pouch that comes with a belt gives its place to another.
				else
					local own = part:GetAttribute("Limb")
					if place.room then
						scaleAround(part, place.room, Vector3.new(own and middleOf(own) or place.at.X, 0, place.at.Z))
					end
					part:SetAttribute("Limb", own or place.limb)
				end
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

-- How far back a part goes, in studs from the middle of the body. A part of a vest, with a plate in.
local function rearOf(part)
	local frame = part.CFrame
	local half = Vector3.new(frame.XVector.Z, frame.YVector.Z, frame.ZVector.Z):Abs():Dot(part.Size) / 2
	local shift = part:GetAttribute("Shift") or Vector3.zero
	return frame.Position.Z + half + math.max(shift.Z, 0)
end

-- How far to the side a part goes, in studs from the middle of the body.
local function sideOf(part)
	local frame = part.CFrame
	local half = Vector3.new(frame.XVector.X, frame.YVector.X, frame.ZVector.X):Abs():Dot(part.Size) / 2
	return math.abs(frame.Position.X) + half
end

-- How much further back something that starts there has to go, to be over the vest.
local function overVest(fit, start)
	return math.max(0, fit.back * (1 + fit.bulk) - start)
end

function GearDress.FitOf(itemIds)
	local folder = ReplicatedStorage:FindFirstChild("WornModels")
	local fit = { bulk = 0, side = 0, tuck = 1, over = 0, bib = true, belt = 0, hip = 0, back = 0, cape = 0, vest = false }
	local isLong = false
	local capeStart = nil
	for _, id in pairs(itemIds) do
		local template = folder and folder:FindFirstChild(id)
		if template then
			fit.bulk = math.max(fit.bulk, template:GetAttribute("Bulk") or 0)
			fit.tuck = math.min(fit.tuck, template:GetAttribute("Tuck") or 1)
			fit.over = math.max(fit.over, template:GetAttribute("Over") or 0)
			fit.belt = math.max(fit.belt, template:GetAttribute("Belt") or 0)
			fit.hip = math.max(fit.hip, template:GetAttribute("Hip") or 0)
			isLong = isLong or template:GetAttribute("Long") == true
			fit.vest = fit.vest or template:GetAttribute("Slot") == "Vest"
			if isLong or fit.vest then
				fit.bib = false
			end
			for _, part in ipairs(template:GetDescendants()) do
				if part:IsA("BasePart") then
					if part:GetAttribute("OverVest") then
						capeStart = part:GetAttribute("OverVest")
						fit.cape = math.max(fit.cape, rearOf(part))
					elseif part:GetAttribute("Limb") == "UpperTorso" then
						if template:GetAttribute("Slot") == "Vest" then
							fit.back = math.max(fit.back, rearOf(part))
						elseif template:GetAttribute("Slot") == "Shirt" then
							fit.side = math.max(fit.side, sideOf(part))
						end
					end
				end
			end
		end
	end
	if capeStart then
		fit.cape += overVest(fit, capeStart)
	end
	if isLong then
		fit.over = 0 -- A long coat goes over everything.
	end
	return fit
end

-- How many times as wide a vest has to be to go over the sides of the shirt, which are under the arms.
local function widthOver(vest, fit)
	local side = 0
	for _, part in ipairs(vest:GetChildren()) do
		if part:IsA("BasePart") and part:GetAttribute("Limb") == "UpperTorso" then
			side = math.max(side, sideOf(part))
		end
	end
	return side > 0 and math.clamp(fit.side / side, 1, MOST_WIDTH) or 1
end

-- The share of each limb of the body for that piece of gear, or nil if it stays as it is.
local function sharesOf(model, slot, fit)
	if slot == "Vest" then
		local share = Vector3.new(widthOver(model, fit), 1, 1 + fit.bulk)
		return { UpperTorso = share, LowerTorso = share }
	elseif slot == "Pants" and fit.over > 0 then
		return { UpperTorso = Vector3.new(1, 1, fit.over * (1 + fit.bulk)), LowerTorso = OUTSIDE }
	elseif slot == "Pants" then
		return { LowerTorso = Vector3.new(fit.tuck, 1, fit.tuck) }
	end
	return nil
end

-- What is on the belt or the thighs goes over the hem of the shirt: a belt grows around it, and the
-- rest moves out, away from its mount.
local function clearHem(upgrade, fit, done)
	local at = upgrade:GetAttribute("MountFrame")
	local isBelt = upgrade:GetAttribute("Mount") == "Belt"
	local isAside = math.abs(at.LookVector.X) > 0.5 -- At one side of the body, and not in front or behind.
	local wider = Vector3.new(1 + fit.belt / BELT_WIDTH, 1, 1 + fit.belt / BELT_DEPTH)
	local out = at.LookVector * (isAside and fit.hip or fit.belt)
	for _, part in ipairs(upgrade:GetDescendants()) do
		if part:IsA("BasePart") then
			if isBelt then
				scaleAround(part, wider, Vector3.zero)
			else
				part.CFrame += out
			end
			done[part] = true
		end
	end
	upgrade:SetAttribute("MountFrame", at + out) -- For StowIn.
end

-- bulk: how much deeper a vest has to be to go over that shirt, 0.05 being 5 %.
-- side: how far to the sides that shirt goes, in studs from the middle of the body.
-- tuck: how many times as wide and deep the waist of the pants can be to stay under it.
-- over: how many times as deep the bib of some overalls has to be to go over a thin shirt, which is
-- then tucked in; 0 without them. bib: false when it is not seen, under a vest or a long coat.
-- belt, hip: how many studs further out a belt, and what is on the sides of the hips, have to go.
-- back: how far back the vest goes, for what goes over it. cape: how far back that goes, or 0.
-- vest: whether one is worn: what goes over the shirt is not seen under it.
function GearDress.Fit(model, fit)
	local slot = fit and model:GetAttribute("Slot")
	if not slot then
		return
	end
	local shares = sharesOf(model, slot, fit) or NOTHING
	local hidden = nil
	if slot == "Shirt" and fit.over > 0 then
		hidden = "LowerTorso"
	elseif slot == "Pants" and model:GetAttribute("Over") and not fit.bib then
		hidden = "UpperTorso"
	end
	local done = {} -- [part] = true
	for _, child in ipairs(model:GetChildren()) do
		local at = child:GetAttribute("MountFrame")
		if at and slot == "Pants" then
			clearHem(child, fit, done)
		elseif at and slot == "Vest" then -- For StowIn, as with the pants.
			child:SetAttribute("MountFrame", at.Rotation + at.Position * shares.UpperTorso)
			child:SetAttribute("MountRoom", (child:GetAttribute("MountRoom") or Vector3.one) * shares.UpperTorso)
		elseif at and fit.vest and child:GetAttribute("UnderVest") then
			child:Destroy()
		end
	end
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") and not done[part] then
			local limb = part:GetAttribute("Limb")
			-- What a vest has on the arms goes as far forward or back as the rest of it.
			local share = shares[limb] or (slot == "Vest" and Vector3.new(1, 1, 1 + fit.bulk))
			local capeStart = part:GetAttribute("OverVest")
			if capeStart then
				part.CFrame += Vector3.new(0, 0, overVest(fit, capeStart))
			end
			if hidden and limb == hidden then
				part:Destroy()
			elseif share and share ~= Vector3.one then
				scaleAround(part, share, Vector3.zero)
			end
		end
	end
end

-- Of gear that is dressed and still in rest space, or worn: what it returns is always in rest space.
function GearDress.StowIn(models, place, hold)
	for _, model in ipairs(models) do
		for _, upgrade in ipairs(model:GetChildren()) do
			local at = upgrade:GetAttribute("MountFrame")
			if at and upgrade:GetAttribute("Stows") == place and upgrade:GetAttribute("Fits") == hold then
				local carry = at:VectorToWorldSpace(upgrade:GetAttribute("Carry") or Vector3.zero)
				local lean = CFrame.Angles(0, 0, math.rad(upgrade:GetAttribute("Turn") or 0))
				local part = upgrade:FindFirstChildWhichIsA("BasePart", true)
				return {
					at = (at + carry * (upgrade:GetAttribute("MountRoom") or Vector3.one)) * lean * MUZZLE_DOWN,
					limb = part and part:GetAttribute("Limb") or upgrade:GetAttribute("MountLimb"),
				}
			end
		end
	end
	return nil
end

return GearDress
