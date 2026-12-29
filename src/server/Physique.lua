--[[
	Physique (ModuleScript, server only)

	What the skills and traits of the players do to their bodies (see Perks and TraitCatalog): the health
	that they have, how it comes back, and how high they jump. How they move otherwise is in Movement, on the client.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterPlayer = game:GetService("StarterPlayer")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Perks = require(Shared:WaitForChild("Perks"))
local TraitCatalog = require(Shared:WaitForChild("TraitCatalog"))
local Fights = require(script.Parent.Fights)

local Tree = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Mutations"))
local Physique = {}

local HEALTH = 100

local function update(player)
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	if not humanoid or humanoid.Health <= 0 then
		return
	end
	local jump = 1 + Perks.Share(player, "High Jump") + TraitCatalog.Share(player, "Agility") + (Tree.Has(player, 3, 2) and 0.2 or 0)
	humanoid.JumpHeight = StarterPlayer.CharacterJumpHeight * jump
	if humanoid.UseJumpPower then humanoid.JumpPower = StarterPlayer.CharacterJumpPower * math.sqrt(jump) end
	local most = HEALTH * (1 + (Tree.Has(player, 5, 1) and 0.2 or 0) + Perks.Share(player, "Tough") + TraitCatalog.Share(player, "Health"))
	most = math.max(most, player.Character:GetAttribute("OpsHealth") or 0)
	if humanoid.MaxHealth ~= most then
		local share = humanoid.Health / humanoid.MaxHealth
		humanoid.MaxHealth = most
		humanoid.Health = share * most
	end
end

Physique.Refresh = update

local function watchPlayer(player)
	player.CharacterAdded:Connect(function(character)
		character:WaitForChild("Humanoid", 10)
		update(player)
	end)
	-- Of the two, the last one to change (see Skills).
	player:GetAttributeChangedSignal("MutationPath"):Connect(function() update(player) end)
	player:GetAttributeChangedSignal("Skills"):Connect(function()
		task.defer(update, player)
	end)
	player:GetAttributeChangedSignal("Class"):Connect(function()
		update(player)
	end)
	for _, id in ipairs({ "Agility", "Health" }) do
		player:GetAttributeChangedSignal(TraitCatalog.ATTRIBUTE .. id):Connect(function()
			update(player)
		end)
	end
	update(player)
end

local function regrow()
	for _, player in ipairs(Players:GetPlayers()) do
		local health = Perks.Of(player, "Regrowth")
		local humanoid = health > 0 and player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		if humanoid and humanoid.Health > 0 and not Fights.IsIn(player) then
			humanoid.Health = math.min(humanoid.MaxHealth, humanoid.Health + health)
		end
	end
end

function Physique.Start()
	Players.PlayerAdded:Connect(watchPlayer)
	for _, player in ipairs(Players:GetPlayers()) do
		watchPlayer(player)
	end
	task.spawn(function()
		while true do
			task.wait(1)
			regrow()
		end
	end)
end

return Physique
