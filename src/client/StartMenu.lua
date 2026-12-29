--[[
	StartMenu (ModuleScript, client only)

	Tactical Decay start menu faithful to assets/ui/References/Roblox_game_menu_redesign_92446907.png:
	left armor-plate container with corner rivets, VISIONARY stencil header + hazard stripe,
	Hazard Amber PLAY MULTIPLAYER CTA, tactical navigation rows (with Scan Cyan accent on Spins),
	and unified subpanels for Tutorial, Stash, Settings, and patch notes.
]]

local ContentProvider = game:GetService("ContentProvider")
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local Theme = require(Shared:WaitForChild("Theme"))
local LoadingScreen = require(ReplicatedFirst:WaitForChild("LoadingScreen"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local MenuScene = require(script.Parent:WaitForChild("MenuScene"))
local OptionList = require(script.Parent:WaitForChild("OptionList"))
local StashMenu = require(script.Parent:WaitForChild("StashMenu"))
local TopBar = require(script.Parent:WaitForChild("TopBar"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))
local WorldLoading = require(script.Parent:WaitForChild("WorldLoading"))

local create, label, button = UiKit.create, UiKit.label, UiKit.button

local StartMenu = {}

-- Optional static background image; empty shows the live 3D MenuScene.
local BACKGROUND_IMAGE = ""
local MENU_CAMERA_PART_NAME = "MenuCamera"
local MENU_CAMERA_STEP = "VisionaryStartMenuCamera"
local IMAGE_SECONDS = 4
local CYAN_HEX = Theme.ToHex(Theme.CYAN)

local TUTORIAL = "Leave the safe zone to explore and collect loot, but watch out for the zombies: at night there are more, and faster. Return to store it in the vault. Out there you get hungry, thirsty and cold, and zombies leave wounds and infections: eat, drink, dress warm and carry medicine. If you die out there, or leave the game in the middle of a fight, you drop everything you were carrying in a chest.\n\n"
local CONTROLS = {
	[Enum.PreferredInput.KeyboardAndMouse] = "Tab: inventory. 1-9: use slots. Click: attack, or switch on a flashlight. Right click: aim; Shift meanwhile holds your breath. R: reload. T: inspect your weapon. N: night vision, if you wear it. B: switch to backup iron sights while aiming. Middle click: mark where you look, for you and your party. G: drop what is in your hand. Q, E: peek around corners. F: pick up, or hold it to open. Shift: run. C: crouch, or slide while running. Z: dive to the ground. V: switch camera. L: free the mouse in third person.",
	[Enum.PreferredInput.Gamepad] = "Y: inventory. Bumpers: change weapon. Right trigger: attack, or switch on a flashlight. Left trigger: aim; press the left stick meanwhile to hold your breath. X: reload or pick up, or hold it to open. Press the left stick to run. B: crouch, or slide while running. D-pad: down to dive, up to switch camera, right and left to choose an item and use it; hold right for the quick wheel, point with the right stick and let go. While aiming: D-pad up switches to backup iron sights, D-pad left switches night vision, and pressing the right stick marks where you look.",
	[Enum.PreferredInput.Touch] = "The buttons on the right are to attack, aim, reload, run, crouch and dive, and those at the top, for the inventory and the camera. Attack also switches on a flashlight. Tap a slot to use it, and a sign to pick something up. Hold the sign of a crate to open it.",
}

local sections = {
	{ id = "Tutorial", title = "Tutorial", subtitle = "Learn to Play", arrow = true },
	{ id = "Character", title = "Character & Auras", subtitle = "Customize Loadout", arrow = true, summary = "Character and aura customization is in development." },
	{ id = "WeaponSkins", title = "Weapon Skins", subtitle = "Gun Skins & Wraps", summary = "Weapon customization is in development." },
	{ id = "Shop", title = "Shop", subtitle = ('<font color="%s">Spins</font> & Gamepasses'):format(CYAN_HEX), richSubtitle = true, cyanDot = true, summary = "The shop is in development." },
	{ id = "UpdateLog", title = "Update Log", subtitle = "Patch Notes", summary = "Tactical Decay visual overhaul: unified HUD with 3D previews, redesigned start menu, 3-font typography, and dynamic dawn/day/dusk/night + safe zone lighting." },
	{ id = "Stash", title = "Stash", subtitle = "Stored Equipment" },
	{ id = "Settings", title = "Settings", subtitle = "Camera & Graphics" },
}

-- Lifetime state of the open menu (nil when closed).
local openState
local savedFieldOfView

local function lockMenuCamera()
	local frozenShot
	savedFieldOfView = nil
	RunService:BindToRenderStep(MENU_CAMERA_STEP, Enum.RenderPriority.Camera.Value + 1, function()
		local camera = workspace.CurrentCamera
		if not camera then
			return
		end
		frozenShot = frozenShot or camera.CFrame
		savedFieldOfView = savedFieldOfView or camera.FieldOfView
		local framePart = workspace:FindFirstChild(MENU_CAMERA_PART_NAME)
		camera.CameraType = Enum.CameraType.Scriptable
		local sceneShot, sceneFieldOfView = MenuScene.GetShot()
		camera.FieldOfView = sceneFieldOfView or savedFieldOfView
		camera.CFrame = sceneShot or framePart and framePart:IsA("BasePart") and framePart.CFrame or frozenShot
	end)
end

local function unlockMenuCamera()
	RunService:UnbindFromRenderStep(MENU_CAMERA_STEP)
	local camera = workspace.CurrentCamera
	if camera then
		camera.CameraType = Enum.CameraType.Custom
		camera.FieldOfView = savedFieldOfView or camera.FieldOfView
	end
end

local function getStash()
	local state = InventoryClient.Get()
	local entries = {}
	for _, entry in ipairs(state and state.Stash or {}) do
		if entry then
			table.insert(entries, entry)
		end
	end
	return {
		entries = entries,
		unlocked = InventoryLayout.StashSize(state and state.vaultLevel),
		total = InventoryLayout.StashSize(state and state.vaultLevel)
			+ (InventoryLayout.VaultUpgrade(state and state.vaultLevel) and InventoryLayout.LOCKED_STASH_SLOTS or 0),
	}
end

local function prepare(state, gui)
	local text = "Preparing the menu"
	LoadingScreen.Show(text)
	if BACKGROUND_IMAGE == "" then
		MenuScene.Show(function()
			return openState == state
		end, function(share)
			LoadingScreen.Say(text, share)
		end)
	end
	local areLoaded = false
	task.spawn(function()
		ContentProvider:PreloadAsync({ gui, MenuScene.GetModel() })
		areLoaded = true
	end)
	LoadingScreen.Say("Loading images")
	local limit = os.clock() + IMAGE_SECONDS
	while not areLoaded and os.clock() < limit and openState == state do
		task.wait(0.1)
	end
	WorldLoading.Settle()
	if openState == state then
		LoadingScreen.Hide()
	end
end

-- Four subtle corner rivets on the armor plate, matching the mockup.
local function addRivets(plate)
	local corners = {
		{ Vector2.new(0, 0), UDim2.fromOffset(8, 8) },
		{ Vector2.new(1, 0), UDim2.new(1, -8, 0, 8) },
		{ Vector2.new(0, 1), UDim2.new(0, 8, 1, -8) },
		{ Vector2.new(1, 1), UDim2.new(1, -8, 1, -8) },
	}
	for index, spec in ipairs(corners) do
		local rivet = create("Frame", plate, {
			Name = "Rivet" .. index,
			AnchorPoint = spec[1],
			Position = spec[2],
			Size = UDim2.fromOffset(5, 5),
			BackgroundColor3 = Theme.BORDER,
			BackgroundTransparency = 0.25,
			BorderSizePixel = 0,
			ZIndex = 6,
		})
		create("Frame", rivet, {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromOffset(2, 2),
			BackgroundColor3 = Theme.CHARCOAL,
			BorderSizePixel = 0,
			ZIndex = 7,
		})
	end
end

-- Header block with uploaded stencil wordmark or crisp native Tactical Decay fallback.
local function buildHeader(parent)
	local header = create("Frame", parent, {
		Name = "Header",
		LayoutOrder = 0,
		Size = UDim2.new(1, 0, 0, 102),
		BackgroundColor3 = Theme.PANEL,
		BackgroundTransparency = 0.25,
		BorderSizePixel = 0,
	})
	create("Frame", header, {
		Name = "BottomRule",
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.fromScale(0, 1),
		Size = UDim2.new(1, 0, 0, 1),
		BackgroundColor3 = Theme.GUNMETAL,
		BorderSizePixel = 0,
	})

	if Theme.ASSETS.LOGO ~= "" then
		create("ImageLabel", header, {
			Name = "Logo",
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.new(1, -24, 1, -18),
			BackgroundTransparency = 1,
			Image = Theme.ASSETS.LOGO,
			ScaleType = Enum.ScaleType.Fit,
		})
	else
		local wordmark = label(header, "VISIONARY", 44, Theme.FONT_DISPLAY)
		wordmark.Position = UDim2.fromOffset(0, 10)
		wordmark.Size = UDim2.new(1, 0, 0, 48)
		wordmark.TextXAlignment = Enum.TextXAlignment.Center
		wordmark.TextColor3 = Theme.BONE

		local stripeWrap = create("Frame", header, {
			AnchorPoint = Vector2.new(0.5, 0),
			Position = UDim2.new(0.5, 0, 0, 62),
			Size = UDim2.new(1, -36, 0, 7),
			BackgroundTransparency = 1,
		})
		UiKit.hazardStripe(stripeWrap, 7)

		local tagline = label(header, "POST-APOCALYPTIC SURVIVAL SHOOTER", 9, Theme.FONT_TECH)
		tagline.Position = UDim2.fromOffset(0, 76)
		tagline.Size = UDim2.new(1, 0, 0, 16)
		tagline.TextXAlignment = Enum.TextXAlignment.Center
		tagline.TextColor3 = Theme.MUTED
	end
	return header
end

-- Tactical navigation row (or primary Hazard Amber CTA when isPrimary == true).
local function buildMenuRow(parent, spec, isPrimary)
	local rowHeight = isPrimary and 54 or 48
	local row = create("TextButton", parent, {
		Name = spec.id or spec.title,
		LayoutOrder = spec.order,
		Size = UDim2.new(1, 0, 0, rowHeight),
		BackgroundColor3 = isPrimary and Theme.AMBER or Theme.PANEL,
		BackgroundTransparency = isPrimary and 0 or 0.08,
		BorderSizePixel = 0,
		AutoButtonColor = false,
		Modal = true,
		Text = "",
	})
	local stroke = not isPrimary and UiKit.outline(row, Theme.BORDER, 0.35, 1) or nil

	local leftBar = create("Frame", row, {
		Name = "AccentBar",
		Position = UDim2.fromOffset(isPrimary and 6 or 6, 8),
		Size = UDim2.new(0, 3, 1, -16),
		BackgroundColor3 = isPrimary and Theme.CHARCOAL or Theme.GUNMETAL,
		BackgroundTransparency = isPrimary and 0.55 or 0,
		BorderSizePixel = 0,
	})

	local titleLabel = label(row, string.upper(spec.title), isPrimary and 20 or 18, Theme.FONT_DISPLAY)
	titleLabel.Position = UDim2.fromOffset(18, 6)
	titleLabel.Size = UDim2.new(1, -46, 0, 22)
	titleLabel.TextColor3 = isPrimary and Theme.CHARCOAL or Theme.BONE

	local subLabel = label(row, spec.subtitle or "", 13, Theme.FONT_BODY)
	subLabel.Position = UDim2.fromOffset(18, 28)
	subLabel.Size = UDim2.new(1, -46, 0, 16)
	subLabel.TextColor3 = isPrimary and Theme.CHARCOAL or Theme.MUTED
	subLabel.TextTransparency = isPrimary and 0.12 or 0.05
	if spec.richSubtitle then
		subLabel.RichText = true
	end

	-- Cyan status indicator dot on Shop row (Spins & Gamepasses •)
	if spec.cyanDot then
		local dot = create("Frame", row, {
			Name = "SpinsDot",
			AnchorPoint = Vector2.new(0, 0.5),
			Position = UDim2.fromOffset(124, 36),
			Size = UDim2.fromOffset(6, 6),
			BackgroundColor3 = Theme.CYAN,
			BorderSizePixel = 0,
		})
		UiKit.round(dot, 3)
	end

	local chevron = label(row, ">", 13, Theme.FONT_TECH)
	chevron.AnchorPoint = Vector2.new(1, 0.5)
	chevron.Position = UDim2.new(1, -14, 0.5, 0)
	chevron.Size = UDim2.fromOffset(16, 20)
	chevron.TextXAlignment = Enum.TextXAlignment.Right
	chevron.TextColor3 = isPrimary and Theme.CHARCOAL or Theme.MUTED
	chevron.TextTransparency = (isPrimary or spec.arrow) and 0.15 or 0.75

	local function setLit(lit)
		if isPrimary then
			row.BackgroundColor3 = lit and Theme.AMBER:Lerp(Theme.BONE, 0.16) or Theme.AMBER
			chevron.TextTransparency = lit and 0 or 0.15
		else
			row.BackgroundColor3 = lit and Theme.SLOT or Theme.PANEL
			leftBar.BackgroundColor3 = lit and Theme.AMBER or Theme.GUNMETAL
			chevron.TextColor3 = lit and Theme.AMBER or Theme.MUTED
			chevron.TextTransparency = lit and 0 or (spec.arrow and 0.25 or 0.75)
			if stroke then
				stroke.Color = lit and Theme.AMBER or Theme.BORDER
				stroke.Transparency = lit and 0.2 or 0.35
			end
		end
	end

	row.MouseEnter:Connect(function()
		setLit(true)
	end)
	row.MouseLeave:Connect(function()
		setLit(false)
	end)
	row.SelectionGained:Connect(function()
		setLit(true)
	end)
	row.SelectionLost:Connect(function()
		setLit(false)
	end)

	return row, titleLabel
end

function StartMenu.IsOpen()
	return openState ~= nil
end

function StartMenu.Close()
	local state = openState
	if not state then
		return
	end
	openState = nil

	for _, connection in ipairs(state.connections) do
		connection:Disconnect()
	end
	if state.gui then
		if GuiService.SelectedObject and GuiService.SelectedObject:IsDescendantOf(state.gui) then
			GuiService.SelectedObject = nil
		end
		state.gui:Destroy()
	end
	if state.cameraLocked then
		unlockMenuCamera()
	end
	MenuScene.Hide()
end

function StartMenu.Open(cameraController, enterWorld, getReadyHumanoid)
	if openState then
		return
	end
	local connections = {}
	openState = { connections = connections }
	local state = openState

	local player = Players.LocalPlayer
	local playerGui = player:WaitForChild("PlayerGui")
	if openState ~= state then
		return
	end
	lockMenuCamera()
	state.cameraLocked = true
	local function track(connection)
		table.insert(connections, connection)
		return connection
	end

	local gui = create("ScreenGui", playerGui, {
		Name = "VisionaryStartMenu",
		ResetOnSpawn = false,
		DisplayOrder = 10,
		ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	})
	state.gui = gui
	if BACKGROUND_IMAGE ~= "" then
		create("ImageLabel", gui, {
			Size = UDim2.fromScale(1, 1),
			BackgroundTransparency = 1,
			Image = BACKGROUND_IMAGE,
			ScaleType = Enum.ScaleType.Crop,
		})
	end

	local shade = create("Frame", gui, {
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Theme.CHARCOAL,
		BorderSizePixel = 0,
	})
	create("UIGradient", shade, {
		Transparency = BACKGROUND_IMAGE ~= "" and NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.35),
			NumberSequenceKeypoint.new(0.5, 0.85),
			NumberSequenceKeypoint.new(1, 1),
		}) or NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.2),
			NumberSequenceKeypoint.new(0.42, 0.72),
			NumberSequenceKeypoint.new(0.7, 1),
			NumberSequenceKeypoint.new(1, 1),
		}),
	})

	-- Left armor plate container matching Roblox_game_menu_redesign_92446907.png
	local plate = UiKit.panel(gui, nil, {
		name = "MenuPlate",
		backgroundColor = Theme.CHARCOAL,
		backgroundTransparency = Theme.PANEL_TRANSPARENCY,
		borderColor = Theme.GUNMETAL,
		borderTransparency = 0.05,
		borderThickness = 1.5,
	})
	create("UISizeConstraint", plate, { MaxSize = Vector2.new(360, 620) })
	addRivets(plate)

	local column = create("ScrollingFrame", plate, {
		Name = "Rows",
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		CanvasSize = UDim2.fromOffset(0, 0),
		AutomaticCanvasSize = Enum.AutomaticSize.Y,
		ScrollingDirection = Enum.ScrollingDirection.Y,
		ScrollBarThickness = 3,
		ScrollBarImageColor3 = Theme.BORDER,
		Selectable = false,
	})
	create("UIListLayout", column, { Padding = UDim.new(0, 7), SortOrder = Enum.SortOrder.LayoutOrder })
	create("UIPadding", column, {
		PaddingTop = UDim.new(0, 12),
		PaddingBottom = UDim.new(0, 14),
		PaddingLeft = UDim.new(0, 14),
		PaddingRight = UDim.new(0, 14),
	})

	buildHeader(column)
	local play, playLabel = buildMenuRow(column, {
		id = "PlayMultiplayer",
		title = "Play Multiplayer",
		subtitle = "Enter the World",
		order = 1,
	}, true)

	-- Detail subpanel (Tutorial / Settings / Update Log / etc.)
	local panel = UiKit.panel(gui, Theme.AMBER, {
		name = "SubPanel",
		backgroundColor = Theme.CHARCOAL,
		backgroundTransparency = Theme.PANEL_TRANSPARENCY,
		borderColor = Theme.BORDER,
		borderTransparency = 0.15,
	})
	panel.Visible = false
	create("UISizeConstraint", panel, { MaxSize = Vector2.new(380, 380) })

	track(TopBar.Watch(function(height)
		local top = height + 8
		for _, each in ipairs({ plate, panel }) do
			each.Position = UDim2.fromOffset(22, top)
			each.Size = UDim2.new(1, -44, 1, -top - 16)
		end
	end))

	local heading = label(panel, "", 24, Theme.FONT_DISPLAY)
	heading.Position = UDim2.fromOffset(20, 16)
	heading.Size = UDim2.new(1, -40, 0, 34)
	heading.TextColor3 = Theme.BONE

	create("Frame", panel, {
		Position = UDim2.fromOffset(20, 54),
		Size = UDim2.new(1, -40, 0, 1),
		BackgroundColor3 = Theme.GUNMETAL,
		BorderSizePixel = 0,
	})

	local summary = label(panel, "", 15, Theme.FONT_BODY)
	summary.Position = UDim2.fromOffset(20, 64)
	summary.Size = UDim2.new(1, -40, 1, -134)
	summary.TextColor3 = Theme.BONE
	summary.TextWrapped = true
	summary.TextYAlignment = Enum.TextYAlignment.Top

	local settings = create("Frame", panel, {
		Position = UDim2.fromOffset(16, 66),
		Size = UDim2.new(1, -26, 1, -134),
		BackgroundTransparency = 1,
	})
	local options = OptionList.New(settings)
	local back = button(panel, "Back", nil, false)
	back.Position = UDim2.new(0, 16, 1, -54)
	back.Size = UDim2.new(1, -32, 0, 38)

	local function selectForGamepad(item)
		if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
			GuiService.SelectedObject = item
		end
	end

	local entering = false
	local openedFrom
	local stash

	local function firstButton()
		if stash then
			return stash.firstButton
		elseif panel.Visible then
			return settings.Visible and options.first or back
		end
		return play
	end

	local function goBack()
		if stash then
			stash.Close()
			stash = nil
			MenuScene.SetShot(nil)
		elseif panel.Visible then
			panel.Visible = false
		else
			return
		end
		plate.Visible = true
		selectForGamepad(openedFrom)
	end

	for index, section in ipairs(sections) do
		local item = buildMenuRow(column, {
			id = section.id,
			title = section.title,
			subtitle = section.subtitle,
			richSubtitle = section.richSubtitle,
			cyanDot = section.cyanDot,
			arrow = section.arrow,
			order = index + 1,
		}, false)
		item.Activated:Connect(function()
			if entering then
				return
			end
			openedFrom = item
			plate.Visible = false
			if section.id == "Stash" then
				MenuScene.SetShot("StashCamera")
				stash = StashMenu.Open(gui, getStash(), goBack)
			else
				heading.Text = string.upper(section.title)
				summary.Text = section.summary or ""
				if section.id == "Tutorial" then
					summary.Text = TUTORIAL .. (CONTROLS[UserInputService.PreferredInput] or CONTROLS[Enum.PreferredInput.KeyboardAndMouse])
				end
				settings.Visible = section.id == "Settings"
				options:Refresh()
				panel.Visible = true
			end
			selectForGamepad(firstButton())
		end)
	end

	back.Activated:Connect(goBack)

	track(UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(function()
		local selected = GuiService.SelectedObject
		if selected == nil or not selected:IsDescendantOf(gui) then
			selectForGamepad(firstButton())
		end
	end))
	track(UserInputService.InputBegan:Connect(function(input)
		if input.KeyCode == Enum.KeyCode.ButtonB then
			goBack()
		end
	end))

	local function finish(humanoid)
		StartMenu.Close()
		local camera = workspace.CurrentCamera
		if camera then
			camera.CameraSubject = humanoid
		end
		cameraController.Init()
	end

	play.Activated:Connect(function()
		if entering or LoadingScreen.IsOpen() then
			return
		end
		entering = true
		playLabel.Text = "ENTERING..."
		local humanoid = enterWorld()
		if openState ~= state then
			return
		end
		if humanoid then
			finish(humanoid)
			return
		end
		entering = false
		playLabel.Text = "RETRY PLAY"

		while openState == state and not entering do
			humanoid = getReadyHumanoid()
			if humanoid then
				finish(humanoid)
				return
			end
			task.wait(0.25)
		end
	end)

	selectForGamepad(play)
	task.spawn(prepare, state, gui)
end

return StartMenu
