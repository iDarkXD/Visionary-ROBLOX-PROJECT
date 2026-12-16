--[[
	NightVision (ModuleScript, client only)

	Night vision, for whoever wears it on the head: the Night Vision goggles, or a helmet with
	night vision on its "NVG" mount (see GearCatalog). Its key (see Inputs) switches it on and off.
	While on, the world is seen bright and green, darker at the edges; the monocular one is
	weaker. It runs on a battery that lasts BATTERY_SECONDS (twice as long with a battery pack on
	the helmet) and charges again while it is off. The rest of the battery is shown under the
	compass while it is on, or not full.

		NightVision.Start(isInControl)
		NightVision.IsOn() -> boolean
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local WeaponBuild = require(Shared:WaitForChild("WeaponBuild"))
local Effects = require(script.Parent:WaitForChild("Effects"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create = UiKit.create

local NightVision = {}

local GOGGLES = "NightVision" -- The item that is night vision by itself.
local MOUNT, BATTERY_MOUNT = "NVG", "Back"
-- What is on the mount, and how strong it is.
local SCOPES = { NightVision = 1, NVGBinocular = 1, NVGMonocular = 0.7 }
local BATTERY_PACK = "NVGBattery"
local BATTERY_SECONDS = 180
local CHARGE_SHARE = 1 / 3 -- It charges this much slower than it runs out.
local LOW = 0.15 -- With less battery than this, it flickers.
local FADE = 10 -- How fast it goes on and off.
local GREEN = Color3.fromRGB(120, 255, 130)
local EDGE = 0.35 -- How dark the edges are, from 0 to 1.

local player = Players.LocalPlayer
local isInControl
local wanted = false
local amount = 0 -- How much it is on, from 0 to 1.
local battery = 1
local correction, bloom, overlay, edge, readout

-- How strong the night vision on the head is, and how long its battery lasts; nil without any.
local function worn()
	local state = InventoryClient.Get()
	local helmet = state and state.Equipment[table.find(InventoryLayout.EQUIPMENT, "Helmet")]
	if not helmet then
		return nil
	end
	local parts = WeaponBuild.Of(helmet).parts or {}
	local strength = SCOPES[helmet.id] or SCOPES[parts[MOUNT] or ""]
	if not strength then
		return nil
	end
	return strength, BATTERY_SECONDS * (parts[BATTERY_MOUNT] == BATTERY_PACK and 2 or 1)
end

local function build()
	correction = create("ColorCorrectionEffect", nil, {
		Name = "VisionaryNightVision",
		Enabled = false,
	})
	bloom = create("BloomEffect", nil, {
		Name = "VisionaryNightVisionBloom",
		Enabled = false,
		Intensity = 0.6,
		Size = 30,
		Threshold = 0.9,
	})
	overlay = create("ScreenGui", player:WaitForChild("PlayerGui"), {
		Name = "VisionaryNightVision",
		ResetOnSpawn = false,
		Enabled = false,
		DisplayOrder = -3,
		IgnoreGuiInset = true,
		ScreenInsets = Enum.ScreenInsets.None,
	})
	-- A round hole as big as the screen: the stroke around it darkens the edges.
	local hole = create("Frame", overlay, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1.15, 1.15),
		SizeConstraint = Enum.SizeConstraint.RelativeXX,
		BackgroundTransparency = 1,
	})
	create("UICorner", hole, { CornerRadius = UDim.new(0.5, 0) })
	edge = create("UIStroke", hole, { Color = Color3.new(), Thickness = 600, Transparency = 1 })
	readout = UiKit.label(player.PlayerGui:WaitForChild("VisionaryHud", 10) or overlay, "", 11, UiKit.FONT_TECH)
	readout.Name = "NightVisionBattery"
	readout.AnchorPoint = Vector2.new(0.5, 0)
	readout.Position = UDim2.new(0.5, 0, 0, 40)
	readout.Size = UDim2.fromOffset(200, 14)
	readout.TextXAlignment = Enum.TextXAlignment.Center
	readout.TextColor3 = GREEN
	readout.TextStrokeTransparency = 0.5
	readout.Visible = false
end

local function update(deltaTime)
	local strength, seconds = worn()
	if not strength or not isInControl() then
		wanted = wanted and strength ~= nil
	end
	local on = wanted and strength ~= nil and battery > 0
	if on then
		battery = math.max(0, battery - deltaTime / seconds)
		if battery == 0 then
			wanted = false
			Effects.Sound("Empty", workspace.CurrentCamera.Focus.Position)
		end
	else
		battery = math.min(1, battery + deltaTime * CHARGE_SHARE / (seconds or BATTERY_SECONDS))
	end
	amount += ((on and 1 or 0) - amount) * (1 - math.exp(-FADE * deltaTime))
	if not on and amount < 0.01 then
		amount = 0
	end

	local flicker = on and battery < LOW and math.random() < 0.08 and 0.6 or 1
	local power = amount * (strength or 1) * flicker
	local camera = workspace.CurrentCamera
	for _, effect in ipairs({ correction, bloom }) do
		effect.Parent = camera
		effect.Enabled = amount > 0
	end
	correction.Brightness = 0.32 * power
	correction.Contrast = 0.35 * power
	correction.Saturation = -power
	correction.TintColor = Color3.new(1, 1, 1):Lerp(GREEN, amount)
	bloom.Intensity = 0.6 * power
	overlay.Enabled = amount > 0
	edge.Transparency = 1 - EDGE * amount * (strength == 1 and 1 or 1.6)
	readout.Visible = strength ~= nil and (on or battery < 1)
	readout.Text = ("NIGHT VISION  %d%%"):format(math.floor(battery * 100))
	readout.TextColor3 = battery < LOW and Color3.fromRGB(255, 120, 90) or GREEN
end

function NightVision.IsOn()
	return amount > 0.5
end

function NightVision.Start(isPlayerInControl)
	isInControl = isPlayerInControl
	build()
	Inputs.OnPressed("NightVision", function()
		if isInControl() and worn() and (wanted or battery > 0.02) then
			wanted = not wanted
			Effects.Sound("Empty", workspace.CurrentCamera.Focus.Position)
		end
	end)
	RunService.RenderStepped:Connect(update)
end

return NightVision
