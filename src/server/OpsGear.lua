local S=script.Parent
local I=require(S.PlayerInventory)
local Ops={}
local toggles={
	god="God", fly="Fly", noclip="Noclip", invisible="Invisible",
	durability="NoWear", infinite="InfiniteStamina", weight="Weight", ammo="Ammo", reload="Instant",
}
local function toggle(c,key,enabled)
	c:SetAttribute("Ops"..key,enabled or nil)
	if key=="Noclip" and enabled then c:SetAttribute("OpsFly",true) end
	if key=="Fly" and not enabled then c:SetAttribute("OpsNoclip",nil) end
	if key=="God" then
		local old=c:FindFirstChild("OpsShield")
		if old then old:Destroy() end
		if enabled then
			local shield=Instance.new("ForceField")
			shield.Visible=false
			shield.Name="OpsShield"
			shield.Parent=c
		end
	elseif key=="Invisible" then
		local function hide(part)
			local visual=part:IsA("BasePart") or part:IsA("Decal")
			if not visual then return end
			local old=part:GetAttribute("OpsTransparency")
			if enabled and old==nil then
				part:SetAttribute("OpsTransparency",part.Transparency)
				part.Transparency=1
			elseif not enabled and old then
				part.Transparency=old
				part:SetAttribute("OpsTransparency",nil)
			end
		end
		for _,v in c:GetDescendants() do hide(v) end
		if enabled then
			local connection=c.DescendantAdded:Connect(hide)
			c:GetAttributeChangedSignal("OpsInvisible"):Once(function() connection:Disconnect() end)
		end
	elseif key=="Weight" then
		I.Refresh(game.Players:GetPlayerFromCharacter(c))
	end
end
local kits={
	blackops={"M4A1","BulletproofVest","CombatHelmet","CombatBoots","FirstAidKit"},
	medic={"Glock17","FirstAidKit","Bandage","WaterBottle"},
	survivor={"AK47","TacticalVest","CannedFood","WaterBottle"},
}
function Ops.Run(p,name,w,usage)
	local c=p.Character
	local h=c and c:FindFirstChildOfClass("Humanoid")
	if not h or h.Health<=0 then return "Enter the game first." end
	local arg=(w[2] or ""):lower()
	if toggles[name] then
		local key=toggles[name]
		local enabled=not c:GetAttribute("Ops"..key)
		if arg=="on" or arg=="off" then enabled=(arg=="on")~=(name=="durability")
		elseif arg==({infinite="stamina",weight="infinite",ammo="infinite",reload="instant"})[name] then enabled=true
		elseif arg~="" then return usage end
		if enabled~= (c:GetAttribute("Ops"..key)==true) then toggle(c,key,enabled) end
		if key=="InfiniteStamina" and enabled then c:SetAttribute("OpsFill",os.clock()) end
		return key.." "..(enabled and "ON" or "OFF")
	elseif name=="speed" or name=="damage" then
		local n=tonumber(arg)
		local max=name=="speed" and 100 or 10
		if arg~="reset" and not (n and n>=(name=="speed" and 1 or 0.1) and n<=max) then return usage end
		c:SetAttribute(name=="speed" and "OpsSpeed" or "OpsMultiplier",n)
	elseif name=="heal" or name=="restore" then
		h.Health=h.MaxHealth
		if name=="restore" then
			c:SetAttribute("OpsFill",os.clock())
			for _,key in {"Hunger","Thirst","Fatigue","BodyTemp","Wetness"} do
				p:SetAttribute(key,require(game.ReplicatedStorage.Shared.SurvivalCatalog).DEFAULTS[key])
			end
		end
	elseif name=="cure" then
		for _,key in {"Infection","Radiation","Bleeding","Fracture"} do p:SetAttribute(key,0) end
		require(S.MutationService).Cure(p)
	elseif name=="infect" then
		local n=tonumber(arg)
		if not n or n%1~=0 or n<0 or n>100 then return usage end
		p:SetAttribute("Infection",n)
	elseif name=="mutation" then
		if not require(S.MutationService).OpsStage(p,tonumber(arg),w[3]) then return usage end
	elseif name=="repair" then
		if arg~="all" then return usage end
		return "Repaired "..I.OpsCarried(p,true)
	elseif name=="kit" then
		local ids=kits[arg]
		if not ids then return usage end
		local entries={}
		for _,id in ids do
			local entry=require(S.OpsSpawn).Entry(id,"max")
			if not entry then return "Missing kit item "..id end
			table.insert(entries,entry)
		end
		I.GiveAll(p,entries)
		return ("Kit %s %d/%d"):format(arg,#ids-#entries,#ids)
	else return usage end
	return name.." "..arg.." OK"
end
return Ops
