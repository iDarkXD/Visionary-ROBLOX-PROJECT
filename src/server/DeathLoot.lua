--[[
	DeathLoot (ModuleScript, server only)

	Whoever dies outside the safe zone drops everything they carried in a chest, for anybody to
	loot. It shines in the colour of the best item inside. The same goes for whoever leaves the
	game in the middle of a fight (see Fights).
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Assets = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("AssetRegistry"))

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local LootChest = require(Shared:WaitForChild("LootChest"))
local Crates = require(script.Parent.Crates)
local Fights = require(script.Parent.Fights)
local PlayerInventory = require(script.Parent.PlayerInventory)
local TestWorld = require(script.Parent.TestWorld)

local DeathLoot = {}

local LIFETIME = 300 -- Seconds. TODO: decision pending.
local CHEST_SCALE = 0.8
local EMBLEM, EMBLEM_SCALE, EMBLEM_HEIGHT = "DeathToken", 0.8, 3.2 -- Floats above the chest.
local DROP_DISTANCE = 500
local FALL_SECONDS = 1.3 -- What the body takes to fall: the chest comes out after that.
local TRACK_SECONDS = 0.5

local lastGround = {} -- [player] = the last solid ground they were on, for those who fall into the void.
local folder

local function groundBelow(position, distance)
	local params = RaycastParams.new()
	params.RespectCanCollide = true
	local characters = {}
	for _, player in ipairs(Players:GetPlayers()) do
		table.insert(characters, player.Character)
	end
	params.FilterDescendantsInstances = characters
	local hit = workspace:Raycast(position, Vector3.new(0, -distance, 0), params)
	return hit and hit.Position
end

local function rootOf(character)
	return character and character:FindFirstChild("HumanoidRootPart")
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

local function addEmblem(chest)
	local template = Assets.Get("ItemModels", EMBLEM)
	if not template then
		return
	end
	local emblem = template:Clone()
	emblem:ScaleTo(EMBLEM_SCALE)
	emblem:PivotTo(chest:GetPivot() * CFrame.new(0, EMBLEM_HEIGHT, 0))
	emblem:SetAttribute("Spin", 60)
	emblem:SetAttribute("Bob", 0.15)
	CollectionService:AddTag(emblem, "ChestPiece")
	emblem.Parent = chest
end

-- To be called when a character dies or disappears. Yields.
function DeathLoot.Drop(player, character)
	local root = rootOf(character)
	local ground = root and groundBelow(root.Position, DROP_DISTANCE) or lastGround[player]
	if ground and TestWorld.IsSafePosition(ground + Vector3.yAxis) then
		PlayerInventory.CloseVault(player)
		return -- They keep it all.
	end
	local yaw = root and select(2, root.CFrame:ToOrientation()) or 0
	local entries = PlayerInventory.Empty(player)
	if #entries == 0 or not ground then
		return
	end

	task.wait(FALL_SECONDS)
	local rarity = bestRarity(entries)
	local chest = LootChest.New(ItemCatalog.RARITIES[rarity].color)
	chest.Name = "DeathLoot"
	chest:SetAttribute("Rarity", rarity)
	chest:ScaleTo(CHEST_SCALE)
	chest:PivotTo(CFrame.new(ground) * CFrame.Angles(0, yaw, 0))
	addEmblem(chest)
	chest.Parent = folder
	Crates.Place(chest, { title = player.DisplayName .. "'s Loot", contents = entries, lifetime = LIFETIME })
end

function DeathLoot.Start()
	folder = Instance.new("Folder")
	folder.Name = "DeathLoot"
	folder.Parent = workspace

	PlayerInventory.OnLeaving(function(player)
		if Fights.IsIn(player) then
			task.spawn(DeathLoot.Drop, player, player.Character)
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		task.wait() -- It is needed until they have dropped it all.
		lastGround[player] = nil
	end)
	task.spawn(function()
		while true do
			task.wait(TRACK_SECONDS)
			for _, player in ipairs(Players:GetPlayers()) do
				local root = rootOf(player.Character)
				local ground = root and groundBelow(root.Position, 10)
				if ground then
					lastGround[player] = ground
				end
			end
		end
	end)
end

return DeathLoot
