--[[
	Theme (ModuleScript, shared)

	Single source of truth for the Tactical Decay visual identity (see docs/guia_de_marca.md).
	Centralizes colors, the 3 official Roblox fonts, surface opacities,
	rarity glow strength, and uploadable UI asset IDs.
]]

local Theme = {}

-- Core Tactical Decay palette (desaturated military base + controlled functional accents)
Theme.CHARCOAL = Color3.fromRGB(20, 22, 18) -- #141612 Main menus & HUD background
Theme.PANEL = Color3.fromRGB(27, 30, 25) -- #1B1E19 Secondary cards & rows
Theme.SLOT = Color3.fromRGB(34, 38, 31) -- #22261F Secondary buttons & slots
Theme.GUNMETAL = Color3.fromRGB(46, 50, 42) -- #2E322A Dividers, subtle borders, empty slots
Theme.BORDER = Color3.fromRGB(74, 80, 63) -- #4A503F Active borders & keycap frames
Theme.OLIVE = Color3.fromRGB(75, 82, 51) -- #4B5233 Tactical accents & secondary panels
Theme.BONE = Color3.fromRGB(232, 226, 208) -- #E8E2D0 Primary text
Theme.MUTED = Color3.fromRGB(169, 167, 149) -- #A9A795 Secondary text & metadata
Theme.AMBER = Color3.fromRGB(242, 169, 59) -- #F2A93B Brand color, primary CTA, active focus
Theme.HONOR_GOLD = Color3.fromRGB(227, 179, 65) -- #E3B341 Honor Coins
Theme.GREEN = Color3.fromRGB(155, 212, 90) -- #9BD45A Health, XP, Virions
Theme.CYAN = Color3.fromRGB(79, 216, 232) -- #4FD8E8 Skills, skill tree, and Spins ONLY
Theme.RED = Color3.fromRGB(212, 85, 63) -- #D4553F Damage, PvP, critical warning, Death Tokens

-- Unified 3-font typographic system
Theme.FONT_DISPLAY = Enum.Font.Oswald -- Screen titles, zone names, big impact numbers (UPPERCASE)
Theme.FONT_TECH = Enum.Font.Michroma -- Section headers, CTAs, tactical badges, HUD keys (UPPERCASE)
Theme.FONT_BODY = Enum.Font.RobotoCondensed -- Descriptions, lists, inventory, weights, loot tags

-- Surface opacities
Theme.HUD_TRANSPARENCY = 0.18
Theme.PANEL_TRANSPARENCY = 0.08
Theme.SLOT_EMPTY_TRANSPARENCY = 0.42
Theme.SLOT_FULL_TRANSPARENCY = 0.22
Theme.SLOT_LIT_TRANSPARENCY = 0.10

-- Progressive rarity glow strength (0 = matte/no glow, up to 0.65 for Mythic/Outworldly/Godly)
Theme.RARITY_GLOW = {
	Common = 0,
	Uncommon = 0,
	Rare = 0.28,
	Epic = 0.38,
	Legendary = 0.50,
	Mythic = 0.65,
	Outworldly = 0.65,
	Godly = 0.65,
}

-- 9-slice parameters for assets/ui/chamfer_panel.png & chamfer_border.png (64x64, 10px 45-deg cut)
Theme.SLICE_CENTER = Rect.new(12, 12, 52, 52)
Theme.SLICE_SCALE = 0.75

-- Uploadable UI assets (prepared in assets/ui/). Empty strings trigger clean native Luau fallbacks.
Theme.ASSETS = {
	LOGO = "", -- assets/ui/logo_visionary.png (1024x292)
	ICON = "", -- assets/ui/icon_visionary_512.png (512x512)
	CHAMFER_PANEL = "", -- assets/ui/chamfer_panel.png (64x64 9-slice fill)
	CHAMFER_BORDER = "", -- assets/ui/chamfer_border.png (64x64 9-slice outline)
	COIN_VIRION = "", -- assets/ui/coin_virion.png (128x128)
	COIN_HONOR = "", -- assets/ui/coin_honor.png (128x128)
	COIN_DEATH = "", -- assets/ui/coin_death.png (128x128)
	LOADING_BG = "rbxassetid://118763038852691", -- assets/ui/loading_background.png
}

-- Helper to format Color3 as #RRGGBB for RichText tags
function Theme.ToHex(color)
	return string.format(
		"#%02X%02X%02X",
		math.clamp(math.round(color.R * 255), 0, 255),
		math.clamp(math.round(color.G * 255), 0, 255),
		math.clamp(math.round(color.B * 255), 0, 255)
	)
end

return Theme
