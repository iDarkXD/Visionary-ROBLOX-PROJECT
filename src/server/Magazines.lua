--[[
	Magazines (ModuleScript, server only)

	The shots in the weapons of the players, and reloading them with the ammo they carry. They
	have to keep the weapon in their hands until it is done.

		Magazines.Reload(player)         -- The player wants to reload what they hold.
		Magazines.Shoot(player, weapon)  -- Spends a shot of it, but not in the shooting range.
		                                    Returns whether they could.

	While one reloads, the attribute "Reloading" of their character is since when, in time of the
	server. With weapons that take the shots one by one, since when they are putting that one in.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Perks = require(Shared:WaitForChild("Perks"))
local ItemUse = require(script.Parent.ItemUse)
local PlayerInventory = require(script.Parent.PlayerInventory)
local ShootingRange = require(script.Parent.ShootingRange)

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
	return ItemCatalog.GetLoaded(reload.weapon) < Perks.Magazine(player, reload.attack)
		and PlayerInventory.Count(player, reload.attack.ammo) > 0
end

local function begin(player, reload)
	reload.doneAt = os.clock() + Perks.ReloadSeconds(player, reload.attack)
	reload.character:SetAttribute("Reloading", workspace:GetServerTimeNow())
end

local function fill(player, reload)
	local oneByOne = reload.attack.oneByOne
	PlayerInventory.Load(player, reload.weapon, oneByOne and 1 or Perks.Magazine(player, reload.attack))
	if oneByOne and canFill(player, reload) then
		begin(player, reload)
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
		begin(player, reload)
	end
end

function Magazines.Shoot(player, weapon)
	local reload = reloads[player]
	if reload and not reload.attack.oneByOne then
		return false
	end
	stop(player)
	if ShootingRange.IsIn(player) then
		return ItemCatalog.GetLoaded(weapon) > 0
	end
	return PlayerInventory.Shoot(player, weapon)
end

function Magazines.Start()
	RunService.Heartbeat:Connect(update)
	Players.PlayerRemoving:Connect(stop)
end

return Magazines
