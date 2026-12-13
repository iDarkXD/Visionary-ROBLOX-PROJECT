--[[
	Weapons (ModuleScript, client only)

	Attacking with what the player has in the hand (its attack: see ItemCatalog.GetAttack). It aims where the
	camera does and tells the server what it hit, which decides the damage (see Combat); what is
	seen and heard does not wait for it. It also shows the attacks of the other players.

	Reloading is the server's (see Magazines), and the clients move the hands (see BodyChoices).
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
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local Perks = require(Shared:WaitForChild("Perks"))
local Aiming = require(script.Parent:WaitForChild("Aiming"))
local BodyAnimator = require(script.Parent:WaitForChild("BodyAnimator"))
local BodyChoices = require(script.Parent:WaitForChild("BodyChoices"))
local CameraFeel = require(script.Parent:WaitForChild("CameraFeel"))
local Effects = require(script.Parent:WaitForChild("Effects"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local HoldPoses = require(script.Parent:WaitForChild("HoldPoses"))
local HoldPrompt = require(script.Parent:WaitForChild("HoldPrompt"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local InventoryClient = require(script.Parent:WaitForChild("InventoryClient"))
local Movement = require(script.Parent:WaitForChild("Movement"))
local ViewModel = require(script.Parent:WaitForChild("ViewModel"))
local WeaponParts = require(script.Parent:WaitForChild("WeaponParts"))

local Weapons = {}

local ZOMBIE_TAG = "Zombie"
local DRAW_SECONDS = 0.35 -- From taking a weapon to being able to use it.
local EMPTY_SECONDS = 0.35 -- Between one click of an empty weapon and the next.
local SYNC_SECONDS = 0.6 -- What the server may take to count the last shots...
local ASK_SECONDS = 0.4 -- ...and to start to reload.
local STRIKE_ANGLE, TOUCHING = math.rad(45), 3 -- Who is hit without aiming at them: that near the aim, or nearer than that.
-- Share of what the shots spread, and of the recoil, that is left while aiming.
local AIMED_SPREAD, SCOPED_SPREAD, AIMED_RECOIL = 0.3, 0.04, 0.65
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
	return entry and ItemCatalog.GetAttack(entry) or nil, entry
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
	return left, InventoryClient.Count(weapon.ammo), isReloading()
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
		local humanoid, torso = zombie:FindFirstChildOfClass("Humanoid"), zombie:FindFirstChild("UpperTorso")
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

local function showBlood(position, direction, attacker)
	Effects.Dust(position, direction, 7, BLOOD)
	if not attacker or not Sfx.Play("STAB", position, 60, 0.8, attacker) then
		Effects.Sound("Flesh", position)
	end
end

local function showImpact(hit, attacker, shotId)
	if bodyOf(hit.Instance) then
		showBlood(hit.Position, hit.Normal, attacker)
		return
	end
	if attacker then
		Sfx.Play("MELEE-HITTING-SOLID", hit.Position, 60, 0.8)
	elseif shotId then
		Sfx.Impact(shotId, hit.Position, METALS[hit.Material])
	end
	local isTerrain = hit.Instance:IsA("Terrain")
	local color = isTerrain and workspace.Terrain:GetMaterialColor(hit.Material) or hit.Instance.Color
	Effects.Dust(hit.Position, hit.Normal, 3, color:Lerp(Color3.new(0.5, 0.5, 0.5), 0.4))
	if METALS[hit.Material] then
		Effects.Sparks(hit.Position, hit.Normal, 6)
	end
end

-- blast: the radius of the explosion where the first one hit, if it explodes.
local function showShot(sound, muzzle, positions, blast, id, remote)
	local item = id and ItemCatalog.ITEMS[id]
	local suppressed = sound == "Silenced" and not (item and item.attack and item.attack.quiet)
	if suppressed or not Sfx.Shot(id, muzzle, positions, remote) then
		Effects.Sound(sound, muzzle)
	end
	Effects.Flash(muzzle)
	for _, position in ipairs(positions) do
		Effects.Tracer(muzzle, position)
	end
	if blast and positions[1] then
		Effects.Blast(positions[1], blast)
	end
end

-- Another player attacked.
local function onShot(character, positions, sound, blast)
	local held = character and HeldItem.Of(character)
	local item = held and ItemCatalog.ITEMS[held:GetAttribute("ItemId")]
	local weapon = item and item.attack
	if not weapon then
		return
	end
	BodyAnimator.Attack(character)
	local muzzle = muzzleOf(character)
	if not weapon.ammo then
		if not Sfx.Play("MELEE-SWING", muzzle, 60, 0.8, character) then
			Effects.Sound("Swing", muzzle)
		end
		return
	end
	showShot(sound or weapon.sound, muzzle, positions, blast, held:GetAttribute("ItemId"), true)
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
	local hits, positions, impacts = {}, {}, {}
	local aim = Aiming.GetAmount()
	local aimed = (weapon.scope and SCOPED_SPREAD or AIMED_SPREAD) * (1 - Perks.Share(player, "Sharp Eye"))
	local spread = (weapon.spread or 0) * (1 - aim * (1 - aimed))
	local recoil = weapon.recoil * (1 - aim * (1 - AIMED_RECOIL)) * (1 - Perks.Share(player, "Steady"))
	for i = 1, weapon.pellets or 1 do
		local path = scatter(direction, spread) * weapon.reach
		local params = newParams()
		-- What it goes through, and then where it ends.
		for _ = 0, Perks.Of(player, "Piercing") do
			local hit = cast(from, path, params)
			positions[i] = hit and hit.Position or from + path
			table.insert(hits, { position = positions[i], part = hit and hit.Instance or nil })
			table.insert(impacts, hit)
			local body = hit and bodyOf(hit.Instance)
			if not body then
				break
			end
			params:AddToFilter(body)
		end
	end
	attackRemote:FireServer(from, hits)

	local _, entry = heldWeapon()
	local id = entry and entry.id
	showShot(weapon.sound, muzzleOf(root.Parent), positions, weapon.blast, id, false)
	for i, hit in ipairs(impacts) do
		showImpact(hit, nil, i == 1 and id or nil)
	end
	CameraFeel.Kick(recoil, recoil * random:NextNumber(-0.35, 0.35))
end

local function strike(weapon, root)
	if not Sfx.Play("MELEE-SWING", root.Position, 60, 0.8, root.Parent) then
		Effects.Sound("Swing", root.Position)
	end
	local _, entry = heldWeapon()
	task.wait(HoldPoses[ItemCatalog.ITEMS[entry.id].hold].attack.hit)
	if livingRoot() ~= root or heldWeapon() ~= weapon then
		return
	end
	local from, direction = getAim(root)
	local reach = weapon.reach * (1 + Perks.Share(player, "Long Arm"))
	local hit = cast(from, direction * reach, newParams())
	local hits = { hit and { position = hit.Position, part = hit.Instance } or nil }
	local torso = not (hit and bodyOf(hit.Instance)) and zombieAhead(from, direction, reach)
	if torso then
		hits = { { position = torso.Position, part = torso } }
		showBlood(torso.Position - direction, -direction, root.Parent)
	elseif hit then
		showImpact(hit, root.Parent)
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
	if root and loaded and loaded < Perks.Magazine(player, weapon) and spare > 0 and isFree(root) and not isReloading() then
		reloadAskedAt = os.clock()
		combatRemote:FireServer("Reload", loaded == 0)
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
	nextAttackAt = now + weapon.seconds / (1 + (loaded and 0 or Perks.Share(player, "Quick Hands")))
	ViewModel.Attack()
	BodyAnimator.Attack(root.Parent)
	if loaded then
		left, shotAt = loaded - 1, now
		shoot(weapon, root)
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
	if held and BodyChoices.InspectOf(held:GetAttribute("ItemId")) then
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
	if Sfx.Reload(character, held, since) or not since or not held then
		return
	end
	local move, seconds = HoldPoses.ReloadOf(held:GetAttribute("ItemId"), character)
	if WeaponParts.Of(BodyChoices.ReloadOf(held:GetAttribute("ItemId"), character:GetAttribute("ReloadEmpty"))) then
		return -- What its parts do is heard (see BodyAnimator).
	end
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
		elseif what == "Push" then
			Movement.Push(...)
		end
	end)
	player:GetAttributeChangedSignal("HeldSlot"):Connect(function()
		nextAttackAt = math.max(nextAttackAt, os.clock() + DRAW_SECONDS * (1 - Perks.Share(player, "Quick Draw")))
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
