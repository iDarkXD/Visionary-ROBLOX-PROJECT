-- Keep the generated catalog intact. Reviewed local clips and the uploaded body
-- animation form one release unit, with the original timing and logical name.
local shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local provider = game:GetService("ContentProvider")
local base = require(shared:WaitForChild("AnimationCatalog")).ANIMATIONS
local pack = require(shared:WaitForChild("ContentPack"))
local first = script.Parent:WaitForChild("FirstPerson")
local motions = script.Parent:WaitForChild("WeaponMotions")

local function checkClip(folder, name, spec, info)
	local module = folder:FindFirstChild(spec.clip)
	if not module then return folder:FindFirstChild(name) == nil end
	local data = require(module)
	if data.length ~= info.length or data.loop ~= info.loop then return false end
	if folder == first then
		if not next(data.tracks) then return false end
		for _, keys in pairs(data.tracks) do
			if #keys == 0 then return false end
			for _, key in ipairs(keys) do
				if type(key[1]) ~= "number" or typeof(key[2]) ~= "CFrame" then return false end
			end
		end
	else
		if not next(data.pieces) or not next(data.moves) then return false end
	end
	return true
end

local function preload(ids)
	local ready, done = {}, false
	task.spawn(function()
		pcall(function()
			provider:PreloadAsync(ids, function(uri, status)
				ready[uri] = status == Enum.AssetFetchStatus.Success
			end)
		end)
		done = true
	end)
	local deadline = os.clock() + 5
	while not done and os.clock() < deadline do task.wait() end
	return ready
end

local function resolve(entries, fetch)
	fetch = fetch or preload
	local catalog = { ANIMATIONS = table.clone(base), clips = {}, issues = {}, names = {} }
	local pending, ids, counts = {}, {}, {}
	for name, info in pairs(base) do catalog.names["rbxassetid://" .. info.id] = name end
	for _, spec in pairs(entries) do
		if type(spec) == "table" and type(spec.id) == "number" and spec.id > 0 then
			counts[spec.id] = (counts[spec.id] or 0) + 1
		end
	end
	for name, spec in pairs(entries) do
		local info = base[name]
		local ok, valid = pcall(function()
			return info and spec.length == info.length and counts[spec.id] == 1
				and spec.id % 1 == 0 and not catalog.names["rbxassetid://" .. spec.id]
				and type(spec.clip) == "string" and spec.clip ~= "" and spec.clip ~= name
				and checkClip(first, name, spec, info) and checkClip(motions, name, spec, info)
		end)
		if ok and valid then
			local uri = "rbxassetid://" .. spec.id
			pending[uri] = name
			table.insert(ids, uri)
		else
			table.insert(catalog.issues, name .. ": incompatible animation or clips")
		end
	end
	local ready = #ids > 0 and fetch(ids) or {}
	for uri, name in pairs(pending) do
		if ready[uri] then
			local info = table.clone(base[name])
			info.id = entries[name].id
			catalog.ANIMATIONS[name] = info
			catalog.names[uri] = name
			catalog.clips[name] = entries[name].clip
		else
			table.insert(catalog.issues, name .. ": preload failed")
		end
	end
	function catalog.Restore(name)
		catalog.ANIMATIONS[name] = base[name]
		catalog.clips[name] = nil
	end
	return catalog
end

local catalog = resolve(pack.enabled and pack.animations or {}, preload)
for _, issue in ipairs(catalog.issues) do warn("[ContentPack] " .. issue) end
catalog.Resolve = resolve
return catalog
