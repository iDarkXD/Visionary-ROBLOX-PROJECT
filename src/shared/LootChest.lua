--[[
	LootChest (ModuleScript, shared)

	The chests that hold loot. Each rarity says in ItemCatalog which model it uses and its
	colour: from Common to Legendary they share one and only the glow changes; the rarities
	above have their own. The models are in ReplicatedStorage (front facing -Z, pivot at the
	bottom centre).

		local chest = LootChest.ForRarity("Epic")
		chest:PivotTo(spawnCFrame)
		chest.Parent = workspace

		LootChest.SetColor(chest, newColor) -- Recolours an existing chest.

	A chest made with ForRarity can be opened by players: see Crates, on the server, which puts a
	ProximityPrompt in its Hitbox. That prompt says the name of the crate (ObjectText) and whether
	there is something inside (Enabled).

	SetColor changes the parts named "Glow" and every beam, particle and light inside, except
	those named "Accent". The floating pieces are moved by ChestEffects, on each client.
]]

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ItemCatalog = require(script.Parent:WaitForChild("ItemCatalog"))

local LootChest = {}

-- Chests players can open have this tag, and their rarity in the attribute "Rarity".
LootChest.TAG = "LootChest"
LootChest.SEARCH_DISTANCE = 20 -- Studs from a player to a chest that they can open from the inventory.

local DEFAULT_TEMPLATE = "LootChest"
local WHITE = Color3.new(1, 1, 1)

function LootChest.SetColor(chest, color)
	for _, item in ipairs(chest:GetDescendants()) do
		if item.Name == "Accent" then
			continue
		elseif item:IsA("BasePart") then
			if item.Name == "Glow" then
				item.Color = color
			end
		elseif item:IsA("Beam") then
			-- The thin middle of the beam is paler, as if it were brighter.
			item.Color = ColorSequence.new(item.Name == "Core" and color:Lerp(WHITE, 0.4) or color)
		elseif item:IsA("ParticleEmitter") then
			item.Color = ColorSequence.new(color:Lerp(WHITE, 0.25))
		elseif item:IsA("Light") then
			item.Color = color
		end
	end
end

-- Returns a new chest of that colour, not parented yet.
function LootChest.New(color, template)
	local chest = ReplicatedStorage:WaitForChild(template or DEFAULT_TEMPLATE):Clone()
	LootChest.SetColor(chest, color)
	return chest
end

-- Returns a new chest of that rarity (a name in ItemCatalog.RARITIES), not parented yet.
function LootChest.ForRarity(rarity)
	local info = ItemCatalog.RARITIES[rarity]
	assert(info, "Unknown rarity: " .. tostring(rarity))
	local chest = LootChest.New(info.color, info.chest)
	chest:SetAttribute("Rarity", rarity)
	CollectionService:AddTag(chest, LootChest.TAG)
	return chest
end

-- Turns the light of a chest on, or off once there is nothing left inside.
function LootChest.SetLit(chest, lit)
	for _, item in ipairs(chest:GetDescendants()) do
		if item:IsA("Beam") or item:IsA("ParticleEmitter") or item:IsA("Light") then
			item.Enabled = lit
		elseif item:IsA("BasePart") and (item.Name == "Glow" or item.Name == "Accent" or item.Name == "Wing") then
			item.Material = lit and Enum.Material.Neon or Enum.Material.SmoothPlastic
		end
	end
end

return LootChest
