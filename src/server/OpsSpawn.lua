-- StaffConsole checks role and rate before dispatching. Never grant test loot to saved profiles.
local S = script.Parent
local Catalog = require(game.ReplicatedStorage.Shared.ItemCatalog)
local World = require(S.TestWorld)
local Ops = {}
local ids, names = {}, {}
for id, item in pairs(Catalog.ITEMS) do
	if not item.unused and not (item.accessory and item.accessory.unused) then
		ids[id:lower()] = id
		table.insert(names, id)
	end
end
table.sort(names)

local infected = {"Zombie","Runner","Spitter","Exploder","Screamer","HalfTurned","Mutant"}
local human = {"Soldier","BlackOps","Mercenary","Medic","Scientist","Farmer","Miner"}
local mobs = {}
for _, list in {infected,human} do
	for _, id in list do mobs[id:lower()] = id end
end
local function number(arg, limit)
	if not arg then return 1 end
	local n = arg:match("^%d+$") and tonumber(arg)
	if n and n >= 1 and n <= limit then return n end
end

function Ops.Entry(arg, tier, qty)
	local id = ids[(arg or ""):lower()]
	if not id then return nil, "Unknown item. Try catalog <filter>." end
	local item = Catalog.ITEMS[id]
	local amount = number(qty, item.stack or 1)
	if not amount then return nil, "Quantity must be 1-"..(item.stack or 1) end
	local entry = {id=id}
	if item.stack then entry.amount = amount end
	local has = Catalog.HasTiers(id)
	local top = has and Catalog.MostTier(id) or 1
	local token = (tier or "1"):lower()
	local level = token == "max" and top or number(token:gsub("^t",""), top)
	if not level then return nil, has and ("Tier must be 1-"..top) or "Fixed rarity. Use max." end
	if has then entry.tier = level end
	return entry, ("%dx %s %s"):format(amount,id,has and ("T"..level) or item.rarity)
end

local function catalog(filter,page)
	filter = (filter or "all"):lower()
	local matches = {}
	for _, id in names do
		local item = Catalog.ITEMS[id]
		local key = (id.." "..item.name.." "..item.category.." "..item.rarity):lower()
		if filter=="all" or key:find(filter,1,true) then table.insert(matches,id) end
	end
	if #matches==0 then return "No matching items." end
	local pages = math.ceil(#matches/10)
	local n = number(page,pages)
	if not n then return "Page must be 1-"..pages end
	local lines = {("Catalog %d/%d   item|drop <id> [tier|max] [qty]"):format(n,pages)}
	for i=(n-1)*10+1, math.min(n*10,#matches) do
		local id = matches[i]
		local item = Catalog.ITEMS[id]
		local tier = Catalog.HasTiers(id) and (" T1-"..Catalog.MostTier(id)) or ""
		table.insert(lines,id.."  "..item.rarity..tier..(item.stack and (" x"..item.stack) or ""))
	end
	return table.concat(lines,"\n")
end

-- Search an arc facing the character, without passing through walls.
local function site(root, distance, height, width, occupied)
	local origin = root.Position
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = {root.Parent}
	params.RespectCanCollide = true
	local overlap = OverlapParams.new()
	overlap.RespectCanCollide = true
	overlap.MaxParts = 1
	local forward = root.CFrame.LookVector * Vector3.new(1,0,1)
	if forward.Magnitude < 0.1 then return end
	for _,angle in {0,25,-25,50,-50,75,-75,100,-100} do
		local offset = CFrame.Angles(0,math.rad(angle),0):VectorToWorldSpace(forward.Unit)*distance
		if workspace:Raycast(origin,offset,params) then continue end
		local hit = workspace:Raycast(origin+offset+Vector3.yAxis*2,-Vector3.yAxis*12,params)
		if not hit or hit.Normal.Y<0.8 or hit.Material==Enum.Material.Water then continue end
		local pos = hit.Position
		local taken = false
		for _,previous in occupied or {} do
			if (previous-pos).Magnitude < width+1 then taken=true break end
		end
		if taken then continue end
		if height>2 and World.IsSafePosition(pos+Vector3.yAxis*3) then continue end
		local box = CFrame.new(pos+Vector3.yAxis*(height/2+0.35))
		if #workspace:GetPartBoundsInBox(box,Vector3.new(width,height,width),overlap)==0 then return pos end
	end
end

local active = {}
local function spawnGroup(root,id,count,boss)
	local occupied = {}
	local made, reason = 0, "No clear ground nearby."
	for i=1,count do
		local total = 0
		for model in pairs(active) do
			if model.Parent then total+=1 else active[model]=nil end
		end
		if total>=24 then reason="OPS limit reached." break end
		local point = site(root,boss and 32 or 18,boss and 14 or 8,boss and 8 or 4,occupied)
		if not point then break end
		local model
		if table.find(human,id) then
			model = require(S.Frontier).Spawn(id,point+Vector3.yAxis*3.5,true)
		else
			model,reason = require(S.Zombies).SpawnForOps(point,id,root.Parent)
		end
		if not model then break end
		table.insert(occupied,point)
		active[model]=true
		model:SetAttribute("OpsSpawn",true)
		game:GetService("Debris"):AddItem(model,300)
		made+=1
	end
	return ("%s %d/%d"):format(id,made,count)..(made<count and (" - "..(reason or "Try more open ground.")) or "")
end

function Ops.Run(p,name,w,usage)
	if not game:GetService("RunService"):IsStudio() then return "Studio only." end
	if name=="catalog" then return #w<=3 and catalog(w[2],w[3]) or usage end
	local arg=(w[2] or ""):lower()
	if name=="mob" and (arg=="list" or arg=="") then return table.concat(infected,", ").."\n"..table.concat(human,", ") end
	local c=p.Character
	local root=c and c:FindFirstChild("HumanoidRootPart")
	local h=c and c:FindFirstChildOfClass("Humanoid")
	if not root or not h or h.Health<=0 then return "Enter the game first." end
	if not require(S.PlayerData).IsMemoryOnly() then return "Test spawns require in-memory Studio profiles." end
	if name=="item" or name=="drop" then
		if #w<2 or #w>4 then return usage end
		local entry,label=Ops.Entry(w[2],w[3],w[4])
		if not entry then return label end
		if name=="drop" then
			local point=site(root,6,2,2)
			if not point then return "No clear ground nearby." end
			require(S.Drops).Place({entry},point)
			return "Dropped "..label
		end
		if require(S.PlayerInventory).Give(p,entry) then return "Received "..label end
		return ("No room for %d remaining."):format(entry.amount or 1)
	end
	if name=="airdrop" then return #w==1 and require(S.Airdrops).SpawnForOps(p) or usage end
	if World.IsSafePosition(root.Position) then return "Leave the safe zone first." end
	if name=="boss" and #w==2 then
		if arg=="sandworm" then return require(S.Frontier).SandwormForOps(root) end
		if arg=="juggernaut" then return spawnGroup(root,"Juggernaut",1,true) end
	elseif name=="mob" and #w<=3 then
		local count=number(w[3],6)
		if mobs[arg] and count then return spawnGroup(root,mobs[arg],count,false) end
	end
	return usage
end
return Ops
