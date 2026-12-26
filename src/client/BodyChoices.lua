--[[
	BodyChoices (ModuleScript, client only)

	Which animations of AnimationCatalog each body plays, from what BodyAnimator knows of it: on
	the character of the local player (everybody sees them), on the zombies and on the people of
	the town. The characters of the other players are animated by their own clients.

		BodyChoices.Update(body, tracks, now)  -- Every frame. tracks: its BodyTracks.
		BodyChoices.Talked(body, tracks)       -- The local player talked to this person.
		BodyChoices.WeaponGroup(itemId)        -- -> the part of the names of the weapon animations
		                                       --    for it ("Fusil", "Pistola"...) and the one to reload
		BodyChoices.ReloadOf(itemId, isEmpty)  -- -> the name of its animation to reload, or nil.
		                                       --    isEmpty: it had no shots left (see Magazines)
		BodyChoices.InspectOf(itemId)          -- -> the name of its animation to look at it, or nil
		BodyChoices.HOLDS                      -- [a name of HoldPoses] = "Arma_Largo"...
		BodyChoices.USES                       -- [item id] = the animation of using it up

	It follows these attributes of the character, besides those of BodyAnimator:
		ReloadEmpty   the weapon being reloaded was empty (see Magazines)
		Inspecting    since when it looks at its weapon, in time of the server (see Combat)

	The layers are those of BodyTracks: base (how it stands or moves), hold (how it holds its
	weapon), action (what it does with it) and hit (getting hurt).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local AnimationCatalog = require(Shared:WaitForChild("AnimationCatalog"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local CrateTiming = require(Shared:WaitForChild("CrateTiming"))
local Perks = require(Shared:WaitForChild("Perks"))
local HoldPoses = require(script.Parent:WaitForChild("HoldPoses"))
local SupplyUses = require(script.Parent:WaitForChild("Handling"):WaitForChild("SupplyUses"))
local WeaponHandling = require(script.Parent:WaitForChild("Handling"):WaitForChild("WeaponHandling"))
local Movement = require(script.Parent:WaitForChild("Movement"))

local ANIMATIONS = AnimationCatalog.ANIMATIONS

local BodyChoices = {}

-- Speeds that the walks were made for, in studs per second.
local WALK, RUN, CROUCH, CRAWL, SWIM, CLIMB, LIMP = 16, 24, 8, 5, 12, 8, 8
local ZOMBIE_WALK, ZOMBIE_RUN = 6, 13
local MARKED = 0.4 -- Seconds: the health lost so near to a hit was because of it.
local GIANT_WALK, GIANT_RUN, GIANT_CHARGE = 7, 11.5, 31
local STILL = 0.6 -- Slower than this, it stands.
local RUNNING = 18
local HURT = 0.3 -- Share of its health under which it limps.
local TURNING = 2.5 -- Radians per second, standing, to turn its feet.
local LANDING = 0.45 -- Seconds it takes to land, after a fall.
local FELL = 0.5 -- Seconds in the air for it to be a fall.
local GESTURE_EVERY = { 9, 20 } -- Seconds, for the people of the town.

BodyChoices.HOLDS = { Long = "Arma_Largo", Pistol = "Arma_Pistola", Shoulder = "Arma_Hombro" }

-- [class of WeaponCatalog] = the weapon animations it uses.
local GROUPS = {
	Pistol = "Pistola", MachinePistol = "Pistola", Revolver = "Revolver",
	Smg = "Fusil", Rifle = "Fusil", BattleRifle = "Fusil", Marksman = "Fusil", AutoShotgun = "Fusil",
	Lmg = "Ametralladora", Shotgun = "Escopeta", Sniper = "Cerrojo", AntiMateriel = "Cerrojo",
}
-- They load themselves: with the animation of their class, a bolt or a pump would move after each shot.
local SELF_LOADING = { BarrettM82 = true, BenelliM4 = true, M79 = true, MGLM32 = true }
local AK = { AK12 = true, AK47 = true, AK74M = true, AKM = true, AKS74U = true, RPK = true }

-- Blades: their blows, one after another.
local BLOWS = {
	Knife = { "Jugador_Cuchillo_Punalada", "Jugador_Cuchillo_Tajo", "Jugador_Cuchillo_Reves" },
	Melee = { "Jugador_Cuchillo_Tajo", "Jugador_Cuchillo_Reves" },
}
local GUARD = { Knife = "Jugador_Cuchillo_Guardia", Melee = "Jugador_Cuchillo_Guardia" }

-- Only of what has no way of its own to be used up (see SupplyUses, and UseOf).
BodyChoices.USES = {
	Bandage = "Jugador_Vendaje",
	FirstAidKit = "Jugador_Botiquin",
	CannedFood = "Jugador_Comer",
	WaterBottle = "Jugador_Beber",
}

local ZOMBIE_IDLES = { "Zombi_Quieto", "Zombi_Quieto", "Zombi_Buscar" }
local ZOMBIE_WALKS = { "Zombi_Encorvado", "Zombi_Cojo", "Zombi_Tirones" }
local ZOMBIE_HITS = { "Zombi_Impacto", "Zombi_Impacto", "Zombi_Impacto_Cabeza" }

-- The people of the town, by their title: what they do, and how they attend to whoever talks to them.
local POSES = {
	Mayor = "Pose_Manos_Cadera", Guard = "Pose_Guardia", Instructor = "Pose_Brazos_Cruzados",
	Mechanic = "Oficio_Martillar", Survivor = "Pose_Relajada", Elder = "Pose_Anciano",
	Musician = "Pose_Musico", Villager = "Pose_Relajada", Librarian = "Oficio_Leer",
	Caretaker = "Oficio_Barrer", Farmer = "Oficio_Azada", Trainer = "Oficio_Entrenar",
	["Arcade Owner"] = "Oficio_Mostrador", Trader = "Oficio_Mostrador", Gunsmith = "Pose_Brazos_Cruzados",
	Doctor = "Oficio_Anotar", Cook = "Oficio_Cocinar", Captain = "Pose_Guardia",
}
local ATTEND = {
	Trader = "Atender_Comerciante", Gunsmith = "Atender_Comerciante", Cook = "Atender_Comerciante",
	Doctor = "Atender_Doctor", Captain = "Atender_Capitan",
}
local GESTURES = {
	"Gesto_Asentir", "Gesto_Estirarse", "Gesto_Frente", "Gesto_Hablar_1", "Gesto_Hablar_2",
	"Gesto_Rascarse", "Gesto_Saludar", "Gesto_Senalar",
}

local function pick(list, seed)
	return list[math.floor(seed) % #list + 1]
end

local function exists(name)
	return name ~= nil and ANIMATIONS[name] ~= nil
end

-- The animation to use up that item, or nil.
function BodyChoices.UseOf(itemId)
	return itemId and not SupplyUses.Has(itemId) and BodyChoices.USES[itemId] or nil
end

function BodyChoices.WeaponGroup(itemId)
	local item = ItemCatalog.ITEMS[itemId]
	if not item or not item.class then
		return nil
	end
	local group = GROUPS[item.class]
	if item.class == "Launcher" then
		group = item.hold == "Shoulder" and "Lanzacohetes" or "Escopeta"
	end
	return SELF_LOADING[itemId] and "Fusil" or group, AK[itemId] and "AK" or group
end

function BodyChoices.ReloadOf(itemId, isEmpty)
	local item = ItemCatalog.ITEMS[itemId]
	local _, group = BodyChoices.WeaponGroup(itemId)
	if not group or not item.attack or not item.attack.reload or WeaponHandling.Has(itemId) then
		return nil -- It cannot be reloaded, or it has its own way (see WeaponHandling).
	elseif item.attack.oneByOne then
		return "Arma_Escopeta_Recargar_Cartucho"
	end
	local name = "Arma_" .. group .. "_Recargar"
	-- Empty, the bolt or the slide is pulled too, if there is an animation for it.
	if isEmpty and exists(name .. "_Vacio") then
		return name .. "_Vacio"
	elseif isEmpty and exists(name .. "_Vacia") then
		return name .. "_Vacia"
	end
	return exists(name) and name or "Arma_Fusil_Recargar"
end

function BodyChoices.InspectOf(itemId)
	local _, group = BodyChoices.WeaponGroup(itemId)
	local name = group and "Arma_" .. group .. "_Inspeccionar"
	return exists(name) and name or nil
end

local function sinceFall(body, now)
	return now - (body.landedAt or -math.huge)
end

------------------------------------------------------------------------------- Players

local function playerBase(body, now)
	local humanoid, speed = body.humanoid, body.speed * body.scale
	local state = humanoid:GetState()
	local stance = body.stance
	if state == Enum.HumanoidStateType.Swimming then
		if body.root.AssemblyLinearVelocity.Y < -2 then
			return "Jugador_Bucear", math.clamp(body.velocity.Magnitude / SWIM, 0.6, 1.5)
		end
		return speed > 2 and "Jugador_Nadar" or "Jugador_Flotar", math.max(0.6, speed / SWIM)
	elseif state == Enum.HumanoidStateType.Climbing then
		local climbing = math.abs(body.root.AssemblyLinearVelocity.Y)
		return climbing > 0.5 and "Jugador_Trepar" or "Jugador_Trepar_Quieto", math.max(0.6, climbing / CLIMB)
	elseif stance == "Slide" then
		return "Jugador_Deslizarse", 1
	elseif stance == "Dive" then
		return "Jugador_Lanzarse", 1
	elseif stance == "Prone" then
		return speed > STILL and "Jugador_Arrastrarse" or "Jugador_Tumbado", math.clamp(speed / CRAWL, 0.5, 1.6)
	end

	-- In the air, and landing.
	if body.weights.air > 0.5 then
		body.airSince = body.airSince or now
		local rising = body.root.AssemblyLinearVelocity.Y > 1
		return (rising and now - body.airSince < 0.35) and "Jugador_Saltar" or "Jugador_Caer", 1
	elseif body.airSince then
		if now - body.airSince > FELL then
			body.landedAt = now
		end
		body.airSince = nil
	end
	if sinceFall(body, now) < LANDING and speed < RUNNING then
		return "Jugador_Aterrizar", 1
	end

	local hurt = humanoid.Health < humanoid.MaxHealth * HURT
	if stance == "Crouch" then
		return speed > STILL and "Jugador_Agachado_Caminar" or "Jugador_Agachado", math.clamp(speed / CROUCH, 0.5, 1.8)
	elseif speed > RUNNING then
		return "Jugador_Correr", math.clamp(speed / RUN, 0.7, 1.5)
	elseif speed > STILL then
		if hurt then
			return "Jugador_Cojear", math.clamp(speed / LIMP, 0.5, 1.5)
		end
		-- To where it walks, seen from where it looks.
		local velocity = body.velocity
		local name = "Jugador_Caminar"
		if math.abs(velocity.X) > math.abs(velocity.Z) then
			name = velocity.X > 0 and "Jugador_Caminar_Der" or "Jugador_Caminar_Izq"
		elseif velocity.Z > 0 then
			name = "Jugador_Caminar_Atras"
		end
		return name, math.clamp(speed / WALK, 0.5, 1.5)
	elseif math.abs(body.spin) > TURNING and not body.held then
		return body.spin < 0 and "Jugador_Girar_Der" or "Jugador_Girar_Izq", 1
	elseif hurt then
		return "Jugador_Herido", 1
	elseif body.character == Players.LocalPlayer.Character and Movement.GetStamina and select(2, Movement.GetStamina()) then
		return "Jugador_Agotado", 1
	end
	return "Jugador_Quieto", 1
end

-- How it holds its weapon: nil if it is not one, or it cannot be held so now.
local function playerHold(body)
	local hold, held = body.hold, body.held
	if not hold or not held or not body.grip then
		return nil
	end
	local stance = body.stance
	if stance ~= nil and stance ~= "Stand" and stance ~= "Crouch" then
		return nil
	end
	local state = body.humanoid:GetState()
	if state == Enum.HumanoidStateType.Swimming or state == Enum.HumanoidStateType.Climbing then
		return nil
	end
	local holdName = held:GetAttribute("Hold")
	local prefix = BodyChoices.HOLDS[holdName]
	if prefix then
		local aiming = body.weights.aiming > 0.5
		if body.weights.run > 0.5 and not aiming then
			return prefix .. "_Correr"
		end
		return prefix .. (aiming and "_Apuntar" or "_Quieto")
	end
	return GUARD[holdName]
end

-- Shared by the replicated body and the first-person arms. The server clock
-- lets a newly streamed character or a camera change join an action in progress.
function BodyChoices.Interaction(character)
	local prying = character:GetAttribute("Prying")
	if prying then
		return "Jugador_Abrir_Caja", prying, Perks.OpenSeconds(Players.LocalPlayer, CrateTiming.SECONDS)
	end
	local searching = character:GetAttribute("SearchingBag")
	if searching then return "Jugador_Rebuscar_Suelo", searching end
	local opening = character:GetAttribute("VaultOpening")
	if opening then return "Jugador_Boveda_Abrir", opening, character:GetAttribute("VaultDoorSeconds") end
	local using = character:GetAttribute("VaultUsing")
	if using then return "Jugador_Boveda_Usar", using end
	local picked = character:GetAttribute("PickedUpAt")
	if picked and workspace:GetServerTimeNow() - picked < 0.8 and not character:FindFirstChild("HeldItem") then
		return "Jugador_Recoger", picked, 0.8
	end
	local closing = character:GetAttribute("VaultClosing")
	if closing and workspace:GetServerTimeNow() - closing < 1.4 then
		return "Jugador_Boveda_Cerrar", closing, 1.4
	end
	return nil
end

-- What it starts doing with what it holds this frame, if anything.
local function playerAction(body, tracks, now)
	local character, held = body.character, body.held
	local itemId = held and held:GetAttribute("ItemId")
	local player = Players:GetPlayerFromCharacter(character)

	local action, since, duration = BodyChoices.Interaction(character)
	-- Taking out a weapon.
	if held ~= body.drawn then
		body.drawn = held
		local prefix = held and BodyChoices.HOLDS[held:GetAttribute("Hold")]
		if not action and prefix and ItemCatalog.ITEMS[itemId] then
			tracks:Play("action", prefix .. "_Sacar")
		end
	end

	if action ~= body.interaction or since ~= body.interactionSince then
		if action then
			tracks:Play("action", action, {
				seconds = duration, at = workspace:GetServerTimeNow() - since, fade = 0.1,
			})
		elseif body.interaction and tracks:Playing("action") == body.interaction then
			tracks:Stop("action", 0.12)
		end
		body.interaction, body.interactionSince = action, since
	end
	if action then
		body.shotAt = body.attackedAt
		return
	end

	-- Using up food, drinks or medicine.
	local using = player and player:GetAttribute("UsingSlot")
	if using ~= body.using then
		body.using = using
		local name = using and BodyChoices.UseOf(itemId)
		if name then
			tracks:Play("action", name, { seconds = player:GetAttribute("UseSeconds") })
		elseif not using and tracks:Playing("action") and tracks:Playing("action"):find("^Jugador_") then
			tracks:Stop("action")
		end
	end

	-- Reloading.
	local reloading = character:GetAttribute("Reloading")
	if reloading ~= body.reloading then
		body.reloading = reloading
		local name = BodyChoices.ReloadOf(itemId, character:GetAttribute("ReloadEmpty"))
		local _, seconds = HoldPoses.ReloadOf(itemId, character)
		if reloading and name and seconds then
			local track = tracks:Play("action", name, { seconds = seconds, at = workspace:GetServerTimeNow() - reloading, fade = 0.12 })
			body.pendingReload = track and track.Length == 0 and track or nil
		elseif not reloading then
			body.pendingReload = nil
			local playing = tracks:Playing("action")
			if playing and playing:find("_Recargar") then
				tracks:Stop("action")
			end
		end
	end

	-- Length is zero on a cold load. Seek once after the clip becomes
	-- available so the body and camera use the same server timestamp.
	local pending = body.pendingReload
	if pending and reloading and pending.Length > 0 then
		local _, active = tracks:Playing("action")
		if active == pending then
			local elapsed = workspace:GetServerTimeNow() - reloading
			pending.TimePosition = math.clamp(elapsed * pending.Speed, 0, pending.Length - 0.001)
		end
		body.pendingReload = nil
	end

	-- Looking at the weapon: it ends on its own, or with whatever is played over it.
	local inspecting = character:GetAttribute("Inspecting")
	if inspecting ~= body.inspecting then
		body.inspecting = inspecting
		local name = BodyChoices.InspectOf(itemId)
		local elapsed = inspecting and workspace:GetServerTimeNow() - inspecting
		if name and elapsed and elapsed < ANIMATIONS[name].length then
			tracks:Play("action", name, { at = math.max(0, elapsed), fade = 0.15 })
		elseif not inspecting then
			local playing = tracks:Playing("action")
			if playing and playing:find("_Inspeccionar$") then
				tracks:Stop("action")
			end
		end
	end

	-- Shooting, or striking.
	if body.attackedAt ~= body.shotAt then
		body.shotAt = body.attackedAt
		local item = itemId and ItemCatalog.ITEMS[itemId]
		local attack = item and item.attack
		local holdName = held and held:GetAttribute("Hold")
		local group = BodyChoices.WeaponGroup(itemId)
		local name
		if group then
			name = "Arma_" .. group .. (body.weights.aiming > 0.5 and character:GetAttribute("Aiming") and "_Disparar_Apuntando" or "_Disparar")
		elseif BLOWS[holdName] then
			body.blow = (body.blow or 0) % #BLOWS[holdName] + 1
			name = BLOWS[holdName][body.blow]
		end
		if exists(name) and attack then
			local length = ANIMATIONS[name].length
			tracks:Play("action", name, { seconds = math.min(length, attack.seconds or length), fade = 0.05 })
		end
	end
end

local function updatePlayer(body, tracks, now)
	local base, speed = playerBase(body, now)
	tracks:Set("base", base, { speed = speed })
	local hold = playerHold(body)
	if hold then
		local before = tracks:Playing("hold")
		local sprint = hold:match("_Correr$") or (before and before:match("_Correr$"))
		tracks:Set("hold", hold, { fade = sprint and 0.32 or nil })
	else
		tracks:Stop("hold")
	end
	playerAction(body, tracks, now)
	-- Some actions only make sense with what they were started with in the hands.
	local playing = tracks:Playing("action")
	if playing and playing:find("^Arma_") and not hold then
		tracks:Stop("action")
	end
end

------------------------------------------------------------------------------- Zombies

local function updateZombie(body, tracks, now)
	local speed = body.speed * body.scale
	local base, rate
	if body.juggernaut then
		if speed < STILL then
			base, rate = "Juggernaut_Quieto", 1
		elseif speed > 20 then
			base, rate = "Juggernaut_Embestida", speed / GIANT_CHARGE
		elseif speed > 9 then
			base, rate = "Juggernaut_Perseguir", speed / GIANT_RUN
		else
			base, rate = "Juggernaut_Andar", speed / GIANT_WALK
		end
	elseif speed < STILL then
		base, rate = pick(ZOMBIE_IDLES, body.seed), 1
	elseif speed > 9 then
		base, rate = "Zombi_Perseguir", speed / ZOMBIE_RUN
	else
		base, rate = pick(ZOMBIE_WALKS, body.seed * 7), speed / ZOMBIE_WALK
	end
	tracks:Set("base", base, { speed = math.clamp(rate, 0.5, 1.8) })

	-- A jump is a one-shot, not a loop while the zombie is off the ground.
	if not body.juggernaut then
		local state = body.humanoid:GetState()
		local airborne = state == Enum.HumanoidStateType.Jumping or state == Enum.HumanoidStateType.Freefall
		if airborne and not body.airSince then
			body.airSince = now
			if body.root.AssemblyLinearVelocity.Y > 0 and not tracks:Playing("action") then
				tracks:Play("action", "Zombi_Saltar", { fade = 0.08 })
			end
		elseif not airborne and body.airSince then
			local action = tracks:Playing("action")
			if now - body.airSince > 0.25 and (not action or action == "Zombi_Saltar") then
				tracks:Play("action", "Zombi_Aterrizar", { fade = 0.08 })
			end
			body.airSince = nil
		end
	end

	-- Their attacks are not animations: see ZombieAttacks.
	local charges = body.character:GetAttribute("Charges")
	if charges ~= body.charges then
		if body.charges ~= nil or charges then
			tracks:Play("action", "Juggernaut_Rugido", { fade = 0.1 })
		end
		body.charges = charges
	end
end

------------------------------------------------------------------------------- The people of the town

local function updatePerson(body, tracks, now)
	local title = body.character.Name
	tracks:Set("base", POSES[title] or "Pose_Relajada")
	body.gestureAt = body.gestureAt or now + math.random(GESTURE_EVERY[1], GESTURE_EVERY[2])
	if now > body.gestureAt then
		body.gestureAt = now + math.random(GESTURE_EVERY[1], GESTURE_EVERY[2])
		-- Those at their work keep at it.
		if (POSES[title] or "Pose_"):find("^Pose_") and not tracks:Playing("action") then
			tracks:Play("action", GESTURES[math.random(#GESTURES)], { fade = 0.35 })
		end
	end
end

function BodyChoices.Talked(body, tracks)
	local name = ATTEND[body.character.Name] or "Saludo"
	tracks:Play("action", name, { fade = 0.3 })
	body.gestureAt = os.clock() + ANIMATIONS[name].length + GESTURE_EVERY[1]
end

------------------------------------------------------------------------------- Getting hurt

-- Whether it has just been hit by something that says how: its body shows it (see HitReactions).
function BodyChoices.IsHit(body)
	return os.clock() - (body.hitAt or -math.huge) < MARKED
end

local function updateHurt(body, tracks)
	local health = body.humanoid.Health
	if body.health and health < body.health - 0.5 and health > 0 and not body.person and not body.juggernaut
		and not BodyChoices.IsHit(body) then
		tracks:Play("hit", body.zombie and pick(ZOMBIE_HITS, math.random(1, 3)) or "Jugador_Golpeado", { fade = 0.05 })
	end
	body.health = health
end

function BodyChoices.Update(body, tracks, now)
	if body.person then
		updatePerson(body, tracks, now)
		return
	end
	updateHurt(body, tracks)
	if body.zombie then
		updateZombie(body, tracks, now)
	else
		updatePlayer(body, tracks, now)
	end
end

return BodyChoices
