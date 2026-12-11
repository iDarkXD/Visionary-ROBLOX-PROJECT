--[[
	Senses (ModuleScript, client only)

	What some skills let the player see through the walls (see Perks): the zombies near them, and the
	crates and bags.

		Senses.Start(isPlaying)  -- isPlaying() -> boolean: they are in the world.
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local LootChest = require(Shared:WaitForChild("LootChest"))
local Perks = require(Shared:WaitForChild("Perks"))

local Senses = {}

local CHECK_SECONDS = 0.3
local METERS = 0.28 -- In a stud.
local FILL, OUTLINE = 0.85, 0.15 -- Transparencies.
local ZOMBIE = Color3.fromRGB(196, 96, 255)

local player = Players.LocalPlayer
local shown = {} -- [model] = its Highlight

local function isAlive(zombie)
	local humanoid = zombie:FindFirstChildOfClass("Humanoid")
	return humanoid ~= nil and humanoid.Health > 0
end

-- Something is left inside.
local function isFull(chest)
	local prompt = chest:FindFirstChildWhichIsA("ProximityPrompt", true)
	return prompt ~= nil and prompt.Enabled
end

local function colorOfChest(chest)
	local rarity = ItemCatalog.RARITIES[chest:GetAttribute("Rarity")]
	return rarity and rarity.color
end

-- What each skill shows: things with a tag.
local SKILLS = {
	{ perk = "Tracker", tag = "Zombie", isShown = isAlive, colorOf = function()
		return ZOMBIE
	end },
	{ perk = "Pathfinder", tag = LootChest.TAG, isShown = isFull, colorOf = colorOfChest },
}

local function newHighlight(model, color)
	local highlight = Instance.new("Highlight")
	highlight.Name = "VisionarySense"
	highlight.Adornee = model
	highlight.DepthMode = Enum.HighlightDepthMode.AlwaysOnTop
	highlight.FillColor, highlight.OutlineColor = color, color
	highlight.FillTransparency, highlight.OutlineTransparency = FILL, OUTLINE
	highlight.Parent = model
	return highlight
end

local function update(position)
	local seen = {}
	for _, skill in ipairs(SKILLS) do
		local distance = Perks.Of(player, skill.perk) / METERS
		for _, model in ipairs(position and distance > 0 and CollectionService:GetTagged(skill.tag) or {}) do
			local color = model:IsDescendantOf(workspace) and skill.colorOf(model)
			if color and (model:GetPivot().Position - position).Magnitude < distance and skill.isShown(model) then
				seen[model] = true
				shown[model] = shown[model] or newHighlight(model, color)
			end
		end
	end
	for model, highlight in pairs(shown) do
		if not seen[model] then
			highlight:Destroy()
			shown[model] = nil
		end
	end
end

function Senses.Start(isPlaying)
	task.spawn(function()
		while true do
			task.wait(CHECK_SECONDS)
			local root = isPlaying() and player.Character:FindFirstChild("HumanoidRootPart")
			update(root and root.Position)
		end
	end)
end

return Senses
