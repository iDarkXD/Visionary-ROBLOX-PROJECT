--[[
	ReportCatalog (ModuleScript, shared)

	What a player can report another one for (see Reports, on the server, and ReportPanel).

		ReportCatalog.REASONS      -- { { id, name } }, in the order they are shown
		ReportCatalog.IsReason(id) -> boolean
		ReportCatalog.MAX_DETAILS  -- Characters of what they write, at most.
		ReportCatalog.ADMINS       -- User ids of the team, who can read the reports in the game
		ReportCatalog.ADMIN_RANK   -- ...and, if a group owns the game, those of this rank in it or more
		ReportCatalog.ADMIN_ATTRIBUTE -- Of the player, true for them (see Reports)
]]

local ReportCatalog = {}

ReportCatalog.REASONS = {
	{ id = "Cheating", name = "Cheating" },
	{ id = "Exploiting", name = "Exploiting a bug" },
	{ id = "Harassment", name = "Harassment" },
	{ id = "Inappropriate", name = "Bad name or avatar" },
	{ id = "Other", name = "Other" },
}

ReportCatalog.MAX_DETAILS = 200

-- TODO: decision pending: the team's user ids. The owner of the game is always one, and in Studio
-- everybody is, to try it.
ReportCatalog.ADMINS = {}
ReportCatalog.ADMIN_RANK = 254
ReportCatalog.ADMIN_ATTRIBUTE = "Admin"

function ReportCatalog.IsReason(id)
	for _, reason in ipairs(ReportCatalog.REASONS) do
		if reason.id == id then
			return true
		end
	end
	return false
end

return ReportCatalog
