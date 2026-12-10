--[[
	LootChest (ModuleScript, shared)

	One chest model for every rarity: only the colour of its glow changes. The model is
	ReplicatedStorage.LootChest (front facing -Z, pivot at the bottom centre).

		local chest = LootChest.New(Color3.fromRGB(255, 205, 70))
		chest:PivotTo(spawnCFrame)
		chest.Parent = workspace

		LootChest.SetColor(chest, newColor) -- Recolours an existing chest.

	SetColor changes the parts named "Glow" and every beam, particle and light inside.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local LootChest = {}

local TEMPLATE_NAME = "LootChest"
local WHITE = Color3.new(1, 1, 1)

function LootChest.SetColor(chest, color)
	for _, item in ipairs(chest:GetDescendants()) do
		if item:IsA("BasePart") then
			if item.Name == "Glow" then
				item.Color = color
			end
		elseif item:IsA("Beam") then
			-- The thin middle of the beam is paler, as if it were brighter.
			item.Color = ColorSequence.new(item.Name == "Core" and color:Lerp(WHITE, 0.4) or color)
		elseif item:IsA("ParticleEmitter") then
			item.Color = ColorSequence.new(color:Lerp(WHITE, 0.25))
		elseif item:IsA("Light") then
			item.Color = color
		end
	end
end

-- Returns a new chest, not parented yet.
function LootChest.New(color)
	local chest = ReplicatedStorage:WaitForChild(TEMPLATE_NAME):Clone()
	LootChest.SetColor(chest, color)
	return chest
end

return LootChest
