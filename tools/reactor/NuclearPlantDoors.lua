--!strict
--[[
	The doors of the plant: those with a leaf open and close by hand, both of a pair at once, and the armored ones
	slide with the keypad at their side. Goes inside the NuclearPlant model; NuclearPlant.build() puts it there.

	Other scripts of the server move them with the event Doors.Move: Move:Fire("Armored1", true) opens that one.
	The group of each leaf is in its attribute Group. With the attribute Locked in a leaf, its door does not open by hand.
]]

local TweenService = game:GetService("TweenService")

local SWING, SLIDE = 0.6, 3

local plant = script.Parent :: Instance
local doors, places = plant:WaitForChild("Doors"), plant:WaitForChild("Places")
local busy: { [string]: boolean } = {}
local groups: { [string]: { Model } } = {}

for _, leaf in doors:GetChildren() do
	local group = leaf:GetAttribute("Group")
	if leaf:IsA("Model") and type(group) == "string" then
		local some = groups[group] or {}
		table.insert(some, leaf)
		groups[group] = some
	end
end

local function move(group: string, open: boolean)
	local some = groups[group]
	if not some or busy[group] then
		return
	end
	busy[group] = true
	local seconds = if string.sub(group, 1, 7) == "Armored" then SLIDE else SWING
	local count = 0
	for _, leaf in some do
		if leaf:GetAttribute("IsOpen") == open then
			continue
		end
		local from = leaf:GetPivot()
		local to = leaf:GetAttribute(if open then "Open" else "Closed") :: CFrame
		local value = Instance.new("NumberValue")
		value.Changed:Connect(function(alpha)
			leaf:PivotTo(from:Lerp(to, alpha))
		end)
		local tween = TweenService:Create(value, TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut), { Value = 1 })
		tween.Completed:Once(function()
			leaf:PivotTo(to)
			value:Destroy()
		end)
		leaf:SetAttribute("IsOpen", open)
		tween:Play()
		count += 1
	end
	if count > 0 then
		task.wait(seconds + 0.1)
	end
	busy[group] = nil
end

local order = Instance.new("BindableEvent")
order.Name = "Move"
order.Event:Connect(move)
order.Parent = doors

local function toggle(group: string)
	local first = groups[group][1]
	if not first:GetAttribute("Locked") then
		move(group, not first:GetAttribute("IsOpen"))
	end
end

for _, spot in places:GetChildren() do
	local prompt = spot:FindFirstChildOfClass("ProximityPrompt")
	local group = spot:GetAttribute("group")
	if prompt and type(group) == "string" and groups[group] then
		prompt.Triggered:Connect(function()
			toggle(group)
		end)
	end
end
