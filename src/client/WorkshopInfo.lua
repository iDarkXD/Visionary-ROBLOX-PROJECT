--[[
	WorkshopInfo (ModuleScript, client only)

	What the pages of WorkshopMenu have in common: what the player can work on, and how a weapon
	or a piece of gear is written down.

		WorkshopInfo.Workpieces(state, station) -> a list of { key, entry, container, slot }
			-- What the player carries (or wears) that can be worked on at that station.
		WorkshopInfo.Carried(state, test) -> the same, of what they carry, for which test(entry) is true
		WorkshopInfo.Worn(state, test)    -> the same, of what they carry or wear
		WorkshopInfo.Stats(entry, compared?) -> rich text with its numbers; with another entry,
			-- those that would change, in green if better.
		WorkshopInfo.Cost(needs, virions) -> rich text, in red what the player does not have
		WorkshopInfo.CanPay(needs, virions) -> whether they have it all
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CraftCatalog = require(Shared:WaitForChild("CraftCatalog"))
local Currencies = require(Shared:WaitForChild("Currencies"))
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local WeaponBuild = require(Shared:WaitForChild("WeaponBuild"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local WorkshopInfo = {}

local CARRIED = { "Hotbar", table.unpack(InventoryLayout.STORAGE) }
local GOOD, BAD = Color3.fromRGB(110, 230, 120), UiKit.WARNING

local player = Players.LocalPlayer

local function collect(state, containers, test)
	local list = {}
	for _, container in ipairs(containers) do
		for slot, entry in ipairs(state and state[container] or {}) do
			if entry and test(entry) then
				table.insert(list, { key = ("%s:%d:%s"):format(container, slot, entry.id), entry = entry, container = container, slot = slot })
			end
		end
	end
	return list
end

function WorkshopInfo.Carried(state, test)
	return collect(state, CARRIED, test)
end

function WorkshopInfo.Worn(state, test)
	local containers = table.clone(CARRIED)
	table.insert(containers, 1, "Equipment")
	return collect(state, containers, test)
end

function WorkshopInfo.Workpieces(state, station)
	return WorkshopInfo.Worn(state, function(entry)
		return CraftCatalog.Assembles(station, entry.id)
	end)
end

local function colored(text, color)
	return ('<font color="#%s">%s</font>'):format(color:ToHex(), text)
end

-- name, field, how it is written, and whether more is better.
local WEAPON_STATS = {
	{ "Damage", "damage", function(v) return ("%.0f"):format(v) end, true },
	{ "Rate", "seconds", function(v) return ("%.0f/min"):format(60 / v) end, false },
	{ "Reach", "reach", function(v) return ("%.0f"):format(v) end, true },
	{ "Magazine", "magazine", function(v) return ("%d"):format(v) end, true },
	{ "Reload", "reload", function(v) return ("%.2fs"):format(v) end, false },
	{ "Hip-fire", "spread", function(v) return ("%.2f"):format(v) end, false },
	{ "Recoil", "recoil", function(v) return ("%.2f"):format(v) end, false },
	{ "Penetration", "penetration", function(v) return ("%.1f"):format(v) end, true },
	{ "Bullet speed", "velocity", function(v) return ("%.0f"):format(v) end, true },
	{ "Aim time", "aimTime", function(v) return ("%.2fs"):format(v) end, false },
	{ "Mobility", "mobility", function(v) return ("%.0f%%"):format(v * 100) end, true },
	{ "Zoom", "zoom", function(v) return ("%.1fx"):format(v) end, true },
}

local function gearStats(entry, compared)
	local lines = {}
	local function line(name, value, other)
		local text = ("%s  %s"):format(name, value)
		if other and other ~= value then
			text ..= "  →  " .. colored(tostring(other), other > value and GOOD or BAD)
		end
		table.insert(lines, text)
	end
	line("Armor", WeaponBuild.GetArmor(entry), compared and WeaponBuild.GetArmor(compared))
	line("Pockets", WeaponBuild.GetPockets(entry), compared and WeaponBuild.GetPockets(compared))
	line("Holds (kg)", WeaponBuild.GetHolds(entry) / 1000, compared and WeaponBuild.GetHolds(compared) / 1000)
	return table.concat(lines, "\n")
end

-- Its tier, if it has, and then the rest.
local function withTier(entry, text)
	if not ItemCatalog.HasTiers(entry.id) then
		return text
	end
	local _, rarity = ItemCatalog.TierRarity(entry)
	return colored(ItemCatalog.TierName(entry), rarity.color) .. "\n" .. text
end

function WorkshopInfo.Stats(entry, compared)
	local attack = ItemCatalog.GetAttack(entry)
	if not attack or not attack.damage then
		return withTier(entry, gearStats(entry, compared))
	end
	local other = compared and ItemCatalog.GetAttack(compared)
	local lines = {}
	for _, stat in ipairs(WEAPON_STATS) do
		local name, field, write, moreIsBetter = table.unpack(stat)
		local value = attack[field] or (field == "zoom" and 1 or nil)
		if value then
			local text = ("%s  %s"):format(name, write(value))
			local new = other and (other[field] or (field == "zoom" and 1 or nil))
			if new and math.abs(new - value) > 1e-3 then
				text ..= "  →  " .. colored(write(new), (new > value) == moreIsBetter and GOOD or BAD)
			end
			table.insert(lines, text)
		end
	end
	if attack.quiet or (other and other.quiet) then
		table.insert(lines, (attack.quiet and "Quiet" or colored("Quiet", GOOD)))
	end
	return withTier(entry, table.concat(lines, "\n"))
end

function WorkshopInfo.Cost(needs, virions)
	local parts = {}
	for _, need in ipairs(needs) do
		local have = InventoryClient.Count(need.id)
		local text = ("%d %s (%d)"):format(need.amount, ItemCatalog.ITEMS[need.id].name, have)
		table.insert(parts, have >= need.amount and text or colored(text, BAD))
	end
	if (virions or 0) > 0 then
		local text = Currencies.Name(virions, "Virions")
		table.insert(parts, (player:GetAttribute("Virions") or 0) >= virions and text or colored(text, BAD))
	end
	return table.concat(parts, "  ·  ")
end

function WorkshopInfo.CanPay(needs, virions)
	for _, need in ipairs(needs) do
		if InventoryClient.Count(need.id) < need.amount then
			return false
		end
	end
	return (player:GetAttribute("Virions") or 0) >= (virions or 0)
end

return WorkshopInfo
