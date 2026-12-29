-- Transient modifiers on the current character. Only StaffConsole dispatches commands.
local Physique = require(script.Parent.Physique)
local Vitals = {}
local caps = {health="OpsHealth", stamina="OpsStamina"}
local resist = {damage="OpsDamage", radiation="OpsRadiation", cold="OpsCold", heat="OpsHeat"}

function Vitals.Run(player,name,words,usage)
	local c = player.Character
	local h = c and c:FindFirstChildOfClass("Humanoid")
	if not h or h.Health <= 0 then return "Enter the game first." end
	if name=="vitals" then
		if #words==2 and words[2]:lower()=="reset" then
			for _,group in {caps,resist} do
				for _,key in pairs(group) do c:SetAttribute(key,nil) end
			end
			Physique.Refresh(player)
		elseif #words~=1 then return usage end
		local lines={("HP %.0f/%.0f"):format(h.Health,h.MaxHealth)}
		for label,key in pairs(caps) do table.insert(lines,label.." cap: "..tostring(c:GetAttribute(key) or "natural")) end
		for label,key in pairs(resist) do table.insert(lines,label.." resistance: "..(c:GetAttribute(key) or 0).."%") end
		return table.concat(lines,"\n")
	end
	if #words~=3 then return usage end
	local cap = name=="cap"
	local key = (cap and caps or resist)[words[2]:lower()]
	local value = words[3]:match("^%d+$") and tonumber(words[3])
	local low, high = cap and 100 or 0, cap and 1000 or 95
	if not key or not value or value<low or value>high then return usage end
	c:SetAttribute(key,value)
	if key==caps.health then Physique.Refresh(player) end
	return ("%s %s = %d%s"):format(name,words[2]:lower(),value,cap and "" or "%")
end
return Vitals
