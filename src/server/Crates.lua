--[[
	Crates (ModuleScript, server only)

	Lets players open loot chests: hold E next to one. What is inside is shared by everybody.

	The chests of the world are any model tagged LootChest.TAG in Workspace (LootChest.ForRarity
	makes them). Their loot is decided the first time somebody opens them; once empty, their
	light goes out and some time later they are full again. Crates.Place adds one with loot of
	its own, which disappears once empty.

	Each client animates the chests (see ChestEffects) following two attributes:
		Opening  somebody is holding E
		Open     its lid is up
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local LootChest = require(Shared:WaitForChild("LootChest"))
local LootTable = require(script.Parent.LootTable)
local PlayerInventory = require(script.Parent.PlayerInventory)

local Crates = {}

local HOLD_SECONDS = 2.5
local LID_SECONDS = 1 -- What its animation takes, before showing what is inside.
local REACH = 10 -- Studs from the player to open it...
local MAX_DISTANCE = 16 -- ...and to keep looting it.
local REFILL_SECONDS = 60 -- TODO: decision pending.
local CHECK_SECONDS = 0.5
local GONE_SECONDS = 1.5 -- From emptying a chest of Crates.Place to its disappearing.

-- [chest model] = { chest, hitbox, rarity, title, prompt, contents (nil until opened),
-- onChanged, temporary (from Crates.Place), holding = { [player] = true }, openedAt }
local crates = {}

local function isNear(player, crate)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart")
	return humanoid ~= nil and humanoid.Health > 0 and root ~= nil
		and crate.hitbox:IsDescendantOf(workspace)
		and (root.Position - crate.hitbox.Position).Magnitude <= MAX_DISTANCE
end

local function isBeingLooted(crate)
	for _, player in ipairs(Players:GetPlayers()) do
		if PlayerInventory.GetCrate(player) == crate then
			return true
		end
	end
	return false
end

local function closeForAll(crate)
	for _, player in ipairs(Players:GetPlayers()) do
		if PlayerInventory.GetCrate(player) == crate then
			PlayerInventory.CloseCrate(player)
		end
	end
end

local function setHolding(crate, player, holding)
	crate.holding[player] = holding or nil
	crate.chest:SetAttribute("Opening", next(crate.holding) ~= nil)
	if player.Character then
		player.Character:SetAttribute("Reaching", holding or nil)
	end
end

local function remove(chest)
	local crate = crates[chest]
	if crate then
		crates[chest] = nil
		closeForAll(crate)
		for player in pairs(crate.holding) do
			setHolding(crate, player, false)
		end
	end
end

local function onChanged(crate)
	for _, entry in ipairs(crate.contents) do
		if entry then
			return
		end
	end
	closeForAll(crate)
	crate.contents = nil
	crate.prompt.Enabled = false
	LootChest.SetLit(crate.chest, false)
	task.delay(crate.temporary and GONE_SECONDS or REFILL_SECONDS, function()
		if crates[crate.chest] ~= crate then
			return
		elseif crate.temporary then
			remove(crate.chest)
			crate.chest:Destroy()
		else
			crate.chest:SetAttribute("Open", false)
			crate.prompt.Enabled = true
			LootChest.SetLit(crate.chest, true)
		end
	end)
end

local function onOpened(crate, player)
	if not isNear(player, crate) then
		return
	end
	if not crate.contents then
		crate.contents = table.create(InventoryLayout.CRATE_SLOTS, false)
		for slot, entry in ipairs(LootTable.Roll(crate.rarity)) do
			crate.contents[slot] = entry
		end
	end
	if not crate.chest:GetAttribute("Open") then
		crate.openedAt = os.clock()
		crate.chest:SetAttribute("Open", true)
	end
	task.wait(crate.openedAt + LID_SECONDS - os.clock())
	if crates[crate.chest] == crate and crate.contents and isNear(player, crate) then
		PlayerInventory.OpenCrate(player, crate)
	end
end

local function add(chest, title, contents)
	if crates[chest] or not chest:IsDescendantOf(workspace) then
		return
	end
	local rarity = chest:GetAttribute("Rarity")
	local hitbox = chest:FindFirstChild("Hitbox")
	if not ItemCatalog.RARITIES[rarity] or not hitbox then
		warn(("Crates: %s needs a Hitbox part and a valid Rarity attribute."):format(chest:GetFullName()))
		return
	end

	local crate = {
		chest = chest,
		hitbox = hitbox,
		rarity = rarity,
		title = title or rarity .. " Crate",
		contents = contents,
		temporary = contents ~= nil,
		holding = {},
	}
	crate.onChanged = function()
		onChanged(crate)
	end

	local prompt = Instance.new("ProximityPrompt")
	prompt.Style = Enum.ProximityPromptStyle.Custom -- Shown by HoldPrompt.
	prompt.ObjectText = crate.title
	prompt.ActionText = "Open"
	prompt.KeyboardKeyCode = Enum.KeyCode.E
	prompt.HoldDuration = HOLD_SECONDS
	prompt.MaxActivationDistance = REACH
	prompt.RequiresLineOfSight = false
	prompt.Parent = hitbox
	prompt.PromptButtonHoldBegan:Connect(function(player)
		setHolding(crate, player, true)
	end)
	prompt.PromptButtonHoldEnded:Connect(function(player)
		setHolding(crate, player, false)
	end)
	prompt.Triggered:Connect(function(player)
		onOpened(crate, player)
	end)
	crate.prompt = prompt
	crates[chest] = crate
end

-- Adds a chest, already in Workspace, with that list of items inside. It is gone once empty
-- or after those seconds.
function Crates.Place(chest, title, entries, seconds)
	add(chest, title, entries)
	task.delay(seconds, function()
		if crates[chest] then
			remove(chest)
			chest:Destroy()
		end
	end)
end

function Crates.Start()
	CollectionService:GetInstanceAddedSignal(LootChest.TAG):Connect(function(chest)
		add(chest)
	end)
	CollectionService:GetInstanceRemovedSignal(LootChest.TAG):Connect(remove)
	for _, chest in ipairs(CollectionService:GetTagged(LootChest.TAG)) do
		add(chest)
	end
	Players.PlayerRemoving:Connect(function(player)
		for _, crate in pairs(crates) do
			if crate.holding[player] then
				setHolding(crate, player, false)
			end
		end
	end)

	-- Walking away closes it, and the lid falls once nobody is looting it.
	task.spawn(function()
		while true do
			task.wait(CHECK_SECONDS)
			for _, player in ipairs(Players:GetPlayers()) do
				local crate = PlayerInventory.GetCrate(player)
				if crate and not isNear(player, crate) then
					PlayerInventory.CloseCrate(player)
				end
			end
			for chest, crate in pairs(crates) do
				if chest:GetAttribute("Open") and crate.contents
					and os.clock() > crate.openedAt + LID_SECONDS + CHECK_SECONDS and not isBeingLooted(crate) then
					chest:SetAttribute("Open", false)
				end
			end
		end
	end)
end

return Crates
