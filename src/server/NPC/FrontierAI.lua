-- Personal hostility expires. Group reputation never grants access or immunity.
local Players = game:GetService("Players")
local S = script.Parent.Parent
local Inventory = require(S.PlayerInventory)
local Safe = require(S.TestWorld)
local Navigation = require(script.Parent.Navigation)
local V = Vector3.new
local AI = {}
local alerts = setmetatable({}, {__mode = "k"})
local warnings = setmetatable({}, {__mode = "k"})
local jobs = {
	Medic = { work = "Triage", offset = V(7,0,3), product = "FirstAidKit" },
	Scientist = { work = "Analysis", offset = V(-6,0,6), product = "Antidote" },
	Farmer = { work = "Harvest", offset = V(4,0,-7), product = "CannedMeat" },
	Miner = { work = "Salvage", offset = V(-6,0,6), product = "WeaponParts" },
}
local function activity(m, name)
	if m:GetAttribute("Activity") ~= name then m:SetAttribute("Activity", name) end
end
local function clear(a,b,ignore)
	local params=RaycastParams.new()
	params.FilterDescendantsInstances=ignore
	params.RespectCanCollide=true
	return not workspace:Raycast(a,b-a,params)
end
local function go(m,d,destination,now)
	local root=m.HumanoidRootPart
	if not d.nav then
		d.nav={root=root,humanoid=m.Humanoid,kind={radius=2,height=5}}
	end
	if not d.goal or (destination-d.goal).Magnitude>4 then
		d.nav.path=nil
		d.goal=destination
	end
	if clear(root.Position,destination,{m}) then
		m.Humanoid:MoveTo(destination)
	else
		Navigation.followPath(d.nav,destination,now)
	end
end

function AI.Alert(p,group,now)
	alerts[p]=alerts[p] or {}
	alerts[p][group]=now+120
end
function AI.Hostile(p,group,now)
	return alerts[p]~=nil and (alerts[p][group] or 0)>now
end
function AI.Supply(m,d,p)
	if AI.Hostile(p,d.group,os.clock()) then return Inventory.Notify(p,"Security alert. Return later.") end
	local job=jobs[m.Name]
	local reward=job and job.product or "Batteries"
	local request=d.cfg.supply or "FirstAidKit"
	local record=Inventory.GetRecord(p)
	if not record then return end
	record.factionAid=record.factionAid or {}
	if (record.factionAid[m.Name] or 0)>os.time() then return Inventory.Notify(p,"Supply exchange on cooldown") end
	if (d.stock or 0)<1 then return Inventory.Notify(p,"Supplies in production") end
	if not Inventory.Take(p,request,1) then return Inventory.Notify(p,"Requires "..request) end
	if not Inventory.Give(p,{id=reward,amount=1}) then
		Inventory.Give(p,{id=request,amount=1})
		return
	end
	d.stock-=1
	m:SetAttribute("Stock",d.stock)
	record.factionAid[m.Name]=os.time()+1800
end

local function restock(m,d,now)
	if now<(d.nextStock or 0) then return end
	d.nextStock=now+90
	d.stock=math.min(3,(d.stock or 0)+1)
	m:SetAttribute("Stock",d.stock)
end
local function radio(actors,m,d,point,now)
	for other,o in pairs(actors) do
		if other~=m and o.group==d.group and other.Parent and (other.PrimaryPart.Position-m.PrimaryPart.Position).Magnitude<95 then
			o.report=point
			o.untilTime=now+9
		end
	end
end
function AI.Hit(actors,m,d,p)
	local now=os.clock()
	AI.Alert(p,d.group,now)
	local r=p.Character and p.Character:FindFirstChild("HumanoidRootPart")
	d.report=r and r.Position or m.PrimaryPart.Position
	d.untilTime=now+12
	radio(actors,m,d,d.report,now)
end

function AI.Target(m,d,now)
	local r=m.HumanoidRootPart
	local best,target=85,nil
	for _,p in Players:GetPlayers() do
		local c=p.Character
		if c and c:GetAttribute("OpsInvisible") then continue end
		local root=c and c:FindFirstChild("HumanoidRootPart")
		local h=c and c:FindFirstChildOfClass("Humanoid")
		if not root or not h or h.Health<=0 or c:FindFirstChildOfClass("ForceField") then continue end
		local distance=(root.Position-r.Position).Magnitude
		if distance>=best or (root.Position-d.home).Magnitude>110 or Safe.IsSafePosition(root.Position) then continue end
		local hostile=AI.Hostile(p,d.group,now)
		local trespass=d.group=="Military" and d.cfg.gun and (p:GetAttribute("Clearance") or 0)<3
			and distance<55
		if not hostile and not trespass then continue end
		if not clear(r.Position+Vector3.yAxis,root.Position,{m,c}) then continue end
		if not hostile then
			local w=warnings[p]
			if not w or now-w.seen>1.5 then
				w={untilTime=now+6}
				warnings[p]=w
				Inventory.Notify(p,"Military perimeter / L3 required. Withdraw within 6 seconds.")
			end
			w.seen=now
			if now<w.untilTime then continue end
		end
		best,target=distance,root
	end
	return target,best
end

local function civil(m,d,actors,now)
	local r=m.HumanoidRootPart
	local job=jobs[m.Name]
	if m.Name=="Medic" then
		local patient,low=nil,1
		for other,o in pairs(actors) do
			if other~=m and o.group==d.group and other.Parent and (other.PrimaryPart.Position-d.home).Magnitude<75 then
				local fraction=other.Humanoid.Health/other.Humanoid.MaxHealth
				if fraction>0 and fraction<low then patient,low=other,fraction end
			end
		end
		if patient then
			activity(m,"Treating")
			local point=patient.PrimaryPart.Position
			if (point-r.Position).Magnitude>6 or not clear(r.Position,point,{m,patient}) then
				go(m,d,point,now)
			elseif now>=d.at then
				d.at=now+3
				patient.Humanoid.Health=math.min(patient.Humanoid.MaxHealth,patient.Humanoid.Health+12)
			end
			return
		end
	end
	local station=d.home+job.offset
	local goal=d.returning and d.home or station
	if ((goal-r.Position)*V(1,0,1)).Magnitude>3 then
		activity(m,"Transit")
		go(m,d,goal,now)
		d.started=nil
		return
	end
	activity(m,d.returning and "Rest" or job.work)
	d.started=d.started or now
	if now-d.started>=(d.returning and 6 or 12) then
		if not d.returning then restock(m,d,now) end
		d.returning=not d.returning
		d.started=nil
	end
end

function AI.Step(m,d,actors,now)
	local r=m.HumanoidRootPart
	local target,distance=AI.Target(m,d,now)
	m:SetAttribute("OpsTarget",target and target.Parent.Name)
	if target then
		d.report=target.Position
		d.untilTime=now+9
		if now>=(d.nextRadio or 0) then
			radio(actors,m,d,d.report,now)
			d.nextRadio=now+3
		end
	end
	if not d.cfg.gun then
		if (d.untilTime or 0)>now then
			activity(m,"Shelter")
			d.started=nil
			local away=(d.home-d.report)*V(1,0,1)
			go(m,d,d.home+(away.Magnitude>0.1 and away.Unit or Vector3.zAxis)*9,now)
		else
			civil(m,d,actors,now)
		end
		return
	end
	if target then
		activity(m,"Engage")
		if now>=d.walk then
			d.walk=now+3
			local hurt=m.Humanoid.Health<m.Humanoid.MaxHealth*0.7
			for _,offset in {V(10,0,0),V(-10,0,0),V(0,0,12),V(0,0,-12)} do
				local spot=r.Position+offset
				if (spot-d.home).Magnitude<32 and clear(r.Position,spot,{m})
					and not clear(spot,target.Position,{m,target.Parent}) and hurt then
					go(m,d,spot,now)
					activity(m,"Cover")
					break
				end
			end
			if not hurt and distance>35 then
				local delta=(target.Position-d.home)*V(1,0,1)
				if delta.Magnitude>1 then go(m,d,d.home+delta.Unit*math.min(25,delta.Magnitude*0.5),now) end
			end
		end
		return target,distance
	end
	if (d.untilTime or 0)>now then
		activity(m,"Investigate")
		local delta=(d.report-d.home)*V(1,0,1)
		if delta.Magnitude>1 then go(m,d,d.home+delta.Unit*math.min(32,delta.Magnitude),now) end
		return
	end
	activity(m,"Patrol")
	restock(m,d,now)
	if now>=d.walk then
		d.walk=now+6
		d.sign=-d.sign
	end
	go(m,d,d.home+V(0,0,d.sign*12),now)
end
return AI
