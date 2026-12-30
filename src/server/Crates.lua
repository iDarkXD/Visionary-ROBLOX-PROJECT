local Guard = require(script.Parent.Guard)
--[[
	Crates (ModuleScript, server only)

	Everything that players loot: the chests of the world, the bags of the zombies (see Drops)
	and what the dead leave (see DeathLoot). It has to be broken open first, or searched: holding
	E next to it, or from the inventory, as many at a time as the player wants. Once open it
	stays so, for everybody: whoever is around has it in their inventory.

	The RemoteEvent SearchCrate is how it is opened from the inventory. The client sends the
	chest, and whether to start or to stop; the server sends the chest back when it is over.

	The chests of the world are any model tagged LootChest.TAG in Workspace (LootChest.ForRarity
	makes them). Their loot is decided the first time somebody opens them; once empty, their
	light goes out and some time later they are closed and full again.

		Crates.Place(model, options)  -- Adds one, already in Workspace, that is gone once empty:
			title, contents    the list of what it has inside
			slots?             how many it has, if not InventoryLayout.CRATE_SLOTS
			lifetime           the seconds after which it is gone
			isBag?             it is searched, rather than broken open with a crowbar
			isOpen?            it is already open
			onOpened(player)?  when somebody opens it
		Crates.Remove(model)
		Crates.OnOpened(listener)  -- listener(player): they have opened one of the chests of the world.

	Each client animates all of it following these attributes (the times are the server's):
		of the chest       Opening  since when somebody is breaking it open (see ChestEffects)
		                   OpeningSpeed  times the usual one
		                   Seconds  what it takes to open it
		                   Open     it has been opened
		                   IsBag    it is searched, rather than broken open
		                   Key      the name of its container in the inventory
		of the character   Prying   since when it is breaking one open (see BodyAnimator)
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CrateTiming = require(Shared:WaitForChild("CrateTiming"))
local HeldItem = require(Shared:WaitForChild("HeldItem"))
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local FieldBoxes = require(Shared:WaitForChild("FieldBoxes"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local LootChest = require(Shared:WaitForChild("LootChest"))
local Perks = require(Shared:WaitForChild("Perks"))
local HeldItems = require(script.Parent.HeldItems)
local LootTable = require(script.Parent.LootTable)
local PlayerInventory = require(script.Parent.PlayerInventory)

local Crates = {}

local REACH = 7 -- Studs from the player to open it with E...
local MAX_DISTANCE = LootChest.SEARCH_DISTANCE -- ...and to do it from the inventory, and to loot it.
local REFILL_SECONDS = 60 -- TODO: decision pending.
local CHECK_SECONDS = 0.5
local GONE_SECONDS = 1.5 -- From emptying one of Crates.Place to its disappearing.

-- [chest model] = {
--   key        a name of its own, the one of its container in PlayerInventory
--   chest, hitbox, rarity, title, prompt, slots, isBag, seconds (to open it)
--   onOpened   see Crates.Place
--   temporary  it is from Crates.Place
--   contents   nil until it is opened, and once empty
--   openedAt   nil while it is closed
--   holding    { [player] = since when }, those who are opening it
--   onChanged  PlayerInventory calls it when something is taken or left
-- }
local crates = {}
local searches = {} -- [player] = { [crate] = something different each time }, from the inventory.
local count = 0 -- For the keys.
local searchRemote
local listeners = {} -- See Crates.OnOpened.

local function isNear(player, crate, distance)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart")
	return humanoid ~= nil and humanoid.Health > 0 and root ~= nil
		and crate.hitbox:IsDescendantOf(workspace)
		and (root.Position - crate.hitbox.Position).Magnitude <= (distance or MAX_DISTANCE)
end

------------------------------------------------------------------------------- Within reach

-- What is inside can already be seen.
local function isLootable(crate)
	return crate.openedAt ~= nil and crate.contents ~= nil
		and (crate.isBag or os.clock() >= crate.openedAt + CrateTiming.LID_SECONDS)
end

-- Tells the inventory of the player which ones they can loot from where they are.
local function refresh(player)
	local within = {}
	for _, crate in pairs(crates) do
		if isLootable(crate) and isNear(player, crate) then
			table.insert(within, crate)
		end
	end
	table.sort(within, function(a, b) -- The last one to be opened goes first.
		return if a.openedAt ~= b.openedAt then a.openedAt > b.openedAt else a.key < b.key
	end)
	PlayerInventory.SetCrates(player, within)
end

local function refreshAll()
	for _, player in ipairs(Players:GetPlayers()) do
		refresh(player)
	end
end

------------------------------------------------------------------------------- Opening them

-- Prompts and inventory searches share the same clock and interaction range.
local function updatePrying(player)
	local since, searching
	for _, crate in pairs(crates) do
		local start = crate.holding[player]
		if start and isNear(player, crate) then
			if crate.isBag then
				searching = math.min(start, searching or start)
			else
				since = math.min(start, since or start)
			end
		end
	end
	HeldItems.Override(player, since and HeldItem.CROWBAR or nil)
	if player.Character then
		player.Character:SetAttribute("Prying", since)
		player.Character:SetAttribute("SearchingBag", searching)
	end
end

local function setHolding(crate, player, holding)
	if (crate.holding[player] ~= nil) == holding then
		return
	end
	crate.holding[player] = holding and workspace:GetServerTimeNow() or nil
	local first, opener
	for other, since in pairs(crate.holding) do
		if not first or since < first then
			first, opener = since, other
		end
	end
	crate.chest:SetAttribute("OpeningSpeed", opener and 1 / Perks.OpenSeconds(opener, 1) or nil)
	crate.chest:SetAttribute("Opening", first)
	updatePrying(player)
end

local function stopSearching(player, crate)
	local list = searches[player]
	if list and list[crate] then
		list[crate] = nil
		setHolding(crate, player, false)
		if player.Parent then
			searchRemote:FireClient(player, crate.chest)
		end
	end
end

local function stopAll(crate)
	for player in pairs(searches) do
		stopSearching(player, crate)
	end
	for player in pairs(table.clone(crate.holding)) do
		setHolding(crate, player, false)
	end
end

-- Closed, there is something to do with it that takes a while; open, what is inside is seen.
local function updatePrompt(crate)
	local isOpen = crate.openedAt ~= nil
	local search = crate.isBag or crate.boxKind == "Trashcan" or crate.boxKind == "Drawers"
	crate.prompt.ActionText = isOpen and "Loot" or search and "Search" or "Break open"
	crate.prompt.HoldDuration = isOpen and 0 or crate.seconds
	crate.prompt.Enabled = not isOpen or crate.contents ~= nil
end

local function remove(chest)
	local crate = crates[chest]
	if crate then
		stopAll(crate)
		crates[chest] = nil
		refreshAll()
	end
end

local function close(crate)
	crate.openedAt = nil
	crate.chest:SetAttribute("Open", false)
	LootChest.SetLit(crate.chest, true)
	updatePrompt(crate)
end

local function empty(crate)
	crate.contents = nil
	updatePrompt(crate)
	LootChest.SetLit(crate.chest, false)
	refreshAll()
	local cycle={}
	crate.refill=cycle
	task.delay(crate.temporary and GONE_SECONDS or REFILL_SECONDS, function()
		if crate.refill~=cycle then return end
		if crates[crate.chest] ~= crate then
			return
		elseif crate.temporary then
			Crates.Remove(crate.chest)
		else
			close(crate)
		end
	end)
end

local function onChanged(crate)
	for _, entry in ipairs(crate.contents or {}) do
		if entry then
			return
		end
	end
	if crate.contents then
		empty(crate)
	end
end

local function fill(crate, entries)
	crate.contents = table.create(math.max(crate.slots, #entries), false)
	for slot, entry in ipairs(entries) do
		crate.contents[slot] = entry
	end
end

-- Nothing happens if it was already open.
local function open(crate, player)
	if crate.openedAt then
		return
	end
	if not crate.contents then
		fill(crate, LootTable.Roll(crate.rarity, player, crate.boxKind))
	end
	crate.openedAt = os.clock()
	crate.chest:SetAttribute("Open", true)
	stopAll(crate)
	updatePrompt(crate)
	if crate.onOpened then
		task.spawn(crate.onOpened, player)
	end
	for _, listener in ipairs(crate.temporary and {} or listeners) do
		task.spawn(listener, player)
	end
	onChanged(crate) -- It may be empty already.
	task.delay(crate.isBag and 0 or CrateTiming.LID_SECONDS, refreshAll)
end

-- With E, next to it: it is shown to them.
local function onTriggered(crate, player)
	if not isNear(player, crate) then
		return
	end
	open(crate, player)
	while crates[crate.chest] == crate and crate.contents and not isLootable(crate) do
		task.wait()
	end
	if crates[crate.chest] == crate and isLootable(crate) and isNear(player, crate) then
		refresh(player)
		PlayerInventory.Show(player, crate.key)
	end
end

-- What the client asks for: to start opening that one from the inventory, or to stop.
local function onSearch(player, chest, starting)
	local crate = crates[chest]
	if not crate then
		return
	end
	if not starting then
		stopSearching(player, crate)
		return
	elseif crate.openedAt or not isNear(player, crate) then
		searchRemote:FireClient(player, chest)
		return
	end
	local list = searches[player] or {}
	searches[player] = list
	if list[crate] then
		return
	end
	local search = {}
	list[crate] = search
	setHolding(crate, player, true)
	task.delay(Perks.OpenSeconds(player, crate.seconds), function()
		if list[crate] == search then
			stopSearching(player, crate)
			if crates[chest] == crate and isNear(player, crate) then
				open(crate, player)
			end
		end
	end)
end

local function add(chest, options)
	if crates[chest] or not chest:IsDescendantOf(workspace) then
		return
	end
	local rarity = chest:GetAttribute("Rarity")
	local hitbox = chest:FindFirstChild("Hitbox")
	if not ItemCatalog.RARITIES[rarity] or not hitbox then
		warn(("Crates: %s needs a Hitbox part and a valid Rarity attribute."):format(chest:GetFullName()))
		return
	end

	count += 1
	local boxKind = chest:GetAttribute("BoxKind")
	local crate = {
		boxKind = boxKind,
		key = InventoryLayout.CRATE .. count,
		chest = chest,
		hitbox = hitbox,
		rarity = rarity,
		title = options and options.title or FieldBoxes.Names[boxKind] or rarity .. " Crate",
		slots = options and options.slots or InventoryLayout.CRATE_SLOTS,
		isBag = options ~= nil and options.isBag == true,
		onOpened = options and options.onOpened,
		temporary = options ~= nil,
		holding = {},
	}
	crate.seconds = crate.isBag and CrateTiming.BAG_SECONDS or CrateTiming.SECONDS
	crate.onChanged = function()
		onChanged(crate)
	end
	if options then
		fill(crate, options.contents)
		crate.openedAt = options.isOpen and os.clock() or nil
		chest:SetAttribute("Open", options.isOpen)
	end

	local prompt = Instance.new("ProximityPrompt")
	prompt.Style = Enum.ProximityPromptStyle.Custom -- Shown by HoldPrompt.
	prompt.ObjectText = crate.title
	prompt.KeyboardKeyCode = Enum.KeyCode.F
	prompt.MaxActivationDistance = REACH
	prompt.RequiresLineOfSight = false
	crate.prompt = prompt
	updatePrompt(crate)
	prompt.PromptButtonHoldBegan:Connect(function(player)
		if not crate.openedAt then
			setHolding(crate, player, true)
		end
	end)
	prompt.PromptButtonHoldEnded:Connect(function(player)
		if not (searches[player] and searches[player][crate]) then
			setHolding(crate, player, false)
		end
	end)
	prompt.Triggered:Connect(function(player)
		onTriggered(crate, player)
	end)
	prompt.Parent = hitbox
	crates[chest] = crate
	chest:SetAttribute("IsBag", crate.isBag or nil)
	chest:SetAttribute("Seconds", crate.seconds)
	chest:SetAttribute("Key", crate.key)
	CollectionService:AddTag(chest, LootChest.TAG) -- For the list of those nearby.
end

-------------------------------------------------------------------------------

function Crates.Place(model, options)
	add(model, options)
	if options.isOpen then
		refreshAll()
	end
	task.delay(options.lifetime, function()
		if crates[model] then
			Crates.Remove(model)
		end
	end)
end

function Crates.Remove(model)
	remove(model)
	model:Destroy()
end

function Crates.OnOpened(listener)
	table.insert(listeners, listener)
end

function Crates.Restock()
	local count=0
	for _,crate in pairs(crates) do
		if not crate.temporary and crate.openedAt and not crate.contents then
			crate.refill=nil
			close(crate)
			count+=1
		end
	end
	return count
end

function Crates.Start()
	CollectionService:GetInstanceAddedSignal(LootChest.TAG):Connect(function(chest)
		add(chest)
	end)
	CollectionService:GetInstanceRemovedSignal(LootChest.TAG):Connect(remove)
	searchRemote = ReplicatedStorage:WaitForChild("SearchCrate")
	Guard.Connect(searchRemote, onSearch)
	for _, chest in ipairs(CollectionService:GetTagged(LootChest.TAG)) do
		add(chest)
	end
	Players.PlayerRemoving:Connect(function(player)
		searches[player] = nil
		for _, crate in pairs(crates) do
			setHolding(crate, player, false)
		end
	end)

	-- Walking away takes them out of the inventory, and stops the searches.
	task.spawn(function()
		while true do
			task.wait(CHECK_SECONDS)
			for player, list in pairs(searches) do
				for crate in pairs(list) do
					if not isNear(player, crate) then
						stopSearching(player, crate)
					end
				end
			end
			refreshAll()
		end
	end)
end

return Crates
