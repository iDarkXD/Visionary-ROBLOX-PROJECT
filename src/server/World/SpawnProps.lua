local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local FieldBoxes = require(Shared:WaitForChild("FieldBoxes"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local LootChest = require(Shared:WaitForChild("LootChest"))
local SHOWCASE_DISTANCE = 26
local SHOWCASE_SPACING = 8
-- Where the vault goes, from the spawn, if the map does not have one of its own.
local VAULT_TAG = "Vault"
local VAULT_PLACE = CFrame.new(-22, 0, 0) * CFrame.Angles(0, -math.pi / 2, 0)

-- Moves a spot near the spawn down to the ground.
local function onGround(spot)
	local ground = workspace:Raycast(spot.Position + Vector3.new(0, 10, 0), Vector3.new(0, -30, 0))
	return ground and spot.Rotation + ground.Position or spot
end

local function placeVault(spawn, parent)
	for _, vault in ipairs(CollectionService:GetTagged(VAULT_TAG)) do
		if vault:IsDescendantOf(workspace) then
			return
		end
	end
	local template = ReplicatedStorage:FindFirstChild("Vault")
	if not template then
		warn("TestWorld: ReplicatedStorage has no Vault model (see tools/VaultBuilder.lua).")
		return
	end
	local vault = template:Clone()
	vault:PivotTo(onGround(spawn.CFrame * VAULT_PLACE))
	CollectionService:AddTag(vault, VAULT_TAG)
	vault.Parent = parent
end

local function showChests(origin, parent)
	local count = 0
	for _ in pairs(ItemCatalog.RARITIES) do
		count += 1
	end
	for name, rarity in pairs(ItemCatalog.RARITIES) do
		if ReplicatedStorage:FindFirstChild(rarity.chest) then
			local x = (rarity.order - (count + 1) / 2) * SHOWCASE_SPACING
			local chest = LootChest.ForRarity(name)
			chest.Name = name .. "Chest"
			-- Chests face -Z: turned around, they face whoever spawns.
			chest:PivotTo(onGround(origin * CFrame.new(x, 0, -SHOWCASE_DISTANCE)) * CFrame.Angles(0, math.pi, 0))
			chest.Parent = parent
		else
			warn(("TestWorld: ReplicatedStorage has no %s model."):format(rarity.chest))
		end
	end
end

local function showcase(spawn, world)
	local origin = spawn.CFrame
	local town = workspace:FindFirstChild("Town")
	if town and spawn:IsDescendantOf(town) and town:FindFirstChild("ArrivalPlaza") then
		origin *= CFrame.new(-20, 0, 7) * CFrame.Angles(0, math.pi / 2, 0)
	end
	showChests(origin, world)
	-- Field cases have their own row, closer to the player than the rarity showcase.
	for i, kind in ipairs({ "WeaponLocker", "AmmoLocker", "Supply", "Airdrop", "Ammo", "Drawers", "Trashcan" }) do
		local box = FieldBoxes.New(kind)
		local spot = origin * CFrame.new((i - 4) * 5.8, 0, -15)
		box:PivotTo(onGround(spot) * CFrame.Angles(0, math.pi, 0))
		box.Parent = world
	end
end

return {
	placeVault = placeVault,
	showcase = showcase,
}
