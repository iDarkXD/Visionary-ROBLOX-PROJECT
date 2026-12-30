local Guard = require(script.Parent.Guard)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Tree = require(ReplicatedStorage.Shared.Mutations)
local Inventory = require(script.Parent.PlayerInventory)
local TestWorld = require(script.Parent.TestWorld)
local random = Random.new()
local Service = {}

local function publish(player, state)
	player:SetAttribute("MutationPath", state and state.path or "")
	player:SetAttribute("MutationSeconds", state and math.floor(state.seconds) or 0)
	player:SetAttribute("MutationStage", state and state.stage or 0)
end

local function restore(player)
	Inventory.WaitUntilLoaded(player)
	local record = Inventory.GetRecord(player)
	if not record then return end
	if not Tree.Valid(record.mutation) then record.mutation = nil end
	publish(player, record.mutation)
end

function Service.Bite(player, kind)
	if not Tree.Bitten(workspace:GetAttribute("BloodMoon"), kind.bite, random:NextNumber()) then return end
	local record = Inventory.GetRecord(player)
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	if not record or record.mutation or not root or TestWorld.IsSafePosition(root.Position) then return end
	record.mutation = { path = "", stage = 1, seconds = 0 }
	publish(player, record.mutation)
	Inventory.Notify(player, "Mutation detected! Open Mutation in your inventory or use an Antidote.")
end

function Service.Cure(player)
	local record = Inventory.GetRecord(player)
	if not record or not record.mutation then return false end
	record.mutation = nil
	publish(player, nil)
	Inventory.Notify(player, "Mutation cured. All mutation abilities removed.", true)
	return true
end

function Service.OpsStage(player,n,path)
	local record=Inventory.GetRecord(player)
	if not record or not n or n%1~=0 or n<1 or n>5 then return false end
	local prior=record.mutation and record.mutation.path or ""
	local state={stage=n,path=path or (prior..string.rep("1",5)):sub(1,n-1),seconds=0}
	if not Tree.Valid(state) then return false end
	record.mutation=state
	publish(player,state)
	return true
end

function Service.Tick(player, seconds)
	local record = Inventory.GetRecord(player)
	local state = record and record.mutation
	if not state then return end
	if Tree.Advance(state, seconds) then
		publish(player, state)
		Inventory.Notify(player, "Mutation advanced! Choose one new ability in Mutation.")
	elseif state.seconds % 5 == 0 then
		player:SetAttribute("MutationSeconds", state.seconds)
	end
end

function Service.Start()
	Players.PlayerAdded:Connect(restore)
	for _, player in Players:GetPlayers() do task.spawn(restore, player) end
	Guard.Connect(ReplicatedStorage:WaitForChild("MutationChoice"), function(player, stage, branch)
		local record = Inventory.GetRecord(player)
		local body = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		if not record or not body or body.Health <= 0 then return end
		if Tree.Choose(record.mutation, stage, branch) then
			publish(player, record.mutation)
			Inventory.Notify(player, Tree.Nodes[stage][branch], true)
		end
	end)
end

return Service
