--[[
	HeldItem (ModuleScript, shared)

	What a body has in its hands: a model with the item's own (from ReplicatedStorage.ItemModels)
	and an invisible part, "Handle", where the right hand is, facing -Z.

		HeldItem.New("Glock17", build?)   -- The model, or nil if the item has none. build: what the
		                                  -- weapon has on it (see WeaponBuild); as it comes if nil.
		HeldItem.Attach(model, character) -- Puts it in the hands of a body (on the server).
		HeldItem.Of(character)            -- The model it has in its hands, or nil.

	Attributes of the model:
		ItemId
		Look               what it has on it (see WeaponBuild.LookKey)
		Hold               how it is held: a name of HoldPoses, on the client
		Support, Muzzle, Feed, Sight    points of it, seen from the handle (see `weapon` in ItemCatalog)
		Scale, Grip        times its model was made bigger, and where the hand holds it in the model
		                   (at that size): to move its parts (see WeaponParts, on the client)

	The parts of a model named "Magazine" are what the left hand takes out to reload it.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Body = require(script.Parent:WaitForChild("Body"))
local ItemCatalog = require(script.Parent:WaitForChild("ItemCatalog"))
local WeaponBuild = require(script.Parent:WaitForChild("WeaponBuild"))
local WeaponLook = require(script.Parent:WaitForChild("WeaponLook"))

local HeldItem = {}

HeldItem.NAME = "HeldItem"
HeldItem.JOINT = "Grip"
HeldItem.HOLDER = "UpperTorso" -- The part of the body that it is joined to.
HeldItem.CROWBAR = "Crowbar" -- Not an item: what crates are opened with.
HeldItem.MAGAZINE = "Magazine"
HeldItem.SPOON = "Spoon" -- What some food is eaten with: a part of what is held, where the handle is.

local FOLDER_NAME = "ItemModels"
local AIM = CFrame.Angles(0, math.pi / 2, 0) -- The models point to +X, and hands to -Z.
HeldItem.AIM = AIM
local WEAPON_SCALE, ITEM_SCALE = 0.62, 0.42
HeldItem.WEAPON_SCALE = WEAPON_SCALE -- Times the size of its model, a weapon in the hands.
-- Until somebody moves it (see BodyAnimator), it is in front of the chest.
local AT_REST = CFrame.new(Vector3.new(0.4, 0.1, -1.1) - Body.REST.UpperTorso)

local SPOONED = { "^Canned", "^TunaCan$", "^InstantNoodles$", "^MRE$", "^CondensedMilk$", "^DogFood$", "^Sardines$" }
local STEEL = Color3.fromRGB(176, 180, 186)

-- Held like items, but players cannot own them.
local TOOLS = {
	[HeldItem.CROWBAR] = { hold = "Crowbar", grip = Vector3.new(-1.2, 0, 0), support = Vector3.new(-0.55, 0, 0) },
}

-- A spoon with its bowl at the handle and the rest of it behind. It is out of sight until it is used
-- (see SupplyUses, on the client).
local function addSpoon(held)
	for _, info in ipairs({
		{ Vector3.new(0.085, 0.02, 0.12), Vector3.zero },
		{ Vector3.new(0.028, 0.014, 0.34), Vector3.new(0, 0.012, 0.22) },
	}) do
		local part = Instance.new("Part")
		part.Name = HeldItem.SPOON
		part.Size = info[1]
		part.CFrame = held.PrimaryPart.CFrame * CFrame.new(info[2])
		part.Color = STEEL
		part.Material = Enum.Material.Metal
		part.Transparency = 0
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		part.Massless = true
		local weld = Instance.new("WeldConstraint")
		weld.Part0, weld.Part1 = held.PrimaryPart, part
		weld.Parent = part
		part.Parent = held
	end
end

function HeldItem.New(itemId, build)
	local folder = ReplicatedStorage:FindFirstChild(FOLDER_NAME)
	local template = folder and folder:FindFirstChild(itemId)
	local item = TOOLS[itemId] or ItemCatalog.ITEMS[itemId]
	if not template or not item then
		return nil
	end
	-- `scale` of the item: for the models that would be too big in the hands at the usual one.
	local scale = (item.grip and WEAPON_SCALE or ITEM_SCALE) * (item.scale or 1)
	local model = template:Clone()
	local points = item
	if item.attack and WeaponBuild.IsBuildable(itemId) then
		build = build or WeaponBuild.Of({ id = itemId })
		WeaponLook.Dress(model, itemId, build)
		points = WeaponBuild.Layout(itemId, build).points
	end
	local grip = (points.grip or Vector3.zero) * scale

	local held = Instance.new("Model")
	held.Name = HeldItem.NAME
	held:SetAttribute("ItemId", itemId)
	held:SetAttribute("Look", WeaponBuild.LookKey({ id = itemId, build = build }))
	held:SetAttribute("Hold", item.hold or "Food")
	held:SetAttribute("Scale", scale)
	held:SetAttribute("Grip", grip)
	for _, attribute in ipairs({ "Support", "Muzzle", "Feed", "Sight" }) do
		local point = points[attribute:lower()]
		if point then
			held:SetAttribute(attribute, AIM * (point * scale - grip))
		end
	end

	local handle = Instance.new("Part")
	handle.Name = "Handle"
	handle.Size = Vector3.one * 0.2
	handle.Transparency = 1
	handle.CanCollide = false
	handle.CanQuery = false
	handle.CanTouch = false
	handle.Massless = true
	handle.CFrame = CFrame.identity
	handle.Parent = held
	held.PrimaryPart = handle
	for _, pattern in ipairs(SPOONED) do
		if itemId:find(pattern) then
			addSpoon(held)
		end
	end

	-- Times its own: the kit's models keep the scale they were brought in at (0.01).
	model:ScaleTo(model:GetScale() * scale)
	model:PivotTo(AIM * CFrame.new(-grip))
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			part.Anchored = false
			part.CanCollide = false
			part.Massless = true
			local weld = Instance.new("WeldConstraint")
			weld.Part0, weld.Part1 = handle, part
			weld.Parent = part
		end
	end
	model.Parent = held
	return held
end

function HeldItem.Attach(held, character)
	local torso = character:FindFirstChild(HeldItem.HOLDER)
	if not torso then
		return
	end
	local joint = Instance.new("Motor6D")
	joint.Name = HeldItem.JOINT
	joint.Part0, joint.Part1 = torso, held.PrimaryPart
	joint.C0 = AT_REST
	joint.Parent = held
	held:PivotTo(torso.CFrame * AT_REST)
	held.Parent = character
end

function HeldItem.Of(character)
	return character:FindFirstChild(HeldItem.NAME)
end

return HeldItem
