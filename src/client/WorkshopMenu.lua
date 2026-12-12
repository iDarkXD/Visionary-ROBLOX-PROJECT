--[[
	WorkshopMenu (ModuleScript, client only)

	The screen of a station of the town (see Workshop and CraftCatalog), with a tab for each thing
	that is done there: Assemble (WorkshopAssemble), Upgrade (WorkshopUpgrade) and Craft
	(WorkshopCraft). It only asks the server.

		                    Mouse            Gamepad   Touch
		Choose              click            A         tap
		Attach or make      right click      X         the button

		WorkshopMenu.Init(mayOpen)  -- mayOpen() says whether the player is in the world.

	view, what the pages get: { station, canvas, top (of the room below the tabs), size, send(...) }
]]

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CraftCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("CraftCatalog"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local Screen = require(script.Parent:WaitForChild("Screen"))

local WorkshopMenu = {}

local SIZE = Vector2.new(980, 440)
local TOP = Screen.HEADER + 42
local TAB_WIDTH = 110
local PAGES = {
	Assemble = require(script.Parent:WaitForChild("WorkshopAssemble")),
	Upgrade = require(script.Parent:WaitForChild("WorkshopUpgrade")),
	Craft = require(script.Parent:WaitForChild("WorkshopCraft")),
}

local player = Players.LocalPlayer
local remote
-- While it is open: { station, screen, tab (the first), lights, page, pageName }.
local open

local function refresh()
	if open and open.page then
		open.page:Refresh()
	end
end

local function showPage(name)
	if open.page then
		open.page:Destroy()
	end
	open.pageName = name
	for tabName, light in pairs(open.lights) do
		light(tabName == name)
	end
	open.page = PAGES[name].New({
		station = open.station,
		canvas = open.screen.canvas,
		top = TOP,
		size = SIZE,
		send = function(...)
			remote:FireServer(...)
		end,
	})
	open.page:Refresh()
	open.screen:SelectForGamepad(open.page:First() or open.tab)
end

local function openStation(station)
	local info = CraftCatalog.STATIONS[station]
	local screen = Screen.Open({
		name = "Workshop",
		icon = "Bars",
		title = info.name,
		size = SIZE,
		onClose = function()
			open = nil
		end,
	})
	open = { station = station, screen = screen, lights = {} }
	for index, name in ipairs(info.tabs) do
		local tab, light = Screen.Tab(screen.canvas, name)
		tab.Position = UDim2.fromOffset((index - 1) * (TAB_WIDTH + 6), Screen.HEADER)
		tab.Size = UDim2.fromOffset(TAB_WIDTH, 30)
		tab.Activated:Connect(function()
			if open and open.pageName ~= name then
				showPage(name)
			end
		end)
		open.lights[name] = light
		open.tab = open.tab or tab
	end
	showPage(info.tabs[1])
end

function WorkshopMenu.Init(mayOpen)
	remote = ReplicatedStorage:WaitForChild("Workshop")
	remote.OnClientEvent:Connect(function(what, station)
		if what == "Open" and not open and CraftCatalog.STATIONS[station] and mayOpen() then
			openStation(station)
		end
	end)
	InventoryClient.Listen(function(_, message, _, isGood)
		if open then
			refresh()
			if message then
				open.screen:SetMessage(message, isGood)
			end
		end
	end)
	player:GetAttributeChangedSignal("Virions"):Connect(refresh)
	Inputs.OnPressed("QuickMove", function()
		if open and open.page then
			open.page:ActOnSelected(GuiService.SelectedObject)
		end
	end)
end

return WorkshopMenu
