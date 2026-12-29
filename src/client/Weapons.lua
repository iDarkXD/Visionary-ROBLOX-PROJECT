--[[
	Weapons (ModuleScript, client only)

	Attacking with what the player has in the hand (its attack: see ItemCatalog.GetAttack), or
	punching with nothing in it (ItemCatalog.FISTS). In first person it aims where the camera does;
	in third person firearms shoot where the barrel points: from the muzzle, the way the body faces,
	at the height the player looks (a small mark shows where that lands). It tells the server what it hit, which decides the damage (see Combat); what is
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
local Bullets = require(script.Parent:WaitForChild("Bullets"))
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

local ZOMBIE_TAG, WORM_TAG = "Zombie", "Sandworm"
local DRAW_SECONDS = 0.35 -- From taking a weapon to being able to use it.
local EMPTY_SECONDS = 0.35 -- Between one click of an empty weapon and the next.
local SYNC_SECONDS = 0.6 -- What the server may take to count the last shots...
local ASK_SECONDS = 0.4 -- ...and to start to reload.
local STRIKE_ANGLE, TOUCHING = math.rad(55), 3.5 -- Who is hit without aiming at them: that near the aim, or nearer than that.
local MELEE_MARGIN = 2.5 -- Studs: the middle of a body is that much farther than its edge (see Combat).
-- Share of what the shots spread, and of the recoil, that is left while aiming.
local AIMED_SPREAD, SCOPED_SPREAD, AIMED_RECOIL = 0.3, 0.04, 0.65
-- Times the `recoil` of the weapons (degrees, see WeaponCatalog): firearms kick hard.
local RECOIL_SCALE = 2.2
-- Share of the recoil, in degrees, that really turns where the player looks: they have to bring it
-- back down. And how much of it shakes the view besides.
local CLIMB, SHAKE = 0.8, 0.6
-- Times more that they spread from the hip while moving at a walk (more, faster), and in the air.
local MOVING_SPREAD, AIR_SPREAD = 0.6, 1.5
local WALK_SPEED = 16
-- In third person: the most the barrel points up or down, and how much at most a shot bends from it
-- toward what the crosshair in the middle of the screen is on (the barrel is beside the camera).
local MAX_PITCH, CONVERGE = math.rad(70), math.rad(15)
local BARREL_STEP = "VisionaryBarrel"
local MAX_PIERCED = 8 -- Things that are not solid, like leaves, that a blow goes through.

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
local freeAt -- The shots left when the last one took no ammo (see PlayerInventory.Shoot).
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

-- What attacking does now: with what is in the hand, or punching if there is nothing in it.
local function readyAttack()
	local weapon, entry = heldWeapon()
	local character = player.Character
	if not weapon and not entry and character and not HeldItem.Of(character) then
		return ItemCatalog.FISTS, nil
	end
	return weapon, entry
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
	if os.clock() - shotAt > SYNC_SECONDS then
		left, freeAt = loaded, entry.freeAt
	else
		left = math.min(left, loaded)
	end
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

-- In third person, where a firearm shoots from and toward where, and whether the shot bent to the
-- crosshair. Not where the mouse is: where the weapon points.
local function barrelAim(root, reach)
	local character = root.Parent
	local muzzle = muzzleOf(character)
	local head = character:FindFirstChild("Head")
	local params = newParams()
	-- A muzzle on the other side of a wall does not shoot through it.
	if head and workspace:Raycast(head.Position, muzzle - head.Position, params) then
		muzzle = head.Position
	end
	local flat = root.CFrame.LookVector * Vector3.new(1, 0, 1)
	flat = flat.Magnitude > 0.01 and flat.Unit or Vector3.new(0, 0, -1)
	local pitch = math.clamp(math.asin(math.clamp(controller.GetAimCFrame().LookVector.Y, -1, 1)), -MAX_PITCH, MAX_PITCH)
	local direction = flat * math.cos(pitch) + Vector3.yAxis * math.sin(pitch)
	-- The crosshair in the middle (shift lock, gamepad) is a little to the side of the barrel.
	if UserInputService.MouseBehavior == Enum.MouseBehavior.LockCenter or not Inputs.IsKeyboard() then
		local from, toward = getAim(root)
		local hit = cast(from, toward * reach, params)
		local wanted = (hit and hit.Position or from + toward * reach) - muzzle
		if wanted.Magnitude > 0.5 and wanted.Unit:Dot(direction) >= math.cos(CONVERGE) then
			return muzzle, wanted.Unit, true
		end
	end
	return muzzle, direction, false
end

-- The nearest zombie, or head of a worm, in front, or nil.
local function zombieAhead(from, direction, reach)
	local best, bestDistance
	local all = CollectionService:GetTagged(ZOMBIE_TAG)
	for _, worm in ipairs(CollectionService:GetTagged(WORM_TAG)) do
		table.insert(all, worm)
	end
	for _, zombie in ipairs(all) do
		local humanoid = zombie:FindFirstChildOfClass("Humanoid")
		local torso = zombie:FindFirstChild("UpperTorso") or zombie:FindFirstChild("Head")
		if humanoid and humanoid.Health > 0 and torso then
			local offset = torso.Position - from
			local distance = offset.Magnitude
			local isAhead = distance < TOUCHING and offset:Dot(direction) > 0 or offset:Angle(direction) < STRIKE_ANGLE
			if isAhead and distance - MELEE_MARGIN < reach and distance < (bestDistance or math.huge) then
				best, bestDistance = torso, distance
			end
		end
	end
	return best
end

------------------------------------------------------------------------------- What is seen and heard

local function showBlood(position, direction, attacker, part)
	if part and part:GetAttribute("Zone") == "Armor" then
		Effects.Sparks(position, direction, 5) -- The shell of a worm (see Worms).
		Effects.Sound("MetalHit", position)
		return
	end
	Effects.Dust(position, direction, 7, BLOOD)
	if not attacker or not Sfx.Play("STAB", position, 60, 0.8, attacker) then
		Effects.Sound("Flesh", position)
	end
end

local function showImpact(hit, attacker, shotId)
	if bodyOf(hit.Instance) then
		showBlood(hit.Position, hit.Normal, attacker, hit.Instance)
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

-- What is heard and the flash. ahead: where the first bullet goes, far away. The bullets are seen
-- flying (see Bullets).
local function showShot(sound, muzzle, ahead, id, remote)
	local item = id and ItemCatalog.ITEMS[id]
	local suppressed = sound == "Silenced" and not (item and item.attack and item.attack.quiet)
	if suppressed or not Sfx.Shot(id, muzzle, { ahead }, remote) then
		Effects.Sound(sound, muzzle)
	end
	Effects.Flash(muzzle)
end

-- A hole where a bullet comes out of a wall.
local function showExit(hit, out)
	local color = hit.Instance:IsA("Terrain") and Color3.new(0.5, 0.5, 0.5) or hit.Instance.Color
	Effects.Dust(out, -hit.Normal, 2, color:Lerp(Color3.new(0.5, 0.5, 0.5), 0.4))
end

-- Another player attacked. With a firearm, from there and towards those directions, one for each
-- bullet; they are only seen, and the server says if they explode (see Combat).
local function onShot(character, origin, directions, sound)
	local held = character and HeldItem.Of(character)
	local item = held and ItemCatalog.ITEMS[held:GetAttribute("ItemId")]
	local weapon = item and item.attack
	if not held and character and character.PrimaryPart then
		BodyAnimator.Attack(character) -- A punch.
		Effects.Sound("Swing", character.PrimaryPart.Position)
		return
	elseif not weapon then
		return
	end
	BodyAnimator.Attack(character)
	local muzzle = muzzleOf(character)
	if not weapon.ammo or typeof(origin) ~= "Vector3" or type(directions) ~= "table" then
		if not Sfx.Play("MELEE-SWING", muzzle, 60, 0.8, character) then
			Effects.Sound("Swing", muzzle)
		end
		return
	end
	local first = typeof(directions[1]) == "Vector3" and directions[1] or (muzzle - origin)
	showShot(sound or weapon.sound, muzzle, origin + first.Unit * weapon.reach, held:GetAttribute("ItemId"), true)
	for _, direction in ipairs(directions) do
		if typeof(direction) == "Vector3" and direction.Magnitude > 0.5 then
			Bullets.Fire({
				from = origin, direction = direction.Unit, muzzle = muzzle, attack = weapon, ignore = { character },
				onBody = function(hit)
					showBlood(hit.Position, hit.Normal, nil, hit.Instance)
				end,
				onWall = function(hit, out)
					showImpact(hit)
					showExit(hit, out)
				end,
				onEnd = function(_, hit)
					if hit and not weapon.blast then
						showImpact(hit)
					end
				end,
			})
		end
	end
end

------------------------------------------------------------------------------- Attacking

local function livingRoot()
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	return humanoid and humanoid.Health > 0 and character:FindFirstChild("HumanoidRootPart") or nil
end

-- How many times more the shots spread from the hip, for how the player moves: the faster, the
-- more, and in the air even more. Aiming takes most of it away.
local function movingSpread(root, aim)
	local velocity = root.AssemblyLinearVelocity
	local moving = math.min(1.5, (velocity * Vector3.new(1, 0, 1)).Magnitude / WALK_SPEED)
	local humanoid = root.Parent:FindFirstChildOfClass("Humanoid")
	local inAir = humanoid and humanoid.FloorMaterial == Enum.Material.Air
	return 1 + (MOVING_SPREAD * moving + (inAir and AIR_SPREAD or 0)) * (1 - 0.8 * aim)
end

local shots = 0 -- Of this player, to tell the server which one landed.

-- The server is told when the shot is fired, and then, when all its bullets have stopped, what
-- they hit (see Combat).
local function shoot(weapon, root)
	local from, direction
	if controller.IsFirstPerson() then
		from, direction = getAim(root)
	else
		from, direction = barrelAim(root, weapon.reach)
	end
	local aim = Aiming.GetAmount()
	local aimed = (weapon.scope and SCOPED_SPREAD or AIMED_SPREAD) * (1 - Perks.Share(player, "Sharp Eye"))
	local spread = (weapon.spread or 0) * (1 - aim * (1 - aimed)) * movingSpread(root, aim)
	local recoil = weapon.recoil * RECOIL_SCALE * (1 - aim * (1 - AIMED_RECOIL)) * (1 - Perks.Share(player, "Steady"))
	local directions = {}
	for i = 1, weapon.pellets or 1 do
		directions[i] = scatter(direction, spread)
	end
	shots += 1
	local shot = shots
	attackRemote:FireServer(from, nil, shot, directions)

	local _, entry = heldWeapon()
	local id = entry and entry.id
	local muzzle = muzzleOf(root.Parent)
	showShot(weapon.sound, muzzle, from + direction * weapon.reach, id, false)
	local hits, flying = {}, #directions
	for i, toward in ipairs(directions) do
		Bullets.Fire({
			from = from, direction = toward, muzzle = muzzle, attack = weapon, ignore = { root.Parent },
			free = Perks.Of(player, "Piercing"),
			onBody = function(hit)
				table.insert(hits, { position = hit.Position, part = hit.Instance, bullet = i })
				showBlood(hit.Position, hit.Normal, nil, hit.Instance)
			end,
			onWall = function(hit, out)
				showImpact(hit)
				showExit(hit, out)
			end,
			onEnd = function(position, hit)
				-- Where it stopped, for targets and explosions.
				table.insert(hits, { position = position, part = hit and hit.Instance or nil, bullet = i, stop = true })
				if hit and not weapon.blast then
					showImpact(hit, nil, i == 1 and id or nil)
				end
				if weapon.blast and i == 1 then
					Effects.Blast(position, weapon.blast)
				end
				flying -= 1
				if flying == 0 then
					attackRemote:FireServer(from, hits, shot)
				end
			end,
		})
	end
	local sideways = random:NextNumber(-0.35, 0.35)
	CameraFeel.Kick(recoil * SHAKE, recoil * SHAKE * sideways)
	controller.Turn(recoil * CLIMB, recoil * CLIMB * sideways)
end

local function strike(weapon, root)
	if not Sfx.Play("MELEE-SWING", root.Position, 60, 0.8, root.Parent) then
		Effects.Sound("Swing", root.Position)
	end
	local _, entry = readyAttack()
	task.wait(weapon.fists and weapon.hit or HoldPoses[ItemCatalog.ITEMS[entry.id].hold].attack.hit)
	if livingRoot() ~= root or readyAttack() ~= weapon then
		return
	end
	local from, direction = getAim(root)
	local reach = weapon.reach * (1 + Perks.Share(player, "Long Arm"))
	local hit = cast(from, direction * reach, newParams())
	local hits = { hit and { position = hit.Position, part = hit.Instance } or nil }
	local torso = not (hit and bodyOf(hit.Instance)) and zombieAhead(from, direction, reach)
	if torso then
		hits = { { position = torso.Position, part = torso } }
		showBlood(torso.Position - direction, -direction, root.Parent, torso)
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
	local root, weapon, now = livingRoot(), readyAttack(), os.clock()
	if not root or not weapon or now < nextAttackAt or not isFree(root) then
		return
	end
	local loaded = Weapons.GetAmmo()
	local entry = select(2, readyAttack())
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
		-- The server takes no ammo for the same shots (see PlayerInventory.Shoot).
		local free = freeAt ~= loaded and Perks.RollAt(player, "Thrifty", entry.luck or 0, loaded)
		left, freeAt, shotAt = free and loaded or loaded - 1, free and loaded or nil, now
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

-- In third person, with a firearm, a mark where the barrel shoots, unless that is the crosshair.
local function showBarrel()
	local weapon = heldWeapon()
	local root = livingRoot()
	local camera = workspace.CurrentCamera
	if not (weapon and weapon.ammo and root and camera and controller) or controller.IsFirstPerson() then
		controller.SetBarrelPoint(nil)
		return
	end
	local from, direction, converged = barrelAim(root, weapon.reach)
	if converged then
		controller.SetBarrelPoint(nil)
		return
	end
	local hit = cast(from, direction * weapon.reach, newParams())
	local point, inFront = camera:WorldToViewportPoint(hit and hit.Position or from + direction * weapon.reach)
	controller.SetBarrelPoint(inFront and Vector2.new(point.X, point.Y) or nil)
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
		elseif what == "Blast" then
			Effects.Blast(...)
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
	RunService:BindToRenderStep(BARREL_STEP, Enum.RenderPriority.Camera.Value + 5, showBarrel)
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
