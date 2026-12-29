local Players=game:GetService("Players")
local user=Players.LocalPlayer
local remote=game.ReplicatedStorage:WaitForChild("Community")
local pointer=require(script.Parent.CameraPointer)
local gui=Instance.new("ScreenGui")
gui.Name="FieldComms"
gui.ResetOnSpawn=false
gui.DisplayOrder=15
gui.Parent=user:WaitForChild("PlayerGui")
local function widget(parent,class,text,w,h)
	local o=Instance.new(class)
	o.Size=UDim2.new(0,w,0,h)
	o.BackgroundColor3=Color3.fromRGB(35,43,44)
	o.BorderSizePixel=0
	o.TextColor3=Color3.fromRGB(228,222,190)
	o.Font=Enum.Font.GothamMedium
	o.TextSize=13
	o.TextWrapped=true
	o.Text=text
	o.Parent=parent
	return o
end
local open=widget(gui,"TextButton","COMMS",84,34)
local function placeButtons()
	local screens=user.PlayerGui
	local ops=screens:FindFirstChild("Operations")
	local launch=ops and ops:FindFirstChild("Launch")
	local mini=screens:FindFirstChild("VisionaryMinimap")
	local map=mini and mini.Enabled and mini:FindFirstChild("Minimap")
	local y,right=12,10
	if map then
		y=map.AbsolutePosition.Y+map.AbsoluteSize.Y+8
		right=math.max(10,gui.AbsoluteSize.X-map.AbsolutePosition.X-map.AbsoluteSize.X)
	end
	if launch then launch.Position=UDim2.new(1,-right-84,0,y) end
	open.Position=UDim2.new(1,-right-(launch and 172 or 84),0,y)
end
placeButtons()
local body=Instance.new("ScrollingFrame")
body.AnchorPoint=Vector2.new(0.5,0.5)
body.Position=UDim2.fromScale(0.5,0.5)
local function resize()
	local size=gui.AbsoluteSize
	body.Size=UDim2.fromOffset(math.min(352,size.X*0.89),math.min(560,size.Y*0.77))
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
resize()
body.BackgroundColor3=Color3.fromRGB(16,23,24)
body.ScrollBarThickness=4
body.CanvasSize=UDim2.new()
body.AutomaticCanvasSize=Enum.AutomaticSize.None
body.Visible=false
body.Parent=gui
local layout=Instance.new("UIListLayout")
layout.Padding=UDim.new(0,4)
layout.HorizontalAlignment=Enum.HorizontalAlignment.Center
layout.SortOrder=Enum.SortOrder.LayoutOrder
layout.Parent=body
layout:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(function()
	body.CanvasSize=UDim2.fromOffset(0,layout.AbsoluteContentSize.Y+12)
end)
local function row(kind,text,h)
	local o=widget(body,kind,text,320,h or 36)
	o.Size=UDim2.new(1,-16,0,h or 36)
	return o
end
local function toggle()
	body.Visible=not body.Visible
	pointer.SetUnlocked("FieldComms",body.Visible)
end
open.Activated:Connect(toggle)
row("TextButton","FIELD NETWORK     /     CLOSE").Activated:Connect(toggle)
local stats=row("TextLabel","",76)
local target=row("TextBox","")
target.ClearTextOnFocus=false
target.PlaceholderText="Username or user ID"
local function selected()
	for _,p in Players:GetPlayers() do if p.Name:lower()==target.Text:lower() then return p.UserId end end
	return tonumber(target.Text)
end
local reason="Abuse"
local function button(title,action)
	row("TextButton",title).Activated:Connect(function()
		local id=selected()
		if not id and (action:find("Invite") or action:find("Kick") or action=="LegionPromote" or action=="LegionDemote" or action=="History") then
			target.Text=""
			target.PlaceholderText="Enter an exact username or numeric ID"
			target:CaptureFocus()
			return
		end
		remote:FireServer(action,id,reason)
	end)
end
local squad=row("TextLabel","",62)
for _,v in {{"Invite to squad","SquadInvite"},{"Accept squad invite","SquadJoin"},{"Toggle friendly fire","SquadFire"},{"Remove from squad","SquadKick"},{"Leave squad","SquadLeave"}} do button(v[1],v[2]) end
local legion=row("TextLabel","",70)
legion.AutomaticSize=Enum.AutomaticSize.Y
for _,v in {{"Found legion","LegionCreate"},{"Invite to legion","LegionInvite"},{"Accept legion invite","LegionJoin"},{"Promote","LegionPromote"},{"Demote","LegionDemote"},{"Remove from legion","LegionKick"},{"Leave legion","LegionLeave"},{"Refresh roster","LegionSync"}} do button(v[1],v[2]) end
button("Legion activity / UTC","LegionHistory")
local activity=row("TextLabel","",40)
activity.AutomaticSize=Enum.AutomaticSize.Y
activity.Visible=false
local history
remote.OnClientEvent:Connect(function(action,log)
	if action=="LegionLog" then activity.Text=log activity.Visible=log~="" end
	if action=="ModLog" and history then history.Text=log end
end)
local function admin()
	if not user:GetAttribute("Admin") or history then return end
	row("TextLabel","MODERATION  /  confirm target by username or ID")
	local choose=row("TextButton","Reason: Abuse")
	choose.Activated:Connect(function()
		reason=({Abuse="Cheating",Cheating="Spam",Spam="Abuse"})[reason]
		choose.Text="Reason: "..reason
	end)
	button("View history","History")
	for _,action in {"Warn","Kick","Suspend","Revoke"} do
		local text=action=="Suspend" and "Suspend 24 h" or action
		local b=row("TextButton",text)
		local pending
		b.Activated:Connect(function()
			local id=selected()
			if not id then return end
			if pending and pending.id==id and pending.reason==reason then
				remote:FireServer(action,id,reason)
				pending=nil
				b.Text=text
			else
				local token={id=id,reason=reason}
				pending=token
				b.Text="Confirm "..text.." / "..id.." / "..reason
				task.delay(5,function() if pending==token then pending=nil b.Text=text end end)
			end
		end)
	end
	history=row("TextLabel","Select a target and view history",40)
	history.AutomaticSize=Enum.AutomaticSize.Y
end
local function attr(key) return user:GetAttribute(key) end
local markers={}
while task.wait(0.6) do
	placeButtons()
	admin()
	open.Visible=user.Character~=nil or body.Visible
	open.Text=(attr("SquadOffer") or attr("LegionOffer")) and "COMMS +" or "COMMS"
	local team={}
	for _,p in Players:GetPlayers() do
		local same=attr("Squad") and attr("Squad")==p:GetAttribute("Squad")
		local ally=attr("Legion") and attr("Legion")==p:GetAttribute("Legion")
		if same then table.insert(team,p.Name) end
		local head=p.Character and p.Character:FindFirstChild("Head")
		local b=markers[p]
		if b and (not head or b.Adornee~=head or not (same or ally)) then b:Destroy() markers[p]=nil b=nil end
		if p~=user and head and (same or ally) then
			if not b then
				b=Instance.new("BillboardGui")
				b.Adornee=head
				b.Size=UDim2.fromOffset(160,22)
				b.StudsOffset=Vector3.yAxis*1.8
				b.MaxDistance=125
				b.Parent=gui
				widget(b,"TextLabel",p.Name,160,22).BackgroundTransparency=0.4
				markers[p]=b
			end
			b.TextLabel.TextColor3=same and Color3.fromRGB(95,222,187) or Color3.fromRGB(247,190,92)
		end
	end
	for p,b in pairs(markers) do if p.Parent~=Players then b:Destroy() markers[p]=nil end end
	if not body.Visible then continue end
	stats.Text=("SQUAD REP %+d   /   LEGION REP %+d\nClearance L%s   /   Reactor %.2f\n%s"):format(attr("SquadRep") or 0,attr("LegionRep") or 0,attr("Clearance") or 0,attr("ReactorDose") or 0,workspace:GetAttribute("FieldEvent") or "No field alerts")
	squad.Text="SQUAD   /   FF "..(attr("FriendlyFire") and "ON" or "OFF").."   /   Invite: "..(attr("SquadOffer") or "-").."\n"..table.concat(team,", ")
	legion.Text="LEGION "..tostring(attr("Legion") or "-").."   /   Invite: "..(attr("LegionOffer") or "-").."\n"..(attr("LegionGoals") or "").."\n"..(attr("Roster") or "")
end
