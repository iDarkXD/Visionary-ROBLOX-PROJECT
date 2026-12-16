--[[
	Aiming (ModuleScript, client only)

	Aiming down the sights of the weapon in the hand, while its key is down (see Inputs); on touch
	screens, its button starts and stops. It takes the `aimTime` of the weapon (see WeaponCatalog). Things are seen nearer, the mouse turns slower, the player
	walks slower and the shots spread less. Weapons with a scope cover the rest of the screen.
	How fast the mouse turns is what the player chose (see Sensitivity), over the zoom.
	While aiming, the sights sway with the breath and the pulse: more when tired or moving, less
	crouching or lying down. Holding the run key holds the breath for a few seconds and steadies
	them; afterwards, they sway more until the breath is back.
	With an optic and backup iron sights on the top rail (canted or folding), its key (see Inputs)
	goes from one to the other: the irons see nearer, without a scope. Red dots and scopes show the
	reticle that the player chose (see Reticle). That of a red dot is seen inside its glass, where
	the sight points: it moves with the weapon, as a real one does (ViewModel says where, PlaceDot).

		Aiming.Start(CameraController, isInControl)
		Aiming.GetAmount() -> from 0, not aiming, to 1
		Aiming.IsScoped()  -> whether the player looks through a scope right now
		Aiming.GetBreath() -> what is left of the held breath (0 to 1), whether out of it
		Aiming.PlaceDot(lens?, radius?, axis?) -- Each frame, from ViewModel: the middle of the glass
		                   -- of the sight, how wide it is, and where the sight points. nil: no glass.

	Everybody else sees it because of the attribute "Aiming" of the character (see BodyAnimator).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local HeldItem = require(Shared:WaitForChild("HeldItem"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local SurvivalCatalog = require(Shared:WaitForChild("SurvivalCatalog"))
local WeaponBuild = require(Shared:WaitForChild("WeaponBuild"))
local CameraFeel = require(script.Parent:WaitForChild("CameraFeel"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local Movement = require(script.Parent:WaitForChild("Movement"))
local Reticle = require(script.Parent:WaitForChild("Reticle"))
local Sensitivity = require(script.Parent:WaitForChild("Sensitivity"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create = UiKit.create

local Aiming = {}

local RESPONSE = 16 -- How fast it goes from one to the other, with what has no `aimTime` (see WeaponCatalog)...
local AIMED_SHARE = 0.95 -- ...which is the time it takes to get this far.
local SCOPED = 0.9 -- From how much of it the scope is in front of the eye.
local SCOPE_SIZE = 0.92 -- Share of the height of the screen.
local BLACK = Color3.new()
local SCOPE_RETICLE = 1 -- Share of the scope's hole.
local DOT_SIZE = 0.2 -- Share of the height of the screen, of where the reticle of a red dot is drawn.
local FAR = 1000 -- Studs: a red dot's reticle is seen as if it were this far, where the sight points.
local BACKUP_ZOOM = 1.25 -- Through the iron sights.
local BACKUP_SIGHTS = { "CantedIrons", "MBUS" } -- What the ids of backup sights start with.
local SIGHT_NOTE_SECONDS = 1.6
-- The sway: degrees each way, and how fast it goes round (a figure of eight).
local SWAY_DEGREES, SWAY_RATE = 0.16, 1.1
local SWAY_STANCES = { Crouch = 0.6, Prone = 0.3 }
local SWAY_MOVING, SWAY_TIRED = 1.8, 1.5 -- Times as much, moving and without stamina.
local HOLD_SECONDS, HOLD_SWAY = 4, 0.1 -- Holding the breath: how long it lasts, and the sway meanwhile.
local GASP_SWAY, BREATH_BACK = 1.8, 0.5 -- Out of breath: the sway, and how fast it comes back (a share of HOLD_SECONDS).

local player = Players.LocalPlayer
local controller -- CameraController
local isInControl
local setAiming
local scope -- The ScreenGui.
local scopeReticle, scopeHole -- Its frames.
local dot -- The ScreenGui of the red dot, and the name of the sight when it changes.
local dotReticle, dotWindow, dotCorner, sightNote
local noteUntil = 0
local backup, backupOf = false, nil -- Whether the player looks through the irons; and of which weapon.

local amount = 0
local weapon -- The `attack` of what it aims with, until it has stopped aiming.
local toggled = false
local wasAiming = false
local swayTime, swayAt = 0, Vector2.zero -- Where the sway is, in degrees.
local breath, gasping = 1, false -- What is left of the held breath, from 0 to 1.

-- The `attack` of what is in the hand if the player can aim with it now, or nil; and its entry.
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
	return attack, entry
end

-- The ids of its optic and of its backup iron sights, if it has them.
local function sightsOf(entry)
	local optic, irons
	for slot, id in pairs(WeaponBuild.Of(entry).parts or {}) do
		if slot == "Optic" then
			optic = id
		end
		for _, start in ipairs(BACKUP_SIGHTS) do
			if id:sub(1, #start) == start then
				irons = irons or id
			end
		end
	end
	return optic, irons
end

local function nameOf(id)
	local item = ItemCatalog.ITEMS[id]
	return item and item.name or id
end

local function noteSight(text)
	sightNote.Text = string.upper(text)
	noteUntil = os.clock() + SIGHT_NOTE_SECONDS
end

local function switchSights()
	local _, entry = aimable()
	if not entry then
		return
	end
	local optic, irons = sightsOf(entry)
	if not optic then
		noteSight("Iron sights only")
	elseif not irons then
		noteSight("No backup sights: fit canted or folding ones at the workshop")
	else
		backup = not backup
		backupOf = entry.id .. (player:GetAttribute("HeldSlot") or 0)
		noteSight(backup and nameOf(irons) or nameOf(optic))
	end
end

-- What it aims with: its attack, or through the irons.
local function sighted(attack, entry)
	if backup and backupOf ~= entry.id .. (player:GetAttribute("HeldSlot") or 0) then
		backup = false -- Another weapon.
	end
	if not backup then
		return attack
	end
	local through = table.clone(attack)
	through.zoom, through.scope = BACKUP_ZOOM, false
	return through
end

local function wants()
	if Inputs.IsTouch() then
		return toggled
	end
	toggled = false
	return Inputs.IsDown("Aim")
end

-- A black screen with a round hole, and the cross in it.
local function newScope()
	local gui = create("ScreenGui", player:WaitForChild("PlayerGui"), {
		Name = "VisionaryScope",
		ResetOnSpawn = false,
		Enabled = false,
		DisplayOrder = -2,
		ScreenInsets = Enum.ScreenInsets.None,
	})
	scopeHole = create("Frame", gui, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(SCOPE_SIZE, SCOPE_SIZE),
		SizeConstraint = Enum.SizeConstraint.RelativeYY,
		BackgroundTransparency = 1,
	})
	local hole = scopeHole
	create("UICorner", hole, { CornerRadius = UDim.new(0.5, 0) })
	local rim = create("UIStroke", hole, { Color = BLACK, Thickness = 1000 })
	local function cover()
		rim.Thickness = math.max(1, gui.AbsoluteSize.X)
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(cover)
	cover()
	scopeReticle = create("Frame", hole, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(SCOPE_RETICLE, SCOPE_RETICLE),
		BackgroundTransparency = 1,
	})
	return gui
end

-- The reticle of a red dot, in the middle, and the name of the sight under it when it changes.
local function newDot()
	local gui = create("ScreenGui", player:WaitForChild("PlayerGui"), {
		Name = "VisionaryReticle",
		ResetOnSpawn = false,
		DisplayOrder = -1,
		ScreenInsets = Enum.ScreenInsets.None,
	})
	-- The glass of the sight, where the reticle is seen: what falls out of it is not.
	dotWindow = create("CanvasGroup", gui, {
		Name = "Glass",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		Visible = false,
	})
	dotCorner = create("UICorner", dotWindow, { CornerRadius = UDim.new(0, 0) })
	dotReticle = create("Frame", dotWindow, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(DOT_SIZE, DOT_SIZE),
		SizeConstraint = Enum.SizeConstraint.RelativeYY,
		BackgroundTransparency = 1,
	})
	sightNote = UiKit.label(gui, "", 12, UiKit.FONT_TECH)
	sightNote.AnchorPoint = Vector2.new(0.5, 0)
	sightNote.Position = UDim2.new(0.5, 0, 0.5, 46)
	sightNote.Size = UDim2.fromOffset(600, 18)
	sightNote.TextXAlignment = Enum.TextXAlignment.Center
	sightNote.TextStrokeTransparency = 0.4
	return gui
end

local drawnFor -- The optic that the reticles are drawn for.
local function drawReticles()
	Reticle.Draw(scopeReticle, drawnFor)
	Reticle.Draw(dotReticle, drawnFor)
end

-- How much the sights sway now, from 0.
local function swayShare(holding)
	local stamina = Movement.GetStamina()
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	local moving = root and Vector3.new(root.AssemblyLinearVelocity.X, 0, root.AssemblyLinearVelocity.Z).Magnitude > 2
	local share = (SWAY_STANCES[Movement.GetStance()] or 1) * (moving and SWAY_MOVING or 1) * (1 + (SWAY_TIRED - 1) * (1 - stamina))
		* SurvivalCatalog.SwayFactor(player) -- Fatigue and cold.
	if holding then
		return share * HOLD_SWAY
	end
	return gasping and share * GASP_SWAY or share
end

-- Turns the camera along the sway, and spends or gets back the breath.
local function sway(deltaTime, isAiming)
	local holding = isAiming and amount > SCOPED and not gasping and Inputs.IsDown("Run")
	if holding then
		breath = math.max(0, breath - deltaTime / HOLD_SECONDS)
		gasping = breath == 0
	else
		breath = math.min(1, breath + deltaTime * BREATH_BACK / HOLD_SECONDS)
		gasping = gasping and breath < 1
	end
	local wanted = Vector2.zero
	if amount > 0 then
		swayTime += deltaTime * SWAY_RATE * (gasping and 1.6 or 1)
		local size = SWAY_DEGREES * amount * swayShare(holding)
		wanted = Vector2.new(math.sin(swayTime * 2) * 0.5, math.sin(swayTime)) * size
	end
	controller.Turn(wanted.X - swayAt.X, wanted.Y - swayAt.Y)
	swayAt = wanted
end

local function setSensitivity(zoom)
	local wanted = Sensitivity.Of(amount) / zoom
	if math.abs(UserInputService.MouseDeltaSensitivity - wanted) > 1e-4 then
		UserInputService.MouseDeltaSensitivity = wanted
	end
end

local function update(deltaTime)
	local now, entry = aimable()
	local isAiming = now ~= nil and wants()
	if isAiming then
		weapon = sighted(now, entry)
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
	scope.Enabled = Aiming.IsScoped()
	if scope.Enabled then
		local size = weapon.eyepiece or SCOPE_SIZE -- Magnified sights that are not sniper scopes: wider.
		scopeHole.Size = UDim2.fromScale(size, size)
	end
	local optic = entry and (sightsOf(entry))
	local hasOptic = optic ~= nil
	if optic and optic ~= drawnFor then
		drawnFor = optic
		drawReticles()
	end
	dotWindow.Visible = hasOptic and not backup and weapon ~= nil and not weapon.scope
		and amount > SCOPED and controller.IsFirstPerson()
	sightNote.Visible = os.clock() < noteUntil
	sway(deltaTime, isAiming)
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

-- What is left of the held breath, from 0 to 1, and whether the player is out of it.
function Aiming.GetBreath()
	return breath, gasping
end

-- Whether the player looks through the backup iron sights instead of the optic.
function Aiming.UsesBackup()
	return backup
end

function Aiming.PlaceDot(lens, radius, axis)
	local camera = workspace.CurrentCamera
	if not (dotWindow and camera) then
		return
	end
	if not (lens and radius and axis) then
		-- No glass known: in the middle of the screen, as before.
		dotWindow.Position, dotWindow.Size = UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1)
		dotCorner.CornerRadius = UDim.new(0, 0)
		dotReticle.Position = UDim2.fromScale(0.5, 0.5)
		dotReticle.Size = UDim2.fromScale(DOT_SIZE, DOT_SIZE)
		return
	end
	local middle = camera:WorldToViewportPoint(lens)
	local edge = camera:WorldToViewportPoint(lens + camera.CFrame.RightVector * radius)
	local seen = (Vector2.new(edge.X, edge.Y) - Vector2.new(middle.X, middle.Y)).Magnitude
	local point = camera:WorldToViewportPoint(lens + axis.Unit * FAR)
	dotWindow.Position = UDim2.fromOffset(middle.X, middle.Y)
	dotWindow.Size = UDim2.fromOffset(seen * 2, seen * 2)
	dotCorner.CornerRadius = UDim.new(0.5, 0)
	-- Its size does not change with the glass: it is as far as what it points at.
	local size = DOT_SIZE * camera.ViewportSize.Y
	dotReticle.Size = UDim2.fromOffset(size, size)
	dotReticle.Position = UDim2.fromOffset(point.X - middle.X + seen, point.Y - middle.Y + seen)
end

function Aiming.IsScoped()
	return weapon ~= nil and weapon.scope == true and amount > SCOPED and controller.IsFirstPerson()
end

function Aiming.Start(cameraController, isPlayerInControl)
	controller, isInControl = cameraController, isPlayerInControl
	setAiming = ReplicatedStorage:WaitForChild("SetAiming")
	scope = newScope()
	dot = newDot()
	drawReticles()
	Reticle.OnChanged(drawReticles)
	Inputs.OnPressed("SwitchSight", switchSights)
	Inputs.OnPressed("Aim", function()
		toggled = not toggled
	end)
	RunService:BindToRenderStep("VisionaryAiming", Enum.RenderPriority.Input.Value + 1, update)
end

return Aiming
