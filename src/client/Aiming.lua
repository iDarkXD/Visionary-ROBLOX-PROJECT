--[[
	Aiming (ModuleScript, client only)

	Aiming down the sights of the weapon in the hand, while its key is down (see Inputs); on touch
	screens, its button starts and stops. It takes the `aimTime` of the weapon (see WeaponCatalog). Things are seen nearer, the mouse turns slower, the player
	walks slower and the shots spread less. Weapons with a scope cover the rest of the screen, and
	each scope has its own reticle (see Reticle).
	How fast the mouse turns is what the player chose (see Sensitivity), over the zoom.

		Aiming.Start(CameraController, isInControl)
		Aiming.GetAmount() -> from 0, not aiming, to 1
		Aiming.IsScoped()  -> whether the player looks through a scope right now

	Everybody else sees it because of the attribute "Aiming" of the character (see BodyAnimator).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local HeldItem = require(Shared:WaitForChild("HeldItem"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Reticle = require(Shared:WaitForChild("Reticle"))
local ReticleData = require(Shared:WaitForChild("Kit"):WaitForChild("ReticleData"))
local CameraFeel = require(script.Parent:WaitForChild("CameraFeel"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local Movement = require(script.Parent:WaitForChild("Movement"))
local Sensitivity = require(script.Parent:WaitForChild("Sensitivity"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create = UiKit.create

local Aiming = {}

local RESPONSE = 16 -- How fast it goes from one to the other, with what has no `aimTime` (see WeaponCatalog)...
local AIMED_SHARE = 0.95 -- ...which is the time it takes to get this far.
local SCOPED = 0.9 -- From how much of it the scope is in front of the eye.
local SCOPE_SIZE = 0.92 -- Share of the height of the screen.
local BUILT_IN = "Duplex" -- The reticle of the weapons that come with a scope of their own.
local REFLEX_SHARE = 0.4 -- How big those of the red dots are through a magnifier.
local BLACK = Color3.new()

local player = Players.LocalPlayer
local controller -- CameraController
local isInControl
local setAiming
local scope -- { gui, tint, holder, name (of the reticle that is drawn) }

local amount = 0
local weapon -- The `attack` of what it aims with, until it has stopped aiming.
local toggled = false
local wasAiming = false

-- The `attack` of what is in the hand if the player can aim with it now, or nil.
local function aimable()
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local held = character and HeldItem.Of(character)
	local state = held and InventoryClient.Get()
	local entry = state and state.Hotbar[player:GetAttribute("HeldSlot") or 0]
	local attack = entry and entry.id == held:GetAttribute("ItemId") and ItemCatalog.GetAttack(entry)
	local stance = Movement.GetStance()
	if not humanoid or humanoid.Health <= 0 or not (attack and attack.zoom) or not isInControl()
		or stance == "Slide" or stance == "Dive"
		or character:GetAttribute("Reloading") or character:GetAttribute("Prying") or player:GetAttribute("UsingSlot") then
		return nil
	end
	return attack
end

local function wants()
	if Inputs.IsTouch() then
		return toggled
	end
	toggled = false
	return Inputs.IsDown("Aim")
end

-- A black screen with a round hole, and room for a reticle in it.
local function newScope()
	local gui = create("ScreenGui", player:WaitForChild("PlayerGui"), {
		Name = "VisionaryScope",
		ResetOnSpawn = false,
		Enabled = false,
		DisplayOrder = -2,
		ScreenInsets = Enum.ScreenInsets.None,
	})
	local hole = create("Frame", gui, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(SCOPE_SIZE, SCOPE_SIZE),
		SizeConstraint = Enum.SizeConstraint.RelativeYY,
		BackgroundTransparency = 1,
	})
	create("UICorner", hole, { CornerRadius = UDim.new(0.5, 0) })
	local rim = create("UIStroke", hole, { Color = BLACK, Thickness = 1000 })
	local function cover()
		rim.Thickness = math.max(1, gui.AbsoluteSize.X)
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(cover)
	cover()
	local tint = create("Frame", hole, {
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
	})
	create("UICorner", tint, { CornerRadius = UDim.new(0.5, 0) })
	local shade = create("UIStroke", tint, { Color = BLACK, Transparency = 0.45 }) -- The rim of the lens.
	hole:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		shade.Thickness = math.max(1, hole.AbsoluteSize.Y * 0.012)
	end)
	local holder = create("Frame", hole, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
	return { gui = gui, tint = tint, holder = holder }
end

local function showScope(isShown)
	scope.gui.Enabled = isShown
	local name = isShown and (weapon.reticle or BUILT_IN) or scope.name
	if name == scope.name then
		return
	end
	scope.name = name
	scope.holder:ClearAllChildren()
	local data = ReticleData[name]
	scope.tint.BackgroundColor3 = data.tint and data.tint[1] or BLACK
	scope.tint.BackgroundTransparency = data.tint and data.tint[2] or 1
	Reticle.Draw(name, scope.holder, data.kind == "Reflex" and REFLEX_SHARE or 1)
end

local function setSensitivity(zoom)
	local wanted = Sensitivity.Of(amount) / zoom
	if math.abs(UserInputService.MouseDeltaSensitivity - wanted) > 1e-4 then
		UserInputService.MouseDeltaSensitivity = wanted
	end
end

local function update(deltaTime)
	local now = aimable()
	local isAiming = now ~= nil and wants()
	if isAiming then
		weapon = now
	elseif not now then
		toggled = false
	end
	local rate = weapon and weapon.aimTime and -math.log(1 - AIMED_SHARE) / weapon.aimTime or RESPONSE
	amount += ((isAiming and 1 or 0) - amount) * (1 - math.exp(-rate * deltaTime))
	if math.abs(amount - (isAiming and 1 or 0)) < 0.002 then
		amount = isAiming and 1 or 0
	end

	local zoom = weapon and 1 + (weapon.zoom - 1) * amount or 1
	CameraFeel.SetZoom(zoom)
	setSensitivity(zoom)
	showScope(Aiming.IsScoped())
	if isAiming ~= wasAiming then
		wasAiming = isAiming
		Movement.SetAiming(isAiming)
		controller.SetDragPaused(isAiming)
		controller.SetCrosshairHidden(isAiming)
		if player.Character then
			player.Character:SetAttribute("Aiming", isAiming or nil) -- Without waiting for the server.
		end
		setAiming:FireServer(isAiming)
	end
end

function Aiming.GetAmount()
	return amount
end

function Aiming.IsScoped()
	return weapon ~= nil and weapon.scope == true and amount > SCOPED and controller.IsFirstPerson()
end

function Aiming.Start(cameraController, isPlayerInControl)
	controller, isInControl = cameraController, isPlayerInControl
	setAiming = ReplicatedStorage:WaitForChild("SetAiming")
	scope = newScope()
	Inputs.OnPressed("Aim", function()
		toggled = not toggled
	end)
	RunService:BindToRenderStep("VisionaryAiming", Enum.RenderPriority.Input.Value + 1, update)
end

return Aiming
