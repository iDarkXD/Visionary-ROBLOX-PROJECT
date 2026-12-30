-- No arbitrary code, paths or caller-provided roles. Responses are private.
local Players=game:GetService("Players")
local Studio=game:GetService("RunService"):IsStudio()
local S=script.Parent
local Guard=require(S.Guard)
local Reports=require(S.Reports)
local Roles=require(S.StaffRoles)
local Community=require(S.Community)
local Weather=require(game.ReplicatedStorage.Shared.Weather)
local Console={}
local pending,working,issues={},{},{}
local rules={
	catalog={"team","catalog [filter|all] [page]"},
	item={"team","item <id> [tier|max] [quantity]"},
	drop={"team","drop <id> [tier|max] [quantity]"},
	mob={"team","mob <type|list> [1-6]"},
	boss={"team","boss <Juggernaut|Sandworm>"},
	airdrop={"team","airdrop"},
	cap={"team","cap <health|stamina> <100-1000>"},
	resist={"team","resist <damage|radiation|cold|heat> <0-95>"},
	vitals={"team","vitals [reset]"},
	help={"all","help"},
	status={"all","status"},
	where={"all","where"},
	bug={"all","bug <ai|combat|map|ui|legion|inventory>"},
	issues={"team","issues"},
	server={"team","server"},
	weather={"team","weather <event> | <region> <event> [seconds]"},
	event={"dev","event <Crash|Convoy|Supplies|Patrol>",true},
	assets={"dev","assets"},
	players={"admin","players"},
	history={"admin","history <name|id>"},
	warn={"admin","warn <name|id> <Abuse|Cheating|Spam>"},
	kick={"admin","kick <name|id> <Abuse|Cheating|Spam>"},
	suspend={"admin","suspend <name|id> <Abuse|Cheating|Spam>"},
	revoke={"admin","revoke <id> <Abuse|Cheating|Spam>"},
}
local Tools=require(S.OpsTools)
for name,rule in pairs(Tools.Rules) do rules[name]=rule end
local actions={warn="Warn",kick="Kick",suspend="Suspend",revoke="Revoke",history="History"}
local function role(p)
	local forced=Roles[p.UserId]
	if forced then return forced end
	if Studio then return "Studio" end
	if game.CreatorType==Enum.CreatorType.User and p.UserId==game.CreatorId then return "Owner" end
	if game.CreatorType==Enum.CreatorType.Group then
		local ok,rank=pcall(p.GetRankInGroup,p,game.CreatorId)
		if ok and rank==255 then return "Owner" end
	end
	return Reports.IsAdmin(p) and "Admin" or "Player"
end
function Console.Allowed(access,name,inStudio)
	local rule=rules[name]
	if not rule or (rule[3] and not inStudio) then return false end
	if access=="Studio" then return inStudio==true end
	if access=="Owner" then return true end
	if rule[1]=="owner" then return false end
	if access=="Moderator" then
		return rule[1]=="all" or rule[1]=="observe" or name=="warn" or name=="kick" or name=="history" or name=="issues"
	end
	if access=="Tester" then return rule[1]=="all" end
	if access=="Developer" then return rule[1]~="admin" end
	if access=="Admin" then return rule[1]~="dev" end
	return false
end
local function position(p)
	local root=p.Character and p.Character:FindFirstChild("HumanoidRootPart")
	if not root then return "menu" end
	local pos=root.Position
	return ("X %.0f   Y %.0f   Z %.0f"):format(pos.X,pos.Y,pos.Z)
end
local function canonical(list,arg)
	for _,name in ipairs(list) do if name:lower()==(arg or ""):lower() then return name end end
end
local function uidOf(arg)
	if not arg then return end
	for _,p in Players:GetPlayers() do if p.Name:lower()==arg:lower() then return p.UserId end end
	if arg:match("^%d+$") and #arg<=13 then return tonumber(arg) end
end
local function execute(p,access,words)
	local name=(words[1] or ""):lower()
	local prior=pending[p]
	pending[p]=nil
	if name=="confirm" and #words==1 then
		if not prior or prior.expires<os.clock() then return "No active confirmation." end
		if not Console.Allowed(access,prior.name,Studio) then return "Access denied." end
		if prior.name=="clearinventory" then
			if not p.Character or p.Character~=prior.character then return "Character changed." end
			Tools.Audit(p,"confirm",{name,prior.name,tostring(prior.uid or p.UserId)},"")
			return "Cleared "..#require(S.PlayerInventory).Empty(p).." carried entries."
		end
		Tools.Audit(p,"confirm",{name,prior.name,tostring(prior.uid or p.UserId)},"")
		return Community.Moderate(p,actions[prior.name],prior.uid,prior.reason,true) or "Request denied or target unavailable."
	end
	if not Console.Allowed(access,name,Studio) then return "Unavailable command. Use help." end
	local usage="Usage: "..rules[name][2]
	if name=="clearinventory" then
		Tools.Audit(p,name,words,"")
		if #words~=1 or not p.Character then return usage end
		pending[p]={name=name,character=p.Character,expires=os.clock()+10}
		return "Permanently erase carried gear and items? Type confirm within 10s. Vault excluded."
	end
	if Tools.Rules[name] then return Tools.Run(p,name,words,usage,access) end
	if name=="catalog" or name=="item" or name=="drop" or name=="mob" or name=="boss" or name=="airdrop" then
		local result=require(S.OpsSpawn).Run(p,name,words,usage)
		if name~="catalog" then print("[OPS]",p.UserId,access,name,result) end
		return result
	elseif name=="cap" or name=="resist" or name=="vitals" then
		local result=require(S.OpsVitals).Run(p,name,words,usage)
		if name~="vitals" or #words>1 then print("[OPS]",p.UserId,access,name,result) end
		return result
	end
	if name=="help" then
		local list={}
		for key,rule in pairs(rules) do
			if Console.Allowed(access,key,Studio) then table.insert(list,rule[2]..(rule[3] and "  [Studio]" or "")) end
		end
		table.sort(list)
		return table.concat(list,"\n")
	elseif name=="status" then
		return ("%s / %s\nSquad %s   Legion %s   Rank %s\nAccess L%s   Movement corrections %d"):format(
			p.Name,access,tostring(p:GetAttribute("Squad") or "-"),tostring(p:GetAttribute("Legion") or "-"),
			p:GetAttribute("LegionRank") or "-",tostring(p:GetAttribute("Clearance") or 0),p:GetAttribute("MovementCorrections") or 0)
	elseif name=="where" then return position(p)
	elseif name=="bug" then
		local category=canonical({"AI","Combat","Map","UI","Legion","Inventory"},words[2])
		if not category or #words~=2 then return usage end
		if not Guard.Allow(p,"bug",1/15,1) then return "Wait 15 seconds between reports." end
		local note=os.date("!%H:%M UTC").." / "..category.." / "..p.Name.." / "..position(p).." / "..(workspace:GetAttribute("FieldEvent") or "-")
		table.insert(issues,1,note)
		issues[31]=nil
		return "Recorded in this server: "..note
	elseif name=="issues" then return #issues>0 and table.concat(issues,"\n") or "No reports in this server."
	elseif name=="players" then
		local list={}
		for _,v in Players:GetPlayers() do table.insert(list,v.Name.."  #"..v.UserId) end
		return table.concat(list,"\n")
	elseif name=="server" then
		return ("Players %d   NPCs %d   Zombies %d\nEvent %s   Town %s\nBunker power %s"):format(
			#Players:GetPlayers(),#workspace.Frontier:GetChildren(),#workspace.Zombies:GetChildren(),
			workspace:GetAttribute("FieldEvent") or "-",workspace:GetAttribute("TownSiege") or "-",tostring(workspace:GetAttribute("BunkerPower")))
	elseif name=="assets" then
		if not Guard.Allow(p,"assetAudit",1/30,1) then return "Audit cooldown: 30s." end
		local list=require(game.ReplicatedStorage.Shared.AssetRegistry).Audit()
		return #list>0 and table.concat(list,"\n") or "No structural issues in configured mappings."
	elseif name=="event" then
		local kind=canonical({"Crash","Convoy","Supplies","Patrol"},words[2])
		if not kind or #words~=2 then return usage end
		return require(S.FieldEvents).Begin(kind) and "Started "..kind or "An incident is already running."
	elseif name=="weather" then
		if #words==2 then
			for region,events in pairs(Weather.Regions) do
				if canonical(events,words[2]) then table.insert(words,2,region) break end
			end
		end
		local region=canonical({"Temperate","Alpine","Arid"},words[2])
		local event=region and canonical(Weather.Regions[region],words[3])
		if region and (words[3] or ""):lower()=="clear" then event="Clear" end
		local duration=tonumber(words[4] or "90")
		if not event or #words>4 or not duration or duration%1~=0 or duration<15 or duration>300 then
			return usage.." / 15-300s. Example: weather Alpine Blizzard 60"
		end
		require(S.WeatherService).Set(region,event,duration)
		return region.." / "..event.." / "..duration.."s"
	elseif actions[name] then
		local uid=uidOf(words[2])
		if not uid or uid<=0 or uid==p.UserId then return "Select another player by username or positive ID." end
		if name=="history" then return Community.Moderate(p,"History",uid,nil,true) or "Access denied." end
		local reason=canonical({"Abuse","Cheating","Spam"},words[3])
		if not reason or #words~=3 then return usage end
		pending[p]={name=name,uid=uid,reason=reason,expires=os.clock()+10}
		return actions[name]..(name=="suspend" and " 24h" or "").." #"..uid.." / "..reason.."\nType confirm within 10 seconds. Any other command cancels."
	end
end
function Console.Start()
	local remote=Instance.new("RemoteEvent")
	remote.Name="StaffConsole"
	Guard.Connect(remote,function(p,line,ticket)
		if ticket~=nil and (type(ticket)~="number" or ticket%1~=0 or ticket<1) then return end
		if line=="cancel" and ticket then
			if pending[p] and pending[p].ticket==ticket then pending[p]=nil end
			return
		end
		if type(line)~="string" or #line>128 or working[p] or not Guard.Allow(p,"console",2,5) then return end
		if not p:GetAttribute("StaffRole") or p:GetAttribute("StaffRole")=="Player" then return end
		working[p]=true
		local ok,result=pcall(function()
			local words={}
			for word in line:gmatch("%S+") do table.insert(words,word) end
			local name=(words[1] or ""):lower()
			local access=role(p)
			local result=execute(p,access,words)
			if pending[p] then pending[p].ticket=ticket end
			if result and Console.Allowed(access,name,Studio) then
				if name~="clearinventory" then Tools.Audit(p,name,words,result) end
				local passive={catalog=true,clearinventory=true,help=true,server=true,issues=true,assets=true,commandlogs=true,inspect=true,viewinventory=true,serverstats=true,role=true,players=true,setpoint=true}
				if not passive[name] and not result:match("^Usage") and result~="Enter the game first." and
					(rules[name][1]=="team" or name=="event" or name=="spectate") and not (name=="mob" and (not words[2] or words[2]=="list") or name=="vitals" and not words[2]) then
					Tools.Duty(p)
				end
			end
			return result
		end)
		working[p]=nil
		if not ok then warn("Staff console",result) end
		if p.Parent==Players then remote:FireClient(p,ok and result or "Command failed. Check the server log.",line:lower()=="help",ticket,pending[p]~=nil) end
	end)
	remote.Parent=game.ReplicatedStorage
	local function join(p)
		p.CharacterRemoving:Connect(function()
			p:SetAttribute("OpsDuty",nil)
			p.ReplicationFocus=nil
		end)
		local access=role(p)
		if Console.Allowed(access,"help",Studio) then p:SetAttribute("StaffRole",access) end
	end
	Players.PlayerAdded:Connect(join)
	for _,p in Players:GetPlayers() do task.spawn(join,p) end
	Players.PlayerRemoving:Connect(function(p)
		pending[p]=nil
		working[p]=nil
		for _,observer in Players:GetPlayers() do
			local c=observer.Character
			if c and c:GetAttribute("OpsSpectate")==p.UserId then
				c:SetAttribute("OpsSpectate",nil)
				observer.ReplicationFocus=nil
			end
		end
	end)
end
return Console
