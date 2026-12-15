-- Structural surfaces and ground stay on at Medium. Low uses the physical base.
local medium = {NV_Concrete=true, NV_Render=true, NV_Brick=true, NV_Road=true}
return function(variant, tier)
	if tier=="High" then return variant end
	if tier=="Medium" and (medium[variant] or variant:match("^Town_") or variant:match("^NV_Urban_") or variant:match("^NV_Nature_")) then
		return variant
	end
	return ""
end
