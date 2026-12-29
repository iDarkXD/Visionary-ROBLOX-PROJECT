--[[
	WeaponBuild (ModuleScript, shared)

	What a weapon or a piece of gear has on it. An entry of an inventory (see PlayerInventory) may
	have `build`: { parts = { [slot] = item id }, levels = { [part] = level }, colors = { [slot] =
	color } }. Without it, it is as it comes (see `kit` in WeaponCatalog). The colors are those of the
	upgrades that come in several of their own (see GearColors).

	The slots of a weapon are SLOTS, where the accessories of AccessoryCatalog go by their `slot`,
	and one more for each accessory that has none: those that take the place of pieces of the
	weapon, or go on another accessory. The slots of gear are its `mounts`, where the upgrades of
	GearCatalog go. The parts of a weapon (PARTS) have levels, from 0 to MOST_LEVEL, that make it
	better (see PART_EFFECTS).

		WeaponBuild.Of(entry)                         -> its build (do not change it: see Copy)
		WeaponBuild.Copy(build)                       -> one that can be changed
		WeaponBuild.IsBuildable(itemId)               -> whether things go on it
		WeaponBuild.SlotFor(itemId, accessoryId)      -> the slot where it would go, or nil
		WeaponBuild.Attach(itemId, build, accessoryId, color?, wanted?) -> a new build, and the entries
		                                                 { id, color? } that came off to make room; or nil
		                                                 and why not. Gear goes on that `wanted` mount if
		                                                 it can, or else on the first free one.
		WeaponBuild.Detach(itemId, build, slot)       -> a new build, and the entries that came off
		WeaponBuild.Layout(itemId, build?)            -> see Layout below (without a build, its kit)
		WeaponBuild.GetAttack(entry)                  -> its attack, with what it has
		WeaponBuild.GetLoaded(entry)                  -> the shots in it, or nil if it does not shoot
		WeaponBuild.GetArmor(entry), GetPockets(entry), GetHolds(entry)   -- Of gear.
	Both the attack and the armor and weight that gear holds depend on its tier too (see
	ItemCatalog.TierShare).
		WeaponBuild.LookKey(entry)                    -> a text that changes when its look does
		WeaponBuild.Read(itemId, saved)               -> the build that was saved, if it makes sense
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local AccessoryCatalog = require(Shared:WaitForChild("AccessoryCatalog"))
local GearCatalog = require(Shared:WaitForChild("GearCatalog"))
local GearColors = require(Shared:WaitForChild("GearColors"))
local ItemCatalog = require(Shared:WaitForChild("ItemCatalog"))
local AccessoryData = require(Shared:WaitForChild("Kit"):WaitForChild("AccessoryData"))
local WeaponData = require(Shared:WaitForChild("Kit"):WaitForChild("WeaponData"))

local WeaponBuild = {}

-- In the order they are shown.
WeaponBuild.SLOTS = { "Optic", "TopRail", "Muzzle", "Underbarrel", "Side", "Magazine", "Skin", "Charm" }
WeaponBuild.PARTS = { "Barrel", "Muzzle", "Body", "Action", "Trigger", "Magazine", "Stock", "Grip", "Handguard", "Sights", "Bipod" }
WeaponBuild.MOST_LEVEL = 3

-- What each level of a part does to the attack: times, at each level.
-- TODO: decision pending (balance of the upgrades).
WeaponBuild.PART_EFFECTS = {
	Barrel = { damage = 1.04, reach = 1.06 },
	Muzzle = { spread = 0.95 },
	Body = { damage = 1.02, recoil = 0.96 },
	Action = { seconds = 0.97, reload = 0.97 },
	Trigger = { seconds = 0.97 },
	Magazine = { reload = 0.94 },
	Stock = { recoil = 0.93 },
	Grip = { recoil = 0.96, spread = 0.97 },
	Handguard = { spread = 0.95 },
	Sights = { spread = 0.96 },
	Bipod = { recoil = 0.94 },
}

-- The rails where the accessories of each slot go, and where on them they would rather be.
local RAILS = {
	Optic = { "RailTop" },
	TopRail = { "RailTop" },
	Underbarrel = { "RailBottom" },
	Side = { "RailRight", "RailLeft" },
}
local RAIL_NAMES = { RailTop = true, RailBottom = true, RailLeft = true, RailRight = true }
local MIRRORED = CFrame.Angles(math.pi, 0, 0) -- For what is made for one side, on the other one.
local MAGNIFIER_EYEPIECE = 1.15 -- See `eyepiece` in AccessoryCatalog.
local CHARM_AT = Vector3.new(0.35, -0.2, 0.12) -- From the grip.
local SUPPORT_BELOW = Vector3.new(0, -0.15, 0) -- Of a grip under the barrel, where the hand goes.
local EMPTY = { parts = {}, levels = {}, colors = {} }

local ITEMS = ItemCatalog.ITEMS

------------------------------------------------------------------------------- What things are

local function accessoryOf(id)
	local item = id and ITEMS[id]
	return item and item.accessory
end

local function dataOf(id)
	local accessory = accessoryOf(id)
	return accessory and accessory.id and AccessoryData[accessory.id]
end

local function isWeapon(itemId)
	return WeaponData[itemId] ~= nil and ITEMS[itemId] ~= nil and ITEMS[itemId].attack ~= nil
end

local function isGear(itemId)
	local item = ITEMS[itemId]
	return item ~= nil and item.mounts ~= nil
end

function WeaponBuild.IsBuildable(itemId)
	return isWeapon(itemId) or isGear(itemId)
end

function WeaponBuild.Copy(build)
	return {
		parts = table.clone(build.parts or {}),
		levels = table.clone(build.levels or {}),
		colors = table.clone(build.colors or {}),
	}
end

local kits = {} -- [item id] = build
local function kitOf(itemId)
	if not kits[itemId] then
		local build = WeaponBuild.Copy(EMPTY)
		for _, id in ipairs(ITEMS[itemId] and ITEMS[itemId].kit or {}) do
			build = WeaponBuild.Attach(itemId, build, id) or build
		end
		kits[itemId] = build
	end
	return kits[itemId]
end

function WeaponBuild.Of(entry)
	if entry.build then
		return entry.build
	end
	return WeaponBuild.IsBuildable(entry.id) and kitOf(entry.id) or EMPTY
end

------------------------------------------------------------------------------- Where things go

-- The mounts of a weapon with those parts: its own, and the ones that its accessories bring.
local function mountsOf(itemId, parts)
	local mounts = table.clone(WeaponData[itemId].mounts)
	for _, id in pairs(parts) do
		local data = dataOf(id)
		if data and data.mount == "Origin" and data.mounts then
			for name, mount in pairs(data.mounts) do
				if RAIL_NAMES[name] then
					local segments = table.clone(mounts[name] or {})
					table.move(mount, 1, #mount, #segments + 1, segments)
					mounts[name] = segments
				else
					mounts[name] = mount -- A barrel brings its own muzzle.
				end
			end
		end
	end
	return mounts
end

-- Of the segments of those rails, a place for something that long, as near that x as there is,
-- out of what is taken. Returns its position and the rail, or nil.
local function findRoom(mounts, rails, length, nearX, taken)
	local best, bestRail, bestDistance
	for _, rail in ipairs(rails) do
		for index, segment in ipairs(mounts[rail] or {}) do
			local low, high = segment.from.X + length / 2, segment.to.X - length / 2
			if low > high + 1e-4 then
				continue -- Too short for it.
			end
			high = math.max(low, high)
			local used = taken[rail .. index] or {}
			local tries = { math.clamp(nearX, low, high) }
			for _, span in ipairs(used) do
				table.insert(tries, span[1] - length / 2)
				table.insert(tries, span[2] + length / 2)
			end
			for _, x in ipairs(tries) do
				local fits = x >= low - 1e-4 and x <= high + 1e-4
				for _, span in ipairs(used) do
					fits = fits and (x + length / 2 <= span[1] + 1e-4 or x - length / 2 >= span[2] - 1e-4)
				end
				if fits and (not bestDistance or math.abs(x - nearX) < bestDistance) then
					local alpha = (x - segment.from.X) / math.max(segment.to.X - segment.from.X, 1e-4)
					best, bestRail, bestDistance = segment.from:Lerp(segment.to, alpha), { rail, index }, math.abs(x - nearX)
				end
			end
		end
	end
	if best then
		local key = bestRail[1] .. bestRail[2]
		taken[key] = taken[key] or {}
		table.insert(taken[key], { best.X - length / 2, best.X + length / 2 })
		return best, bestRail[1]
	end
	return nil
end

-- Where the slot of each accessory of those parts is, on a weapon.
local function slotOf(id)
	local accessory = accessoryOf(id)
	return accessory and (accessory.slot or id)
end

--[[
	Of a weapon with that build: {
		places = { [slot] = CFrame from the weapon's origin, of the accessory's },
		hidden = { [name of a piece of the weapon] = true },  -- Others take their place.
		points = { grip, support, muzzle, feed, sight },      -- As in WeaponData, with what it has.
		backup = point of its backup iron sights (top rail), or nil; cant = degrees they lean to the side.
		missing = { [slot] = true },                          -- What there was no room for.
	}
]]
function WeaponBuild.Layout(itemId, build)
	build = build or WeaponBuild.Of({ id = itemId })
	local data, item, parts = WeaponData[itemId], ITEMS[itemId], build.parts or {}
	local mounts = mountsOf(itemId, parts)
	local points = { grip = item.grip, support = item.support, muzzle = item.muzzle, feed = item.feed, sight = item.sight }
	local layout = { places = {}, hidden = {}, points = points, missing = {} }
	local taken = {}
	local function put(slot, cframe)
		if cframe then
			layout.places[slot] = cframe
		else
			layout.missing[slot] = true
		end
	end
	local function onRail(slot, nearX)
		local id = parts[slot]
		local accessory, accessoryData = accessoryOf(id), dataOf(id)
		if not accessory then
			return
		end
		local at, rail = findRoom(mounts, RAILS[slot], accessoryData.length or 0.3, nearX, taken)
		put(slot, at and CFrame.new(at) * (rail ~= accessoryData.mount and MIRRORED or CFrame.identity))
	end

	-- Rails, the sight first: where the eye is.
	local railTop = mounts.RailTop and mounts.RailTop[1]
	onRail("Optic", points.sight.X + (dataOf(parts.Optic) and dataOf(parts.Optic).length or 0) / 2)
	onRail("TopRail", railTop and railTop.to.X or points.muzzle.X)
	onRail("Underbarrel", points.support.X)
	onRail("Side", points.support.X + 0.3)

	-- Points.
	if parts.Muzzle and dataOf(parts.Muzzle) then
		put("Muzzle", CFrame.new(mounts.Muzzle.at))
	end
	if parts.Magazine and dataOf(parts.Magazine) then
		put("Magazine", dataOf(parts.Magazine).mount == "Origin" and CFrame.identity or mounts.Magazine and CFrame.new(mounts.Magazine.at))
		for _, piece in ipairs(data.parts.Magazine or {}) do
			layout.hidden[piece] = true
		end
	end
	if parts.Charm then
		put("Charm", CFrame.new(points.grip + CHARM_AT))
	end
	-- The rest: on the weapon, at the magazine, or on other accessories (after those).
	local later = {}
	for slot, id in pairs(parts) do
		local accessoryData = not layout.places[slot] and not layout.missing[slot] and dataOf(id)
		if accessoryData and accessoryData.mount == "Origin" then
			put(slot, CFrame.identity)
		elseif accessoryData and accessoryData.mount == "Magazine" then
			put(slot, mounts.Magazine and CFrame.new(mounts.Magazine.at))
		elseif accessoryData and accessoryData.mount == "Accessory" then
			table.insert(later, slot)
		end
	end
	for _, slot in ipairs(later) do
		local accessoryData = dataOf(parts[slot])
		local onSlot
		for otherSlot, id in pairs(parts) do
			if accessoryOf(id).id == accessoryData.attachTo then
				onSlot = otherSlot
			end
		end
		local base = onSlot and layout.places[onSlot]
		local point = base and dataOf(parts[onSlot]).points and dataOf(parts[onSlot]).points[(accessoryData.attachPoint or ""):lower()]
		put(slot, base and base * CFrame.new(point or Vector3.zero))
	end

	-- What they hide, and where things are now.
	for slot, id in pairs(parts) do
		local accessoryData = dataOf(id)
		if accessoryData and layout.places[slot] then
			for _, piece in ipairs(accessoryData.replaces or {}) do
				layout.hidden[piece] = true
			end
		end
	end
	if mounts.Muzzle ~= data.mounts.Muzzle then
		points.muzzle = mounts.Muzzle.at
	end
	local muzzleData = layout.places.Muzzle and dataOf(parts.Muzzle)
	if muzzleData and muzzleData.points and muzzleData.points.muzzle then
		points.muzzle = (layout.places.Muzzle * CFrame.new(muzzleData.points.muzzle)).Position
	end
	local opticData = layout.places.Optic and dataOf(parts.Optic)
	if opticData and opticData.points and opticData.points.sight then
		points.sight = (layout.places.Optic * CFrame.new(opticData.points.sight)).Position
	end
	-- Backup iron sights on the top rail: what the eye looks through, or the front post if that is all.
	local ironsData = layout.places.TopRail and dataOf(parts.TopRail)
	local ironsPoint = ironsData and ironsData.points and (ironsData.points.sight or ironsData.points.frontPost)
	if ironsPoint then
		layout.backup = (layout.places.TopRail * CFrame.new(ironsPoint)).Position
		layout.cant = ironsData.cant or 0
	end
	local under = layout.places.Underbarrel and accessoryOf(parts.Underbarrel)
	if under and under.kind == "Grip" then
		points.support = layout.places.Underbarrel.Position + SUPPORT_BELOW
	end
	return layout
end

------------------------------------------------------------------------------- Changing it

-- Whether that accessory can go on that weapon at all, whatever else it has.
local function fitsWeapon(itemId, accessory, accessoryData)
	local item, data = ITEMS[itemId], WeaponData[itemId]
	if accessory.unused then
		return false, "It cannot be used yet"
	elseif accessory.fits == "Pistol" and item.hold ~= "Pistol" or accessory.fits == "Long" and item.hold == "Pistol" then
		return false, "It does not fit this kind of weapon"
	elseif accessoryData and accessoryData.platform and accessoryData.platform ~= data.platform then
		return false, "It is made for another weapon"
	elseif item.class == "Launcher" and accessory.slot ~= "Optic" and accessory.slot ~= "Skin" and accessory.slot ~= "Charm" then
		return false, "It does not fit this kind of weapon"
	end
	return true
end

-- Of the parts, those that are on that one, and those that are on those...
local function onTopOf(parts, slot)
	local found = {}
	local modelId = accessoryOf(parts[slot]) and accessoryOf(parts[slot]).id
	for otherSlot, id in pairs(parts) do
		local data = dataOf(id)
		if otherSlot ~= slot and data and data.mount == "Accessory" and data.attachTo == modelId then
			table.insert(found, otherSlot)
			for _, above in ipairs(onTopOf(parts, otherSlot)) do
				table.insert(found, above)
			end
		end
	end
	return found
end

local function removeSlot(build, slot, removed)
	local parts, colors = build.parts, build.colors
	if not parts[slot] then
		return
	end
	for _, above in ipairs(onTopOf(parts, slot)) do
		if parts[above] then
			table.insert(removed, { id = parts[above], color = colors[above] })
			parts[above], colors[above] = nil, nil
		end
	end
	table.insert(removed, { id = parts[slot], color = colors[slot] })
	parts[slot], colors[slot] = nil, nil
end

local function overlaps(list, other)
	for _, name in ipairs(list or {}) do
		if table.find(other or {}, name) then
			return true
		end
	end
	return false
end

function WeaponBuild.SlotFor(itemId, accessoryId)
	local accessory, upgrade = accessoryOf(accessoryId), ITEMS[accessoryId] and ITEMS[accessoryId].upgrade
	if isWeapon(itemId) and accessory then
		return accessory.slot or accessoryId
	elseif isGear(itemId) and upgrade then
		return nil -- It depends on which mounts are free: see Attach.
	end
	return nil
end

local function attachToGear(itemId, build, upgradeId, color, wanted)
	local item, upgrade = ITEMS[itemId], ITEMS[upgradeId].upgrade
	if upgrade.slot ~= item.slot then
		return nil, "It goes on " .. GearCatalog.GoesOn(upgrade.slot)
	end
	local new, removed = WeaponBuild.Copy(build), {}
	local slot, taken
	for _, mount in ipairs(upgrade.mounts) do
		if table.find(item.mounts, mount) then
			if new.parts[mount] then
				taken = taken or mount
			elseif not slot or mount == wanted then
				slot = mount
			end
		end
	end
	slot = slot or taken -- If they are all taken, it takes the place of what is there.
	if not slot then
		return nil, "This one has no room for it"
	end
	removeSlot(new, slot, removed)
	new.parts[slot], new.colors[slot] = upgradeId, GearColors.Read(upgradeId, color)
	return new, removed
end

function WeaponBuild.Attach(itemId, build, accessoryId, color, wanted)
	build = build or WeaponBuild.Of({ id = itemId })
	if isGear(itemId) and ITEMS[accessoryId] and ITEMS[accessoryId].upgrade then
		return attachToGear(itemId, build, accessoryId, color, wanted)
	end
	local accessory = accessoryOf(accessoryId)
	if not isWeapon(itemId) or not accessory then
		return nil, "It does not go on that"
	end
	local accessoryData = accessory.id and AccessoryData[accessory.id]
	local fits, why = fitsWeapon(itemId, accessory, accessoryData)
	if not fits then
		return nil, why
	end
	local slot = accessory.slot or accessoryId
	local new, removed = WeaponBuild.Copy(build), {}
	removeSlot(new, slot, removed)
	if accessoryData then
		local mount = accessoryData.mount
		if mount == "Magazine" and not mountsOf(itemId, new.parts).Magazine then
			return nil, "This weapon has no magazine for it"
		elseif mount == "Accessory" then
			local found = false
			for _, id in pairs(new.parts) do
				found = found or accessoryOf(id).id == accessoryData.attachTo
			end
			if not found then
				local name = AccessoryCatalog.OF_MODEL[accessoryData.attachTo]
				return nil, "It goes on a " .. (ITEMS[name] and ITEMS[name].name or accessoryData.attachTo)
			end
		elseif RAILS[slot] and not mountsOf(itemId, new.parts)[RAILS[slot][1]] and not (RAILS[slot][2] and mountsOf(itemId, new.parts)[RAILS[slot][2]]) then
			return nil, "This weapon has no rail for it"
		end
		-- What takes the place of the same pieces comes off.
		for otherSlot, id in pairs(new.parts) do
			local other = dataOf(id)
			if other and overlaps(accessoryData.replaces, other.replaces) then
				removeSlot(new, otherSlot, removed)
			end
		end
	end
	new.parts[slot] = accessoryId
	if accessoryData and WeaponBuild.Layout(itemId, new).missing[slot] then
		return nil, "There is no room for it"
	end
	-- Something else may have lost its room, or what it went on.
	local layout = WeaponBuild.Layout(itemId, new)
	for otherSlot in pairs(layout.missing) do
		removeSlot(new, otherSlot, removed)
	end
	return new, removed
end

function WeaponBuild.Detach(itemId, build, slot)
	build = build or WeaponBuild.Of({ id = itemId })
	local new, removed = WeaponBuild.Copy(build), {}
	removeSlot(new, slot, removed)
	if isWeapon(itemId) then
		for otherSlot in pairs(WeaponBuild.Layout(itemId, new).missing) do
			removeSlot(new, otherSlot, removed)
		end
	end
	return new, removed
end

------------------------------------------------------------------------------- What it does

local function round(value)
	return math.round(value * 1000) / 1000
end

local function keyOf(build, withLevels)
	local list = {}
	for slot, id in pairs(build.parts or {}) do
		local color = build.colors and build.colors[slot]
		table.insert(list, slot .. "=" .. id .. (color and ":" .. color or ""))
	end
	if withLevels then
		for part, level in pairs(build.levels or {}) do
			table.insert(list, part .. "#" .. level)
		end
	end
	table.sort(list)
	return table.concat(list, ";")
end

function WeaponBuild.LookKey(entry)
	local key = keyOf(WeaponBuild.Of(entry), false)
	return entry.color and key .. "|" .. entry.color or key
end

-- Below its last tier, a weapon hurts less, and its shots spread and kick more (see
-- ItemCatalog.TierShare).
local function atTier(attack, share)
	if share < 1 then
		attack.damage = attack.damage and attack.damage * share
		attack.spread = attack.spread and attack.spread / share
		attack.recoil = attack.recoil and attack.recoil / share
	end
	return attack
end

local attacks = {} -- [id and key] = attack
function WeaponBuild.GetAttack(entry)
	local item = ITEMS[entry.id]
	local base = item and item.attack
	local share = base and ItemCatalog.TierShare(entry) or 1
	if base and not isWeapon(entry.id) and share < 1 then
		local key = entry.id .. "|tier" .. ItemCatalog.TierOf(entry)
		attacks[key] = attacks[key] or table.freeze(atTier(table.clone(base), share))
		return attacks[key]
	end
	if not base or not isWeapon(entry.id) then
		return base
	end
	local build = WeaponBuild.Of(entry)
	local key = entry.id .. "|" .. keyOf(build, true) .. "|" .. ItemCatalog.TierOf(entry)
	if attacks[key] then
		return attacks[key]
	end
	local attack = table.clone(base)
	local bonus, magnified = 0, nil
	for _, id in pairs(build.parts) do
		local accessory = accessoryOf(id)
		for field, times in pairs(accessory.mods or {}) do
			if attack[field] then
				attack[field] *= times
			end
		end
		for field, value in pairs(accessory.sets or {}) do
			attack[field] = value
		end
		magnified = accessory.addZoom or magnified
		attack.magazine = accessory.capacity or attack.magazine
		bonus += accessory.capacityBonus or 0
	end
	-- A magnifier, after the sight (whatever order they come in): looked through as a scope.
	if magnified and (attack.zoom or 1) < magnified then
		attack.zoom = magnified
		attack.scope = true
		attack.eyepiece = attack.eyepiece or MAGNIFIER_EYEPIECE
	end
	if attack.magazine then
		attack.magazine += bonus
	end
	for part, level in pairs(build.levels) do
		for field, times in pairs(WeaponBuild.PART_EFFECTS[part] or {}) do
			if attack[field] then
				attack[field] *= times ^ level
			end
		end
	end
	atTier(attack, share)
	for _, field in ipairs({ "damage", "seconds", "reach", "reload", "spread", "recoil" }) do
		attack[field] = attack[field] and round(attack[field])
	end
	table.freeze(attack)
	attacks[key] = attack
	return attack
end

function WeaponBuild.GetLoaded(entry)
	local attack = WeaponBuild.GetAttack(entry)
	return attack and attack.magazine and (entry.loaded or attack.magazine) or nil
end

local function gearSum(entry, field)
	local item = ITEMS[entry.id]
	local total = item and item[field] or 0
	for _, id in pairs(entry.build and entry.build.parts or {}) do
		local upgrade = ITEMS[id] and ITEMS[id].upgrade
		total += upgrade and upgrade[field] or 0
	end
	return total
end

-- Below its last tier, gear protects less, and holds less weight (see ItemCatalog.TierShare).
function WeaponBuild.GetArmor(entry)
	local item = ITEMS[entry.id]
	local own = item and item.armor or 0
	return gearSum(entry, "armor") - own + math.round(own * ItemCatalog.TierShare(entry))
end

function WeaponBuild.GetPockets(entry)
	return gearSum(entry, "pockets")
end

function WeaponBuild.GetHolds(entry)
	local item = ITEMS[entry.id]
	return math.round((item and item.holds or 0) * ItemCatalog.TierShare(entry))
		+ (WeaponBuild.GetPockets(entry) - (item and item.pockets or 0)) * GearCatalog.GRAMS_PER_POCKET
end

------------------------------------------------------------------------------- Saving

function WeaponBuild.Read(itemId, saved)
	if type(saved) ~= "table" or not WeaponBuild.IsBuildable(itemId) then
		return nil
	end
	local build = WeaponBuild.Copy(EMPTY)
	local slots = {}
	for slot in pairs(type(saved.parts) == "table" and saved.parts or {}) do
		if type(slot) == "string" then
			table.insert(slots, slot)
		end
	end
	table.sort(slots, function(a, b) -- What goes on other accessories, last.
		local dataA, dataB = dataOf(saved.parts[a]), dataOf(saved.parts[b])
		return (dataA and dataA.mount == "Accessory" and 1 or 0) < (dataB and dataB.mount == "Accessory" and 1 or 0)
	end)
	for _, slot in ipairs(slots) do
		local id = saved.parts[slot]
		if type(id) == "string" and ITEMS[id] then
			local color = type(saved.colors) == "table" and saved.colors[slot]
			build = WeaponBuild.Attach(itemId, build, id, color, slot) or build
		end
	end
	local parts = isWeapon(itemId) and WeaponData[itemId].parts or {}
	for part, level in pairs(type(saved.levels) == "table" and saved.levels or {}) do
		if parts[part] and type(level) == "number" then
			build.levels[part] = math.clamp(math.floor(level), 0, WeaponBuild.MOST_LEVEL)
		end
	end
	return build
end

return WeaponBuild
