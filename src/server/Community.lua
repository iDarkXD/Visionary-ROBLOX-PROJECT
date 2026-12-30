-- Squads live in this server. Legion rosters live under a unique founder key;
-- a saved profile only points to a roster, it never grants membership.
local Players=game:GetService("Players")
local studio=game:GetService("RunService"):IsStudio()
local stores=game:GetService("DataStoreService")
local I=require(script.Parent.PlayerInventory)
local Guard=require(script.Parent.Guard)
local Reports=require(script.Parent.Reports)
local C={}
local remote
local squads, invites, offers, busy, memory={},{},{},{},{}
local function update(key, fn)
	if studio then
		local result=fn(memory[key] and table.clone(memory[key]))
		if result then memory[key]=result end
		return result
	end
	return stores:GetDataStore("Community_v1"):UpdateAsync(key,fn)
end
local function read(key)
	if studio then return memory[key] end
	return stores:GetDataStore("Community_v1"):GetAsync(key)
end
local function tell(p,msg) I.Notify(p,msg,true) end
function C.Friendly(a,b)
	local s=squads[a]
	return s~=nil and s==squads[b] and not s.fire
end
local function publish(s)
	for p in pairs(s.members) do
		p:SetAttribute("Squad",s.leader.UserId)
		p:SetAttribute("SquadRep",s.rep or 0)
		p:SetAttribute("FriendlyFire",s.fire)
	end
end
local function leave(p)
	local s=squads[p]
	if not s then return end
	squads[p],s.members[p]=nil,nil
	p:SetAttribute("Squad",nil)
	p:SetAttribute("SquadRep",nil)
	p:SetAttribute("FriendlyFire",nil)
	if s.leader==p then
		s.leader=next(s.members)
		for other,offer in pairs(invites) do
			if offer.group==s then
				invites[other]=nil
				other:SetAttribute("SquadOffer",nil)
			end
		end
	end
	if s.leader then publish(s) end
end
function C.Squad(p,action,target)
	local s=squads[p]
	if action=="SquadInvite" and target and target~=p and not squads[target] then
		if not s then
			s={members={[p]=true},leader=p,fire=false}
			squads[p]=s
			publish(s)
		end
		if s.leader~=p then return end
		invites[target]={group=s,expires=os.clock()+60}
		target:SetAttribute("SquadOffer",p.Name)
		local token=invites[target]
		task.delay(60,function()
			if invites[target]==token then invites[target]=nil target:SetAttribute("SquadOffer",nil) end
		end)
		tell(target,p.Name.." invited you to a squad. Open COMMS.")
	elseif action=="SquadJoin" and not s and invites[p] then
		local offer=invites[p]
		invites[p]=nil
		p:SetAttribute("SquadOffer",nil)
		s=offer.group
		if not s.leader or offer.expires<os.clock() then return end
		local count=0
		for _ in s.members do count+=1 end
		if count>=6 then return tell(p,"Squad full") end
		squads[p],s.members[p]=s,true
		publish(s)
	elseif action=="SquadLeave" then leave(p)
	elseif action=="SquadKick" and s and s.leader==p and target and squads[target]==s then leave(target)
	elseif action=="SquadFire" and s and s.leader==p then s.fire=not s.fire publish(s) end
end

-- Only confirmed server outcomes change a group's shared standing.
local function score(n)
	return math.clamp(tonumber(n) or 0,-100,100)
end

local Legion=require(script.Parent.Legion)
C.ChangeStanding=Legion.Standing
C.ChangeRoster=Legion.Change
local sync
local function share(roster)
	for _,member in Players:GetPlayers() do
		local profile=I.GetRecord(member)
		if profile and profile.legion==roster.id then
			sync(member,profile,roster)
		end
	end
end

function C.Salvage(p)
	if p:GetAttribute("OpsDuty") then return end
	local id=p:GetAttribute("Legion")
	if not id or (p:GetAttribute("LegionSupplies") or 0)>=6 then return end
	task.spawn(function()
		local ok,r=pcall(update,"L"..id,function(old) return Legion.Salvage(old,p.UserId) end)
		if not ok then warn("Legion objective update failed",id)
		elseif r then share(r) end
	end)
end

local function award(a,b,delta,seen)
	local s=squads[a]
	if s and s==squads[b] and not seen[s] then
		seen[s]=true
		s.rep=score((s.rep or 0)+delta)
		publish(s)
	end
	local id=a:GetAttribute("Legion")
	if not id or id~=b:GetAttribute("Legion") or seen[id] then return end
	seen[id]=true
	task.spawn(function()
		local ok,roster=pcall(update,"L"..id,function(old)
			return C.ChangeStanding(old,a.UserId,b.UserId,delta)
		end)
		if not ok then warn("Legion standing update failed",id) return end
		if roster then share(roster) end
	end)
end

function C.Defended(credit)
	local previous,seen={},{}
	for p,count in pairs(credit) do
		if p:GetAttribute("OpsDuty") then continue end
		if count>0 and p.Parent==Players then
			for _,other in previous do award(p,other,5,seen) end
			table.insert(previous,p)
		end
	end
end

function C.TeamKill(a,b)
	if a~=b then award(a,b,-15,{}) end
end

sync=function(p,profile,roster)
	if roster and roster.members[tostring(p.UserId)] then
		profile.legion=roster.id
		p:SetAttribute("Legion",roster.id)
		p:SetAttribute("LegionRep",score(roster.rep))
		p:SetAttribute("LegionRank",Legion.Rank(roster,p.UserId))
		p:SetAttribute("LegionGoals",Legion.Summary(roster))
		p:SetAttribute("LegionBonus",Legion.Bonus(roster))
		p:SetAttribute("LegionSupplies",roster.supplies or 0)
		local list={}
		for member,name in pairs(roster.members) do table.insert(list,name.." #"..member.." / "..Legion.Rank(roster,tonumber(member))) end
		table.sort(list)
		p:SetAttribute("Roster",table.concat(list,", "))
	else
		profile.legion=nil
		p:SetAttribute("Legion",nil)
		p:SetAttribute("LegionRep",nil)
		for _,key in {"LegionRank","LegionGoals","LegionBonus","LegionSupplies"} do p:SetAttribute(key,nil) end
		if remote then remote:FireClient(p,"LegionLog","") end
		p:SetAttribute("Roster",nil)
	end
end
function C.Legion(p,action,target)
	local profile=I.GetRecord(p)
	if not profile then return end
	local id=profile.legion
	if action=="LegionSync" then
		if id then sync(p,profile,read("L"..id)) end
		return
	end
	if action=="LegionHistory" and id then
		local roster=read("L"..id)
		if not Legion.Rank(roster,p.UserId) then return end
		local lines={}
		for _,e in ipairs(roster.history or {}) do
			table.insert(lines,os.date("!%m-%d %H:%M ",e.at)..e.text)
		end
		remote:FireClient(p,"LegionLog",#lines>0 and table.concat(lines,"\n") or "No activity")
		return
	end
	if action=="LegionInvite" then
		if not id or not target or target==p or target:GetAttribute("Legion") then return end
		if not Legion.CanInvite(read("L"..id),p.UserId) then return tell(p,"Officer rank required") end
		offers[target]={id=id,inviter=p.UserId,expires=os.clock()+120}
		target:SetAttribute("LegionOffer",p.Name)
		local token=offers[target]
		task.delay(120,function()
			if offers[target]==token then offers[target]=nil target:SetAttribute("LegionOffer",nil) end
		end)
		return tell(target,p.Name.." invited you to a Legion. Open COMMS.")
	end
	local inviter
	if action=="LegionCreate" and not id then id=p.UserId
	elseif action=="LegionJoin" and not id and offers[p] and offers[p].expires>=os.clock() then id,inviter=offers[p].id,offers[p].inviter
	elseif action=="LegionLeave" and id then
	elseif (action=="LegionKick" or action=="LegionPromote" or action=="LegionDemote") and id and target and target~=p then
	else return end
	local roster=update("L"..id,function(old)
		return C.ChangeRoster(old,id,p,action,target,inviter)
	end)
	if not roster then return tell(p,"Check rank, membership, invitation and capacity") end
	sync(p,profile,roster)
	offers[p]=nil
	p:SetAttribute("LegionOffer",nil)
	for _,other in Players:GetPlayers() do
		local r=I.GetRecord(other)
		if other~=p and r and r.legion==id and not busy[other] then sync(other,r,roster) end
	end
end

function C.ApplySanction(old,action,reason,by,now)
	local log=old and table.clone(old.log) or {}
	local untilTime=old and old.untilTime
	if action=="Suspend" then untilTime=now+86400 elseif action=="Revoke" then untilTime=nil end
	table.insert(log,1,{action=action,reason=reason,by=by,at=now})
	log[31]=nil
	return {log=log,untilTime=untilTime}
end
local reasons={Abuse=true,Cheating=true,Spam=true}
function C.Moderate(p,action,uid,reason,console)
	if uid<=0 or uid>1e13 then return end
	local moderator=console and require(script.Parent.StaffRoles)[p.UserId]=="Moderator"
		and (action=="History" or action=="Warn" or action=="Kick")
	if uid==p.UserId or not moderator and (p:GetAttribute("Admin")~=true or not Reports.IsAdmin(p)) then return end
	local target=Players:GetPlayerByUserId(uid)
	local key="M"..uid
	if action=="History" then
		local record=read(key)
		local lines={}
		for _,e in ipairs(record and record.log or {}) do
			table.insert(lines,os.date("!%Y-%m-%d %H:%M",e.at).." "..e.action.." "..e.reason.." @"..e.by)
		end
		local result=tostring(uid).." UTC\n"..table.concat(lines,"\n")
		if console then return result end
		remote:FireClient(p,"ModLog",result)
		return
	end
	if not reasons[reason] or not ({Warn=true,Kick=true,Suspend=true,Revoke=true})[action] then return end
	if action~="Revoke" and (not target or target:GetAttribute("Admin") or
		(moderator and target:GetAttribute("StaffRole") and target:GetAttribute("StaffRole")~="Player") or
		(not studio and Reports.IsAdmin(target))) then return end
	local now=os.time()
	update(key,function(old)
		return C.ApplySanction(old,action,reason,p.Name,now)
	end)
	tell(p,action.." recorded for "..uid)
	if action=="Warn" then I.Notify(target,"Moderator warning: "..reason)
	elseif action=="Suspend" or action=="Kick" then target:Kick(action.." / "..reason) end
	return action.." recorded for "..uid
end
local function perform(p,action,uid,reason)
	if type(action)~="string" then return end
	if uid~=nil and (type(uid)~="number" or uid%1~=0) then return end
	local target=uid and Players:GetPlayerByUserId(uid)
	if action:sub(1,5)=="Squad" then C.Squad(p,action,target)
	elseif action:sub(1,6)=="Legion" then
		if (action=="LegionKick" or action=="LegionPromote" or action=="LegionDemote") and uid and not target then target={UserId=uid} end
		C.Legion(p,action,target)
	elseif uid then C.Moderate(p,action,uid,reason) end
end
local function run(p,...)
	if busy[p] then return end
	busy[p]=true
	local ok,err=pcall(perform,p,...)
	busy[p]=nil
	if not ok then warn("Community",err) tell(p,"Service unavailable. Try again.") end
end
function C.Start()
	remote=Instance.new("RemoteEvent")
	remote.Name="Community"
	Guard.Connect(remote,function(p,...)
		if Guard.Allow(p,"community",0.8,4) then run(p,...) end
	end)
	remote.Parent=game.ReplicatedStorage
	local function join(p)
		local ok,data=pcall(read,"M"..p.UserId)
		if not ok then warn("Moderation check unavailable",p.UserId)
		elseif data and (data.untilTime or 0)>os.time() then p:Kick("Suspended until "..os.date("!%Y-%m-%d %H:%M UTC",data.untilTime)) return end
		I.WaitUntilLoaded(p)
		while p.Parent==Players do
			run(p,"LegionSync")
			task.wait(90)
		end
	end
	Players.PlayerAdded:Connect(join)
	for _,p in Players:GetPlayers() do task.spawn(join,p) end
	Players.PlayerRemoving:Connect(function(p) leave(p) invites[p],offers[p]=nil,nil end)
end
return C
