local Players=game.Players
local S=script.Parent
local Guard=require(S.Guard)
local Day=require(game.ReplicatedStorage.Shared.DayCycle)
local I=require(S.PlayerInventory)
local Ops={Rules={}}
local rules=Ops.Rules
local function group(role,commands)
	for _,usage in commands do rules[usage:match("^%S+")]={role,usage} end
end
group("team",{
	"duty on","god [on|off]","heal","restore","infinite stamina","cure","infect <0-100>","mutation <1-5> [path]",
	"speed <1-100|reset>","weight infinite","invisible [on|off]","fly [on|off]","noclip [on|off]",
	"tp <DeadCity|Town|Airfield|Bunker|Pyramid|place|point>","goto <player>","bring <player>","return","setpoint <name>",
	"ammo infinite","repair all","durability <off|on>","kit <blackops|medic|survivor>","damage <0.1-10|reset>",
	"reload instant","clearinventory","time <0-23>","freezetime [on|off]","bloodmoon","horde Town [3-60]",
	"blackout [on|off]","clear mobs <1-300>","resetloot","hitboxes","showzones","showspawns","aidebug","commandlogs [page]"
})
group("observe",{"inspect <player>","viewinventory <player>","spectate <player|off>","serverstats"})
group("owner",{"role <player> <Admin|Developer|Moderator|Tester|Player>"})
local logs={}
local points=setmetatable({},{__mode="k"})
function Ops.Audit(p,name,words,result)
	if not rules[name] and not table.find({"item","mob","boss","drop","airdrop","event","weather","cap","resist","kick","warn","revoke","suspend","confirm","vitals"},name) then return end
	if name=="commandlogs" then return end
	local detail=""
	for i=2,math.min(#words,4) do
		local arg=words[i]
		local valid=tonumber(arg) or Players:FindFirstChild(arg) or rules[arg]
		if valid or (name=="item" or name=="drop") and require(game.ReplicatedStorage.Shared.ItemCatalog).ITEMS[arg] then
			detail..=" "..arg
		end
	end
	table.insert(logs,1,os.date("!%H:%M:%S").." "..p.Name.." "..name..detail)
	if #logs>150 then table.remove(logs) end
end
function Ops.Duty(p)
	local c=p.Character
	if not c or not c:FindFirstChild("Head") or p:GetAttribute("OpsDuty") then return end
	p:SetAttribute("OpsDuty",true)
	local tag=Instance.new("BillboardGui")
	tag.Name="StaffOnDuty"
	tag.Size=UDim2.fromOffset(140,24)
	tag.StudsOffset=Vector3.yAxis*2
	tag.MaxDistance=100
	tag.Parent=c.Head
	local text=Instance.new("TextLabel")
	text.BackgroundColor3=Color3.fromRGB(18,24,27)
	text.TextColor3=Color3.fromRGB(240,199,116)
	text.Text="OPS  /  "..p:GetAttribute("StaffRole"):upper()
	text.Font=Enum.Font.Code
	text.TextSize=15
	text.Size=UDim2.fromScale(1,1)
	text.Parent=tag
	local function sync() tag.Enabled=not c:GetAttribute("OpsInvisible") end
	c:GetAttributeChangedSignal("OpsInvisible"):Connect(sync)
	sync()
end
local function nearGround(center,ignore)
	local params=RaycastParams.new()
	params.RespectCanCollide=true
	params.FilterDescendantsInstances=ignore
	local box=OverlapParams.new()
	box.RespectCanCollide=true
	for _,offset in {Vector3.zero,Vector3.xAxis*8,-Vector3.xAxis*8,Vector3.zAxis*8,-Vector3.zAxis*8} do
		local hit=workspace:Raycast(center+offset,-Vector3.yAxis*1200,params)
		if hit and hit.Normal.Y>.7 and hit.Material~=Enum.Material.Water then
			local cf=CFrame.new(hit.Position+Vector3.yAxis*4)
			if #workspace:GetPartBoundsInBox(cf,Vector3.new(3,6,3),box)==0 then return cf end
		end
	end
end
local function navigate(p,name,arg,target)
	local who=name=="bring" and target or p
	local c=who.Character
	local root=c and c:FindFirstChild("HumanoidRootPart")
	if not root or c.Humanoid.Health<=0 or c.Humanoid.SeatPart then return "Character unavailable or seated." end
	local saved=points[who] or {}
	points[who]=saved
	local cf
	if name=="setpoint" then
		if not arg:match("^[%w_]+$") or #arg>24 or arg=="return" then return "Invalid point." end
		local n=0
		for _ in pairs(saved) do n+=1 end
		if n>=21 and not saved[arg] then return "Point limit reached." end
		saved[arg]=c:GetPivot()
		return "Saved "..arg
	elseif name=="goto" or name=="bring" then
		local other=name=="bring" and p or target
		if not other.Character then return "Player unavailable." end
		cf=nearGround((other.Character:GetPivot()*CFrame.new(5,2,0)).Position,{c,other.Character})
	elseif name=="return" then cf=saved["return"]
	else
		cf=saved[arg]
		if not cf then
			local center
			if arg=="town" then center=workspace.Town.Rules.SafeZone.Position+Vector3.yAxis*60 end
			for _,place in workspace.Map.Places:GetChildren() do
				if place.Name:lower()==(arg=="deadcity" and "city" or arg) and place:IsA("Model") then
					local base,size=place:GetBoundingBox()
					center=base.Position+Vector3.yAxis*(size.Y/2+20)
				end
			end
			if center then cf=nearGround(center,{c}) end
		end
	end
	if not cf then return "No clear destination or unknown point." end
	saved["return"]=c:GetPivot()
	root.AssemblyLinearVelocity=Vector3.zero
	c:PivotTo(cf)
	Guard.Reset(who)
	return who.Name.." moved. Use return to go back."
end
local function clear(pos,radius)
	local count=0
	for _,folder in {workspace.Zombies,workspace.Frontier} do
		for _,m in folder:GetChildren() do
			if m:IsA("Model") and (m:GetAttribute("OpsSpawn") or m:GetAttribute("Kind")) and not m:GetAttribute("TownAttacker")
				and m.Name~="Juggernaut" and (m:GetPivot().Position-pos).Magnitude<=radius then
				m:Destroy()
				count+=1
			end
		end
	end
	return "Removed "..count.." mobs"
end
function Ops.Run(p,name,w,usage,access)
	local arg=(w[2] or ""):lower()
	local n=tonumber(arg)
	if #w> (table.find({"mutation","role","horde","clear"},name) and 3 or 2) then return usage end
	local target
	for _,other in Players:GetPlayers() do
		if other.Name:lower()==arg or other.UserId==n then target=other end
	end
	if name=="role" then
		if not target or target==p or target:GetAttribute("StaffRole")=="Owner" or target:GetAttribute("OpsDuty") then return "Choose an off-duty non-owner." end
		for _,role in {"Admin","Developer","Moderator","Tester","Player"} do
			if role:lower()==(w[3] or ""):lower() then
				require(S.StaffRoles)[target.UserId]=role
				target:SetAttribute("Admin",role=="Admin")
				target:SetAttribute("StaffRole",role)
				return target.Name.." / "..role.." (this server)"
			end
		end
		return usage
	elseif name=="commandlogs" then
		local page=tonumber(w[2] or "1")
		if not page or page%1~=0 or page<1 or page>15 then return usage end
		local first=(page-1)*10+1
		return first>#logs and "No entries." or table.concat(logs,"\n",first,math.min(#logs,first+9))
	elseif name=="serverstats" then
		return ("Uptime %ds | %d players | %.1f physics FPS | %.0f MB | %d zombies"):format(workspace.DistributedGameTime,#Players:GetPlayers(),workspace:GetRealPhysicsFPS(),game:GetService("Stats"):GetTotalMemoryUsageMb(),#workspace.Zombies:GetChildren())
	elseif name=="inspect" or name=="viewinventory" then
		if not target then return usage end
		if name=="viewinventory" then return I.OpsCarried(target,false) end
		local h=target.Character and target.Character:FindFirstChildOfClass("Humanoid")
		local lines={target.Name.." #"..target.UserId,h and ("HP %.1f/%.1f"):format(h.Health,h.MaxHealth) or "menu"}
		for _,k in {"Hunger","Thirst","BodyTemp","Infection","Radiation","MutationStage","OpsDuty","MovementCorrections"} do
			table.insert(lines,k.." "..tostring(target:GetAttribute(k) or 0))
		end
		return table.concat(lines,"\n")
	elseif name=="spectate" then
		if arg~="off" and (not target or target==p) then return usage end
		if not p.Character then return "Enter the game first." end
		if arg=="off" then target=nil end
		p.Character:SetAttribute("OpsSpectate",target and target.UserId)
		p.ReplicationFocus=target and target.Character and target.Character:FindFirstChild("HumanoidRootPart") or nil
		return "Spectate "..arg
	elseif name=="time" then
		if not n or n%1~=0 or n<0 or n>=24 then return usage end
		Day.SetHour(n)
	elseif name=="bloodmoon" then Day.SetHour(20,true)
	elseif name=="freezetime" or name=="blackout" then
		local attr=name=="freezetime" and "OpsClock" or "OpsBlackout"
		if arg~="" and arg~="off" and arg~="on" then return usage end
		local on=arg=="on" or (arg=="" and not workspace:GetAttribute(attr))
		if name=="freezetime" then Day.Freeze(on) else workspace:SetAttribute(attr,on) end
		return name.." "..tostring(on)
	elseif name=="horde" then
		local count=tonumber(w[3] or "24")
		if arg~="town" or not count or count%1~=0 or count<3 or count>60 then return usage end
		return require(S.TownSiege).Begin(count) and "Town siege started" or "Requires defenders, no active siege or blood moon."
	elseif name=="resetloot" then
		if not Guard.Allow(p,"restock",1/60,1) then return "Cooldown 60s." end
		return "Restocked "..require(S.Crates).Restock().." empty crates."
	elseif name=="clear" then
		local radius=tonumber(w[3])
		if not p.Character or arg~="mobs" or not radius or radius%1~=0 or radius<1 or radius>300 then return usage end
		return clear(p.Character:GetPivot().Position,radius)
	elseif table.find({"hitboxes","showzones","showspawns","aidebug"},name) then
		if not p.Character then return "Enter the game first." end
		local key="Ops_"..name
		p.Character:SetAttribute(key,not p.Character:GetAttribute(key))
		return name.." "..tostring(p.Character:GetAttribute(key))
	elseif name=="goto" or name=="bring" then
		if not target or target==p then return usage end
		if name=="bring" and target:GetAttribute("StaffRole")=="Owner" then return "Protected." end
		return navigate(p,name,arg,target)
	elseif name=="tp" or name=="setpoint" or name=="return" then return navigate(p,name,arg)
	elseif name=="duty" then if arg~="on" then return usage end return "Duty lasts until respawn. Competitive progress paused."
	else return require(S.OpsGear).Run(p,name,w,usage) end
	return name.." OK"
end
return Ops
