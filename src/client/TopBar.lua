--[[
	TopBar (ModuleScript, client only)

	Roblox's own buttons at the top of the screen. The chat is hidden, except on phones and tablets.
	The logo and the voice cannot be hidden by a game: what we draw has to leave room for them.

		TopBar.Start()
		TopBar.GetHeight()  -> pixels from the top of the screen that are theirs
		TopBar.Watch(onHeight)
]]

local GuiService = game:GetService("GuiService")
local StarterGui = game:GetService("StarterGui")
local UserInputService = game:GetService("UserInputService")

local TopBar = {}

local RETRY_SECONDS = 0.5

function TopBar.GetHeight()
	return GuiService.TopbarInset.Max.Y
end

-- Calls onHeight with it now, and when it changes: it is 0 until Roblox's buttons appear. Returns
-- the connection.
function TopBar.Watch(onHeight)
	onHeight(TopBar.GetHeight())
	return GuiService:GetPropertyChangedSignal("TopbarInset"):Connect(function()
		onHeight(TopBar.GetHeight())
	end)
end

function TopBar.Start()
	-- Our own screens replace these, and the inventory uses the key of the first one (Tab).
	local hidden = { "PlayerList", "Backpack", "Health" }
	local isPhone = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
	if not isPhone then
		table.insert(hidden, "Chat")
		task.spawn(function()
			-- As of 2026 Roblox ignores this, and keeps its logo: it is here for the day it does not.
			-- (It fails while Roblox's scripts are not ready yet.)
			while not pcall(StarterGui.SetCore, StarterGui, "TopbarEnabled", false) do
				task.wait(RETRY_SECONDS)
			end
		end)
	end
	for _, name in ipairs(hidden) do
		StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType[name], false)
	end
end

return TopBar
