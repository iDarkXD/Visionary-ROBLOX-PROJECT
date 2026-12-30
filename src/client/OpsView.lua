-- Staff-only display. Server attributes are the only switches used by gameplay.
local Players=game:GetService("Players")
local Run=game:GetService("RunService")
local Input=game:GetService("UserInputService")
local Collection=game:GetService("CollectionService")
local p=Players.LocalPlayer
local original={}
local function movement(dt)
	local c=p.Character
	local root=c and c:FindFirstChild("HumanoidRootPart")
	local h=c and c:FindFirstChildOfClass("Humanoid")
	if c and c:GetAttribute("OpsNoclip") then
		for _,part in c:GetDescendants() do
			if part:IsA("BasePart") and part.CanCollide then original[part]=true part.CanCollide=false end
		end
	else
		for part in pairs(original) do
			if part.Parent then part.CanCollide=true end
			original[part]=nil
		end
	end
	if root and h and h.Health>0 and c:GetAttribute("OpsFly") then
		local up=0
		if not Input:GetFocusedTextBox() then
			if Input:IsKeyDown(Enum.KeyCode.Space) or h.Jump then up=1 end
			if Input:IsKeyDown(Enum.KeyCode.LeftControl) or Input:IsKeyDown(Enum.KeyCode.Q) then up=-1 end
		end
		root.AssemblyLinearVelocity=(h.MoveDirection+Vector3.yAxis*up)*45+Vector3.yAxis*workspace.Gravity*dt*.5
	end
end
local function spectate()
	local id=p.Character and p.Character:GetAttribute("OpsSpectate")
	if not id then return end
	local target=Players:GetPlayerByUserId(id)
	local r=target and target.Character and target.Character:FindFirstChild("HumanoidRootPart")
	if r then
		local cam=workspace.CurrentCamera
		cam.CFrame=CFrame.lookAt((r.CFrame*CFrame.new(0,4,10)).Position,r.Position+Vector3.yAxis)
		cam.Focus=r.CFrame
	end
end
local function draw(folder)
	local c=p.Character
	folder:ClearAllChildren()
	if not c then return end
	local function box(part,cf,size,color)
		if not part then return end
		local b=Instance.new("BoxHandleAdornment")
		b.Adornee=part
		b.CFrame=cf
		b.Color3=color
		b.Transparency=.74
		b.Size=size
		b.AlwaysOnTop=true
		b.ZIndex=1
		b.Parent=folder
	end
	local function outline(model,color)
		local edge=Instance.new("SelectionBox")
		edge.Adornee=model
		edge.LineThickness=.28
		edge.Color3=color
		edge.SurfaceTransparency=1
		edge.Parent=folder
	end
	local function marker(part,msg)
		local label=Instance.new("BillboardGui")
		label.Adornee=part
		label.AlwaysOnTop=true
		label.Size=UDim2.fromOffset(222,24)
		label.StudsOffset=Vector3.yAxis*4
		local t=Instance.new("TextLabel")
		t.Size=UDim2.fromScale(1,1)
		t.BackgroundColor3=Color3.fromRGB(19,25,30)
		t.BackgroundTransparency=.2
		t.Font=Enum.Font.Code
		t.TextColor3=Color3.fromRGB(251,189,105)
		t.Text=msg
		t.Parent=label
		label.Parent=folder
	end
	if c:GetAttribute("Ops_showzones") then
		for _,part in Collection:GetTagged("SafeZone") do
			if part:IsA("BasePart") then outline(part,Color3.fromRGB(67,230,149)) end
		end
		for _,zone in workspace.Map.Places:GetChildren() do
			if zone:IsA("Model") and zone:FindFirstChildWhichIsA("BasePart",true) then
				outline(zone,Color3.fromRGB(86,164,236))
			end
		end
	end
	local spawns=c:GetAttribute("Ops_showspawns")
	local ai=c:GetAttribute("Ops_aidebug")
	local boxes=c:GetAttribute("Ops_hitboxes")
	if spawns then
		for _,part in Collection:GetTagged("OpsSpawnLocation") do marker(part,"PLAYER SPAWN") end
	end
	if not ai and not boxes and not spawns then return end
	local function actor(m)
		local r=m:FindFirstChild("HumanoidRootPart")
		if not r or (r.Position-c:GetPivot().Position).Magnitude>400 then return end
		if boxes then
			for _,part in m:GetDescendants() do
				if part.Name=="Hitbox" and part:IsA("BasePart") then box(part,CFrame.identity,part.Size,Color3.fromRGB(254,105,69)) end
			end
		end
		if ai and not Players:GetPlayerFromCharacter(m) and m:FindFirstChild("Humanoid") then
			marker(r,("%s %d > %s"):format(m.Name,m.Humanoid.Health,m:GetAttribute("OpsTarget") or "idle"))
		end
		local pos=spawns and m:GetAttribute("OpsOrigin")
		if pos then box(r,r.CFrame:ToObjectSpace(CFrame.new(pos)),Vector3.new(3,2,3),Color3.fromRGB(255,202,70)) end
	end
	for _,id in {"Zombies","Frontier"} do
		local f=workspace:FindFirstChild(id)
		if f then for _,m in f:GetChildren() do actor(m) end end
	end
	if boxes then for _,other in Players:GetPlayers() do if other.Character then actor(other.Character) end end end
end
return function(gui)
	local folder=Instance.new("Folder")
	folder.Name="Diagnostics"
	folder.Parent=gui
	Run.PreSimulation:Connect(movement)
	Run:BindToRenderStep("OpsSpectate",Enum.RenderPriority.Last.Value,spectate)
	task.spawn(function()
		while gui.Parent do
			task.wait(1)
			draw(folder)
		end
	end)
end
