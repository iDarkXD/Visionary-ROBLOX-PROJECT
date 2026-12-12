--[[
	Avatar (ModuleScript, server only)

	Gives everybody the same character, whatever the avatar of their Roblox account is: the one of
	Body, bare and of the colour of the skin. Players are told apart by what they wear over it (see
	Wardrobe, which also gives them something to wear where they have nothing).

		Avatar.Start()    -- Yields. Characters loaded from then on are like that.
		Avatar.NewBody()  -- A bare body, for enemies. Not parented.

	TODO: decision pending (the team's own character). Its colour is below.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterPlayer = game:GetService("StarterPlayer")

local Body = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Body"))
local Ragdoll = require(script.Parent.Ragdoll)

local Avatar = {}

local SKIN = Color3.fromRGB(204, 154, 120)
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
			item.Color = SKIN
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
