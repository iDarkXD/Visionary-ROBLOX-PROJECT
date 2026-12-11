--[[
	Weapons (ModuleScript, client only)

	Attacking with what the player has in the hand (its `attack` in ItemCatalog). It aims where the
	camera does and tells the server what it hit, which decides the damage (see Combat); what is
	seen and heard does not wait for it. It also shows the attacks of the other players.

	Reloading is the server's (see Magazines), and the clients move the hands (see HoldPoses).
	So is inspecting what is in the hand: the client asks, the server tells everybody (see Combat).

		Weapons.Start(CameraController, isInControl)
		Weapons.OnHit(callback)  -- callback(isHead, isDead): the player hurt something.
		Weapons.GetAmmo()        -> of what is in the hand, the shots it has, how many more the
		                            player carries and whether it is being reloaded; nil if it has none
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local HeldItem = require(Shared:WaitForChild("HeldItem"))
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local BodyAnimator = require(script.Parent:WaitForChild("BodyAnimator"))
local CameraFeel = require(script.Parent:WaitForChild("CameraFeel"))
local Effects = require(script.Parent:WaitForChild("Effects"))
local HoldPoses = require(script.Parent:WaitForChild("HoldPoses"))
local HoldPrompt = require(script.Parent:WaitForChild("HoldPrompt"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local Movement = require(script.Parent:WaitForChild("Movement"))
local ViewModel = require(script.Parent:WaitForChild("ViewModel"))

local Weapons = {}

local ZOMBIE_TAG = "Zombie"
local DRAW_SECONDS = 0.35 -- From taking a weapon to being able to use it.
local EMPTY_SECONDS = 0.35 -- Between one click of an empty weapon and the next.
local SYNC_SECONDS = 0.6 -- What the server may take to count the last shots...
local ASK_SECONDS = 0.4 -- ...and to start to reload.
local STRIKE_SECONDS = 0.24 -- From starting to strike to hitting.
local STRIKE_ANGLE, TOUCHING = math.rad(45), 3 -- Who is hit without aiming at them: that near the aim, or nearer than that.
local MAX_PIERCED = 8 -- Things that are not solid, like leaves, that a bullet goes through.

local BLOOD = Color3.fromRGB(110, 16, 16)
local METALS = { [Enum.Material.Metal] = true, [Enum.Material.DiamondPlate] = true, [Enum.Material.CorrodedMetal] = true, [Enum.Material.Foil] = true }

local player = Players.LocalPlayer
local random = Random.new()
local controller -- CameraController
local isInControl
local attackRemote, combatRemote
local onHit = function() end

local nextAttackAt = 0
-- The shots left, counting those that the server has not counted yet.
local left = 0
local shotAt = -math.huge
local reloadAskedAt = -math.huge
local stopAskedAt = -math.huge -- Of inspecting.

------------------------------------------------------------------------------- What is in the hand

-- Its `attack`, or nil, and how it is in the inventory.
local function heldWeapon()
	local state = InventoryClient.Get()
	local entry = state and state.Hotbar[player:GetAttribute("HeldSlot") or 0]
	return entry and ItemCatalog.ITEMS[entry.id].attack or nil, entry
end

local function countOf(itemId)
	local state, total = InventoryClient.Get(), 0
	for _, container in ipairs({ "Hotbar", table.unpack(InventoryLayout.STORAGE) }) do
		for _, entry in ipairs(state[container]) do
			if entry and entry.id == itemId then
				total += entry.amount or 1
			end
		end
	end
	return total
end

local function isReloading()
	local character = player.Character
	return os.clock() - reloadAskedAt < ASK_SECONDS or character ~= nil and character:GetAttribute("Reloading") ~= nil
end

function Weapons.GetAmmo()
	local weapon, entry = heldWeapon()
	if not weapon or not weapon.ammo then
		return nil
	end
	local loaded = ItemCatalog.GetLoaded(entry)
	left = os.clock() - shotAt > SYNC_SECONDS and loaded or math.min(left, loaded)
	return left, countOf(weapon.ammo), isReloading()
end

-- Where the bullets of a character come out.
local function muzzleOf(character)
	local inView = character == player.Character and ViewModel.GetMuzzle()
	if inView then
		return inView
	end
	local held = HeldItem.Of(character)
	local point = held and held.PrimaryPart and held:GetAttribute("Muzzle")
	return point and held.PrimaryPart.CFrame * point or character:GetPivot().Position
end

------------------------------------------------------------------------------- Aiming

-- Where the player attacks from and towards where.
local function getAim(root)
	local aim = controller.GetAimCFrame()
	local from, direction = aim.Position, aim.LookVector
	if Inputs.IsKeyboard() and UserInputService.MouseBehavior ~= Enum.MouseBehavior.LockCenter then
		-- With the mouse free, to where it is.
		local mouse = UserInputService:GetMouseLocation()
		local ray = workspace.CurrentCamera:ViewportPointToRay(mouse.X, mouse.Y)
		from, direction = ray.Origin, ray.Direction
	end
	-- In third person the camera is behind the player: what is between them does not count.
	return from + direction * math.max(0, (root.Position - from):Dot(direction)), direction
end

local function scatter(direction, degrees)
	local angle = math.rad(degrees) * math.sqrt(random:NextNumber())
	local turned = CFrame.lookAlong(Vector3.zero, direction) * CFrame.Angles(0, 0, random:NextNumber(0, 2 * math.pi))
	return (turned * CFrame.Angles(angle, 0, 0)).LookVector
end

-- The character or the zombie of which that is a part, or nil.
local function bodyOf(part)
	local model = part:FindFirstAncestorOfClass("Model")
	return model and model:FindFirstChildOfClass("Humanoid") and model or nil
end

local function newParams()
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = { player.Character }
	params.IgnoreWater = true
	return params
end

local function cast(from, path, params)
	for _ = 1, MAX_PIERCED do
		local hit = workspace:Raycast(from, path, params)
		if not hit or hit.Instance.CanCollide or bodyOf(hit.Instance) then
			return hit
		end
		params:AddToFilter(hit.Instance)
	end
	return nil
end

-- The nearest zombie in front, or nil.
local function zombieAhead(from, direction, reach)
	local best, bestDistance
	for _, zombie in ipairs(CollectionService:GetTagged(ZOMBIE_TAG)) do
		local humanoid, torso = zombie:FindFirstChildOfClass("Humanoid"), zombie:FindFirstChild("Torso")
		if humanoid and humanoid.Health > 0 and torso then
			local offset = torso.Position - from
			local distance = offset.Magnitude
			local isAhead = distance < TOUCHING and offset:Dot(direction) > 0 or offset:Angle(direction) < STRIKE_ANGLE
			if isAhead and distance < math.min(reach, bestDistance or reach) then
				best, bestDistance = torso, distance
			end
		end
	end
	return best
end

------------------------------------------------------------------------------- What is seen and heard

local function showBlood(position, direction)
	Effects.Dust(position, direction, 7, BLOOD)
	Effects.Sound("Flesh", position)
end

local function showImpact(hit)
	if bodyOf(hit.Instance) then
		showBlood(hit.Position, hit.Normal)
		return
	end
	local isTerrain = hit.Instance:IsA("Terrain")
	local color = isTerrain and workspace.Terrain:GetMaterialColor(hit.Material) or hit.Instance.Color
	Effects.Dust(hit.Position, hit.Normal, 3, color:Lerp(Color3.new(0.5, 0.5, 0.5), 0.4))
	if METALS[hit.Material] then
		Effects.Sparks(hit.Position, hit.Normal, 6)
	end
end

local function showShot(weapon, muzzle, positions)
	Effects.Sound(weapon.sound, muzzle)
	Effects.Flash(muzzle)
	for _, position in ipairs(positions) do
		Effects.Tracer(muzzle, position)
	end
end

-- What is heard of the move after a shot (the bolt, the pump...), while it has the same in the hands.
local function playAfterShot(character)
	local held = HeldItem.Of(character)
	local hold = held and HoldPoses[held:GetAttribute("Hold")]
	for _, sound in ipairs(hold and hold.attack and hold.attack.sounds or {}) do
		task.delay(sound[1], function()
			if HeldItem.Of(character) == held and held.PrimaryPart then
				Effects.Sound(sound[2], held:GetPivot().Position)
			end
		end)
	end
end

-- Another player attacked.
local function onShot(character, positions)
	local held = character and HeldItem.Of(character)
	local item = held and ItemCatalog.ITEMS[held:GetAttribute("ItemId")]
	local weapon = item and item.attack
	if not weapon then
		return
	end
	BodyAnimator.Attack(character)
	local muzzle = muzzleOf(character)
	if not weapon.ammo then
		Effects.Sound("Swing", muzzle)
		return
	end
	showShot(weapon, muzzle, positions)
	playAfterShot(character)
	for _, position in ipairs(positions) do
		Effects.Sparks(position, muzzle - position, 3)
	end
end

------------------------------------------------------------------------------- Attacking

local function livingRoot()
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	return humanoid and humanoid.Health > 0 and character:FindFirstChild("HumanoidRootPart") or nil
end

local function shoot(weapon, root)
	local from, direction = getAim(root)
	local params = newParams()
	local hits, positions, impacts = {}, {}, {}
	for i = 1, weapon.pellets or 1 do
		local path = scatter(direction, weapon.spread or 0) * weapon.reach
		local hit = cast(from, path, params)
		positions[i] = hit and hit.Position or from + path
		hits[i] = { position = positions[i], part = hit and hit.Instance or nil }
		table.insert(impacts, hit)
	end
	attackRemote:FireServer(from, hits)

	showShot(weapon, muzzleOf(root.Parent), positions)
	for _, hit in ipairs(impacts) do
		showImpact(hit)
	end
	CameraFeel.Kick(weapon.recoil, weapon.recoil * random:NextNumber(-0.35, 0.35))
end

local function strike(weapon, root)
	Effects.Sound("Swing", root.Position)
	task.wait(STRIKE_SECONDS)
	if livingRoot() ~= root or heldWeapon() ~= weapon then
		return
	end
	local from, direction = getAim(root)
	local hit = cast(from, direction * weapon.reach, newParams())
	local hits = { hit and { position = hit.Position, part = hit.Instance } or nil }
	local torso = not (hit and bodyOf(hit.Instance)) and zombieAhead(from, direction, weapon.reach)
	if torso then
		hits = { { position = torso.Position, part = torso } }
		showBlood(torso.Position - direction, -direction)
	elseif hit then
		showImpact(hit)
		CameraFeel.Shake(0.4)
	end
	attackRemote:FireServer(from, hits)
end

-- Whether the player can do something with what is in the hand.
local function isFree(root)
	return isInControl() and not root.Parent:GetAttribute("Prying") and not player:GetAttribute("UsingSlot")
end

local function reload()
	local root, weapon = livingRoot(), heldWeapon()
	local loaded, spare = Weapons.GetAmmo()
	if root and loaded and loaded < weapon.magazine and spare > 0 and isFree(root) and not isReloading() then
		reloadAskedAt = os.clock()
		combatRemote:FireServer("Reload")
	end
end

local function attack()
	local root, weapon, now = livingRoot(), heldWeapon(), os.clock()
	if not root or not weapon or now < nextAttackAt or not isFree(root) then
		return
	end
	local loaded = Weapons.GetAmmo()
	if isReloading() and not (weapon.oneByOne and loaded > 0) then
		return
	elseif loaded == 0 then
		nextAttackAt = now + EMPTY_SECONDS
		Effects.Sound("Empty", root.Position)
		reload()
		return
	end
	nextAttackAt = now + weapon.seconds
	ViewModel.Attack()
	BodyAnimator.Attack(root.Parent)
	if loaded then
		left, shotAt = loaded - 1, now
		shoot(weapon, root)
		playAfterShot(root.Parent)
	else
		strike(weapon, root)
	end
end

-- To look at what is in the hand, if it has a way to be looked at.
local function inspect()
	local root, weapon = livingRoot(), heldWeapon()
	if not root or not weapon or not isFree(root) or isReloading() or os.clock() < nextAttackAt then
		return
	end
	local held = HeldItem.Of(root.Parent)
	local hold = held and HoldPoses[held:GetAttribute("Hold")]
	if hold and hold.inspect then
		combatRemote:FireServer("Inspect")
	end
end

-- Running puts an end to it.
local function stopInspecting()
	local character, now = player.Character, os.clock()
	if character and character:GetAttribute("Inspecting") and Movement.IsRunning() and now - stopAskedAt > ASK_SECONDS then
		stopAskedAt = now
		combatRemote:FireServer("StopInspect")
	end
end

-- What is heard of a character that reloads.
local function onReloading(character)
	local since, held = character:GetAttribute("Reloading"), HeldItem.Of(character)
	if not since or not held then
		return
	end
	local move, seconds = HoldPoses.ReloadOf(held:GetAttribute("ItemId"), character:GetAttribute("ReloadEmpty"))
	for _, sound in ipairs(move and move.sounds or {}) do
		task.wait(since + sound[1] * seconds - workspace:GetServerTimeNow())
		if character:GetAttribute("Reloading") ~= since or HeldItem.Of(character) ~= held then
			return -- It was interrupted.
		end
		Effects.Sound(sound[2], held:GetPivot().Position)
	end
end

function Weapons.OnHit(callback)
	onHit = callback
end

function Weapons.Start(cameraController, isPlayerInControl)
	controller, isInControl = cameraController, isPlayerInControl
	attackRemote = ReplicatedStorage:WaitForChild("Attack")
	combatRemote = ReplicatedStorage:WaitForChild("Combat")
	combatRemote.OnClientEvent:Connect(function(what, ...)
		if what == "Shot" then
			onShot(...)
		elseif what == "Hit" then
			onHit(...)
		end
	end)
	player:GetAttributeChangedSignal("HeldSlot"):Connect(function()
		nextAttackAt = math.max(nextAttackAt, os.clock() + DRAW_SECONDS)
		shotAt, reloadAskedAt = -math.huge, -math.huge
	end)
	Inputs.OnPressed("Attack", attack)
	Inputs.OnPressed("Reload", function()
		-- With a gamepad, the same button is for what is nearby.
		if not (Inputs.IsGamepad() and HoldPrompt.IsShown()) then
			reload()
		end
	end)
	Inputs.OnPressed("Inspect", inspect)
	RunService.Heartbeat:Connect(function()
		stopInspecting()
		local weapon = heldWeapon()
		if weapon and weapon.automatic and Inputs.IsDown("Attack") then
			attack()
		end
	end)

	local function watchCharacter(character)
		character:GetAttributeChangedSignal("Reloading"):Connect(function()
			onReloading(character)
		end)
	end
	local function watchPlayer(other)
		other.CharacterAdded:Connect(watchCharacter)
		if other.Character then
			watchCharacter(other.Character)
		end
	end
	Players.PlayerAdded:Connect(watchPlayer)
	for _, other in ipairs(Players:GetPlayers()) do
		watchPlayer(other)
	end
end

return Weapons
