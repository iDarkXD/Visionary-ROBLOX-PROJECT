--[[
	Avatar (ModuleScript, server only)

	Gives everybody an R6 body, whatever the avatar of their Roblox account is, with their own
	colours, face, clothes and accessories. The body shapes of the account are left out: all
	bodies are the same, so that what is worn over them (see Wardrobe) fits everybody.

		Avatar.Start()    -- Yields. Characters loaded from then on are R6.
		Avatar.NewBody()  -- A bare R6 body, for enemies. Not parented.
]]

local Players = game:GetService("Players")
local StarterPlayer = game:GetService("StarterPlayer")

local Ragdoll = require(script.Parent.Ragdoll)

local Avatar = {}

-- What is left out of the account's avatar.
local SHAPES = { "Head", "Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg" }
-- Of the body, until the account's own arrive.
local SKIN = Color3.fromRGB(204, 154, 120)
local CLOTHES = { Torso = Color3.fromRGB(74, 82, 90), ["Left Leg"] = Color3.fromRGB(52, 54, 60), ["Right Leg"] = Color3.fromRGB(52, 54, 60) }

local RETRY_SECONDS = 2

local template
local looks = {} -- [player] = HumanoidDescription

-- Nobody can come into the world without it, so it does not give up.
local function loadBody()
	while true do
		local ok, body = pcall(function()
			return Players:CreateHumanoidModelFromDescriptionAsync(Instance.new("HumanoidDescription"), Enum.HumanoidRigType.R6)
		end)
		if ok then
			return body
		end
		warn("Avatar: could not make the body: " .. tostring(body))
		task.wait(RETRY_SECONDS)
	end
end

local function makeTemplate()
	local body = loadBody()
	local humanoid = body:FindFirstChildOfClass("Humanoid")
	humanoid.UseJumpPower = StarterPlayer.CharacterUseJumpPower
	humanoid.JumpHeight = StarterPlayer.CharacterJumpHeight
	humanoid.BreakJointsOnDeath = false -- See Ragdoll.
	for _, item in ipairs(body:GetDescendants()) do
		if item:IsA("LuaSourceContainer") or item:IsA("BodyColors") then
			item:Destroy()
		elseif item:IsA("BasePart") then
			item.Color = CLOTHES[item.Name] or SKIN
			item.Material = Enum.Material.SmoothPlastic
		end
	end
	return body
end

local function lookOf(player)
	if not looks[player] then
		local look = Players:GetHumanoidDescriptionFromUserIdAsync(math.max(1, player.CharacterAppearanceId))
		for _, shape in ipairs(SHAPES) do
			look[shape] = 0
		end
		looks[player] = look
	end
	return looks[player]
end

local function dress(player, character)
	local humanoid = character:WaitForChild("Humanoid", 10)
	if not humanoid or humanoid.RigType ~= Enum.HumanoidRigType.R6 then
		return
	end
	local ok, problem = pcall(function()
		humanoid:ApplyDescriptionAsync(lookOf(player))
	end)
	if not ok then
		warn(("Avatar: %s keeps the plain body: %s"):format(player.Name, tostring(problem)))
	end
end

local function watchPlayer(player)
	player.CharacterAdded:Connect(function(character)
		task.spawn(Ragdoll.Watch, character)
		dress(player, character)
	end)
	task.spawn(pcall, lookOf, player) -- Ahead of time, for when they come into the world.
end

function Avatar.NewBody()
	return template:Clone()
end

function Avatar.Start()
	template = makeTemplate()
	-- Roblox makes every character from this model, instead of the account's avatar.
	local character = template:Clone()
	character.Name = "StarterCharacter"
	character.Parent = StarterPlayer
	-- And gives each one its own "Animate" script, unless there is one with that name here. Bodies
	-- are moved by BodyAnimator, on the client.
	local noAnimations = Instance.new("LocalScript")
	noAnimations.Name = "Animate"
	noAnimations.Parent = StarterPlayer.StarterCharacterScripts

	Players.PlayerAdded:Connect(watchPlayer)
	for _, player in ipairs(Players:GetPlayers()) do
		watchPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		looks[player] = nil
	end)
end

return Avatar
