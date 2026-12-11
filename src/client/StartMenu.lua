local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local GuiService = game:GetService("GuiService")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local InventoryLayout = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("InventoryLayout"))
local LoadingScreen = require(ReplicatedFirst:WaitForChild("LoadingScreen"))
local Graphics = require(script.Parent:WaitForChild("Graphics"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local MenuScene = require(script.Parent:WaitForChild("MenuScene"))
local StashMenu = require(script.Parent:WaitForChild("StashMenu"))
local TopBar = require(script.Parent:WaitForChild("TopBar"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))
local WorldLoading = require(script.Parent:WaitForChild("WorldLoading"))

local create, label, button = UiKit.create, UiKit.label, UiKit.button

local StartMenu = {}

-- Uploaded from assets/ui/logo_visionary.png (1024x256).
local LOGO_IMAGE = "rbxassetid://106379048234575"
-- Image asset id of assets/ui/menu_background.png once uploaded, e.g. "rbxassetid://123".
-- Empty: the 3D scene of MenuScene is shown instead.
local BACKGROUND_IMAGE = ""
-- Until the 3D scene is ready (or if there is none), this BasePart in Workspace frames the
-- map instead. Without it, the camera is frozen where it was when the menu opened.
local MENU_CAMERA_PART_NAME = "MenuCamera"
local MENU_CAMERA_STEP = "VisionaryStartMenuCamera"
local IMAGE_SECONDS = 4 -- The most that they are waited for.

local TUTORIAL = "Leave the safe zone to explore and collect loot, but watch out for the zombies: at night there are more, and faster. Return to store it in the vault. If you die out there, or leave the game in the middle of a fight, you drop everything you were carrying in a chest.\n\n"
local CONTROLS = {
	[Enum.PreferredInput.KeyboardAndMouse] = "Tab: inventory. 1-9: use slots. Click: attack, or switch on a flashlight. Right click: aim. R: reload. E: pick up, or hold it to open. Shift: run. C: crouch, or slide while running. Z: dive to the ground. V: switch camera. L: free the mouse in third person.",
	[Enum.PreferredInput.Gamepad] = "Y: inventory. Bumpers: change weapon. Right trigger: attack, or switch on a flashlight. Left trigger: aim. X: reload or pick up, or hold it to open. Press the left stick to run. B: crouch, or slide while running. D-pad: down to dive, up to switch camera, right and left to choose an item and use it.",
	[Enum.PreferredInput.Touch] = "The buttons on the right are to attack, aim, reload, run, crouch and dive, and those at the top, for the inventory and the camera. Attack also switches on a flashlight. Tap a slot to use it, and a sign to pick something up. Hold the sign of a crate to open it.",
}

local sections = {
	{ id = "Tutorial", title = "Tutorial", subtitle = "Learn to Play" },
	{ id = "Character", title = "Character & Auras", subtitle = "Customize Loadout", summary = "Character and aura customization is in development." },
	{ id = "WeaponSkins", title = "Weapon Skins", subtitle = "Gun Skins & Wraps", summary = "Weapon customization is in development." },
	{ id = "Shop", title = "Shop", subtitle = "Spins & Gamepasses", summary = "The shop is in development." },
	{ id = "UpdateLog", title = "Update Log", subtitle = "Patch Notes", summary = "The first prototype includes the start menu, first- and third-person views, and an adjustable camera drag setting." },
	{ id = "Stash", title = "Stash", subtitle = "Stored Equipment" },
	{ id = "Settings", title = "Settings", subtitle = "Camera & Graphics" },
}

-- Lifetime state of the open menu (nil when closed).
local openState
-- Field of view to give back to the game when the menu closes.
local savedFieldOfView

-- Keeps the camera on a fixed shot while the menu is open, so the player cannot look
-- around or zoom behind it. Re-applied every frame in case something resets CameraType.
-- The framing part is looked up here because it may replicate after the menu opens.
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

-- What the player has in the vault, for StashMenu.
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
		unlocked = InventoryLayout.STASH_SLOTS,
		total = InventoryLayout.STASH_SLOTS + InventoryLayout.LOCKED_STASH_SLOTS,
	}
end

-- The scene and the images of the menu, behind the LoadingScreen. Yields.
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

-- enterWorld() requests the spawn and yields; returns the Humanoid, or nil on timeout.
-- getReadyHumanoid() returns the spawned Humanoid right now, or nil.
function StartMenu.Open(cameraController, enterWorld, getReadyHumanoid)
	if openState then
		return
	end
	-- Reserve the state before any yield so a second Open call cannot build a second menu.
	local connections = {}
	openState = { connections = connections }
	local state = openState

	local player = Players.LocalPlayer
	local playerGui = player:WaitForChild("PlayerGui")
	if openState ~= state then
		return -- Closed while waiting.
	end
	-- Movement needs no lock: the player has no character until the server spawns one.
	-- Do not wait for Roblox's PlayerModule here; its location depends on the place settings.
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
		BackgroundColor3 = Color3.fromRGB(7, 13, 14),
		BorderSizePixel = 0,
	})
	create("UIGradient", shade, {
		-- The artwork is already dark on the left, so it needs a little less shading than the 3D scene.
		Transparency = BACKGROUND_IMAGE ~= "" and NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.35),
			NumberSequenceKeypoint.new(0.5, 0.85),
			NumberSequenceKeypoint.new(1, 1),
		}) or NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.25),
			NumberSequenceKeypoint.new(0.45, 0.75),
			NumberSequenceKeypoint.new(0.7, 1),
			NumberSequenceKeypoint.new(1, 1),
		}),
	})

	local column = create("ScrollingFrame", gui, {
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		CanvasSize = UDim2.fromOffset(0, 0),
		AutomaticCanvasSize = Enum.AutomaticSize.Y,
		ScrollingDirection = Enum.ScrollingDirection.Y,
		ScrollBarThickness = 4,
	})
	create("UISizeConstraint", column, { MaxSize = Vector2.new(365, math.huge) })
	create("UIListLayout", column, { Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder })
	create("UIPadding", column, { PaddingLeft = UDim.new(0, 2), PaddingBottom = UDim.new(0, 6) })
	create("ImageLabel", column, {
		Name = "Logo",
		LayoutOrder = 0,
		Size = UDim2.new(1, -5, 0, 92),
		BackgroundTransparency = 1,
		Image = LOGO_IMAGE,
		ScaleType = Enum.ScaleType.Fit,
	})
	local play, playLabel = button(column, "Play Multiplayer", "Enter the World", true)
	play.LayoutOrder = 1

	local panel = create("Frame", gui, {
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.15,
		BorderSizePixel = 0,
		Visible = false,
	})
	create("UISizeConstraint", panel, { MaxSize = Vector2.new(365, 330) })
	track(TopBar.Watch(function(height)
		local top = height + 6
		for _, each in ipairs({ column, panel }) do
			each.Position = UDim2.fromOffset(20, top)
			each.Size = UDim2.new(1, -40, 1, -top - 12)
		end
	end))
	local heading = label(panel, "", 24, Enum.Font.GothamBold)
	heading.Position = UDim2.fromOffset(20, 16)
	heading.Size = UDim2.new(1, -40, 0, 40)
	heading.TextScaled = true
	create("UITextSizeConstraint", heading, { MaxTextSize = 24 })
	local summary = label(panel, "", 16, Enum.Font.Gotham)
	summary.Position = UDim2.fromOffset(20, 62)
	summary.Size = UDim2.new(1, -40, 1, -138)
	summary.TextWrapped = true
	summary.TextScaled = true
	summary.TextYAlignment = Enum.TextYAlignment.Top
	create("UITextSizeConstraint", summary, { MaxTextSize = 16 })
	local drag, dragLabel = button(panel, "Camera Drag", nil, false)
	drag.Position = UDim2.fromOffset(16, 70)
	drag.Size = UDim2.new(1, -32, 0, 40)
	local graphics, graphicsLabel = button(panel, "Low Graphics", nil, false)
	graphics.Position = UDim2.fromOffset(16, 116)
	graphics.Size = UDim2.new(1, -32, 0, 40)
	local graphicsHint = label(panel, "For weaker devices: without shadows, and with less detail far away.", 12, Enum.Font.Gotham)
	graphicsHint.Position = UDim2.fromOffset(20, 162)
	graphicsHint.Size = UDim2.new(1, -40, 0, 32)
	graphicsHint.TextColor3 = UiKit.TEXT_DIM
	graphicsHint.TextWrapped = true
	graphicsHint.TextYAlignment = Enum.TextYAlignment.Top
	local back = button(panel, "Back", nil, false)
	back.Position = UDim2.new(0, 16, 1, -56)
	back.Size = UDim2.new(1, -32, 0, 40)

	local function selectForGamepad(item)
		if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
			GuiService.SelectedObject = item
		end
	end

	local function updateDragLabel()
		dragLabel.Text = cameraController.IsDragEnabled() and "Camera Drag · On" or "Camera Drag · Off"
	end
	drag.Activated:Connect(function()
		cameraController.SetDragEnabled(not cameraController.IsDragEnabled())
		updateDragLabel()
	end)

	local function updateGraphicsLabel()
		graphicsLabel.Text = Graphics.IsLow() and "Low Graphics · On" or "Low Graphics · Off"
	end
	graphics.Activated:Connect(function()
		Graphics.SetLow(not Graphics.IsLow())
		updateGraphicsLabel()
	end)

	local entering = false
	local openedFrom
	local stash -- The stash menu while it is open.

	local function firstButton()
		if stash then
			return stash.firstButton
		elseif panel.Visible then
			return drag.Visible and drag or back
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
		column.Visible = true
		selectForGamepad(openedFrom)
	end

	for index, section in ipairs(sections) do
		local item = button(column, section.title, section.subtitle, false)
		item.LayoutOrder = index + 1
		item.Activated:Connect(function()
			if entering then
				return
			end
			openedFrom = item
			column.Visible = false
			if section.id == "Stash" then
				MenuScene.SetShot("StashCamera")
				stash = StashMenu.Open(gui, getStash(), goBack)
			else
				heading.Text = section.title
				summary.Text = section.summary or ""
				if section.id == "Tutorial" then
					summary.Text = TUTORIAL .. CONTROLS[UserInputService.PreferredInput]
				end
				for _, each in ipairs({ drag, graphics, graphicsHint }) do
					each.Visible = section.id == "Settings"
				end
				updateDragLabel()
				updateGraphicsLabel()
				panel.Visible = true
			end
			selectForGamepad(firstButton())
		end)
	end

	back.Activated:Connect(goBack)

	-- Gamepad: select something when the player switches to a controller mid-menu,
	-- and let B return from a section to the main list.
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
		playLabel.Text = "Entering…"
		local humanoid = enterWorld()
		if openState ~= state then
			return
		end
		if humanoid then
			finish(humanoid)
			return
		end
		entering = false
		playLabel.Text = "Retry Play"

		-- The server may still deliver the character after the timeout. Never leave it
		-- exposed in the world behind the menu. Stops when the player retries.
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
