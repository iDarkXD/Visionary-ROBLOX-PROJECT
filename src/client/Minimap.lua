--[[
	Minimap (ModuleScript, client only)

	In the top right corner, the land around the player, as in the map of the plaza, with the north
	up: an arrow in the middle is the player, and turns to where the camera looks. (A map that turns
	would not be cut at the edges: Roblox does not cut what is turned.)

		Minimap.Start(isVisible)   -- isVisible() says when to show it.
		Minimap.Heading() -> where the camera looks, in degrees from the north, clockwise; or nil
		Minimap.SHARE              -- Of the height of the screen that it takes, with its margin...
		Minimap.MARGIN             -- ...which is this, in pixels (see Tracker, which goes under it).

	Where the map is comes from Workspace.Map.Lands (see tools/map/MapBuilder.lua): its "Origin" is
	its north-west corner, with X to the east and Z to the south. Its picture is the one of the board
	of the plaza (MAP_IMAGES in tools/town/TownBuildings.lua), in four quarters; if the land is drawn
	again, they have to be changed here too.
]]

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local Minimap = {}

Minimap.SHARE = 0.27
Minimap.MARGIN = 10

local MAP_IMAGES = { "rbxassetid://73582601141889", "rbxassetid://134171929531828", "rbxassetid://101369056354079", "rbxassetid://139954122809706" }
local MAP_SIZE = Vector2.new(12000, 9008) -- Studs that the picture covers (Plan.HIGH - Plan.LOW, in MapPlan).
local VIEW = 650 -- Studs from one side of the minimap to the other.
local ARROW_COLOR = Color3.fromRGB(255, 206, 84)
local NORTH_COLOR = Color3.fromRGB(255, 96, 86)

local player = Players.LocalPlayer
local lands -- The StringValue, once it is there.

local function origin()
	if not lands or not lands.Parent then
		local map = workspace:FindFirstChild("Map")
		lands = map and map:FindFirstChild("Lands")
	end
	return lands and lands:GetAttribute("Origin")
end

function Minimap.Heading()
	local camera, corner = workspace.CurrentCamera, origin()
	if not camera or not corner then
		return nil
	end
	local look = corner:VectorToObjectSpace(camera.CFrame.LookVector)
	if look.X * look.X + look.Z * look.Z < 1e-6 then
		return nil
	end
	return math.deg(math.atan2(look.X, -look.Z)) % 360
end

function Minimap.Start(isVisible)
	local gui = create("ScreenGui", player:WaitForChild("PlayerGui"), {
		Name = "VisionaryMinimap",
		ResetOnSpawn = false,
		Enabled = false,
	})
	local frame = create("Frame", gui, {
		Name = "Minimap",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -Minimap.MARGIN, 0, Minimap.MARGIN),
		Size = UDim2.fromScale(Minimap.SHARE, Minimap.SHARE),
		SizeConstraint = Enum.SizeConstraint.RelativeYY,
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.2,
		BorderSizePixel = 0,
		ClipsDescendants = true,
	})
	-- Its edge, over it.
	local rim = create("Frame", gui, {
		Name = "Rim",
		AnchorPoint = frame.AnchorPoint,
		Position = frame.Position,
		Size = frame.Size,
		SizeConstraint = frame.SizeConstraint,
		BackgroundTransparency = 1,
	})
	UiKit.outline(rim, UiKit.TEXT, 0.55)
	local map = create("Frame", frame, { Name = "Map", BackgroundTransparency = 1 })
	for index, image in ipairs(MAP_IMAGES) do
		create("ImageLabel", map, {
			Position = UDim2.fromScale((index - 1) % 2 / 2, (index - 1) // 2 / 2),
			Size = UDim2.fromScale(0.5, 0.5),
			BackgroundTransparency = 1,
			Image = image,
			ScaleType = Enum.ScaleType.Stretch,
		})
	end
	local arrow = label(rim, "▲", 18, Enum.Font.GothamBlack)
	arrow.AnchorPoint = Vector2.new(0.5, 0.5)
	arrow.Position = UDim2.fromScale(0.5, 0.5)
	arrow.Size = UDim2.fromOffset(20, 20)
	arrow.TextXAlignment = Enum.TextXAlignment.Center
	arrow.TextColor3 = ARROW_COLOR
	arrow.TextStrokeTransparency = 0.3
	local north = label(rim, "N", 13, Enum.Font.GothamBlack)
	north.AnchorPoint = Vector2.new(0.5, 0)
	north.Position = UDim2.new(0.5, 0, 0, 3)
	north.Size = UDim2.fromOffset(16, 16)
	north.TextXAlignment = Enum.TextXAlignment.Center
	north.TextColor3 = NORTH_COLOR
	north.TextStrokeTransparency = 0.3

	RunService.RenderStepped:Connect(function()
		local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
		local corner, heading = origin(), Minimap.Heading()
		local shown = isVisible() and root ~= nil and corner ~= nil and heading ~= nil
		gui.Enabled = shown
		if not shown then
			return
		end
		local size = frame.AbsoluteSize.X
		local pixels = size / VIEW -- For each stud.
		local point = corner:PointToObjectSpace(root.Position)
		map.Size = UDim2.fromOffset(MAP_SIZE.X * pixels, MAP_SIZE.Y * pixels)
		map.Position = UDim2.new(0.5, -point.X * pixels, 0.5, -point.Z * pixels)
		arrow.Rotation = heading
	end)
end

return Minimap
