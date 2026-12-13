--[[
	MissionMenu (ModuleScript, client only)

	The missions of the captain of the town: the player takes them there, and comes back for the
	reward. It only asks the server (see Missions).

		MissionMenu.Init(mayOpen)  -- mayOpen() says whether the player is in the world.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Currencies = require(Shared:WaitForChild("Currencies"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local MissionCatalog = require(Shared:WaitForChild("MissionCatalog"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local MissionsClient = require(script.Parent:WaitForChild("MissionsClient"))
local Screen = require(script.Parent:WaitForChild("Screen"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local MissionMenu = {}

local SIZE = Vector2.new(960, 410) -- Low, so that it is big on phones.
local TOP = Screen.HEADER + 30
local ROW, GAP = 82, 6
local BUTTON = Vector2.new(124, 34)
local GREEN = Color3.fromRGB(92, 204, 96)
local ACTIONS = {
	Accept = { text = "Accept", color = Color3.fromRGB(24, 64, 113) },
	Claim = { text = "Get reward", color = Color3.fromRGB(38, 104, 46) },
	Drop = { text = "Give up", color = UiKit.DARK },
}
local HELP = ("Take up to %d at once. Come back here for the reward."):format(MissionCatalog.MOST)

local remote
local view -- While it is open: { screen, rows ({ update, button }...) }.

local function rewardOf(mission)
	local rewards = { Currencies.Name(mission.virions, "Virions") }
	for _, entry in ipairs(mission.items or {}) do
		local name = ItemCatalog.ITEMS[entry.id].name
		if entry.rarity then
			name = ItemCatalog.TierName(entry) .. " " .. name
		end
		table.insert(rewards, (entry.amount or 1) > 1 and name .. " x" .. entry.amount or name)
	end
	return table.concat(rewards, "  +  ")
end

local function newText(parent, text, y, height, size, font, color)
	local line = label(parent, text, size, font)
	line.Position = UDim2.fromOffset(16, y)
	line.Size = UDim2.new(1, -BUTTON.X - 54, 0, height)
	line.TextColor3 = color
	line.TextTruncate = Enum.TextTruncate.AtEnd
	return line
end

-- Returns the bar, and what fills it.
local function newBar(parent)
	local track, fill = UiKit.bar(parent, GREEN)
	track.AnchorPoint = Vector2.new(0, 1)
	track.Position = UDim2.fromScale(0, 1)
	track.Size = UDim2.new(1, 0, 0, 2)
	return track, fill
end

local function addRow(parent, index, mission)
	local frame = create("Frame", parent, {
		Name = mission.id,
		Position = UDim2.fromOffset(1, 1 + (index - 1) * (ROW + GAP)),
		Size = UDim2.new(1, -12, 0, ROW),
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.4,
		BorderSizePixel = 0,
	})
	newText(frame, mission.name, 10, 20, 15, Enum.Font.GothamBold, UiKit.TEXT)
	newText(frame, mission.description:format(mission.goal), 31, 16, 12, Enum.Font.Gotham, UiKit.TEXT_DIM)
	newText(frame, rewardOf(mission), 52, 18, 12, Enum.Font.GothamBold, UiKit.GOLD)
	local count = label(frame, "", 13, Enum.Font.GothamBold)
	count.AnchorPoint = Vector2.new(1, 0)
	count.Position = UDim2.new(1, -16, 0, 8)
	count.Size = UDim2.fromOffset(BUTTON.X, 24)
	count.TextXAlignment = Enum.TextXAlignment.Center
	local bar, fill = newBar(frame)

	local button, text = UiKit.button(frame, "", nil, false)
	button.BackgroundTransparency = 0.1
	button.AnchorPoint = Vector2.new(1, 0)
	button.Size = UDim2.fromOffset(BUTTON.X, BUTTON.Y)
	text.Position, text.Size = UDim2.new(), UDim2.fromScale(1, 1)
	text.TextXAlignment = Enum.TextXAlignment.Center
	local action
	button.Activated:Connect(function()
		remote:FireServer(action, mission.id)
	end)

	local function update()
		local progress = MissionsClient.GetProgress(mission)
		local isDone = progress == mission.goal
		action = not progress and "Accept" or isDone and "Claim" or "Drop"
		text.Text = ACTIONS[action].text
		button.BackgroundColor3 = ACTIONS[action].color
		button.Position = UDim2.new(1, -16, 0, progress and 34 or (ROW - BUTTON.Y) / 2)
		count.Text = progress and ("%d / %d"):format(progress, mission.goal) or ""
		count.TextColor3 = isDone and GREEN or UiKit.TEXT
		bar.Visible = progress ~= nil
		fill.Size = UDim2.fromScale((progress or 0) / mission.goal, 1)
	end
	update()
	return { update = update, button = button }
end

local function open()
	local screen = Screen.Open({
		name = "Missions",
		icon = "List",
		title = "Missions",
		size = SIZE,
		onClose = function()
			view = nil
		end,
	})
	view = { screen = screen, rows = {} }
	local help = label(screen.canvas, HELP, 13, Enum.Font.Gotham)
	help.Position = UDim2.fromOffset(0, Screen.HEADER - 6)
	help.Size = UDim2.new(1, 0, 0, 24)
	help.TextColor3 = UiKit.TEXT_DIM
	local list = UiKit.scroller(screen.canvas, "List")
	list.Position = UDim2.fromOffset(0, TOP)
	list.Size = UDim2.new(1, 0, 1, -TOP)
	list.CanvasSize = UDim2.fromOffset(0, #MissionCatalog.LIST * (ROW + GAP))
	for index, mission in ipairs(MissionCatalog.LIST) do
		view.rows[index] = addRow(list, index, mission)
	end
	screen:SelectForGamepad(view.rows[1].button)
end

function MissionMenu.Init(mayOpen)
	remote = ReplicatedStorage:WaitForChild("Missions")
	remote.OnClientEvent:Connect(function(what)
		if what == "Open" and not view and mayOpen() then
			open()
		end
	end)
	MissionsClient.Listen(function()
		for _, row in ipairs(view and view.rows or {}) do
			row.update()
		end
	end)
	InventoryClient.Listen(function(_, message, _, isGood)
		if view and message then
			view.screen:SetMessage(message, isGood)
		end
	end)
end

return MissionMenu
