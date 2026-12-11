--[[
	TownClient (ModuleScript, client only)

	What the people of the town do for the player they talk to (see Neighbors, on the server): they
	say something in a bubble over their head, or open a page of the menu.

		TownClient.Start(openPage)  -- openPage(name): opens the menu of the player there.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextChatService = game:GetService("TextChatService")

local TownClient = {}

function TownClient.Start(openPage)
	ReplicatedStorage:WaitForChild("Town").OnClientEvent:Connect(function(what, ...)
		if what == "Say" then
			local person, text = ...
			local head = person and person:FindFirstChild("Head") -- It may not be streamed in.
			if head then
				TextChatService:DisplayBubble(head, text)
			end
		elseif what == "Page" then
			openPage(...)
		end
	end)
end

return TownClient
