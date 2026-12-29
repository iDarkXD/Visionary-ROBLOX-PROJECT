--[[
	Screen (ModuleScript, client only)

	What the screens that open in front of the world because of something in it have in common,
	like the store's. They close with the button, with the key of the inventory, or if the player
	dies or walks away. How they look is in MenuShell. There is one at a time.

		Screen.Init()
		Screen.Open({ name, icon, title, size (Vector2), onClose }) -> screen   -- icon: see MenuShell.
		screen.canvas                    -- A Frame of that size. The first HEADER pixels are taken.
		screen:SetMessage(text, isGood)  -- For a while.
		screen:SelectForGamepad(button)  -- If there is nothing selected.
		screen:Close()
		Screen.IsOpen()                  -- Whether there is any.
		Screen.Tab(parent, text) -> a button to change what is shown, and a function to light it
]]

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Currencies = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Currencies"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local MenuShell = require(script.Parent:WaitForChild("MenuShell"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local Screen = {}
Screen.__index = Screen

Screen.HEADER = 44

local LEAVE_DISTANCE = 16 -- Studs from where the player was.
local CLOSED_SECONDS = 0.1

local player = Players.LocalPlayer
local current
local closedAt = -math.huge

local function rootOf()
	return player.Character and player.Character:FindFirstChild("HumanoidRootPart")
end

local function isAlive(root)
	local humanoid = root.Parent:FindFirstChildOfClass("Humanoid")
	return humanoid ~= nil and humanoid.Health > 0
end

local function buildHeader(self, title)
	UiKit.title(self.canvas, title)
	local money = label(self.canvas, "", 16, UiKit.FONT_BODY)
	money.AnchorPoint = Vector2.new(1, 0)
	money.Position = UDim2.fromScale(1, 0)
	money.Size = UDim2.new(0.4, 0, 0, 32)
	money.TextXAlignment = Enum.TextXAlignment.Right
	money.TextColor3 = UiKit.TEXT_DIM
	money.RichText = true
	local function showMoney()
		money.Text = ('Virions <font color="#9BD45A"><b>%s</b></font>')
			:format(Currencies.Write(player:GetAttribute("Virions") or 0))
	end
	table.insert(self.connections, player:GetAttributeChangedSignal("Virions"):Connect(showMoney))
	showMoney()
end

function Screen.Open(info)
	if current then
		current:Close()
	end
	local self = setmetatable({ onClose = info.onClose, connections = {} }, Screen)
	self.shell = MenuShell.New({
		name = info.name,
		size = info.size,
		onClose = function()
			self:Close()
		end,
	})
	self.canvas = self.shell.canvas
	local _, light = self.shell:AddTab(info.name, info.icon)
	light(true)
	current = self
	buildHeader(self, info.title)
	local root = rootOf()
	local start = root and root.Position
	table.insert(self.connections, RunService.Heartbeat:Connect(function()
		local now = rootOf()
		if not now or not start or not isAlive(now) or (now.Position - start).Magnitude > LEAVE_DISTANCE then
			self:Close()
		end
	end))
	return self
end

function Screen:SetMessage(text, isGood)
	self.shell:Say(text, isGood)
end

function Screen:SelectForGamepad(button)
	self.shell:SelectForGamepad(button)
end

function Screen:Close()
	if current ~= self then
		return
	end
	current = nil
	closedAt = os.clock()
	for _, connection in ipairs(self.connections) do
		connection:Disconnect()
	end
	self.shell:Destroy()
	if self.onClose then
		self.onClose()
	end
end

function Screen.Tab(parent, text)
	local tab = create("TextButton", parent, {
		Name = text,
		Text = string.upper(text),
		TextSize = 11,
		Font = UiKit.FONT_TECH,
		BackgroundColor3 = UiKit.GOLD,
		BorderSizePixel = 0,
	})
	local stroke = UiKit.outline(tab, UiKit.LINE, 0.3, 1)
	return tab, function(active)
		tab.BackgroundColor3 = active and UiKit.GOLD or UiKit.PANEL
		tab.BackgroundTransparency = active and 0 or 0.25
		tab.TextColor3 = active and UiKit.DARK or UiKit.TEXT_DIM
		stroke.Color = active and UiKit.GOLD or UiKit.LINE
	end
end

-- Also just after closing it, so that the key that does it does not do anything else.
function Screen.IsOpen()
	return current ~= nil or os.clock() - closedAt < CLOSED_SECONDS
end

function Screen.Init()
	for _, name in ipairs({ "Inventory", "Close" }) do
		Inputs.OnPressed(name, function()
			if current then
				current:Close()
			end
		end)
	end
end

return Screen
