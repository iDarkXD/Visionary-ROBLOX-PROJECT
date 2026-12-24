-- Local quality changes survive streaming. Never change physical properties.
local tags=game:GetService("CollectionService")
local Quality={}
local low=false

local function apply(p)
	if p:IsA("Decal") and p:HasTag("TownStain") then
		p.Transparency=low and 1 or p:GetAttribute("Fade")
		return
	end
	if not p:IsA("BasePart") then return end
	if p:HasTag("TownBasicTree") then
		p.Transparency=low and p:GetAttribute("TreeOpacityBase") or 1
	end
	if p:HasTag("TownFineDetail") then
		p.LocalTransparencyModifier=low and 1 or 0
	end
	if p:HasTag("TownMaterial") then
		if low then
			p.MaterialVariant=""
			p.Color=p:GetAttribute("BaseTint") or p.Color
		elseif p:GetAttribute("TownTint") then
			if not p:HasTag("NV_TownSurface") then p.MaterialVariant="Town_"..p.Material.Name end
			p.Color=p:GetAttribute("TownTint")
		end
	end
end

local tracked={"TownMaterial","TownFineDetail","TownBasicTree","TownStain"}
function Quality.SetLow(value)
	low=value
	for _,tag in tracked do
		for _,p in tags:GetTagged(tag) do apply(p) end
	end
end
function Quality.Start()
	for _,tag in tracked do
		tags:GetInstanceAddedSignal(tag):Connect(apply)
	end
end
return Quality
