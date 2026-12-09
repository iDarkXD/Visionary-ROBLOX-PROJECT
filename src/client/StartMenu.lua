local Players = game:GetService("Players")
local GuiService = game:GetService("GuiService")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local StartMenu = {}

-- Optional asset uploaded to Roblox with the background artwork only.
local BACKGROUND_IMAGE = ""
-- Optional BasePart in Workspace whose CFrame frames the scene behind the menu.
-- Without it, the camera is frozen where it was when the menu opened.
local MENU_CAMERA_PART_NAME = "MenuCamera"
local MENU_CAMERA_STEP = "VisionaryStartMenuCamera"

local sections = {
	{ id = "Tutorial", title = "Tutorial", subtitle = "Learn to Play", summary = "Leave the safe zone to explore and collect loot. Return to store it in your vault. If you die outside, you drop the loot you were carrying.\n\nPress V to switch camera views. In first person, hold L to make the pointer opaque." },
	{ id = "Character", title = "Character & Auras", subtitle = "Customize Loadout", summary = "Character and aura customization is in development." },
	{ id = "WeaponSkins", title = "Weapon Skins", subtitle = "Gun Skins & Wraps", summary = "Weapon customization is in development." },
	{ id = "Shop", title = "Shop", subtitle = "Spins & Gamepasses", summary = "The shop is in development." },
	{ id = "UpdateLog", title = "Update Log", subtitle = "Patch Notes", summary = "The first prototype includes the start menu, first- and third-person views, and an adjustable camera drag setting." },
	{ id = "Stash", title = "Stash", subtitle = "Stored Equipment", summary = "The vault is in development." },
	{ id = "Settings", title = "Settings", subtitle = "Camera Controls" },
}

-- Lifetime state of the open menu (nil when closed).
local openState

local function create(className, parent, properties)
	local instance = Instance.new(className)
	for name, value in pairs(properties) do
		instance[name] = value
	end
	instance.Parent = parent
	return instance
end

local function label(parent, content, size, font)
	return create("TextLabel", parent, {
		BackgroundTransparency = 1,
		Text = content,
		TextSize = size,
		Font = font,
		TextColor3 = Color3.fromRGB(244, 244, 239),
		TextXAlignment = Enum.TextXAlignment.Left,
	})
end

local function button(parent, title, subtitle, primary)
	local fill = primary and Color3.fromRGB(24, 64, 113) or Color3.fromRGB(15, 21, 22)
	local item = create("TextButton", parent, {
		Name = title,
		Size = UDim2.new(1, -5, 0, 52),
		BackgroundColor3 = fill,
		BackgroundTransparency = primary and 0.08 or 0.18,
		Modal = true,
		Text = "",
	})
	create("UICorner", item, { CornerRadius = UDim.new(0, 26) })
	create("UIStroke", item, {
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		Color = primary and Color3.fromRGB(111, 162, 225) or Color3.fromRGB(129, 141, 134),
		Transparency = 0.35,
	})
	local titleLabel = label(item, title, 18, Enum.Font.GothamBold)
	titleLabel.Position = UDim2.fromOffset(19, 0)
	titleLabel.Size = UDim2.new(1, -38, 1, 0)
	if subtitle then
		local hint = label(item, subtitle, 13, Enum.Font.Gotham)
		hint.Size = UDim2.new(0.44, -19, 1, 0)
		hint.Position = UDim2.fromScale(0.56, 0)
		hint.TextXAlignment = Enum.TextXAlignment.Right
		hint.TextColor3 = Color3.fromRGB(195, 204, 206)
		local function resizeText()
			hint.Visible = item.AbsoluteSize.X >= 365
			titleLabel.Size = hint.Visible and UDim2.new(0.56, -19, 1, 0) or UDim2.new(1, -38, 1, 0)
		end
		item:GetPropertyChangedSignal("AbsoluteSize"):Connect(resizeText)
		resizeText()
	end
	return item, titleLabel
end

-- Keeps the camera on a fixed shot while the menu is open, so the player cannot look
-- around or zoom behind it. Re-applied every frame in case something resets CameraType.
-- The framing part is looked up here because it may replicate after the menu opens.
local function lockMenuCamera()
	local frozenShot
	RunService:BindToRenderStep(MENU_CAMERA_STEP, Enum.RenderPriority.Camera.Value + 1, function()
		local camera = workspace.CurrentCamera
		if not camera then
			return
		end
		frozenShot = frozenShot or camera.CFrame
		local framePart = workspace:FindFirstChild(MENU_CAMERA_PART_NAME)
		camera.CameraType = Enum.CameraType.Scriptable
		camera.CFrame = framePart and framePart:IsA("BasePart") and framePart.CFrame or frozenShot
	end)
end

local function unlockMenuCamera()
	RunService:UnbindFromRenderStep(MENU_CAMERA_STEP)
	local camera = workspace.CurrentCamera
	if camera then
		camera.CameraType = Enum.CameraType.Custom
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
	-- Set together with the camera lock; nil if closed before Open finished waiting.
	if state.controls then
		unlockMenuCamera()
		state.controls:Enable()
	end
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
	local playerScripts = player:WaitForChild("PlayerScripts")
	local controls = require(playerScripts:WaitForChild("PlayerModule")):GetControls()
	local playerGui = player:WaitForChild("PlayerGui")
	if openState ~= state then
		return -- Closed while waiting.
	end
	controls:Disable()
	lockMenuCamera()
	state.controls = controls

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
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.03),
			NumberSequenceKeypoint.new(0.5, 0.23),
			NumberSequenceKeypoint.new(1, 0.68),
		}),
	})

	local column = create("ScrollingFrame", gui, {
		Position = UDim2.fromOffset(20, 48),
		Size = UDim2.new(1, -40, 1, -60),
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		CanvasSize = UDim2.fromOffset(0, 0),
		AutomaticCanvasSize = Enum.AutomaticSize.Y,
		ScrollingDirection = Enum.ScrollingDirection.Y,
		ScrollBarThickness = 4,
	})
	create("UISizeConstraint", column, { MaxSize = Vector2.new(460, math.huge) })
	create("UIListLayout", column, { Padding = UDim.new(0, 9), SortOrder = Enum.SortOrder.LayoutOrder })
	create("UIPadding", column, { PaddingLeft = UDim.new(0, 2), PaddingBottom = UDim.new(0, 6) })
	local logo = label(column, "VISIONARY", 49, Enum.Font.Arcade)
	logo.LayoutOrder = 0
	logo.Size = UDim2.new(1, -5, 0, 78)
	logo.TextScaled = true
	logo.TextColor3 = Color3.fromRGB(244, 214, 134)
	create("UITextSizeConstraint", logo, { MaxTextSize = 60 })
	create("UIStroke", logo, { Color = Color3.fromRGB(24, 28, 20), Thickness = 2 })
	local play, playLabel = button(column, "Play Multiplayer", "Enter the World", true)
	play.LayoutOrder = 1

	local panel = create("Frame", gui, {
		Position = column.Position,
		Size = column.Size,
		BackgroundColor3 = Color3.fromRGB(16, 23, 24),
		Visible = false,
	})
	create("UISizeConstraint", panel, { MaxSize = Vector2.new(460, 330) })
	create("UICorner", panel, { CornerRadius = UDim.new(0, 22) })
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
	drag.Size = UDim2.new(1, -32, 0, 52)
	local back = button(panel, "Back", nil, false)
	back.Position = UDim2.new(0, 16, 1, -64)
	back.Size = UDim2.new(1, -32, 0, 52)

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

	local entering = false
	local openedFrom
	for index, section in ipairs(sections) do
		local item = button(column, section.title, section.subtitle, false)
		item.LayoutOrder = index + 1
		item.Activated:Connect(function()
			if entering then
				return
			end
			openedFrom = item
			heading.Text = section.title
			summary.Text = section.summary or ""
			drag.Visible = section.id == "Settings"
			updateDragLabel()
			column.Visible = false
			panel.Visible = true
			selectForGamepad(drag.Visible and drag or back)
		end)
	end

	local function goBack()
		if not panel.Visible then
			return
		end
		panel.Visible = false
		column.Visible = true
		selectForGamepad(openedFrom)
	end
	back.Activated:Connect(goBack)

	-- Gamepad: select something when the player switches to a controller mid-menu,
	-- and let B return from a section to the main list.
	track(UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(function()
		local selected = GuiService.SelectedObject
		if selected == nil or not selected:IsDescendantOf(gui) then
			selectForGamepad(panel.Visible and (drag.Visible and drag or back) or play)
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
		if entering then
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
end

return StartMenu
