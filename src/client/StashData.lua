--[[
	StashData (ModuleScript, client only)

	What the stash menu shows. There is no inventory system yet, so this returns sample items in
	Studio and an empty stash in the published game. Once the server keeps each player's stash,
	Get() should return that instead; the menu does not need to change.

	Shape: { unlocked = slots the player has, total = slots shown (the rest appear locked),
	entries = { { id = item id, amount = number?, rarity = overrides the item's own? }, ... } }
]]

local RunService = game:GetService("RunService")

local StashData = {}

-- TODO: decision pending (stash capacity and how it is expanded).
local UNLOCKED_SLOTS = 30
local TOTAL_SLOTS = 36

local SAMPLE = {
	{ id = "AssaultRifle" },
	{ id = "SniperRifle", rarity = "Godly" },
	{ id = "TacticalVest" },
	{ id = "NightVision" },
	{ id = "RifleAmmo", amount = 153 },
	{ id = "FirstAidKit", amount = 2 },
	{ id = "PumpShotgun" },
	{ id = "GasMask" },
	{ id = "CombatHelmet" },
	{ id = "ShotgunShells", amount = 48 },
	{ id = "AssaultRifle", rarity = "Legendary" },
	{ id = "Grenade", amount = 3 },
	{ id = "Antidote" },
	{ id = "Smg" },
	{ id = "PistolAmmo", amount = 300 },
	{ id = "DeathToken", amount = 5 },
	{ id = "Backpack" },
	{ id = "Machete", rarity = "Outworldly" },
	{ id = "Bandage", amount = 12 },
	{ id = "Pistol" },
	{ id = "CarKey" },
	{ id = "CannedFood", amount = 6 },
	{ id = "WaterBottle", amount = 4 },
	{ id = "WorldMap" },
	{ id = "Radio" },
	{ id = "RifleAmmo", amount = 83 },
	{ id = "TacticalVest", rarity = "Mythic" },
}

function StashData.Get()
	return {
		unlocked = UNLOCKED_SLOTS,
		total = TOTAL_SLOTS,
		entries = RunService:IsStudio() and SAMPLE or {},
	}
end

return StashData
