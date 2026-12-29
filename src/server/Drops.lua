--[[
	Drops (ModuleScript, server only)

	Bags with things inside, lying in the world for whoever searches them: they are looted like
	any other crate (see Crates).

		Drops.Place(entries, position, options?)
			-- entries: a list of { id, rarity?, amount? }. position: of the ground. options:
			-- virions (for whoever searches it), scale, isOpen (it does not have to be searched),
			-- slots.
		Drops.OnSearched(listener)  -- listener(player): they were the first to search one.

	They are as plain as they can be, because there can be many. With one thing inside that has a
	model of its own (see HeldItem), that is what lies on the ground, over a ring of its rarity's
	colour, instead of the bag.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Currencies = require(Shared:WaitForChild("Currencies"))
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local HeldItem = require(Shared:WaitForChild("HeldItem"))
local LootChest = require(Shared:WaitForChild("LootChest"))
local Crates = require(script.Parent.Crates)
local Boosts = require(script.Parent.Boosts)
local PlayerInventory = require(script.Parent.PlayerInventory)

local Drops = {}

local DROP_DISTANCE, DROP_DEPTH = 2, 12 -- Studs ahead of whoever drops something, and below that.
local LIFETIME = 120 -- Seconds. TODO: decision pending.
local MOST = 40 -- With more than these, the oldest one is gone.
local TITLE = "Loot Bag"
local CLOTH = Color3.fromRGB(150, 120, 80)

local drops = {} -- The models, from the oldest to the newest.
local listeners = {}
local template -- The bag.
local folder

local function newPart(parent, name, size, cframe)
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.CFrame = cframe
	part.Color = CLOTH
	part.Material = Enum.Material.Fabric
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.Parent = parent
	return part
end

-- A ball, as flat as its size.
local function newBall(parent, name, size, cframe)
	local part = newPart(parent, name, size, cframe)
	local mesh = Instance.new("SpecialMesh")
	mesh.MeshType = Enum.MeshType.Sphere
	mesh.Parent = part
	return part
end

-- Three parts, with the pivot where it touches the ground. The sack is its Hitbox, for Crates, and
-- the rope shines with the colour of what is inside, to be found at night without any light.
local function newTemplate()
	local bag = Instance.new("Model")
	bag.Name = "LootBag"
	local sack = newBall(bag, "Hitbox", Vector3.new(1.7, 1.35, 1.5), CFrame.new(0, 0.55, 0))
	newBall(bag, "Neck", Vector3.new(0.72, 0.8, 0.66), CFrame.new(0.04, 1.36, 0) * CFrame.Angles(0, 0, math.rad(-8)))
	local rope = newPart(bag, "Glow", Vector3.new(0.2, 0.84, 0.84), CFrame.new(0, 1.16, 0) * CFrame.Angles(0, 0, math.rad(90)))
	rope.Shape = Enum.PartType.Cylinder
	rope.Material = Enum.Material.Neon
	bag.PrimaryPart = sack
	bag.WorldPivot = CFrame.new()
	bag.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	return bag
end

-- Shows the one thing inside the bag lying on the ground, rather than the bag. The sack stays,
-- unseen, as the Hitbox. Returns whether it could.
local function dressAsItem(drop, entries)
	local entry = #entries == 1 and entries[1]
	local model = entry and HeldItem.New(entry.id, entry.build)
	if not model then
		return false
	end
	for _, part in ipairs(drop:GetChildren()) do
		if part:IsA("BasePart") and part.Name ~= "Glow" then
			part.Transparency = 1
		end
	end
	local ground = drop:GetPivot()
	local ring = drop:FindFirstChild("Glow")
	ring.Size = Vector3.new(0.05, 2, 2)
	ring.Transparency = 0.7
	ring.CFrame = ground * CFrame.new(0, 0.03, 0) * CFrame.Angles(0, 0, math.rad(90))
	-- On its side, as if it had been let fall.
	model:PivotTo(ground * CFrame.Angles(0, 0, math.rad(90)))
	local box, size = model:GetBoundingBox()
	model:PivotTo(model:GetPivot() + Vector3.new(0, ground.Y - (box.Y - size.Y / 2) + 0.02, 0) + (ground.Position - box.Position) * Vector3.new(1, 0, 1))
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			part.Anchored = true
			part.CanQuery = false
			part.CanTouch = false
			part.CastShadow = false
		end
	end
	model.Name = "Item"
	model.Parent = drop
	return true
end

local function remove(drop)
	local index = table.find(drops, drop)
	if index then
		table.remove(drops, index)
		Crates.Remove(drop)
	end
end

local function bestRarity(entries)
	local best = "Common"
	for _, entry in ipairs(entries) do
		local rarity = entry.rarity or ItemCatalog.ITEMS[entry.id].rarity
		if ItemCatalog.RARITIES[rarity].order > ItemCatalog.RARITIES[best].order then
			best = rarity
		end
	end
	return best
end

function Drops.Place(entries, position, options)
	options = options or {}
	local virions = options.virions
	local rarity = bestRarity(entries)
	local drop = template:Clone()
	drop:SetAttribute("Rarity", rarity)
	LootChest.SetColor(drop, ItemCatalog.RARITIES[rarity].color)
	drop:ScaleTo(options.scale or 1)
	drop:PivotTo(CFrame.new(position) * CFrame.Angles(0, math.random() * 2 * math.pi, 0))
	if (options.scale or 1) == 1 then
		dressAsItem(drop, entries)
	end
	drop.Parent = folder
	drop.Destroying:Once(function()
		local index = table.find(drops, drop)
		if index then
			table.remove(drops, index)
		end
	end)
	table.insert(drops, drop)
	if #drops > MOST then
		remove(drops[1])
	end

	Crates.Place(drop, {
		title = TITLE,
		contents = entries,
		slots = options.slots or InventoryLayout.LOOT_BAG_SLOTS,
		lifetime = LIFETIME,
		isBag = true,
		isOpen = options.isOpen,
		onOpened = function(player)
			local found = virions and Boosts.Apply(player, "Virions", virions)
			if found and PlayerInventory.AddMoney(player, "Virions", found, "Found on zombies") then
				PlayerInventory.Notify(player, "+" .. Currencies.Name(found, "Virions"), true)
			end
			for _, listener in ipairs(listeners) do
				task.spawn(listener, player)
			end
		end,
	})
end

function Drops.OnSearched(listener)
	table.insert(listeners, listener)
end

-- What a player leaves on the ground.
local function dropFrom(player, entries)
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	if not root then
		return
	end
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = { player.Character }
	params.RespectCanCollide = true
	local ahead = root.Position + root.CFrame.LookVector * Vector3.new(1, 0, 1) * DROP_DISTANCE
	local ground = workspace:Raycast(ahead, Vector3.yAxis * -DROP_DEPTH, params)
	Drops.Place(entries, ground and ground.Position or root.Position - Vector3.yAxis * 3, {
		isOpen = true,
		slots = InventoryLayout.CRATE_SLOTS,
	})
end

function Drops.Start()
	PlayerInventory.OnDropped(dropFrom)
	template = newTemplate()
	folder = Instance.new("Folder")
	folder.Name = "Drops"
	folder.Parent = workspace
end

return Drops
