--!strict
--[[
	The gates of the base: the posts of the fourth floor open and close them, and that of the command room, the hatch
	of the bunker. Two levers open the hatch from inside, and only open it. Goes inside the AirBase model; AirBase.build() puts it there.

	Other scripts of the server move them with the event Doors.Move: Move:Fire("Hatch", true) opens it.
	The groups are Vehicles, Aircraft, Hangars and Hatch.
]]

local TweenService = game:GetService("TweenService")

local SECONDS = 5
local EVERYTHING = { "Vehicles", "Aircraft", "Hangars", "Hatch" } -- What a lockdown closes.

local base = script.Parent :: Instance
local doors, places = base:WaitForChild("Doors"), base:WaitForChild("Places")
local busy: { [string]: boolean } = {}

local function leaves(group: string): { Model }
	local found = {}
	for _, leaf in doors:GetChildren() do
		if leaf:IsA("Model") and leaf.Name == group then
			table.insert(found, leaf)
		end
	end
	return found
end

local function move(group: string, open: boolean)
	if busy[group] then
		return
	end
	busy[group] = true
	local count = 0
	for _, leaf in leaves(group) do
		if leaf:GetAttribute("IsOpen") == open then
			continue
		end
		local from = leaf:GetPivot()
		local to = leaf:GetAttribute(if open then "Open" else "Closed") :: CFrame
		local value = Instance.new("NumberValue")
		value.Changed:Connect(function(alpha)
			leaf:PivotTo(from:Lerp(to, alpha))
		end)
		local tween = TweenService:Create(value, TweenInfo.new(SECONDS, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut), { Value = 1 })
		tween.Completed:Once(function()
			leaf:PivotTo(to)
			value:Destroy()
		end)
		leaf:SetAttribute("IsOpen", open)
		tween:Play()
		count += 1
	end
	if count > 0 then
		task.wait(SECONDS + 0.1)
	end
	busy[group] = nil
end

local order = Instance.new("BindableEvent")
order.Name = "Move"
order.Event:Connect(move)
order.Parent = doors

for _, spot in places:GetChildren() do
	local prompt = spot:FindFirstChildOfClass("ProximityPrompt")
	local group = spot:GetAttribute("opens")
	if spot.Name ~= "Control" or not prompt or type(group) ~= "string" then
		continue
	end
	if group == "Lockdown" then
		prompt.ActionText = "Close everything"
		prompt.Triggered:Connect(function()
			for _, one in EVERYTHING do
				task.spawn(move, one, false)
			end
		end)
	elseif spot:GetAttribute("release") then
		prompt.ActionText = "Open"
		prompt.RequiresLineOfSight = true
		prompt.Triggered:Connect(function(player)
			-- Only from its side of the wall.
			local character = player.Character
			if character and (spot :: BasePart).CFrame:PointToObjectSpace(character:GetPivot().Position).Z > -1 then
				move(group, true)
			end
		end)
	elseif #leaves(group) > 0 then
		prompt.ActionText = "Open / close"
		prompt.Triggered:Connect(function()
			move(group, not leaves(group)[1]:GetAttribute("IsOpen"))
		end)
	else
		-- Phalanx, Patriot and Rheinmetall: the game says what they do. It listens to the Used event of the post.
		local used = Instance.new("BindableEvent")
		used.Name = "Used"
		used.Parent = spot
		prompt.Triggered:Connect(function(player)
			used:Fire(player, group)
		end)
	end
end
