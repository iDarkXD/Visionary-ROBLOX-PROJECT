local I=require(script.Parent.PlayerInventory)
local Guard=require(script.Parent.Guard)
local ItemUse=require(script.Parent.ItemUse)
local F={}
local V=Vector3.new
local circuits={}
local folder
local function notify(p,msg) I.Notify(p,msg,true) end
local function part(parent,name,pos,size,color)
	local x=Instance.new("Part")
	x.Name=name
	x.Size=size
	x.Position=pos
	x.Anchored=true
	x.Material=Enum.Material.Metal
	x.Color=color or Color3.fromRGB(67,76,70)
	x.Parent=parent
	return x
end
F.Part=part
function F.Prompt(x,title,action,callback)
	local prompt=Instance.new("ProximityPrompt")
	prompt.Style=Enum.ProximityPromptStyle.Custom
	prompt.ObjectText=title
	prompt.ActionText=action
	prompt.MaxActivationDistance=9
	prompt.HoldDuration=0.65
	prompt.Parent=x
	prompt.Triggered:Connect(function(p)
		if not prompt.Enabled or not x:IsDescendantOf(workspace) or not Guard.Near(p,x.Position,10)
			or not Guard.Allow(p,"interact",2,2) then return end
		local eye=p.Character.HumanoidRootPart.Position+Vector3.yAxis
		local params=RaycastParams.new()
		params.FilterDescendantsInstances={p.Character}
		params.RespectCanCollide=true
		local hit=workspace:Raycast(eye,x.Position-eye,params)
		if not hit or hit.Instance==x or hit.Instance:IsDescendantOf(x.Parent) and x.Parent:IsA("Model") then
			callback(p)
		end
	end)
	return prompt
end
local function publish(p,r)
	for _,key in {"VisionariesRep","MilitaryRep","Clearance"} do p:SetAttribute(key,r[key] or 0) end
end
function F.Rep(p,group,delta)
	local r=I.GetRecord(p)
	if not r then return end
	local key=group.."Rep"
	r[key]=math.clamp((r[key] or 0)+delta,-100,100)
	publish(p,r)
end
function F.Powered(id)
	local c=circuits[id]
	return c and c.expires>os.clock()
end
function F.Authorized(clearance,level,powered)
	return type(clearance)=="number" and clearance>=level and powered==true
end
function F.Can(p,id,level)
	local r=I.GetRecord(p)
	if not r or (r.Clearance or 0)<level then notify(p,"Requires L"..level.." access card") return false end
	if not F.Authorized(r.Clearance,level,F.Powered(id)) then notify(p,"Generator offline. Bring a gas can.") return false end
	return true
end
function F.Fuel(p,id)
	local c=circuits[id]
	if not c or F.Powered(id) then return false end
	if not I.Take(p,"GasCan",1) then notify(p,"Requires 1 Gas Can") return false end
	c.expires=os.clock()+900
	notify(p,id.." power online / 15 minutes")
	return true
end
local function generator(id,pos)
	local x=part(folder,id.." Generator",pos,V(4,3,3))
	local led=part(folder,id.." Status",pos+V(0,1.65,0),V(3,0.3,1))
	led.Material=Enum.Material.Neon
	local c={expires=0,light=Instance.new("PointLight")}
	circuits[id]=c
	c.light.Parent=led
	c.light.Range=16
	local prompt=F.Prompt(x,id,"Fuel / 1 Gas Can",function(p)
		F.Fuel(p,id)
	end)
	task.spawn(function()
		while x.Parent do
			local on=F.Powered(id)
			prompt.Enabled=not on
			led.Color=on and Color3.fromRGB(92,222,154) or Color3.fromRGB(202,62,39)
			c.light.Enabled=on
			workspace:SetAttribute(id.."Power",on)
			task.wait(1)
		end
	end)
end
local function terminal(name,pos,action,callback)
	local x=part(folder,name,pos,V(2,4,1),Color3.fromRGB(46,53,53))
	part(folder,"Reader",pos+V(0,1.1,0),V(2.1,0.6,1.1),Color3.fromRGB(204,158,64)).CanCollide=false
	F.Prompt(x,name,action,callback)
	return x
end
local function relief(pos,group)
	terminal(group.." relief",pos,"Donate First Aid Kit / +5 rep",function(p)
		if not I.Take(p,"FirstAidKit",1) then return notify(p,"First Aid Kit required") end
		F.Rep(p,group,5)
		notify(p,group.." reputation +5")
	end)
end
local function card(pos,level,cost)
	terminal("L"..level.." card issuer",pos,"Authorize / "..cost.." Virions",function(p)
		local r=I.GetRecord(p)
		if not r or (r.Clearance or 0)~=level-1 then return notify(p,"Requires previous tier or already issued") end
		if not I.AddMoney(p,"Virions",-cost,"Access L"..level) then return notify(p,"Insufficient Virions") end
		r.Clearance=level
		publish(p,r)
		notify(p,"L"..level.." clearance acquired")
	end)
end
local function move(p,pos)
	Guard.Reset(p)
	p.Character:PivotTo(CFrame.new(pos))
end
function F.Repair(p)
	local entry=ItemUse.GetHeld(p)
	if not entry or (entry.condition or 100)>=100 then
		entry=nil
		for _,gear in ipairs(I.GetEquipment(p) or {}) do
			if gear and (gear.condition or 100)<100 then entry=gear break end
		end
	end
	if not entry then return notify(p,"Hold a damaged weapon or equip damaged gear") end
	if not I.Take(p,"ScrapMetal",1) then return notify(p,"Requires Scrap Metal") end
	entry.condition=100
	notify(p,entry.id.." repaired")
end
function F.Start()
	folder=Instance.new("Folder")
	folder.Name="FieldNetwork"
	folder.Parent=workspace
	local function join(p)
		I.WaitUntilLoaded(p)
		local r=I.GetRecord(p)
		if r then publish(p,r) end
	end
	game.Players.PlayerAdded:Connect(join)
	for _,p in game.Players:GetPlayers() do task.spawn(join,p) end
	local places=workspace.Map.Places
	relief(V(-3170,117.84,-2292),"Military")
	relief(V(-2968,-1.76,1550),"Visionaries")
	local tower=places.RadioTower
	local console=part(tower,"Console",V(-3259,117,-321),V(2,4,2))
	generator("Radio",console.Position+V(-7,-0.5,0))
	card(console.Position+V(0,0,7),1,25)
	game:GetService("CollectionService"):AddTag(tower,"RadioTower")
	local base=V(-3220,24,6900)
	generator("Airfield",base+V(16,1.5,5))
	card(base+V(16,2,-5),2,55)
	-- Sealed service bunker until the permanent Airfield interior arrives.
	part(folder,"Roof",base+V(0,11,0),V(24,2,24))
	part(folder,"Deck",base,V(24,1,24))
	for _,s in {-1,1} do
		part(folder,"Wall",base+V(11*s,5,0),V(2,10,24))
		part(folder,"Wall",base+V(0,5,s*11),V(24,10,2))
	end
	terminal("Airfield bunker L2",base+V(12.6,2,0),"Enter",function(p)
		if F.Can(p,"Airfield",2) then move(p,base+V(6,4,0)) end
	end)
	terminal("Exit",base+V(9,2,0),"Leave",function(p) move(p,base+V(19,4,0)) end)
	card(base+V(-6,2,0),3,100)
	local light=Instance.new("PointLight")
	light.Range=24
	light.Enabled=false
	workspace:GetAttributeChangedSignal("AirfieldPower"):Connect(function() light.Enabled=F.Powered("Airfield") end)
	light.Parent=part(folder,"Ceiling light",base+V(0,9,0),V(4,0.5,2))
	generator("Bunker",V(-3410,119.5,-2290))
	terminal("Military bunker L3",V(-3410,120,-2276),"Enter",function(p)
		if F.Can(p,"Bunker",3) then move(p,V(-3470,122,-2275)) end
	end)
	part(folder,"Airlock",V(-3452,131,-2275),V(2,26,46))
	terminal("Exit",V(-3462,120,-2275),"Leave",function(p) move(p,V(-3403,122,-2275)) end)
	card(V(-3560,120,-2280),4,150)
	card(V(-3660,120,-2244),5,250)
	for _,spec in {{"Missile control",4,-2300},{"HELIOS",5,-2248}} do
		terminal(spec[1],V(-3688,120,spec[3]),"Verify / L"..spec[2],function(p)
			if F.Can(p,"Bunker",spec[2]) then
				p:SetAttribute(spec[2]==4 and "MissileAccess" or "HeliosAccess",workspace:GetServerTimeNow()+60)
				notify(p,spec[1].." access granted / standby")
			end
		end)
	end
	terminal("Field repair",V(-3400,120,-2260),"Repair / 1 Scrap Metal",F.Repair)
	local spawn=workspace:FindFirstChild("SafeSpawn",true) or workspace:FindFirstChildWhichIsA("SpawnLocation",true)
	if spawn then terminal("Field repair",spawn.Position+V(8,2,0),"Repair / 1 Scrap Metal",F.Repair) end
end
return F
