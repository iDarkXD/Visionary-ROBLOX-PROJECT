--[[
	Tracker (ModuleScript, client only)

	In a corner of the screen, how the missions that the player has taken are going.

		Tracker.Start(isVisible)  -- isVisible() says when to show it.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local MissionCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("MissionCatalog"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local Minimap = require(script.Parent:WaitForChild("Minimap"))
local MissionsClient = require(script.Parent:WaitForChild("MissionsClient"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local Tracker = {}

local WIDTH, MARGIN = 260, 14
local LINE_HEIGHT = 20
local GREEN = Color3.fromRGB(120, 226, 122)

local player = Players.LocalPlayer
local lines = {} -- The TextLabels.

local function newLine(panel, order)
	local line = label(panel, "", 14, Enum.Font.GothamBold)
	line.LayoutOrder = order
	line.Size = UDim2.new(1, 0, 0, LINE_HEIGHT)
	line.TextStrokeTransparency = 0.5
	table.insert(lines, line)
	return line
end

local function showMission(mission, line)
	local progress = MissionsClient.GetProgress(mission)
	local isDone = progress == mission.goal
	line.Visible = progress ~= nil
	line.Text = isDone and mission.name .. "  ·  see the captain"
		or ("%s  ·  %d / %d"):format(mission.name, progress or 0, mission.goal)
	line.TextColor3 = isDone and GREEN or UiKit.TEXT
end

-- Away from the chat and, on touch screens, from the buttons; on the right, under the minimap.
local function place(panel)
	local side = Inputs.IsTouch() and 0 or 1
	panel.AnchorPoint = Vector2.new(side, 0)
	panel.Position = side == 0 and UDim2.new(0, MARGIN, 0, 8)
		or UDim2.new(1, -MARGIN, Minimap.SHARE, Minimap.MARGIN + 8)
	for _, line in ipairs(lines) do
		line.TextXAlignment = side == 0 and Enum.TextXAlignment.Left or Enum.TextXAlignment.Right
	end
end

function Tracker.Start(isVisible)
	local gui = create("ScreenGui", player:WaitForChild("PlayerGui"), {
		Name = "VisionaryTracker",
		ResetOnSpawn = false,
		Enabled = false,
	})
	local panel = create("Frame", gui, { Size = UDim2.fromOffset(WIDTH, 200), BackgroundTransparency = 1 })
	create("UIListLayout", panel, { SortOrder = Enum.SortOrder.LayoutOrder })
	local ofMission = {}
	for index, mission in ipairs(MissionCatalog.LIST) do
		ofMission[mission] = newLine(panel, index)
	end

	MissionsClient.Listen(function()
		for mission, line in pairs(ofMission) do
			showMission(mission, line)
		end
	end)
	RunService.Heartbeat:Connect(function()
		local visible = isVisible()
		if visible and not gui.Enabled then
			place(panel)
		end
		gui.Enabled = visible
	end)
end

return Tracker
