--[[
	Avatar (ModuleScript, server only)

	Gives everybody the same character, whatever the avatar of their Roblox account is: the one of
	Body. Players are told apart by what they wear over it (see Wardrobe).

		Avatar.Start()    -- Yields. Characters loaded from then on are like that.
		Avatar.NewBody()  -- A bare body, for enemies. Not parented.

	TODO: decision pending (the team's own character). Its colours are below.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterPlayer = game:GetService("StarterPlayer")

local Body = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Body"))
local Ragdoll = require(script.Parent.Ragdoll)
local WornModels = require(script.Parent.WornModels)

local Avatar = {}

local SKIN, SHIRT, TROUSERS = Color3.fromRGB(204, 154, 120), Color3.fromRGB(74, 82, 90), Color3.fromRGB(52, 54, 60)
-- Of the parts whose name ends like that. The others are of the colour of the skin. Roblox only
-- gives one to each limb: the rest is in its clothes.
local COLORS = { Torso = SHIRT, UpperLeg = TROUSERS, LowerLeg = TROUSERS, Foot = TROUSERS }
local CLOTHES = "Survivor" -- A name of WornModels.
local FACE = "rbxasset://textures/face.png"
local HEAD_SIZE = 1.25

-- What the body of Roblox has besides its parts: Body joins them.
local LEFT_OUT = {
	"LuaSourceContainer", "ValueBase", "BodyColors", "HumanoidDescription", "BaseWrap",
	"Constraint", "NoCollisionConstraint", "JointInstance",
}

local RETRY_SECONDS = 2

local template

-- Nobody can come into the world without it, so it does not give up.
local function loadBody()
	local shape = Instance.new("HumanoidDescription")
	shape.BodyTypeScale, shape.ProportionScale = 0, 0
	while true do
		local ok, body = pcall(function()
			return Players:CreateHumanoidModelFromDescriptionAsync(shape, Enum.HumanoidRigType.R15)
		end)
		if ok then
			return body
		end
		warn("Avatar: could not make the body: " .. tostring(body))
		task.wait(RETRY_SECONDS)
	end
end

-- The classic one.
local function newHead()
	local head = Instance.new("Part")
	head.Name = "Head"
	head.Size = Vector3.new(2, 1, 1)
	local shape = Instance.new("SpecialMesh")
	shape.MeshType = Enum.MeshType.Head
	shape.Scale = Vector3.one * HEAD_SIZE
	shape.Parent = head
	local face = Instance.new("Decal")
	face.Name = "face"
	face.Texture = FACE
	face.Parent = head
	return head
end

local function colorOf(name)
	for ending, color in pairs(COLORS) do
		if name:sub(-#ending) == ending then
			return color
		end
	end
	return SKIN
end

local function makeTemplate()
	local body = loadBody()
	body.Head:Destroy()
	newHead().Parent = body
	for _, item in ipairs(body:GetDescendants()) do
		for _, class in ipairs(LEFT_OUT) do
			if item:IsA(class) then
				item:Destroy()
				break
			end
		end
		if item:IsA("Attachment") and item.Name:find("RigAttachment") then
			item:Destroy()
		elseif item:IsA("BasePart") then
			item.Anchored = false
			item.Color = colorOf(item.Name)
			item.Material = Enum.Material.SmoothPlastic
		end
	end
	Body.Join(body)
	body.PrimaryPart = body.HumanoidRootPart

	local humanoid = body:FindFirstChildOfClass("Humanoid")
	humanoid.UseJumpPower = StarterPlayer.CharacterUseJumpPower
	humanoid.JumpHeight = StarterPlayer.CharacterJumpHeight
	humanoid.BreakJointsOnDeath = false -- See Ragdoll.
	return body
end

local function watchPlayer(player)
	player.CharacterAdded:Connect(Ragdoll.Watch)
end

function Avatar.NewBody()
	return template:Clone()
end

function Avatar.Start()
	template = makeTemplate()
	-- Roblox makes every character from this model, instead of the account's avatar.
	local character = template:Clone()
	character.Name = "StarterCharacter"
	local clothes = WornModels.Wear(CLOTHES)
	clothes.Name = "Clothes"
	WornModels.Attach(clothes, character)
	clothes.Parent = character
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
end

return Avatar
