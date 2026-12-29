-- Client, Play. Use copies of existing clips and a fake preload result.
local client = game.Players.LocalPlayer.PlayerScripts.Client
local isolated = Instance.new("Folder")
local module = client.PackAnimations:Clone()
module.Parent = isolated
local key = "Arma_AK_Recargar"
for _, group in ipairs({ "FirstPerson", "WeaponMotions" }) do
	local folder = Instance.new("Folder")
	folder.Name = group
	folder.Parent = isolated
	local clip = client[group][key]:Clone()
	clip.Parent = folder
	local copy = clip:Clone()
	copy.Name = "Test"
	copy.Parent = folder
end
local api = require(module)
local original = require(game.ReplicatedStorage.Shared.AnimationCatalog).ANIMATIONS[key]
local entries = { [key] = { id = 123, clip = "Test", length = original.length } }
local function success(ids) return { [ids[1]] = true } end
local result = api.Resolve(entries, success)
assert(result.ANIMATIONS[key].id == 123 and result.clips[key] == "Test", result.issues[1])
assert(result.names["rbxassetid://" .. original.id] == key and result.names["rbxassetid://123"] == key)
result.Restore(key)
assert(result.ANIMATIONS[key] == original and not result.clips[key])
result = api.Resolve(entries, function() return {} end)
assert(result.ANIMATIONS[key] == original and #result.issues == 1)
isolated.WeaponMotions.Test:Destroy()
result = api.Resolve(entries, success)
assert(result.ANIMATIONS[key] == original and #result.issues == 1)
isolated:Destroy()
assert(require(client.WeaponParts).Of(key).length == original.length)
return "pack animations OK"
