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
limit.MaxSize=Vector2.new(630,416)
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
output.Size=UDim2.new(1,-24,1,-144)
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
local function run(line)
	if not line:match("%S") or #line>128 then return end
	input.Text=""
	append("> "..line)
	remote:FireServer(line)
end
local function change()
	panel.Visible=not panel.Visible
	pointer.SetUnlocked("Operations",panel.Visible)
	if panel.Visible then
		if #entries==0 then run("help") end
		if inputService.KeyboardEnabled then input:CaptureFocus() end
	else input:ReleaseFocus() end
end
local shortcuts={"help","status","where",role=="Tester" and "bug" or "issues"}
for i,name in ipairs(shortcuts) do
	local b=text(panel,"TextButton",name,name:upper(),UDim2.new(.25,-9,0,29),UDim2.new((i-1)*.25,6,0,45))
	b.TextSize=13
	b.Activated:Connect(function()
		if name=="bug" then input.Text="bug " input:CaptureFocus() else run(name) end
	end)
end
remote.OnClientEvent:Connect(append)
toggle.Activated:Connect(change)
close.Activated:Connect(change)
submit.Activated:Connect(function() run(input.Text) end)
input.FocusLost:Connect(function(enter) if enter then run(input.Text) end end)
inputService.InputBegan:Connect(function(key,used)
	if key.KeyCode==Enum.KeyCode.F4 and (not used or input:IsFocused()) then change() end
end)
