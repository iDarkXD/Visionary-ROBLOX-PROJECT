local Players=game:GetService("Players")
local S=script.Parent
local Guard=require(S.Guard)
local F=require(S.Facilities)
local Avatar=require(S.Avatar)
local I=require(S.PlayerInventory)
local Worn=require(S.WornModels)
local Harm=require(S.Harm)
local World=require(S.TestWorld)
local Regions=require(S.Regions)
local Held=require(game.ReplicatedStorage.Shared.HeldItem)
local V=Vector3.new
local A={}
local actors={}
local folder
local profiles={
	Soldier={hp=110,gun="Glock17",damage=7},
	BlackOps={hp=210,gun="M4A1",damage=13},
	Mercenary={hp=145,gun="AK47",damage=10},
	Medic={supply="Bandage"}, Scientist={supply="Batteries"},
	Farmer={supply="CannedFood"}, Miner={supply="ScrapMetal"},
}
local function visible(a,b,ignore)
	local params=RaycastParams.new()
	params.FilterDescendantsInstances=ignore
	params.RespectCanCollide=true
	return not workspace:Raycast(a,b-a,params)
end
local function label(part,title)
	local b=Instance.new("BillboardGui")
	b.Size=UDim2.fromOffset(145,22)
	b.StudsOffset=V(0,3.4,0)
	b.MaxDistance=42
	b.Parent=part
	local t=Instance.new("TextLabel")
	t.Size=UDim2.fromScale(1,1)
	t.Text=title
	t.TextColor3=Color3.fromRGB(236,215,153)
	t.BackgroundTransparency=0.4
	t.BackgroundColor3=Color3.fromRGB(20,24,25)
	t.Parent=b
end
local rewards={Medic="FirstAidKit",Scientist="Antidote",Miner="WeaponParts",Farmer="CannedMeat",Mercenary="Batteries"}
local function soldier(role,pos,temporary)
	local cfg=profiles[role]
	local group=role=="Mercenary" and "Visionaries" or "Military"
	local m=Avatar.NewBody()
	m.Name=role
	m:SetAttribute("Faction",group)
	local h,r=m.Humanoid,m.HumanoidRootPart
	h.MaxHealth=cfg.hp or 80
	h.Health=h.MaxHealth
	h.WalkSpeed=10
	h.DisplayDistanceType=Enum.HumanoidDisplayDistanceType.None
	local outfit=Instance.new("Model")
	outfit.Name="Worn"
	for _,id in {"Jeans",role=="BlackOps" and "BulletproofVest" or cfg.gun and "TacticalVest" or "FieldShirt",role=="BlackOps" and "CombatHelmet" or "CombatBoots"} do
		local gear=Worn.Wear(id)
		if gear then Worn.Attach(gear,m) gear.Parent=outfit end
	end
	outfit.Parent=m
	if cfg.gun then
		local held=Held.New(cfg.gun)
		if held then Held.Attach(held,m) end
	end
	m:PivotTo(CFrame.new(pos))
	m.Parent=folder
	r:SetNetworkOwner(nil)
	label(r,role=="Mercenary" and "VISIONARIES" or role:upper())
	local d={group=group,home=pos,cfg=cfg,at=0,walk=0,sign=1}
	actors[m]=d
	m.Destroying:Once(function() actors[m]=nil end)
	h.Died:Once(function()
		actors[m]=nil
		task.delay(4,function() m:Destroy() end)
		if not temporary then task.delay(180,soldier,role,pos) end
	end)
	local item=cfg.supply or "FirstAidKit"
	F.Prompt(r,role,"Donate "..item.." / +5 rep",function(p)
		if h.Health<=0 then return end
		if not I.Take(p,item,1) then return I.Notify(p,"Supply required: "..item) end
		F.Rep(p,group,5)
		I.Notify(p,group.." +5",true)
		local record=I.GetRecord(p)
		local reward=rewards[role]
		if reward and record and (p:GetAttribute(group.."Rep") or 0)>=20 then
			record.factionAid=record.factionAid or {}
			if os.time()>=(record.factionAid[role] or 0) and I.Give(p,{id=reward,amount=1}) then
				record.factionAid[role]=os.time()+1800
			end
		end
	end)
	return m
end
function A.Hit(p,m,amount)
	local d=actors[m]
	if not d or not m.Parent or m.Humanoid.Health<=0 then return false end
	if d.group then F.Rep(p,d.group,-15) end
	local health=m.Humanoid
	health:TakeDamage(amount)
	if d.worm and health.Health<=0 then I.AddMoney(p,"Virions",200,"Sandworm") end
	return true
end
local function think(m,d,now)
	local r,h=m.HumanoidRootPart,m.Humanoid
	local best,target=85,nil
	for _,p in Players:GetPlayers() do
		local c=p.Character
		local root=c and c:FindFirstChild("HumanoidRootPart")
		local human=c and c:FindFirstChildOfClass("Humanoid")
		local rep=p:GetAttribute(d.group.."Rep") or 0
		local hostile=rep<0 or (d.group=="Military" and (p:GetAttribute("Clearance") or 0)<3 and rep<20)
		if root and human and human.Health>0 and hostile and not World.IsSafePosition(root.Position)
			and (root.Position-d.home).Magnitude<110 then
			local distance=(root.Position-r.Position).Magnitude
			if distance<best and visible(r.Position+Vector3.yAxis,root.Position,{m,c}) then best,target=distance,root end
		end
	end
	if target and d.cfg.gun then
		if now>=d.at then
			d.at=now+(m.Name=="BlackOps" and 1.1 or 1.9)
			Harm.Hurt(target.Parent,d.cfg.damage,d.group)
			r.CFrame=CFrame.lookAt(r.Position,V(target.Position.X,r.Position.Y,target.Position.Z))
			local origin=r.Position+Vector3.yAxis
			local trace=F.Part(folder,"Tracer",(origin+target.Position)/2,V(0.05,0.05,best),Color3.fromRGB(245,188,106))
			trace.CanCollide=false
			trace.CanQuery=false
			trace.Material=Enum.Material.Neon
			trace.CFrame=CFrame.lookAt(trace.Position,target.Position)
			game.Debris:AddItem(trace,0.09)
		end
		if h.Health<h.MaxHealth*0.7 and now>=d.walk then
			d.walk=now+3
			for _,offset in {V(10,0,0),V(-10,0,0),V(0,0,12),V(0,0,-12)} do
				local spot=r.Position+offset
				if (spot-d.home).Magnitude<32 and visible(r.Position,spot,{m}) and not visible(spot,target.Position,{m,target.Parent}) then
					h:MoveTo(spot)
					return
				end
			end
			h:MoveTo(d.home)
		end
	elseif now>=d.walk then
		d.walk=now+5
		d.sign=-d.sign
		h:MoveTo(d.home+V(0,0,d.sign*(d.cfg.gun and 12 or 4)))
		if m.Name=="Medic" then
			for other,info in pairs(actors) do
				if info.group==d.group and (other.HumanoidRootPart.Position-r.Position).Magnitude<32 then
					other.Humanoid.Health=math.min(other.Humanoid.MaxHealth,other.Humanoid.Health+8)
				end
			end
		end
	end
end
local worm,ready=nil,0
local function sand(now)
	if now<ready then return end
	local target
	for _,p in Players:GetPlayers() do
		local c=p.Character
		local r=c and c:FindFirstChild("HumanoidRootPart")
		if r and c:FindFirstChildOfClass("Humanoid") and c.Humanoid.Health>0 and Regions.In("Pyramid",r.Position) then target=r break end
	end
	if not target then if worm then actors[worm]=nil worm:Destroy() worm=nil end return end
	ready=now+9
	local point=target.Position-V(0,2.8,0)
	local warning=F.Part(folder,"Tremor",point,V(0.3,24,24),Color3.fromRGB(209,126,51))
	warning.Shape=Enum.PartType.Cylinder
	warning.Orientation=V(0,0,90)
	warning.Transparency=0.45
	warning.CanCollide=false
	game.Debris:AddItem(warning,2)
	task.delay(2,function()
		if not target.Parent or not Regions.In("Pyramid",target.Position) or ready>os.clock()+10 then return end
		if not worm then
			worm=Instance.new("Model")
			worm.Name="Sandworm"
			local h=Instance.new("Humanoid")
			h.RequiresNeck=false
			h.MaxHealth=950
			h.Health=950
			h.Parent=worm
			for i=0,7 do
				local x=F.Part(worm,i==0 and "HumanoidRootPart" or "Scale",V(i*0.25,i*1.65,0),V(8-i*0.29,2.4,8-i*0.29),i%2==0 and Color3.fromRGB(112,73,44) or Color3.fromRGB(157,106,60))
				x.CanCollide=false
				x.Shape=Enum.PartType.Ball
				if i==0 then worm.PrimaryPart=x end
			end
			local mouth=F.Part(worm,"Maw",V(1.75,12.5,0),V(4.6,0.5,4.6),Color3.fromRGB(54,21,22))
			mouth.Shape=Enum.PartType.Ball
			mouth.CanCollide=false
			for n=1,12 do
				local angle=n*math.pi/6
				local tooth=Instance.new("WedgePart")
				tooth.Size=V(0.55,1.7,0.7)
				tooth.CFrame=CFrame.new(1.75,13,0)*CFrame.Angles(0,angle,0)*CFrame.new(0,0,2.1)*CFrame.Angles(-0.22,0,0)
				tooth.Anchored=true
				tooth.CanCollide=false
				tooth.Color=Color3.fromRGB(218,200,156)
				tooth.Parent=worm
			end
			worm.Parent=folder
			actors[worm]={worm=true}
			h.Died:Once(function()
				local old=worm
				actors[old]=nil
				worm=nil
				ready=os.clock()+600
				old:Destroy()
			end)
			worm.Destroying:Once(function() if worm then actors[worm]=nil end end)
		end
		local creature=worm
		task.spawn(function()
			for step=0,12 do
				if worm~=creature then return end
				creature:PivotTo(CFrame.new(point-Vector3.yAxis*14*(1-step/12)^2))
				task.wait(0.03)
			end
			task.wait(4.5)
			for step=1,12 do
				if worm~=creature then return end
				creature:PivotTo(CFrame.new(point-Vector3.yAxis*14*(step/12)^2))
				task.wait(0.03)
			end
		end)
		for _,p in Players:GetPlayers() do
			if Guard.Near(p,point,12) and Regions.In("Pyramid",p.Character.HumanoidRootPart.Position) then Harm.Hurt(p.Character,30,"Sandworm") end
		end
	end)
end
function A.Start()
	folder=Instance.new("Folder")
	folder.Name="Frontier"
	folder.Parent=workspace
	for _,spec in {
		{"Soldier",-3320,122,-2235},{"Soldier",-3365,122,-2300},
		{"BlackOps",-3520,122,-2275},{"BlackOps",-3625,122,-2265},
		{"Medic",-3670,122,-2370},{"Scientist",-3650,122,-2300},
		{"Farmer",-3680,122,-2170},{"Miner",-3655,122,-2170},
		{"Mercenary",-2950,-1,1480},{"Mercenary",-2980,-1,1500},{"Mercenary",-2939,-1,1480},
	} do soldier(spec[1],V(spec[2],spec[3],spec[4])) end
	task.spawn(function()
		while task.wait(0.55) do
			local now=os.clock()
			for m,d in pairs(actors) do if not d.worm and m.Parent then think(m,d,now) end end
			sand(now)
		end
	end)
end
A.Spawn=soldier
return A
