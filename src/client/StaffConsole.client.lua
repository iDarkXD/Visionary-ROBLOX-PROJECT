local player=game.Players.LocalPlayer
local inputService=game:GetService("UserInputService")
local pointer=require(script.Parent.CameraPointer)
local remote=game.ReplicatedStorage:WaitForChild("StaffConsole")
if not player:GetAttribute("StaffRole") then player:GetAttributeChangedSignal("StaffRole"):Wait() end
local role=player:GetAttribute("StaffRole")
if not role then return end
local gui=Instance.new("ScreenGui")
gui.Name="Operations"
gui.DisplayOrder=45
gui.ResetOnSpawn=false
gui.Parent=player:WaitForChild("PlayerGui")
local gold=Color3.fromRGB(238,193,109)
local dark=Color3.fromRGB(15,22,24)
local pale=Color3.fromRGB(214,228,222)
local slate=Color3.fromRGB(38,50,52)
local function text(parent,class,name,label,size,position)
	local item=Instance.new(class)
	item.Name=name
	item.BackgroundColor3=slate
	item.BorderSizePixel=0
	item.TextColor3=pale
	item.Text=label
	item.Font=Enum.Font.Code
	item.TextSize=15
	item.Size=size
	item.Position=position
	item.Parent=parent
	return item
end
local toggle=text(gui,"TextButton","Launch","OPS / F4",UDim2.fromOffset(84,34),UDim2.new(1,-94,0.32,18))
toggle.TextColor3=gold
local panel=Instance.new("Frame")
panel.Name="Console"
panel.AnchorPoint=Vector2.new(.5,.5)
panel.Position=UDim2.fromScale(.5,.5)
panel.Size=UDim2.fromScale(.93,.77)
panel.BackgroundColor3=dark
panel.BorderSizePixel=0
panel.Visible=false
panel.Parent=gui
local limit=Instance.new("UISizeConstraint")
limit.MaxSize=Vector2.new(710,480)
limit.Parent=panel
local edge=Instance.new("UIStroke")
edge.Color=Color3.fromRGB(77,89,86)
edge.Parent=panel
local title=text(panel,"TextLabel","Title","  VISIONARY    /    "..role:upper(),UDim2.new(1,-45,0,38),UDim2.new())
title.TextXAlignment=Enum.TextXAlignment.Left
title.TextColor3=gold
local close=text(panel,"TextButton","Close","X",UDim2.fromOffset(44,38),UDim2.new(1,-44,0,0))
local output=Instance.new("ScrollingFrame")
output.Name="Transcript"
output.BackgroundTransparency=1
output.BorderSizePixel=0
output.ScrollBarThickness=4
output.ScrollBarImageColor3=gold
output.Size=UDim2.new(1,-24,1,-187)
output.Position=UDim2.fromOffset(12,83)
output.CanvasSize=UDim2.new()
output.Parent=panel
local log=text(output,"TextLabel","Log","",UDim2.new(1,-10,0,0),UDim2.new())
log.TextWrapped=true
log.BackgroundTransparency=1
log.TextXAlignment=Enum.TextXAlignment.Left
log.TextYAlignment=Enum.TextYAlignment.Top
local function measure()
	local width=math.max(10,output.AbsoluteSize.X-18)
	local h=game:GetService("TextService"):GetTextSize(log.Text,log.TextSize,log.Font,Vector2.new(width,100000)).Y+8
	log.Size=UDim2.new(1,-10,0,h)
	output.CanvasSize=UDim2.fromOffset(0,h+12)
	output.CanvasPosition=Vector2.new(0,math.max(0,h+12-output.AbsoluteSize.Y))
end
output:GetPropertyChangedSignal("AbsoluteSize"):Connect(measure)
local entries={}
local function append(line)
	table.insert(entries,line)
	if #entries>20 then table.remove(entries,1) end
	log.Text=table.concat(entries,"\n\n")
	measure()
end
local input=text(panel,"TextBox","Command","",UDim2.new(1,-108,0,40),UDim2.new(0,12,1,-51))
input.ClearTextOnFocus=false
input.PlaceholderText="  Type a command"
input.TextXAlignment=Enum.TextXAlignment.Left
local pad=Instance.new("UIPadding")
pad.PaddingLeft=UDim.new(0,9)
pad.Parent=input
local submit=text(panel,"TextButton","Submit","RUN  >",UDim2.fromOffset(78,40),UDim2.new(1,-90,1,-51))
submit.BackgroundColor3=gold
submit.TextColor3=dark
local history,index={},1
local catalog=require(game.ReplicatedStorage.Shared.ItemCatalog)
local buttons={}
local usages={}
local function complete(value)
	input:CaptureFocus()
	input.Text=value
	input.CursorPosition=#value+1
end
for i=1,3 do
	local b=text(panel,"TextButton","Option"..i,"",UDim2.new(1/3,-10,0,32),UDim2.new((i-1)/3,5,1,-91))
	b.TextSize=13
	b.TextColor3=gold
	b.TextTruncate=Enum.TextTruncate.AtEnd
	b.Activated:Connect(function() complete(b:GetAttribute("Fill") or "") end)
	buttons[i]=b
end
local args={
	infinite={"stamina"},ammo={"infinite"},weight={"infinite"},reload={"instant"},repair={"all"},clear={"mobs "},horde={"Town "},duty={"on"},
	mob=string.split("Zombie Mutant Soldier Runner Spitter Screamer Exploder HalfTurned Mercenary BlackOps Farmer Miner Scientist Medic"," "),
	boss={"Juggernaut","Sandworm"},kit={"blackops","medic","survivor"},cap={"health","stamina"},
	resist={"heat","cold","damage","radiation"},tp=string.split("Town DeadCity Bunker Airfield Pyramid PowerPlant Camp ToxicLake RadioTower"," "),
	weather={"Storm","Blizzard","Thunderstorm","Rain","Sandstorm","RadioactiveRain"},
}
local function suggest()
	local line=input.Text:lower()
	local command,part=line:match("^(%S+) (.*)$")
	local list={}
	local function add(label,value) table.insert(list,{label,value}) end
	if not command then
		for id in pairs(usages) do if id:sub(1,#line)==line then add(id,id.." ") end end
	elseif usages[command] then
		if command=="item" or command=="drop" or command=="catalog" then
			local token,tier=part:match("^(%S+) (.*)$")
			for id,item in pairs(catalog.ITEMS) do
				if item.unused or item.accessory and item.accessory.unused then continue end
				local max=catalog.HasTiers(id) and catalog.MostTier(id)
				if token==id:lower() and command~="catalog" then
					for n=1,max or 1 do
						local value=max and ("T"..n) or "max"
						if value:lower():sub(1,#tier)==tier then add(value,command.." "..id.." "..value) end
					end
					if max then add("MAX",command.." "..id.." max") end
				elseif not token and (id:lower():find(part,1,true) or item.name:lower():find(part,1,true)) then
					add(id.." / "..(max and ("T1-"..max) or item.rarity),command.." "..id..(command=="catalog" and "" or " "))
				end
			end
		else
			local options=args[command] or {}
			if usages[command]:find("<player",1,true) then
				options={}
				for _,other in game.Players:GetPlayers() do table.insert(options,other.Name) end
			elseif #options==0 and usages[command]:find("on|off",1,true) then options={"on","off"} end
			for _,value in options do
				if value:lower():sub(1,#part)==part then add(value,command.." "..value) end
			end
		end
	end
	table.sort(list,function(a,b) return a[1]<b[1] end)
	for i,b in buttons do
		local option=list[i]
		b.Visible=option~=nil
		b.Text=option and option[1] or ""
		b:SetAttribute("Fill",option and option[2])
	end
	title.Text="  OPS / "..role:upper().."    "..(usages[command or line] or (player:GetAttribute("OpsDuty") and "ON DUTY  /  XP PAUSED" or "COMMAND CENTER"))
end
title.TextTruncate=Enum.TextTruncate.AtEnd
input:GetPropertyChangedSignal("Text"):Connect(suggest)
player:GetAttributeChangedSignal("OpsDuty"):Connect(suggest)
inputService.InputBegan:Connect(function(key)
	if not input:IsFocused() then return end
	local k=key.KeyCode
	if k==Enum.KeyCode.Up or k==Enum.KeyCode.Down then
		index=math.clamp(index+(k==Enum.KeyCode.Up and -1 or 1),1,#history+1)
		task.defer(complete,history[index] or "")
	elseif k==Enum.KeyCode.Tab and buttons[1].Visible then task.defer(complete,buttons[1]:GetAttribute("Fill")) end
end)
local function run(line,ticket)
	if not line:match("%S") or #line>128 then return end
	line=line:match("^%s*(.-)%s*$")
	if history[#history]~=line then table.insert(history,line) end
	if #history>40 then table.remove(history,1) end
	index=#history+1
	input.Text=""
	append("> "..line)
	remote:FireServer(line,ticket)
end
local menu
local function hide()
	menu.dismiss()
	panel.Visible=false
	menu.root.Visible=false
	input:ReleaseFocus()
	pointer.SetUnlocked("Operations",false)
end
local function terminal()
	menu.dismiss()
	menu.root.Visible=false
	panel.Visible=true
	if inputService.KeyboardEnabled then input:CaptureFocus() end
end
local function openMenu()
	panel.Visible=false
	input:ReleaseFocus()
	pointer.SetUnlocked("Operations",true)
	menu.open()
	if not next(usages) then run("help") end
end
menu=require(script.Parent.OpsMenu)(gui,run,hide,terminal,function(ticket) remote:FireServer("cancel",ticket) end)
local function change()
	if panel.Visible or menu.root.Visible then hide() else openMenu() end
end
local back=text(panel,"TextButton","Menu","MENU",UDim2.fromOffset(66,32),UDim2.new(1,-116,0,3))
back.TextColor3=gold
back.Activated:Connect(openMenu)
title.Size=UDim2.new(1,-120,0,38)
local shortcuts={"help","status","where","catalog"}
for i,name in ipairs(shortcuts) do
	local b=text(panel,"TextButton",name,name:upper(),UDim2.new(.25,-9,0,29),UDim2.new((i-1)*.25,6,0,45))
	b.TextSize=13
	b.Activated:Connect(function()
		if name=="catalog" then
			if role=="Tester" then complete("bug ")
			elseif role=="Moderator" then run("issues")
			else complete("catalog ") end
		else run(name) end
	end)
end
remote.OnClientEvent:Connect(function(message,isHelp,ticket,confirm)
	if isHelp then
		usages={}
		for line in message:gmatch("[^\n]+") do usages[line:match("^%S+")]=line end
		suggest()
		if not ticket then menu.load(usages) end
	end
	if ticket then menu.receive(message,ticket,confirm) end
	append(message)
end)
local function refresh()
	role=player:GetAttribute("StaffRole") or "Player"
	panel.catalog.Text=role=="Tester" and "BUG" or role=="Moderator" and "ISSUES" or "CATALOG"
	gui.Enabled=role~="Player"
	if panel.Visible or menu.root.Visible then hide() end
	menu.reset()
	entries={}
	history={}
	usages={}
	log.Text=""
	index=1
	input.Text=""
	suggest()
end
player:GetAttributeChangedSignal("StaffRole"):Connect(refresh)
refresh()
require(script.Parent.OpsView)(gui)
toggle.Activated:Connect(change)
close.Activated:Connect(change)
submit.Activated:Connect(function() run(input.Text) end)
input.FocusLost:Connect(function(enter) if enter then run(input.Text) end end)
inputService.InputBegan:Connect(function(key,used)
	if gui.Enabled and key.KeyCode==Enum.KeyCode.F4 and (not used or input:IsFocused() or menu.root.Visible) then change() end
end)
