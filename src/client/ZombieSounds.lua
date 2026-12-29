--[[
	ZombieSounds (ModuleScript, client only)

	The zombies growl every now and then, and whenever they attack.

		ZombieSounds.Start()
]]

local CollectionService = game:GetService("CollectionService")

local Effects = require(script.Parent:WaitForChild("Effects"))

local ZombieSounds = {}

local TAG = "Zombie"
local GROWLS = { "Growl1", "Growl2", "Growl3", "Growl4" }
local JUGGERNAUT_GROWL = "BigGrowl"
local SILENCE = NumberRange.new(4, 11) -- Seconds.
local HEARING = 110 -- Studs.

local random = Random.new()

local function isAlive(zombie)
	local humanoid = zombie:FindFirstChildOfClass("Humanoid")
	return zombie:IsDescendantOf(workspace) and humanoid ~= nil and humanoid.Health > 0
end

local function growl(zombie)
	local head, camera = zombie:FindFirstChild("Head"), workspace.CurrentCamera
	if head and camera and (head.Position - camera.CFrame.Position).Magnitude < HEARING then
		local isJuggernaut = zombie:GetAttribute("Kind") == "Juggernaut"
		Effects.Sound(isJuggernaut and JUGGERNAUT_GROWL or GROWLS[random:NextInteger(1, #GROWLS)], head.Position)
	end
end

local function add(zombie)
	if not zombie:WaitForChild("Humanoid", 10) then
		return
	end
	zombie:GetAttributeChangedSignal("Casting"):Connect(function()
		local cast = zombie:GetAttribute("Casting")
		local head = zombie:FindFirstChild("Head")
		if cast == "Screamer" and head then
			Effects.Sound("Roar", head.Position)
		elseif cast then
			growl(zombie)
		end
	end)
	zombie:GetAttributeChangedSignal("Attacks"):Connect(function()
		growl(zombie)
	end)
	while isAlive(zombie) do
		task.wait(random:NextNumber(SILENCE.Min, SILENCE.Max))
		if isAlive(zombie) then
			growl(zombie)
		end
	end
end

function ZombieSounds.Start()
	CollectionService:GetInstanceAddedSignal(TAG):Connect(add)
	for _, zombie in ipairs(CollectionService:GetTagged(TAG)) do
		task.spawn(add, zombie)
	end
end

return ZombieSounds
