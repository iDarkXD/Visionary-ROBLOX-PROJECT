-- Server, Play. Temporary isolated tree; no changes to real templates.
local storage = game.ReplicatedStorage
local shared = storage.Shared
local Assets = require(shared.AssetRegistry)
local function add(parent, class, name)
	local node = Instance.new(class)
	node.Name = name
	node.Parent = parent
	return node
end
local root = Instance.new("Folder")
local old = storage.ItemModels.AK47:Clone()
old.Parent = add(root, "Folder", "ItemModels")
local release = add(add(root, "Folder", "AssetPacks"), "Folder", "test")
local config = { enabled = false, version = "test", assets = {
	ItemModels = { AK47 = { name = "new", required = { "Magazine" } } },
} }
local registry = Assets.new(root, config)
assert(#registry.Audit() == 1)
local fresh = old:Clone()
fresh.Name = "new"
fresh.Parent = add(release, "Folder", "ItemModels")
assert(registry.Get("ItemModels", "AK47") == old)
config.enabled = true
assert(#registry.Audit() == 0 and registry.Get("ItemModels", "AK47") == fresh)
fresh.Parent = nil
assert(registry.Get("ItemModels", "AK47") == old)
fresh.Parent = release.ItemModels
for _, part in ipairs(fresh:GetDescendants()) do
	if part.Name == "Magazine" then part:Destroy() end
end
assert(registry.Get("ItemModels", "AK47") == old)
config.assets.Skins = { Test = { name = "Finish" } }
local skin = add(add(release, "Folder", "Skins"), "Folder", "Finish")
assert(#registry.Audit() == 2)
for _, name in ipairs({"Wood", "Metal", "Polymer"}) do add(skin, "SurfaceAppearance", name) end
assert(registry.Get("Skins", "Test") == skin)
config.assets.WornModels = { Jacket = { name = "J" } }
local coat = add(add(release, "Folder", "WornModels"), "Model", "J")
local part = add(coat, "Part", "Fabric")
assert(not registry.Get("WornModels", "Jacket"))
part:SetAttribute("Limb", "UpperTorso")
local scriptAsset = add(coat, "ModuleScript", "Unexpected")
assert(not registry.Get("WornModels", "Jacket"))
scriptAsset:Destroy()
assert(registry.Get("WornModels", "Jacket") == coat)
root:Destroy()
local held = assert(require(shared.HeldItem).New("AK47"))
local icon = assert(require(shared.WeaponLook).New("AK47"))
assert(held:FindFirstChild("Magazine", true) and icon:FindFirstChild("Magazine", true))
held:Destroy()
icon:Destroy()
return "content pack OK"
