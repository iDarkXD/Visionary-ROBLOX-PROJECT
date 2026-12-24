--[[
	Townsfolk (ModuleScript, server only)

	The people of the town, that players talk to. They stand on the parts of the map that have a
	tag, looking where the part does (-Z).

		Townsfolk.Add("Shop", { title, action, wears (list of items), skin }, function(player, person) ... end)
			-- The function: what happens when a player talks to them. person: their model.
		Townsfolk.IsNear(player, "Shop") -> whether the player is next to one of those

	The clients move them, because of the tag "Person" (see BodyAnimator).
]]

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GearDress = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GearDress"))
local Avatar = require(script.Parent.Avatar)
local WornModels = require(script.Parent.WornModels)

local Townsfolk = {}

local PERSON_TAG = "Person"
local REACH = 9 -- Studs.
local FEET = 3 -- From the middle of the body to the ground.

local spots = {} -- [tag] = { [part of the map] = the person there }

local function newPerson(info)
	local person = Avatar.NewBody()
	person.Name = info.title
	local root, humanoid = person.HumanoidRootPart, person:FindFirstChildOfClass("Humanoid")
	root.Anchored = true
	humanoid.EvaluateStateMachine = false
	humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	humanoid.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	for _, part in ipairs(person:GetChildren()) do
		if part:IsA("BasePart") and info.skin then
			part.Color = info.skin
		end
	end
	local worn = Instance.new("Model")
	worn.Name = "Worn"
	local fit = GearDress.FitOf(info.wears)
	for _, itemId in ipairs(info.wears) do
		local clothes = WornModels.Wear(itemId, false, nil, fit)
		if clothes then
			WornModels.Attach(clothes, person)
			clothes.Parent = worn
		end
	end
	worn.Parent = person
	return person
end

local function groundUnder(spot)
	local params = RaycastParams.new()
	params.RespectCanCollide = true
	local hit = workspace:Raycast(spot.Position + Vector3.yAxis * 3, Vector3.yAxis * -8, params)
	return hit and hit.Position or spot.Position
end

function Townsfolk.Add(tag, info, onTalk)
	spots[tag] = {}

	local function add(spot)
		if spots[tag][spot] or not spot:IsDescendantOf(workspace) then
			return
		end
		local person = newPerson(info)
		local place = spot.CFrame.Rotation + groundUnder(spot) + Vector3.yAxis * FEET
		person:PivotTo(place * person.HumanoidRootPart.CFrame:ToObjectSpace(person:GetPivot()))
		local prompt = Instance.new("ProximityPrompt")
		prompt.Style = Enum.ProximityPromptStyle.Custom -- Shown by HoldPrompt.
		prompt.ObjectText = info.title
		prompt.ActionText = info.action
		prompt.KeyboardKeyCode = Enum.KeyCode.F
		prompt.MaxActivationDistance = REACH
		prompt.RequiresLineOfSight = false
		prompt.Triggered:Connect(function(player)
			onTalk(player, person)
		end)
		prompt.Parent = person.HumanoidRootPart
		spots[tag][spot] = person
		CollectionService:AddTag(person, PERSON_TAG)
		person.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
		person.Parent = spot.Parent
	end

	CollectionService:GetInstanceAddedSignal(tag):Connect(add)
	CollectionService:GetInstanceRemovedSignal(tag):Connect(function(spot)
		if spots[tag][spot] then
			spots[tag][spot]:Destroy()
			spots[tag][spot] = nil
		end
	end)
	for _, spot in ipairs(CollectionService:GetTagged(tag)) do
		add(spot)
	end
end

function Townsfolk.IsNear(player, tag)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not humanoid or humanoid.Health <= 0 then
		return false
	end
	for _, person in pairs(spots[tag]) do
		if (person:GetPivot().Position - character:GetPivot().Position).Magnitude < REACH * 2 then
			return true
		end
	end
	return false
end

return Townsfolk
