--[[
	InventoryMenu (ModuleScript, client only)

	The screen with everything of the player (how it looks is in MenuShell). Its tabs go from one
	page to another, and there is another one to go back to the start menu, except in the middle of a
	fight. To add a page, add it to
	PAGES: a ModuleScript with
		HELP         what is written at the bottom, for each Enum.PreferredInput
		New(shell, goTo) -> page, in shell.canvas. It is made again if the size of that changes.
			-- goTo(name): to another page. It has:
			page.frame
			page:Refresh(state)  -- What InventoryClient has, when it changes and when it is shown.
			page:GetFirst()      -> what is selected first with a gamepad, or nil
			page:Destroy()
]]

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local EconomyPage = require(script.Parent:WaitForChild("EconomyPage"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local InventoryPage = require(script.Parent:WaitForChild("InventoryPage"))
local LevelPage = require(script.Parent:WaitForChild("LevelPage"))
local MenuShell = require(script.Parent:WaitForChild("MenuShell"))
local SettingsPage = require(script.Parent:WaitForChild("SettingsPage"))
local SpinPage = require(script.Parent:WaitForChild("SpinPage"))

local InventoryMenu = {}

local PAGES = {
	{ name = "Inventory", icon = "Bag", module = InventoryPage },
	{ name = "Economy", icon = "Coin", module = EconomyPage },
	{ name = "Levels", label = "Experience", icon = "Bars", module = LevelPage },
	{ name = "Mutation", icon = "Spark", module = require(script.Parent:WaitForChild("MutationPage")) },
	{ name = "Spins", icon = "Spark", module = SpinPage },
	{ name = "Settings", icon = "Sliders", module = SettingsPage },
}
local INVENTORY = 1
local LEAVE, SURE = "Main Menu", "Press again to leave"
local IN_FIGHT, NOT_IN_FIGHT = "In combat  %d", "You cannot leave in the middle of a fight"
local SURE_SECONDS = 3
local LEAVE_REFRESH = 0.2

local player = Players.LocalPlayer
local action
local canOpen, leaveWorld

local state -- What InventoryClient has.
local view -- While the menu is open: { shell, pages, lights (of the tabs), shown (a number) }.

local function showHelp()
	view.shell:SetHelp(PAGES[view.shown].module.HELP[UserInputService.PreferredInput] or "")
end

-- With a gamepad there must always be something selected.
local function selectForGamepad()
	view.shell:SelectForGamepad(view.pages[view.shown]:GetFirst())
end

local function refresh(message, isGood)
	for _, page in ipairs(view.pages) do
		page:Refresh(state)
	end
	selectForGamepad()
	if message then
		view.shell:Say(message, isGood)
	end
	if state.show then
		InventoryMenu.ShowPage(INVENTORY)
		view.pages[INVENTORY]:Reveal(state.show)
	end
end

local function destroyPages()
	for _, page in ipairs(view.pages) do
		page:Destroy()
	end
	view.pages = {}
end

local function goTo(name)
	for index, info in ipairs(PAGES) do
		if info.name == name then
			InventoryMenu.ShowPage(index)
		end
	end
end

local function buildPages()
	for index, info in ipairs(PAGES) do
		view.pages[index] = info.module.New(view.shell, goTo)
		view.pages[index].frame.Visible = index == view.shown
	end
end

-- The size of the screen has changed.
local function rebuild()
	local rebuilding = view
	if not view or view.isRebuilding then
		return
	end
	view.isRebuilding = true
	task.defer(function()
		if view == rebuilding then
			view.isRebuilding = false
			destroyPages()
			buildPages()
			refresh()
		end
	end)
end

-- What is left of the fight the player is in (see Fights, on the server).
local function fightSeconds()
	return math.max(0, (player:GetAttribute("FightEnds") or 0) - workspace:GetServerTimeNow())
end

-- It has to be pressed twice, not to leave by mistake.
local function addLeaveTab(shell)
	local tab, light = shell:AddTab(LEAVE, "Exit", nil, true)
	shell:AddLine(true)
	local sureUntil = 0
	local function show()
		local fight, isSure = fightSeconds(), os.clock() < sureUntil
		tab.Content.Title.Text = string.upper(fight > 0 and IN_FIGHT:format(math.ceil(fight)) or isSure and SURE or LEAVE)
		light(fight == 0 and isSure)
	end
	tab.Activated:Connect(function()
		if fightSeconds() > 0 then
			sureUntil = 0
			shell:Say(NOT_IN_FIGHT)
		elseif os.clock() < sureUntil then
			InventoryMenu.Close()
			leaveWorld()
			return
		else
			sureUntil = os.clock() + SURE_SECONDS
		end
		show()
	end)
	task.spawn(function()
		while tab.Parent do -- While it is open.
			show()
			task.wait(LEAVE_REFRESH)
		end
	end)
end

local function build()
	local shell = MenuShell.New({ name = "Inventory", onClose = InventoryMenu.Close, onFit = rebuild })
	view = { shell = shell, pages = {}, lights = {}, shown = INVENTORY }
	addLeaveTab(shell)
	for index, info in ipairs(PAGES) do
		local _, light = shell:AddTab(info.name, info.icon, function()
			InventoryMenu.ShowPage(index)
		end, false, info.label)
		light(index == view.shown)
		view.lights[index] = light
	end
	buildPages()
end

function InventoryMenu.ShowPage(index)
	if not view or view.shown == index then
		return
	end
	view.shown = index
	for other, page in ipairs(view.pages) do
		page.frame.Visible = other == index
		view.lights[other](other == index)
	end
	view.pages[index]:Refresh(state)
	if Inputs.IsGamepad() then
		GuiService.SelectedObject = view.pages[index]:GetFirst()
	end
	showHelp()
end

------------------------------------------------------------------------------- Opening and closing

function InventoryMenu.IsOpen()
	return view ~= nil
end

-- page: the name of one, if it is not the first.
function InventoryMenu.Open(page)
	if view or not state or not canOpen() then
		return
	end
	build()
	refresh()
	showHelp()
	if page then
		goTo(page)
	end
end

function InventoryMenu.Close()
	if not view then
		return
	end
	destroyPages()
	view.shell:Destroy()
	view = nil
	if state.atVault then
		action:FireServer("CloseVault")
	end
end

local function turnPage(step)
	if view then
		InventoryMenu.ShowPage((view.shown - 1 + step) % #PAGES + 1)
	end
end

-- mayOpen() says whether the player is in the world, rather than in the start menu, where
-- leave() takes them.
function InventoryMenu.Init(mayOpen, leave)
	canOpen, leaveWorld = mayOpen, leave
	action = ReplicatedStorage:WaitForChild("InventoryAction")

	InventoryClient.Listen(function(newState, message, _, isGood)
		state = newState
		if view then
			refresh(message, isGood)
		elseif newState.show then
			InventoryMenu.Open() -- The player has just opened something.
		end
	end)

	Inputs.OnPressed("Inventory", function()
		if view then
			InventoryMenu.Close()
		else
			InventoryMenu.Open()
		end
	end)
	Inputs.OnPressed("Close", InventoryMenu.Close)
	Inputs.OnPressed("NextPage", function()
		turnPage(1)
	end)
	Inputs.OnPressed("PreviousPage", function()
		turnPage(-1)
	end)
	-- G: what is in the hand, or in the menu what is pointed at (see InventoryPage).
	Inputs.OnPressed("DropHeld", function()
		local slot = player:GetAttribute("HeldSlot")
		if not view and slot and canOpen() then
			action:FireServer("Drop", "Hotbar", slot)
		end
	end)
	Inputs.OnPressed("DropItem", function()
		if view and view.shown == INVENTORY then
			view.pages[INVENTORY]:DropPointed(GuiService.SelectedObject)
		end
	end)
	Inputs.OnPressed("QuickMove", function()
		if view and view.shown == INVENTORY and GuiService.SelectedObject then
			view.pages[INVENTORY]:QuickMove(GuiService.SelectedObject)
		end
	end)
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(function()
		if view then
			showHelp()
			selectForGamepad()
		end
	end)

	local function watchCharacter(character)
		InventoryMenu.Close()
		local humanoid = character:WaitForChild("Humanoid", 10)
		if humanoid then
			humanoid.Died:Connect(InventoryMenu.Close)
		end
	end
	player.CharacterAdded:Connect(watchCharacter)
	if player.Character then
		task.spawn(watchCharacter, player.Character)
	end
end

return InventoryMenu
