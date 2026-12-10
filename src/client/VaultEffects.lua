--[[
	VaultEffects (ModuleScript, client only)

	Opens and closes the doors of the vaults: the models tagged "VaultDoor" inside a vault, which
	turn around their pivot the degrees of their attribute OpenAngle. A model named "Wheel" in
	the door turns before it opens. They follow the attribute "Open" of the vault (see Vault, on
	the server).
]]

local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Effects = require(script.Parent:WaitForChild("Effects"))

local VaultEffects = {}

local TAG = "VaultDoor"
local WHEEL_SECONDS, SWING_SECONDS = 0.5, 0.9
local TOTAL = WHEEL_SECONDS + SWING_SECONDS
local WHEEL_TURN = math.rad(250)

local doors = {} -- [model] = { vault, hitbox, rest, wheel, wheelRest, angle, progress (0 to TOTAL) }

local function add(door)
	if not door:IsDescendantOf(workspace) then
		return -- The model kept in storage.
	end
	local vault = door:FindFirstAncestorOfClass("Model")
	local hitbox = vault and vault:WaitForChild("Hitbox", 10)
	if not hitbox then
		return
	end
	local wheel = door:FindFirstChild("Wheel")
	doors[door] = {
		vault = vault,
		hitbox = hitbox,
		rest = hitbox.CFrame:ToObjectSpace(door:GetPivot()),
		wheel = wheel,
		wheelRest = wheel and door:GetPivot():ToObjectSpace(wheel:GetPivot()),
		angle = math.rad(door:GetAttribute("OpenAngle") or 0),
		progress = 0,
	}
	vault:GetAttributeChangedSignal("Open"):Connect(function()
		Effects.Sound(vault:GetAttribute("Open") and "VaultOpen" or "VaultClose", hitbox.Position)
	end)
end

local function pose(door, data)
	local swing = math.clamp((data.progress - WHEEL_SECONDS) / SWING_SECONDS, 0, 1)
	swing = TweenService:GetValue(swing, Enum.EasingStyle.Quad, Enum.EasingDirection.InOut)
	door:PivotTo(data.hitbox.CFrame * data.rest * CFrame.Angles(0, data.angle * swing, 0))
	if data.wheel then
		local turn = math.clamp(data.progress / WHEEL_SECONDS, 0, 1)
		turn = TweenService:GetValue(turn, Enum.EasingStyle.Quad, Enum.EasingDirection.InOut)
		data.wheel:PivotTo(door:GetPivot() * data.wheelRest * CFrame.Angles(0, 0, WHEEL_TURN * turn))
	end
end

local function update(deltaTime)
	for door, data in pairs(doors) do
		local goal = data.vault:GetAttribute("Open") and TOTAL or 0
		if data.progress ~= goal then
			local step = goal > data.progress and deltaTime or -deltaTime
			data.progress = math.clamp(data.progress + step, 0, TOTAL)
			pose(door, data)
		end
	end
end

function VaultEffects.Start()
	CollectionService:GetInstanceAddedSignal(TAG):Connect(add)
	CollectionService:GetInstanceRemovedSignal(TAG):Connect(function(door)
		doors[door] = nil
	end)
	for _, door in ipairs(CollectionService:GetTagged(TAG)) do
		task.spawn(add, door)
	end
	RunService.PreRender:Connect(update)
end

return VaultEffects
