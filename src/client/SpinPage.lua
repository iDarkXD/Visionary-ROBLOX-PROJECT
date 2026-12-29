--[[
	SpinPage (ModuleScript, client only)

	The page of the InventoryMenu about the spins (see SpinCatalog): a button for each kind, with how many
	the player has. Each one opens a menu of its own, which is a ModuleScript in MENUS with
		New(parent, { size, isSmall, goTo }) -> menu. `goTo` is the one of the pages. It has:
			menu.first       -- What is selected first with a gamepad.
			menu:Refresh()   -- When what the player has changes.
			menu:Destroy()
	The kinds with none are not ready yet. There is a sky behind, that takes the whole screen.
]]

local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local SpinCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("SpinCatalog"))
local BranchSpins = require(script.Parent:WaitForChild("BranchSpins"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local StarrySky = require(script.Parent:WaitForChild("StarrySky"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local SpinPage = {}
SpinPage.__index = SpinPage

SpinPage.HELP = {}

local MENUS = { Branch = BranchSpins, Booster = BranchSpins }

local TITLE_HEIGHT = 42 -- There is none on small screens.
local MENU_HEADER, SMALL_MENU_HEADER = 42, 36
local CARD_GAP = 16
local MOST_HEIGHT = 330
local BACK = Vector2.new(64, 28)
local DIM = 0.55 -- What is not ready.

local function writeCount(count)
	return count == 1 and "You have 1" or ("You have %d"):format(count)
end

------------------------------------------------------------------------------- The kinds

function SpinPage:_newCard(kind, x, y, width, height)
	local isReady = MENUS[kind.id] ~= nil
	local dim = isReady and 0 or DIM
	local card = create("TextButton", self.home, {
		Name = kind.id,
		Text = "",
		AutoButtonColor = false,
		Position = UDim2.fromOffset(x, y),
		Size = UDim2.fromOffset(width, height),
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.35,
		BorderSizePixel = 0,
	})
	-- Its colour comes up from the bottom.
	local wash = create("Frame", card, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = kind.color, BorderSizePixel = 0 })
	local gradient = create("UIGradient", wash, { Rotation = 90 })
	create("Frame", card, {
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.fromScale(0, 1),
		Size = UDim2.new(1, 0, 0, 3),
		BackgroundColor3 = kind.color,
		BackgroundTransparency = dim,
		BorderSizePixel = 0,
	})
	local function text(content, size, font, top, textHeight, color)
		local part = label(card, content, size, font)
		part.Position = UDim2.new(0, 20, top, 0)
		part.Size = UDim2.new(1, -40, textHeight, 0)
		part.TextXAlignment = Enum.TextXAlignment.Center
		part.TextColor3 = color
		part.TextTransparency = dim
		return part
	end
	text(kind.icon, math.floor(height * 0.24), UiKit.FONT_DISPLAY, 0.08, 0.36, UiKit.TEXT)
	text(string.upper(kind.name), 22, UiKit.FONT_DISPLAY, 0.48, 0.1, UiKit.TEXT)
	local description = text(kind.description, 14, UiKit.FONT_BODY, 0.59, 0.18, UiKit.TEXT_DIM)
	description.TextWrapped = true
	description.TextYAlignment = Enum.TextYAlignment.Top
	local count = text("COMING SOON", 12, UiKit.FONT_TECH, 0.82, 0.1, isReady and kind.color or UiKit.TEXT_DIM)

	local function light(isLit)
		local strength = not isReady and 0.9 or isLit and 0.45 or 0.7
		gradient.Transparency = NumberSequence.new(1, strength)
	end
	light(false)
	if isReady then
		for event, isLit in pairs({ MouseEnter = true, SelectionGained = true, MouseLeave = false, SelectionLost = false }) do
			card[event]:Connect(function()
				light(isLit)
			end)
		end
		card.Activated:Connect(function()
			light(false)
			self:_open(kind)
		end)
	else
		card.Active, card.Selectable = false, false
	end
	return { kind = kind, button = card, count = isReady and count or nil }
end

function SpinPage:_buildHome()
	local size = self.shell.size
	self.home = create("Frame", self.frame, { Name = "Home", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
	local top = 0
	if not self.shell.isSmall then
		UiKit.title(self.home, "Spins")
		top = TITLE_HEIGHT
	end
	local width = (size.X + CARD_GAP) / #SpinCatalog.KINDS - CARD_GAP
	local height = math.min(MOST_HEIGHT, size.Y - top)
	local y = top + (size.Y - top - height) / 2
	self.cards = {}
	for index, kind in ipairs(SpinCatalog.KINDS) do
		self.cards[index] = self:_newCard(kind, (index - 1) * (width + CARD_GAP), y, width, height)
	end
end

------------------------------------------------------------------------------- The menu of each kind

function SpinPage:_open(kind)
	self:_close()
	self.home.Visible = false
	local size, isSmall = self.shell.size, self.shell.isSmall
	local header = isSmall and SMALL_MENU_HEADER or MENU_HEADER
	local frame = create("Frame", self.frame, { Name = kind.id, Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
	local back = UiKit.pill(frame, "‹  Back", BACK.X, BACK.Y)
	back.Position = UDim2.fromOffset(1, 3)
	back.Activated:Connect(function()
		self:_close()
	end)
	local title = UiKit.title(frame, kind.name)
	title.Position = UDim2.fromOffset(BACK.X + 18, 0)
	local count = label(frame, "", 14, UiKit.FONT_TECH)
	count.AnchorPoint = Vector2.new(1, 0)
	count.Position = UDim2.fromScale(1, 0)
	count.Size = UDim2.fromOffset(300, 32)
	count.TextXAlignment = Enum.TextXAlignment.Right
	count.TextColor3 = kind.color

	local body = create("Frame", frame, {
		Name = "Body",
		Position = UDim2.fromOffset(0, header),
		Size = UDim2.new(1, 0, 1, -header),
		BackgroundTransparency = 1,
	})
	local menu = MENUS[kind.id].New(body, {
		size = Vector2.new(size.X, size.Y - header),
		isSmall = isSmall,
		goTo = self.goTo,
		kind = kind,
	})
	self.menu = { kind = kind, frame = frame, content = menu, count = count }
	self:_update()
	if Inputs.IsGamepad() then
		GuiService.SelectedObject = menu.first
	end
end

function SpinPage:_close()
	local menu = self.menu
	if not menu then
		return
	end
	self.menu = nil
	menu.content:Destroy()
	menu.frame:Destroy()
	self.home.Visible = true
	self:_update()
	if Inputs.IsGamepad() then
		GuiService.SelectedObject = self:GetFirst()
	end
end

-------------------------------------------------------------------------------

function SpinPage.New(shell, goTo)
	local self = setmetatable({
		frame = create("Frame", shell.canvas, { Name = "Spins", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 }),
		shell = shell,
		goTo = goTo,
	}, SpinPage)
	self:_buildHome()
	self.frame:GetPropertyChangedSignal("Visible"):Connect(function()
		self:_showSky()
	end)
	return self
end

function SpinPage:Destroy()
	self:_close()
	if self.sky then
		self.sky:Destroy()
	end
	self.frame:Destroy()
end

function SpinPage:_showSky()
	if self.frame.Visible and not self.sky then
		self.sky = StarrySky.New(self.shell.back)
	end
	if self.sky then
		self.sky.Visible = self.frame.Visible
	end
end

function SpinPage:_update()
	for _, card in ipairs(self.cards) do
		if card.count then
			card.count.Text = writeCount(InventoryClient.CountAll(card.kind.item))
		end
	end
	local menu = self.menu
	if menu then
		menu.count.Text = writeCount(InventoryClient.CountAll(menu.kind.item))
		menu.content:Refresh()
	end
end

function SpinPage:Refresh()
	self:_update()
	self:_showSky()
end

function SpinPage:GetFirst()
	return self.menu and self.menu.content.first or self.cards[1].button
end

return SpinPage
