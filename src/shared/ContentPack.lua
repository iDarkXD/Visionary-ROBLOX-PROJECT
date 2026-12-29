-- Stable logical keys only. See docs/content-packs.md before enabling a release.
return {
	enabled = false,
	version = "",
	assets = {
		ItemModels = {}, -- AK47 = { name = "AK47_v2", required = { "Magazine" } },
		WornModels = {},
		WeaponAccessories = {},
		GearUpgrades = {},
		Skins = {}, -- Arctic = { name = "Arctic_v2" },
	},
	animations = {}, -- Arma_AK_Recargar = { id = 123, clip = "AKReloadV2", length = 2.5 },
	thermal = {}, -- by clothing item id, see SurvivalCatalog
}
