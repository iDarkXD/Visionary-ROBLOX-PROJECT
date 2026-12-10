--[[
	Fights (ModuleScript, server only)

	Who is in a fight: from hurting something or being hurt by it, until some seconds go by or
	they get to the safe zone. Whoever leaves the game in the middle of one does not keep what
	they carry (see DeathLoot).

		Fights.Join(player)         -- Or nil, if they have just left.
		Fights.IsIn(player) -> boolean

	The attribute "FightEnds" of the player, for the Hud, is when it will be over, in time of the
	server.
]]

local Players = game:GetService("Players")

local TestWorld = require(script.Parent.TestWorld)

local Fights = {}

local SECONDS = 15 -- TODO: decision pending.
local CHECK_SECONDS = 0.5

local function isSafe(player)
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	return root ~= nil and TestWorld.IsSafePosition(root.Position)
end

function Fights.IsIn(player)
	return (player:GetAttribute("FightEnds") or 0) > workspace:GetServerTimeNow()
end

function Fights.Join(player)
	if player and not isSafe(player) then
		player:SetAttribute("FightEnds", workspace:GetServerTimeNow() + SECONDS)
	end
end

function Fights.Start()
	task.spawn(function()
		while true do
			task.wait(CHECK_SECONDS)
			for _, player in ipairs(Players:GetPlayers()) do
				if player:GetAttribute("FightEnds") and (isSafe(player) or not Fights.IsIn(player)) then
					player:SetAttribute("FightEnds", nil)
				end
			end
		end
	end)
end

return Fights
