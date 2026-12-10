--[[
	Magazines (ModuleScript, server only)

	The shots in the weapons of the players, and reloading them with the ammo they carry. They
	have to keep the weapon in their hands until it is done.

		Magazines.Reload(player)         -- The player wants to reload what they hold.
		Magazines.Shoot(player, weapon)  -- Spends a shot of it. Returns whether they could.

	While one reloads, the attribute "Reloading" of their character is since when, in time of the
	server. With weapons that take the shots one by one, since when they are putting that one in.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local ItemCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ItemCatalog"))
local ItemUse = require(script.Parent.ItemUse)
local PlayerInventory = require(script.Parent.PlayerInventory)

local Magazines = {}

local reloads = {} -- [player] = { weapon, attack (of ItemCatalog), character, doneAt }

local function stop(player)
	local reload = reloads[player]
	if reload then
		reloads[player] = nil
		reload.character:SetAttribute("Reloading", nil)
	end
end

-- Whether there is room in the weapon and something to fill it with.
local function canFill(player, reload)
	return ItemCatalog.GetLoaded(reload.weapon) < reload.attack.magazine
		and PlayerInventory.Count(player, reload.attack.ammo) > 0
end

local function begin(reload)
	reload.doneAt = os.clock() + reload.attack.reload
	reload.character:SetAttribute("Reloading", workspace:GetServerTimeNow())
end

local function fill(player, reload)
	local oneByOne = reload.attack.oneByOne
	PlayerInventory.Load(player, reload.weapon, oneByOne and 1 or reload.attack.magazine)
	if oneByOne and canFill(player, reload) then
		begin(reload)
	else
		stop(player)
	end
end

local function update()
	local now = os.clock()
	for player, reload in pairs(reloads) do
		if player.Character ~= reload.character or ItemUse.GetReady(player) ~= reload.weapon then
			stop(player)
		elseif now >= reload.doneAt then
			fill(player, reload)
		end
	end
end

function Magazines.Reload(player)
	local weapon = ItemUse.GetReady(player)
	local attack = weapon and ItemCatalog.ITEMS[weapon.id].attack
	if not attack or not attack.magazine or reloads[player] then
		return
	end
	local reload = { weapon = weapon, attack = attack, character = player.Character }
	if canFill(player, reload) then
		reloads[player] = reload
		begin(reload)
	end
end

function Magazines.Shoot(player, weapon)
	local reload = reloads[player]
	if reload and not reload.attack.oneByOne then
		return false
	end
	stop(player)
	return PlayerInventory.Shoot(player, weapon)
end

function Magazines.Start()
	RunService.Heartbeat:Connect(update)
	Players.PlayerRemoving:Connect(stop)
end

return Magazines
