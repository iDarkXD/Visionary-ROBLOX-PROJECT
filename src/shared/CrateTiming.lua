--[[
	CrateTiming (ModuleScript, shared)

	How a crate is broken open with a crowbar, in seconds: some blows to loosen the lid and then
	pulling it up until it bursts. The server counts it and each client draws it: the crate in
	ChestEffects, whoever opens it in BodyAnimator and ViewModel.
]]

return {
	BAG_SECONDS = 1, -- What it takes to search a bag, which has no lid to break.
	SECONDS = 2.5, -- From the start until the lid bursts open.
	BLOWS = { 0.42, 0.95, 1.48 }, -- When each blow lands.
	PULLS = { 1.85, 2.15, 2.45 }, -- When it pulls the hardest.
	LID_SECONDS = 1, -- What the lid takes to open, before showing what is inside.
}
