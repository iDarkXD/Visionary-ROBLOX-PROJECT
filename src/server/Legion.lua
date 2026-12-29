-- Pure record transitions for Community_v1. Never mutate UpdateAsync input.
local Legion = {}
local order = {"Recruit", "Member", "Officer", "Founder"}
local power = { Recruit=1, Member=2, Officer=3, Founder=4 }
local labels = {
	LegionCreate="founded", LegionJoin="joined", LegionLeave="left",
	LegionKick="removed", LegionPromote="promoted", LegionDemote="demoted",
}

function Legion.Rank(r, uid)
	local key = tostring(uid)
	if not r or not r.members[key] then return nil end
	if uid == r.id then return "Founder" end
	local rank = r.ranks and r.ranks[key]
	return (rank=="Recruit" or rank=="Officer") and rank or "Member"
end

function Legion.CanInvite(r, uid)
	return (power[Legion.Rank(r,uid)] or 0) >= 3
end

local function copy(old,id)
	local r = old and table.clone(old) or {id=id,rep=0}
	r.members = table.clone(r.members or {})
	r.ranks = table.clone(r.ranks or {})
	r.history = table.clone(r.history or {})
	r.defenses = r.defenses or 0
	r.supplies = r.supplies or 0
	return r
end

local function log(r,message)
	table.insert(r.history,1,{at=os.time(),text=message})
	r.history[31]=nil
	return r
end

function Legion.Change(old,id,p,action,target,inviter)
	if old and old.id~=id then return nil end
	local r = copy(old,id)
	local me = tostring(p.UserId)
	local rank = Legion.Rank(r,p.UserId)
	local message = p.Name.." "..(labels[action] or "")
	if action=="LegionCreate" then
		if id~=p.UserId then return nil end
		if next(r.members) then return rank=="Founder" and r or nil end
		r=copy(nil,id)
		r.members[me]=p.Name
	elseif action=="LegionJoin" then
		if rank or not Legion.CanInvite(r,inviter) then return nil end
		local n=0
		for _ in pairs(r.members) do n+=1 end
		if n>=24 then return nil end
		r.members[me],r.ranks[me]=p.Name,"Recruit"
		message ..= " via "..r.members[tostring(inviter)]
	elseif action=="LegionLeave" and rank then
		r.members[me],r.ranks[me]=nil,nil
		if rank=="Founder" then
			if next(r.members) then return nil end
			return copy(nil,id)
		end
	else
		if not target or not Legion.CanInvite(r,p.UserId) then return nil end
		local key=tostring(target.UserId)
		local other=Legion.Rank(r,target.UserId)
		if not other or power[other]>=power[rank] then return nil end
		message ..= " "..r.members[key]
		if action=="LegionKick" then
			r.members[key],r.ranks[key]=nil,nil
		elseif action=="LegionPromote" or action=="LegionDemote" then
			local level=power[other]+(action=="LegionPromote" and 1 or -1)
			if level<1 or level>=power[rank] then return nil end
			r.ranks[key]=order[level]
			message ..= " / "..order[level]
		else return nil end
	end
	return log(r,message)
end

function Legion.Standing(old,first,second,delta)
	if not old or first==second or not Legion.Rank(old,first) or not Legion.Rank(old,second) then return nil end
	local r=copy(old,old.id)
	r.rep=math.clamp((r.rep or 0)+delta,-100,100)
	if delta>0 then r.defenses=math.min(3,r.defenses+1) end
	local label=delta>0 and "Town defended" or "Ally killed"
	return log(r,("%s (%+d) / %s, %s"):format(label,delta,r.members[tostring(first)],r.members[tostring(second)]))
end

function Legion.Salvage(old,uid)
	if not Legion.Rank(old,uid) or (old.supplies or 0)>=6 then return nil end
	local r=copy(old,old.id)
	r.supplies+=1
	return log(r,r.members[tostring(uid)].." recovered supplies")
end

-- Ongoing mission bonus. No claim currency or client-supplied amounts.
function Legion.Bonus(r)
	if not r then return 0 end
	local rep=r.rep or 0
	local base=rep>=75 and 10 or rep>=40 and 7 or rep>=15 and 4 or 0
	if base==0 then return 0 end
	return base+((r.defenses or 0)>=3 and 3 or 0)+((r.supplies or 0)>=6 and 2 or 0)
end

function Legion.Payout(bonus,amount)
	return amount+math.floor(amount*bonus/100)
end

function Legion.Summary(r)
	return ("Town %d/3  /  Supplies %d/6  /  Missions +%d%%"):format(r.defenses or 0,r.supplies or 0,Legion.Bonus(r))
end
return Legion
