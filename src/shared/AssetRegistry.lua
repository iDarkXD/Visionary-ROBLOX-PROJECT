-- The imported tree contains data only. Never require anything from AssetPacks.
local storage = game:GetService("ReplicatedStorage")
local pack = require(script.Parent.ContentPack)
local rest = require(script.Parent.Body).REST
local weapons = require(script.Parent:WaitForChild("Kit"):WaitForChild("WeaponData"))
local classic = { Torso = true, ["Left Arm"] = true, ["Right Arm"] = true,
	["Left Leg"] = true, ["Right Leg"] = true }
local groups = { ItemModels = true, WornModels = true, WeaponAccessories = true,
	GearUpgrades = true, Skins = true }

local function child(parent, key)
	return parent and parent:FindFirstChild(key)
end

local function check(group, key, asset, spec, original)
	if not asset then return "missing asset" end
	if not asset.Archivable then return "not cloneable" end
	local parts = {}
	for _, obj in ipairs(asset:GetDescendants()) do
		if obj:IsA("LuaSourceContainer") or not obj.Archivable then
			return "script or non-cloneable descendant"
		end
		if obj:IsA("BasePart") then
			parts[obj.Name] = true
			if group == "WornModels" then
				local limb = obj:GetAttribute("Limb")
				if not (rest[limb] or classic[limb]) then return "invalid Limb on " .. obj.Name end
			end
		end
	end
	if group == "Skins" then
		if not asset:IsA("Folder") then return "expected skin folder" end
		for _, material in ipairs({ "Wood", "Metal", "Polymer" }) do
			local look = child(asset, material)
			if not look or not look:IsA("SurfaceAppearance") then return "missing " .. material end
		end
	else
		if not asset:IsA("Model") or not next(parts) then return "expected model with parts" end
		local kit = group == "ItemModels" and weapons[key]
		if kit then
			for _, pieces in pairs(kit.parts) do
				for _, piece in ipairs(pieces) do
					if not parts[piece] and (not original or original:FindFirstChild(piece, true)) then
						return "missing kit part " .. piece
					end
				end
			end
		end
		if type(spec.required or {}) ~= "table" then return "invalid required list" end
		for _, name in ipairs(spec.required or {}) do
			if not parts[name] then return "missing part " .. tostring(name) end
		end
	end
end

local function new(root, config)
	local registry, cache = {}, {}
	local function candidate(group, key, spec, original)
		if not groups[group] or type(spec) ~= "table" or type(spec.name) ~= "string"
			or spec.name == "" or type(config.version) ~= "string" or config.version == "" then
			return nil, "invalid mapping or version"
		end
		local version = child(child(root, "AssetPacks"), config.version)
		local asset = child(child(version, group), spec.name)
		local reason = check(group, key, asset, spec, original)
		if reason then return nil, reason end
		return asset
	end

	function registry.Get(group, key)
		local original = child(child(root, group), key)
		local entries = config.enabled and config.assets[group]
		local spec = entries and entries[key]
		if not spec then return original end
		local slot = group .. "/" .. key
		local found = cache[slot]
		if found and found:IsDescendantOf(root) then return found end
		local asset = candidate(group, key, spec, original)
		cache[slot] = asset
		return asset or original
	end

	-- Also checks staged (disabled) releases without changing the selected templates.
	function registry.Audit()
		local issues = {}
		for group, entries in pairs(config.assets) do
			for key, spec in pairs(entries) do
				local _, reason = candidate(group, key, spec, child(child(root, group), key))
				if reason then table.insert(issues, group .. "/" .. key .. ": " .. reason) end
			end
		end
		table.sort(issues)
		return issues
	end
	return registry
end

local registry = new(storage, pack)
registry.new = new
if pack.enabled and game:GetService("RunService"):IsServer() then
	for _, issue in ipairs(registry.Audit()) do warn("[ContentPack] " .. issue) end
end
return registry
