--[[
	Water (ModuleScript, server only)

	Bottles that are drunk are kept, empty (items with `empties`, see SupplyCatalog), and an empty
	one is filled at the water of the terrain, a river or a lake, standing in it or at its edge
	(items with `use.fill`: what it becomes). That water is dirty: boil it at a campfire, or purify
	it (see CraftCatalog).

		Water.Start()
		Water.IsNear(position) -> whether there is water of the terrain at hand there
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ItemCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ItemCatalog"))
local ItemUse = require(script.Parent.ItemUse)
local PlayerInventory = require(script.Parent.PlayerInventory)

local Water = {}

local RESOLUTION = 4 -- Of the terrain's voxels.
local REACH = 6 -- Studs around them, sideways.
local BELOW, ABOVE = 6, 2 -- Studs under and over the middle of their body.
local NOT_NEAR = "There is no water here: find a river or a lake"

local function rootOf(player)
	return player.Character and player.Character:FindFirstChild("HumanoidRootPart")
end

function Water.IsNear(position)
	local low = position - Vector3.new(REACH, BELOW, REACH)
	local high = position + Vector3.new(REACH, ABOVE, REACH)
	local region = Region3.new(low, high):ExpandToGrid(RESOLUTION)
	-- With shorelines, water shares its voxels with the ground: it has a channel of its own.
	local channels = workspace.Terrain:ReadVoxelChannels(region, RESOLUTION, { "LiquidOccupancy" })
	local liquid, size = channels.LiquidOccupancy, channels.Size
	for x = 1, size.X do
		for y = 1, size.Y do
			for z = 1, size.Z do
				if liquid[x][y][z] > 0 then
					return true
				end
			end
		end
	end
	return false
end

local function giveOne(player, itemId)
	PlayerInventory.GiveAll(player, { { id = itemId, amount = 1 } })
end

function Water.Start()
	ItemUse.AddCheck(function(player, _, use)
		if not use.fill then
			return true
		end
		local root = rootOf(player)
		return root ~= nil and Water.IsNear(root.Position), NOT_NEAR
	end)
	ItemUse.OnUsed(function(player, itemId, use)
		if use.fill then
			local root = rootOf(player)
			-- They may have walked away while filling it: then it stays empty.
			giveOne(player, (root and Water.IsNear(root.Position)) and use.fill or itemId)
		end
		local empties = ItemCatalog.ITEMS[itemId].empties
		if empties then
			giveOne(player, empties)
		end
	end)
end

return Water
