-- Only the Studio-tagged surfaces participate. Newly streamed parts use the current tier.
local collection = game:GetService("CollectionService")
local InteriorPrint = require(script.Parent:WaitForChild("InteriorPrint"))
local tag = "NV_TownSurface"
local detailTag = "NV_UrbanDetail"
local levels = { Low=1, Medium=2, High=3 }
local tier
local connection
local architecture = { NV_Concrete=true, NV_Render=true, NV_Brick=true, NV_Road=true }
local SurfaceQuality = {}

local function detail(item)
	local minimum = item:GetAttribute("NV_Tier")
	if not minimum then return end
	local opacity = item:GetAttribute("NV_Opacity") or 1
	-- FarDetails independently uses LocalTransparencyModifier for distance.
	item.Transparency = levels[tier] >= minimum and 1-opacity or 1
end

local function apply(part)
	local full = part:GetAttribute("NV_Surface")
	if not full or not part:IsA("BasePart") then return end
	local keep = tier == "High" or (tier == "Medium" and (architecture[full] or full:match("^Town_")))
	local target = keep and full or ""
	if part.MaterialVariant ~= target then part.MaterialVariant = target end
end

function SurfaceQuality.set(value)
	if tier == value then return end
	tier = value
	InteriorPrint.set(value)
	if not connection then
		connection = collection:GetInstanceAddedSignal(tag):Connect(apply)
		collection:GetInstanceAddedSignal(detailTag):Connect(detail)
	end
	for _, part in collection:GetTagged(tag) do apply(part) end
	for _, item in collection:GetTagged(detailTag) do detail(item) end
end

return SurfaceQuality
