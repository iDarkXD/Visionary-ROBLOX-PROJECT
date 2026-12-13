-- Run in Studio's Edit command bar to create missing masters, preserving artist edits.
local storage = game:GetService("ReplicatedStorage")
local shared = storage.Shared
-- Load fresh copies so Studio's require cache cannot retain an older collection.
local scratch = Instance.new("Folder")
shared.ContainerArt:Clone().Parent = scratch
shared.FieldBoxes:Clone().Parent = scratch
local field = require(scratch.FieldBoxes)
local folder = storage:FindFirstChild("FieldBoxes")
if not folder then
	folder = Instance.new("Folder")
	folder.Name = "FieldBoxes"
	folder.Parent = storage
end

local created = {}
for kind in pairs(field.Names) do
	local name = field.ModelName(kind)
	if not folder:FindFirstChild(name) then
		local model = field.Build(kind)
		assert(model.Name == name and model.PrimaryPart == model.Hitbox)
		assert(model:HasTag("LootChest") and model.Lid:HasTag("ChestLid"))
		table.insert(created, model)
	end
end
scratch:Destroy()
for _, model in ipairs(created) do
	model.Parent = folder
end
return { created = #created, total = #folder:GetChildren() }
