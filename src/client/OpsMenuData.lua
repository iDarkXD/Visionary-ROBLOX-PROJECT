-- Presentation only. The server supplies the allowed set through help and validates every request.
local catalog=require(game.ReplicatedStorage.Shared.ItemCatalog)
local weather=require(game.ReplicatedStorage.Shared.Weather)
local D={groups={},byId={},items={},categories={"All"},points={}}
local seen={}
for id,item in pairs(catalog.ITEMS) do
	if item.unused or item.accessory and item.accessory.unused then continue end
	table.insert(D.items,id)
	if not seen[item.category] then
		seen[item.category]=true
		table.insert(D.categories,item.category)
	end
end
table.sort(D.items)
table.sort(D.categories)
local current
local function group(label)
	current={label=label,entries={}}
	table.insert(D.groups,current)
end
local function add(id,title,desc,...)
	local entry={id=id,title=title,desc=desc,fields={...},group=current.label}
	table.insert(current.entries,entry)
	D.byId[id]=entry
end
local function pick(label,choices,default)
	if type(choices)=="string" then choices=string.split(choices," ") end
	return {label=label,choices=choices,default=default or type(choices)=="table" and choices[1]}
end
local function num(label,min,max,default,step)
	return {label=label,min=min,max=max,default=tostring(default),step=step or 1}
end
local function typed(label,default)
	return {label=label,typed=true,default=default}
end
local switch=pick("State","on off")
local function player(kind)
	return {label="Player",player=kind}
end
local reason=pick("Reason","Abuse Cheating Spam")
local places=string.split("Town DeadCity Airfield Bunker Pyramid PowerPlant ToxicLake Junkyard Outpost Ruins RadioTower Camp Cave Coliseum Quarry"," ")
local function destinations()
	local list=table.clone(places)
	for _,v in D.points do table.insert(list,v) end
	return list
end
group("Character")
add("vitals","Vitals","Check your active limits or reset them.",pick("Action","View reset"))
add("heal","Heal","Restore health to its current maximum.")
add("restore","Restore needs","Refill health, stamina, hunger and thirst. Normalize temperature.")
add("cap","Raise limit","Keep the current percentage when changing your maximum.",pick("Attribute","health stamina"),num("Maximum",100,1000,250,25))
add("resist","Resistance","Reduce damage or exposure by a percentage.",pick("Protection","damage radiation cold heat"),num("Percent",0,95,50,5))
add("god","Invulnerability","Toggle protection against incoming damage.",switch)
add("infinite","Infinite stamina","Stop spending stamina while moving.",pick("Mode","stamina off"))
add("weight","Carry weight","Ignore weight penalties. Slot limits still apply.",pick("Mode","infinite off"))
add("invisible","Invisibility","Hide your character and avoid NPC targeting.",switch)
add("cure","Cure","Remove mutation abilities, infection, radiation and injuries.")
add("infect","Infection","Set the infection level of your character.",num("Percent",0,100,50,5))
add("mutation","Mutation","Choose a stage. Auto keeps existing choices and fills missing branches with 1.",num("Stage",1,5,1),{label="Previous branches",path=true,default="Auto"})
group("Inventory")
local item={label="Item",item=true,default="AK47"}
local tier={label="Tier",tier=true,default="max"}
local count=num("Quantity",1,1,1)
count.stack=true
add("item","Give item","Add an item to your inventory. Items can be saved.",item,tier,count)
add("drop","Drop item","Place collectible loot on clear ground in front of you.",item,tier,count)
add("catalog","Browse catalog","List IDs, rarities, tiers and stack sizes.",pick("Category",D.categories,"All"),num("Page",1,math.ceil(#D.items/10),1))
add("kit","Equipment kit","Receive a preset loadout up to your available space.",pick("Loadout","blackops medic survivor"))
add("repair","Repair gear","Restore the condition of all damaged items you carry.")
add("durability","Durability","Turn wear on or off for gear and weapons.",pick("Wear","off on"))
add("ammo","Infinite ammo","Stop consuming rounds in a loaded magazine.",pick("Mode","infinite off"))
add("reload","Instant reload","Remove the reload delay. Requires ammunition.",pick("Mode","instant off"))
add("damage","Damage multiplier","Adjust outgoing damage or restore normal damage.",num("Multiplier",0.1,10,2,0.1))
add("clearinventory","Clear inventory","Permanently erase carried items and equipment. Vault excluded.")
group("Spawns")
add("mob","Spawn NPCs","Spawn a group outside safe zones on clear ground.",pick("Type","Zombie Runner Spitter Exploder Screamer HalfTurned Mutant Soldier BlackOps Mercenary Medic Scientist Farmer Miner"),num("Count",1,6,1))
add("boss","Spawn boss","Juggernaut requires Airfield. Sandworm requires Pyramid.",pick("Boss","Juggernaut Sandworm"))
add("airdrop","Call airdrop","Send supplies to a nearby landing site. Descent takes 40 seconds.")
add("clear","Clear mobs","Remove nearby common infected and temporary OPS actors.",num("Radius in studs",1,300,100,10))
add("resetloot","Restock loot","Refill empty permanent containers across this server.")
group("Travel")
add("tp","Teleport","Travel to a location or a personal saved point.",pick("Destination",destinations,"Town"))
add("setpoint","Save location","Save your position for this server.",typed("Point name","base"))
add("return","Go back","Return to your last position before teleporting.")
add("goto","Go to player","Move near another player.",player("other"))
add("bring","Bring player","Move another player to your position.",player("other"))
add("speed","Move speed","Set walking speed in studs per second.",num("Studs per second",1,100,30,5))
add("fly","Flight","Space ascends. Q or left Ctrl descends. Off also ends noclip.",switch)
add("noclip","No collision","Pass through walls. Enabling this also starts flight.",switch)
group("World")
add("time","Set time","Change the clock for the entire server.",num("Hour",0,23,12))
add("freezetime","Freeze time","Pause or resume the day and night cycle.",switch)
add("weather","Weather","Set a regional weather event.",pick("Region","Temperate Alpine Arid"),{label="Weather",weather=true,default="Storm"},num("Seconds",15,300,90,15))
add("bloodmoon","Blood moon","Advance this server to a blood moon at 20:00.")
add("horde","Town siege","Distribute attackers across three waves. Requires defenders.",num("Attackers",3,60,24,3))
add("blackout","Blackout","Disable or restore powered circuits across the server.",switch)
add("event","Field event","Start a local event in Studio.",pick("Incident","Crash Convoy Supplies Patrol"))
group("Players")
add("players","Online players","List players and their user IDs.")
add("inspect","Inspect player","View health, survival and movement information.",player("any"))
add("viewinventory","View inventory","Read carried gear and items.",player("any"))
add("spectate","Spectate","Follow another player or return to your camera.",player("camera"))
add("role","Assign role","Change access for this server only. Owner only.",player("other"),pick("Role","Tester Moderator Admin Developer Player"))
group("Moderation")
add("history","Sanction history","Review previous moderation actions.",player("history"))
add("warn","Issue warning","Notify a player and record a warning.",player("other"),reason)
add("kick","Remove player","Disconnect a player from this server.",player("other"),reason)
add("suspend","Suspend player","Suspend access for 24 hours.",player("other"),reason)
add("revoke","Lift suspension","Revoke a suspension by user ID.",player("id"),reason)
group("Diagnostics")
add("serverstats","Performance","Check memory, physics, uptime and player count.")
add("server","Server state","View NPC population, incidents and bunker power.")
add("hitboxes","Hitboxes","Toggle nearby damage hitboxes.")
add("showzones","Region outlines","Toggle loaded region and safe zone boundaries.")
add("showspawns","Spawn points","Toggle spawn and NPC origin markers.")
add("aidebug","AI targets","Toggle nearby NPC health and target labels.")
add("assets","Asset audit","Check configured content references.")
add("commandlogs","Command log","Review recent commands in this server.",num("Page",1,15,1))
group("Session")
add("status","My status","Check your role, squad and access level.")
add("where","Coordinates","Read your world position.")
add("duty","Start duty","Show your staff badge and pause progression until respawn.")
add("bug","Report a bug","Record this location and issue category.",pick("Category","ai combat map ui legion inventory"))
add("issues","Bug reports","Review reports from this server.")
add("help","All commands","Show the command syntax available to your role.")
D.danger={clearinventory=true,warn=true,kick=true,suspend=true,revoke=true,role=true,resetloot=true,clear=true,blackout=true,bloodmoon=true,horde=true,bring=true}
function D.options(field,values)
	if field.weather then
		local list=table.clone(weather.Regions[values[1]])
		table.insert(list,"Clear")
		return list
	elseif field.tier then
		local list={"max"}
		if catalog.HasTiers(values[1]) then
			for i=1,catalog.MostTier(values[1]) do table.insert(list,"T"..i) end
		end
		return list
	elseif field.player then
		local list={}
		for _,p in game.Players:GetPlayers() do
			if p~=game.Players.LocalPlayer or field.player=="any" or field.player=="history" then table.insert(list,p.Name) end
		end
		table.sort(list)
		if field.player=="camera" then table.insert(list,"off") end
		return list
	end
	return type(field.choices)=="function" and field.choices() or field.choices
end
function D.line(id,v)
	local a=table.clone(v)
	if id=="repair" then return "repair all" end
	if id=="duty" then return "duty on" end
	if id=="horde" then return "horde Town "..a[1] end
	if id=="clear" then return "clear mobs "..a[1] end
	if id=="vitals" and a[1]=="View" then return id end
	if id=="mutation" and a[2]=="Auto" then a[2]=nil end
	if id=="revoke" then
		local p=game.Players:FindFirstChild(a[1])
		if p and p:IsA("Player") then a[1]=tostring(p.UserId) end
	end
	for i=1,#D.byId[id].fields do
		if not a[i] and id=="mutation" and i==2 then break end
		if not a[i] or not a[i]:match("^[%w_%.%-]+$") then return nil end
	end
	return #a==0 and id or id.." "..table.concat(a," ")
end
return D
