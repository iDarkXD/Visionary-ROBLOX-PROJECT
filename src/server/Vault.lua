--[[
	Vault (ModuleScript, server only)

	The vaults of the world, where players keep what they do not want to lose: any model tagged
	"Vault" in Workspace, with a part named "Hitbox". Everybody finds their own things in any of
	them (the Stash of PlayerInventory).

	The attribute "Open" of the model says whether somebody is using it (see VaultEffects).
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")

local PlayerInventory = require(script.Parent.PlayerInventory)

local Vault = {}

local TAG = "Vault"
local REACH = 9 -- Studs.
local HOLD_SECONDS = 0.5
local DOOR_SECONDS = 1.1 -- What it takes to see inside.
local CHECK_SECONDS = 0.5

local vaults = {} -- [model] = { hitbox, openedAt }

local function isInUse(hitbox)
	for _, player in ipairs(Players:GetPlayers()) do
		if PlayerInventory.GetVault(player) == hitbox then
			return true
		end
	end
	return false
end

local function isNear(player, hitbox)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	return humanoid ~= nil and humanoid.Health > 0
		and (character:GetPivot().Position - hitbox.Position).Magnitude < REACH * 2
end

local function add(model)
	local hitbox = model:IsDescendantOf(workspace) and model:FindFirstChild("Hitbox")
	if not hitbox or vaults[model] then
		return
	end
	local vault = { hitbox = hitbox, openedAt = 0 }
	vaults[model] = vault

	local prompt = Instance.new("ProximityPrompt")
	prompt.Style = Enum.ProximityPromptStyle.Custom -- Shown by HoldPrompt.
	prompt.ObjectText = "Vault"
	prompt.ActionText = "Open"
	prompt.KeyboardKeyCode = Enum.KeyCode.E
	prompt.HoldDuration = HOLD_SECONDS
	prompt.MaxActivationDistance = REACH
	prompt.RequiresLineOfSight = false
	prompt.Parent = hitbox
	prompt.Triggered:Connect(function(player)
		local character = player.Character
		if not character or not isNear(player, hitbox) then return end
		local started = workspace:GetServerTimeNow()
		character:SetAttribute("VaultDoorSeconds", DOOR_SECONDS)
		character:SetAttribute("VaultOpening", started)
		character:SetAttribute("VaultClosing", nil)
		vault.openedAt = os.clock()
		model:SetAttribute("Open", true)
		task.wait(DOOR_SECONDS)
		if character ~= player.Character or character:GetAttribute("VaultOpening") ~= started then return end
		character:SetAttribute("VaultOpening", nil)
		if isNear(player, hitbox) then
			PlayerInventory.OpenVault(player, hitbox)
		end
	end)
end

function Vault.Start()
	CollectionService:GetInstanceAddedSignal(TAG):Connect(add)
	CollectionService:GetInstanceRemovedSignal(TAG):Connect(function(model)
		vaults[model] = nil
	end)
	for _, model in ipairs(CollectionService:GetTagged(TAG)) do
		add(model)
	end
	task.spawn(function()
		while true do
			task.wait(CHECK_SECONDS)
			for _, player in ipairs(Players:GetPlayers()) do
				local open = PlayerInventory.GetVault(player)
				if open and not isNear(player, open) then
					PlayerInventory.CloseVault(player)
				end
			end
			for model, vault in pairs(vaults) do
				if model:GetAttribute("Open") and os.clock() - vault.openedAt > DOOR_SECONDS + CHECK_SECONDS
					and not isInUse(vault.hitbox) then
					model:SetAttribute("Open", false)
				end
			end
		end
	end)
end

return Vault
