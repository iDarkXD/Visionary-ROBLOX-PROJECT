--[[
	AirdropMenu (ModuleScript, client only)

	The computer of the radio tower: the map, where the player chooses where the supply drop falls.
	What cannot be chosen is in red (see AirdropRules). It only asks the server (see Airdrops), which
	checks it all again.

		              Mouse             Gamepad              Touch
		Choose        click             a place of the map   tap
		Adjust        the arrows        the arrows           the arrows
		Zoom          wheel, + and -    + and -              + and -
		Move the map  drag              follows the point    drag

		AirdropMenu.Init(mayOpen)  -- mayOpen() says whether the player is in the world.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local AirdropRules = require(Shared:WaitForChild("AirdropRules"))
local Lands = require(Shared:WaitForChild("Lands"))
local MapSites = require(Shared:WaitForChild("MapSites"))
local Screen = require(script.Parent:WaitForChild("Screen"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local AirdropMenu = {}

local SIZE = Vector2.new(900, 440) -- Low, so that it is big on phones.
local TOP = Screen.HEADER
local MAP = Vector2.new(math.floor((SIZE.Y - TOP) * MapSites.SIZE.X / MapSites.SIZE.Y), SIZE.Y - TOP)
local SIDE_X = MAP.X + 24
local SIDE = SIZE.X - SIDE_X
local ZOOMS = { 1, 2, 4 }
local BUTTON, BUTTON_GAP = Vector2.new((SIDE - 3 * 7) / 4, 50), 7 -- Of the arrows and the zoom: for a finger.
local NUDGE = 100 -- Studs that an arrow moves the point.
local DRAG = 8 -- Pixels: moving less than this is a click.
local METERS = 0.28 -- In a stud (as in Pings).
local ANSWER_SECONDS = 5
local CENTER = Vector2.new(0.5, 0.5)
local BELOW = Vector2.new(0.5, -1) -- The name of a place, which leaves it in sight.
local HINT = "Choose a point on the map."
local ARROWS = { { "◀", -1, 0 }, { "▲", 0, -1 }, { "▼", 0, 1 }, { "▶", 1, 0 } }

local player = Players.LocalPlayer
local remote
-- While it is open: { screen, keepOut, window, board, target, zoom (index of ZOOMS), middle (Vector2, share
-- of the map in the middle of the window), point (Vector2, studs), press, isWaiting, refused (why the server did not call it)... }.
local view

local function shareOf(x, z)
	return UDim2.fromScale(x / MapSites.SIZE.X, z / MapSites.SIZE.Y)
end

------------------------------------------------------------------------------- What is shown

local function showMap()
	local zoom = ZOOMS[view.zoom]
	local edge = 0.5 / zoom
	view.middle = Vector2.new(math.clamp(view.middle.X, edge, 1 - edge), math.clamp(view.middle.Y, edge, 1 - edge))
	view.board.Size = UDim2.fromScale(zoom, zoom)
	view.board.Position = UDim2.fromScale(0.5 - view.middle.X * zoom, 0.5 - view.middle.Y * zoom)
	view.zoomText.Text = zoom .. "×"
end

local function showPoint()
	local point = view.point
	local why = point and AirdropRules.Blocked(point.X, point.Y, view.keepOut)
	view.target.Visible = point ~= nil
	view.place.Text = HINT
	view.details.Text = ""
	if point then
		local color = why and UiKit.WARNING or UiKit.GOLD
		view.target.Position = shareOf(point.X, point.Y)
		view.targetText.TextColor3 = color
		view.ring.Color = color
		local land = Lands.At(MapSites.Origin() * Vector3.new(point.X, 0, point.Y))
		view.place.Text = MapSites.NameAt(point.X, point.Y) or string.upper(land or "Wilds")
		local from = view.keepOut.frame.Position
		local meters = (point - Vector2.new(from.X, from.Z)).Magnitude * METERS
		view.details.Text = ("%.1f km from the radio station"):format(meters / 1000)
	end
	view.why.Text = why or view.refused or ""
	local isReady = point ~= nil and not why and not view.isWaiting
	view.call.Active, view.call.AutoButtonColor = isReady, isReady
	view.call.BackgroundTransparency = isReady and 0 or 0.65
	view.callText.Text = view.isWaiting and "CALLING..." or "CALL THE AIRDROP"
end

local function choose(x, z)
	if view.isWaiting then
		return
	end
	view.refused = nil
	view.point = Vector2.new(math.clamp(x, 0, MapSites.SIZE.X), math.clamp(z, 0, MapSites.SIZE.Y))
	-- What an arrow moves out of the window comes back to it.
	local share = view.point / MapSites.SIZE
	local half = 0.5 / ZOOMS[view.zoom]
	view.middle = Vector2.new(
		math.clamp(view.middle.X, share.X - half, share.X + half),
		math.clamp(view.middle.Y, share.Y - half, share.Y + half)
	)
	showMap()
	showPoint()
end

local function changeZoom(by)
	view.zoom = math.clamp(view.zoom + by, 1, #ZOOMS)
	if by > 0 and view.point then
		view.middle = view.point / MapSites.SIZE
	end
	showMap()
end

local function call()
	local point = view.point
	if not point or view.isWaiting or AirdropRules.Blocked(point.X, point.Y, view.keepOut) then
		return
	end
	local this = view
	this.isWaiting = true
	showPoint()
	remote:FireServer(point.X, point.Y)
	task.delay(ANSWER_SECONDS, function()
		if view == this and this.isWaiting then
			this.isWaiting = false
			showPoint()
		end
	end)
end

------------------------------------------------------------------------------- The map

-- A piece of the map where nothing may fall. isRound: a circle.
local function addBlocked(position, size, isRound, rotation)
	local zone = create("Frame", view.board, {
		Name = "Blocked",
		AnchorPoint = CENTER,
		Position = position,
		Size = size,
		Rotation = rotation or 0,
		BackgroundColor3 = UiKit.WARNING,
		BackgroundTransparency = 0.62,
		BorderSizePixel = 0,
		ZIndex = 2,
	})
	if isRound then
		create("UICorner", zone, { CornerRadius = UDim.new(0.5, 0) })
	end
	UiKit.outline(zone, UiKit.WARNING, 0.2, 1)
end

local function addSites()
	for _, site in ipairs(MapSites.LIST) do
		if not site[5] then
			local button = create("TextButton", view.board, {
				Name = site[1],
				AnchorPoint = BELOW,
				Position = shareOf(site[2], site[3]),
				Size = UDim2.fromOffset(12 + #site[1] * 6, 15),
				BackgroundColor3 = UiKit.DARK,
				BackgroundTransparency = 0.25,
				BorderSizePixel = 0,
				Text = site[1],
				TextSize = 10,
				Font = Enum.Font.GothamBold,
				TextColor3 = UiKit.TEXT,
				ZIndex = 3,
			})
			view.firstSite = view.firstSite or button
			button.Activated:Connect(function()
				choose(site[2], site[3])
			end)
		end
	end
end

local function pointOf(input)
	return Vector2.new(input.Position.X, input.Position.Y)
end

local function isPointer(input)
	return input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch
end

-- A click chooses the point, and dragging moves the map.
local function followPointer()
	view.window.InputBegan:Connect(function(input)
		if isPointer(input) then
			view.press = { input = input, at = pointOf(input), middle = view.middle }
		end
	end)
	view.window.InputChanged:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseWheel then
			changeZoom(input.Position.Z > 0 and 1 or -1)
		end
	end)
	view.connections = {
		UserInputService.InputChanged:Connect(function(input)
			local press = view.press
			local isMouse = input.UserInputType == Enum.UserInputType.MouseMovement
			if not press or not (input == press.input or isMouse and press.input.UserInputType == Enum.UserInputType.MouseButton1) then
				return
			end
			local moved = pointOf(input) - press.at
			press.isDrag = press.isDrag or moved.Magnitude > DRAG
			if press.isDrag then
				view.middle = press.middle - moved / view.board.AbsoluteSize
				showMap()
			end
		end),
		UserInputService.InputEnded:Connect(function(input)
			local press = view.press
			local isMouse = input.UserInputType == Enum.UserInputType.MouseButton1
			if not press or not (input == press.input or isMouse and press.input.UserInputType == input.UserInputType) then
				return
			end
			view.press = nil
			if not press.isDrag then
				local share = (press.at - view.board.AbsolutePosition) / view.board.AbsoluteSize
				choose(share.X * MapSites.SIZE.X, share.Y * MapSites.SIZE.Y)
			end
		end),
	}
end

local function addMap(canvas)
	local window = create("TextButton", canvas, {
		Name = "Map",
		Position = UDim2.fromOffset(0, TOP),
		Size = UDim2.fromOffset(MAP.X, MAP.Y),
		BackgroundColor3 = UiKit.DARK,
		BorderSizePixel = 0,
		ClipsDescendants = true,
		AutoButtonColor = false,
		Selectable = false,
		Text = "",
	})
	UiKit.outline(window, UiKit.LINE, 0.1, 1)
	view.window = window
	view.board = create("Frame", window, { Name = "Board", BackgroundTransparency = 1 })
	for index, image in ipairs(MapSites.IMAGES) do
		create("ImageLabel", view.board, {
			Position = UDim2.fromScale((index - 1) % 2 / 2, (index - 1) // 2 / 2),
			Size = UDim2.fromScale(0.5, 0.5),
			BackgroundTransparency = 1,
			Image = image,
			ImageColor3 = Color3.fromHex("C4CBBF"),
		})
	end
	for _, zone in ipairs(AirdropRules.ZONES) do
		addBlocked(shareOf(zone[1], zone[2]), shareOf(2 * zone[3], 2 * zone[3]), true)
	end
	local frame, half = view.keepOut.frame, view.keepOut.half
	local turn = math.deg(math.atan2(frame.RightVector.Z, frame.RightVector.X))
	addBlocked(shareOf(frame.Position.X, frame.Position.Z), shareOf(2 * half.X, 2 * half.Y), false, turn)
	addSites()

	view.target = create("Frame", view.board, {
		Name = "Target",
		AnchorPoint = CENTER,
		Size = UDim2.fromOffset(26, 26),
		BackgroundTransparency = 1,
		Visible = false,
		ZIndex = 5,
	})
	UiKit.round(view.target, 13)
	view.ring = UiKit.outline(view.target, UiKit.GOLD, 0, 2)
	view.targetText = label(view.target, "+", 24, Enum.Font.GothamBold)
	view.targetText.Size = UDim2.fromScale(1, 1)
	view.targetText.TextXAlignment = Enum.TextXAlignment.Center
	followPointer()
end

------------------------------------------------------------------------------- Beside it

local function addText(canvas, y, height, size, font, color)
	local text = label(canvas, "", size, font)
	text.Position = UDim2.fromOffset(SIDE_X, TOP + y)
	text.Size = UDim2.fromOffset(SIDE, height)
	text.TextColor3 = color
	text.TextWrapped = true
	text.TextYAlignment = Enum.TextYAlignment.Top
	return text
end

local function addPill(canvas, text, column, y, onPressed)
	local pill = UiKit.pill(canvas, text, BUTTON.X, BUTTON.Y)
	pill.Position = UDim2.fromOffset(SIDE_X + (column - 1) * (BUTTON.X + BUTTON_GAP), TOP + y)
	pill.Activated:Connect(onPressed)
	return pill
end

local function addSide(canvas)
	UiKit.heading(canvas, "Drop point").Position = UDim2.fromOffset(SIDE_X, TOP)
	view.place = addText(canvas, 24, 34, 26, UiKit.FONT_DISPLAY, UiKit.TEXT)
	view.details = addText(canvas, 60, 18, 15, UiKit.FONT_BODY, UiKit.TEXT_DIM)
	view.why = addText(canvas, 82, 20, 15, UiKit.FONT_BODY, UiKit.WARNING)

	UiKit.heading(canvas, "Adjust").Position = UDim2.fromOffset(SIDE_X, TOP + 106)
	for index, arrow in ipairs(ARROWS) do
		addPill(canvas, arrow[1], index, 126, function()
			if view.point then
				choose(view.point.X + arrow[2] * NUDGE, view.point.Y + arrow[3] * NUDGE)
			end
		end)
	end
	UiKit.heading(canvas, "Zoom").Position = UDim2.fromOffset(SIDE_X, TOP + 184)
	addPill(canvas, "-", 1, 204, function()
		changeZoom(-1)
	end)
	view.zoomText = label(canvas, "", 18, UiKit.FONT_BODY)
	view.zoomText.Position = UDim2.fromOffset(SIDE_X + BUTTON.X + BUTTON_GAP, TOP + 204)
	view.zoomText.Size = UDim2.fromOffset(BUTTON.X, BUTTON.Y)
	view.zoomText.TextXAlignment = Enum.TextXAlignment.Center
	addPill(canvas, "+", 3, 204, function()
		changeZoom(1)
	end)

	local notes = addText(canvas, 266, 80, 15, UiKit.FONT_BODY, UiKit.TEXT_DIM)
	notes.LineHeight = 1.15
	notes.Text = ("Costs %d batteries. The crate takes %d seconds to land.\n\nEverybody in the server is told where it falls, and the red smoke draws the zombies around.")
		:format(AirdropRules.COST, AirdropRules.FALL_SECONDS)

	view.call, view.callText = UiKit.button(canvas, "Call the airdrop", nil, true)
	view.call.Position = UDim2.fromOffset(SIDE_X, SIZE.Y - 44)
	view.call.Size = UDim2.fromOffset(SIDE, 44)
	view.call.Activated:Connect(call)
end

local function open(frame, half)
	local screen = Screen.Open({
		name = "Radio",
		icon = "List",
		title = "Call an airdrop",
		size = SIZE,
		onClose = function()
			for _, connection in ipairs(view.connections) do
				connection:Disconnect()
			end
			view = nil
		end,
	})
	view = { screen = screen, keepOut = { frame = frame, half = half }, zoom = 1, middle = CENTER, connections = {} }
	addMap(screen.canvas)
	addSide(screen.canvas)
	showMap()
	showPoint()
	screen:SelectForGamepad(view.firstSite)
end

function AirdropMenu.Init(mayOpen)
	remote = ReplicatedStorage:WaitForChild("AirdropCall")
	remote.OnClientEvent:Connect(function(what, ...)
		if what == "Open" and not view and mayOpen() and MapSites.Origin() then
			open(...)
		elseif what == "Done" and view then
			view.screen:Close()
		elseif what == "Failed" and view then
			view.isWaiting, view.refused = false, (...)
			showPoint()
		end
	end)
end

return AirdropMenu
