-- North-up HUD. The survey is created in Studio by tools/map/MinimapSurvey.
-- The four plaza images remain available while the terrain loads.
-- The marks of Pings (and airdrops) are on it too, at its edge when they are farther.
local Input=game:GetService("UserInputService")
local Inputs=require(script.Parent:WaitForChild("Inputs"))
local HudOptions=require(script.Parent:WaitForChild("HudOptions"))
local Pings=require(script.Parent:WaitForChild("Pings"))
local Raster=require(script.Parent:WaitForChild("MinimapRaster"))
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create, label = UiKit.create, UiKit.label

local Minimap = {}

Minimap.SHARE = 0.32
Minimap.MARGIN = 10

local MAP_IMAGES = { "rbxassetid://73582601141889", "rbxassetid://134171929531828", "rbxassetid://101369056354079", "rbxassetid://139954122809706" }
local MAP_SIZE = Vector2.new(12000, 9008) -- Studs that the picture covers (Plan.HIGH - Plan.LOW, in MapPlan).
local ARROW_COLOR = Color3.fromRGB(255, 206, 84)
local NORTH_COLOR = Color3.fromRGB(255, 96, 86)

local player = Players.LocalPlayer
local lands -- The StringValue, once it is there.

local function origin()
	if not lands or not lands.Parent then
		local map = workspace:FindFirstChild("Map")
		lands = map and map:FindFirstChild("Lands")
	end
	return lands and lands:GetAttribute("Origin")
end

function Minimap.Heading()
	local camera, corner = workspace.CurrentCamera, origin()
	if not camera or not corner then
		return nil
	end
	local look = corner:VectorToObjectSpace(camera.CFrame.LookVector)
	if look.X * look.X + look.Z * look.Z < 1e-6 then
		return nil
	end
	return math.deg(math.atan2(look.X, -look.Z)) % 360
end


-- Positions are relative to Lands.Origin, in the same axes as the compass.
local sites={
	{"TOWN",6032,4544,290},{"AIRFIELD",1537,1509,530},{"POWER PLANT",3721,1573,230},
	{"TOXIC LAKE",3796,2260,255},{"CAMP",7174,1571,200},{"RADIO",8838,1232,90},
	{"BUNKER",10807,1091,155},{"DEAD CITY",3017,4388,560},{"QUARRY",1408,7523,260},
	{"RUINS",3913,6997,190},{"PYRAMID",6149,7378,230},{"COLISEUM",9434,4481,260},
	{"JUNKYARD",8376,7076,250},{"CAVE",11120,7134,80},{"OUTPOST",10289,8017,98},
	{"REFUGE",5789,4458,32,true},{"CLINIC",6175,4739,24,true},{"HALL",6032,4304,39,true},
	{"STORE",6264,4443,26,true},{"MISSIONS",6257,4668,32,true},{"EAST AVE",6408,4544,85,true},
}
local spans={480,960,1920}
local zoomNames={"4×","2×","1×"}
local center=Vector2.new(.5,.5)
local ink=Color3.fromHex("131A19")
local function textBox(parent,name,value,pos,w,h,font)
	local t=label(parent,value,12,font or Enum.Font.RobotoCondensed)
	t.Name=name
	t.AnchorPoint=center
	t.Position=pos
	t.Size=UDim2.fromOffset(w,h)
	t.TextXAlignment=Enum.TextXAlignment.Center
	t.TextStrokeTransparency=.35
	t.TextStrokeColor3=ink
	return t
end

function Minimap.Start(isVisible)
	local gui=create("ScreenGui",player:WaitForChild("PlayerGui"),{
		Name="VisionaryMinimap",ResetOnSpawn=false,Enabled=false,ZIndexBehavior=Enum.ZIndexBehavior.Sibling,
	})
	local frame=create("Frame",gui,{
		Name="Minimap",AnchorPoint=Vector2.new(1,0),
		Position=UDim2.new(1,-Minimap.MARGIN,0,Minimap.MARGIN),
		Size=UDim2.fromScale(Minimap.SHARE,Minimap.SHARE),
		SizeConstraint=Enum.SizeConstraint.RelativeYY,BackgroundColor3=ink,BorderSizePixel=0,
	})
	UiKit.outline(frame,UiKit.TEXT,.52)
	-- Keep clear of TouchControls' View and Inventory buttons and the compass.
	local function layout()
		local touch=Inputs.IsTouch()
		gui.ScreenInsets=touch and Enum.ScreenInsets.DeviceSafeInsets or Enum.ScreenInsets.CoreUISafeInsets
		local screen=gui.AbsoluteSize
		if touch and screen.X>screen.Y then
			local side=math.clamp(math.round(screen.Y*.33),92,170)
			local besideCompass=screen.X/2-130-side>=118
			frame.Position=UDim2.new(1,-130,0,besideCompass and 6 or 43)
			if not besideCompass then side=math.clamp(screen.Y-254,86,side) end
			frame.Size=UDim2.fromOffset(side,side)
		elseif touch then
			local side=math.clamp(math.round(screen.X*.32),92,160)
			frame.Position=UDim2.new(1,-8,0,126)
			frame.Size=UDim2.fromOffset(side,side)
		else
			frame.Position=UDim2.new(1,-Minimap.MARGIN,0,Minimap.MARGIN)
			frame.Size=UDim2.fromScale(Minimap.SHARE,Minimap.SHARE)
		end
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(layout)
	Input:GetPropertyChangedSignal("PreferredInput"):Connect(layout)
	layout()
	local view=create("Frame",frame,{Name="Viewport",BackgroundColor3=ink,BorderSizePixel=0,
		Position=UDim2.fromOffset(3,3),Size=UDim2.new(1,-6,1,-6),ClipsDescendants=true})
	local map=create("Frame",view,{Name="Board",BackgroundTransparency=1})
	for i,id in MAP_IMAGES do
		create("ImageLabel",map,{Position=UDim2.fromScale((i-1)%2/2,(i-1)//2/2),
			Size=UDim2.new(.5,1,.5,1),BackgroundTransparency=1,Image=id,ImageColor3=Color3.fromHex("D1D8CD")})
	end
	local raster=create("Frame",view,{Name="Terrain",AnchorPoint=center,Visible=false,
		Size=UDim2.fromScale(1,1),BackgroundTransparency=1})
	local markers={}
	for i,site in sites do
		local marker=textBox(view,"Landmark",site[1],UDim2.new(),50,14,Enum.Font.GothamBold)
		marker.TextSize=10
		marker.BackgroundColor3=ink
		marker.BackgroundTransparency=.23
		marker.BorderSizePixel=0
		marker.Size=UDim2.fromOffset(9+#site[1]*6,14)
		UiKit.round(marker,2)
		marker.Visible=false
		markers[i]=marker
	end
	-- The marks of Pings: diamonds of their colour, made as they are needed.
	local pingDots={}
	local function showPings(corner,point,span,size)
		local list=Pings.GetMarks()
		for i,mark in list do
			local dot=pingDots[i]
			if not dot then
				dot=textBox(view,"Ping","◆",UDim2.new(),14,14,Enum.Font.GothamBlack)
				dot.TextSize=14
				dot.ZIndex=3
				pingDots[i]=dot
			end
			local at=corner:PointToObjectSpace(mark.position)
			local x,y=(at.X-point.X)*size/span,(at.Z-point.Z)*size/span
			local edge=size*.5-8
			local far=math.max(math.abs(x),math.abs(y))
			if far>edge then x,y=x*edge/far,y*edge/far end
			dot.Position=UDim2.new(.5,x,.5,y)
			dot.TextColor3=mark.color
			dot.Visible=true
		end
		for i=#list+1,#pingDots do pingDots[i].Visible=false end
	end
	local north=textBox(view,"North","N",UDim2.new(.5,0,0,9),19,18,Enum.Font.GothamBold)
	north.BackgroundColor3=ink
	north.BackgroundTransparency=.12
	north.TextColor3=NORTH_COLOR
	north.BorderSizePixel=0
	local pin=create("Frame",view,{Name="Player",AnchorPoint=center,Position=UDim2.fromScale(.5,.5),
		Size=UDim2.fromOffset(22,22),BackgroundColor3=ink,BackgroundTransparency=.08,BorderSizePixel=0})
	UiKit.round(pin,11)
	UiKit.outline(pin,ARROW_COLOR,.15,1.5)
	local arrow=textBox(pin,"Bearing","▲",UDim2.new(.5,0,.5,-1),19,19,Enum.Font.GothamBlack)
	arrow.TextSize=17
	arrow.TextColor3=ARROW_COLOR
	local bar=create("Frame",view,{Name="Readout",AnchorPoint=Vector2.new(0,1),Position=UDim2.fromScale(0,1),
		Size=UDim2.new(1,0,0,19),BackgroundColor3=ink,BackgroundTransparency=.09,BorderSizePixel=0})
	local zone=textBox(bar,"Zone","",UDim2.new(0,5,.5,0),100,15,Enum.Font.GothamBold)
	zone.TextXAlignment=Enum.TextXAlignment.Left
	zone.AnchorPoint=Vector2.new(0,.5)
	zone.Size=UDim2.new(1,-46,0,14)
	zone.TextScaled=true
	create("UITextSizeConstraint",zone,{MaxTextSize=11,MinTextSize=6})
	local zoom=textBox(bar,"Zoom","",UDim2.new(1,-20,.5,0),38,16,Enum.Font.GothamBold)
	zoom.TextColor3=ARROW_COLOR
	zoom.TextSize=11
	local button=create("TextButton",view,{Name="CycleZoom",Size=UDim2.fromScale(1,1),Text="",
		BackgroundTransparency=1,AutoButtonColor=false,Selectable=false})
	local level=2
	Inputs.AddButton("MapZoom",button)
	Inputs.OnPressed("MapZoom",function()
		if gui.Enabled then level=level==1 and 3 or level-1 end
	end)
	local draw,source,names,grid,step,rows
	local last,previousSpan,previousSize
	local visibleLabels={}
	local function connectAtlas(data)
		source=data
		draw=nil
		last=nil
		grid,step,rows=data.Value,data:GetAttribute("Step"),data:GetAttribute("Rows")
		names=string.split(data:GetAttribute("Names"),",")
		map.Visible=true
		raster.Visible=false
		raster:ClearAllChildren()
		task.spawn(function()
			local ok,renderer=pcall(Raster.load,data,raster)
			if ok and renderer and source==data then draw=renderer last=nil end
		end)
	end
	RunService.RenderStepped:Connect(function()
		local root=player.Character and player.Character:FindFirstChild("HumanoidRootPart")
		local corner=origin()
		gui.Enabled=isVisible() and HudOptions.IsShown("Minimap") and root~=nil and corner~=nil
		if not gui.Enabled then return end
		if source~=lands then connectAtlas(lands) end
		local point=corner:PointToObjectSpace(root.Position)
		local span=spans[level]
		local size=view.AbsoluteSize.X
		if size<1 then return end
		local heading=Minimap.Heading()
		if heading then arrow.Rotation=heading end
		showPings(corner,point,span,size)
		if last and previousSpan==span and previousSize==size
			and math.abs(last.X-point.X)<.35 and math.abs(last.Z-point.Z)<.35 then return end
		last,previousSpan,previousSize=point,span,size
		if draw then
			local ok=pcall(draw,point,span)
			if ok then map.Visible=false else draw=nil raster.Visible=false map.Visible=true end
		end
		if not draw then
			map.Size=UDim2.fromScale(MAP_SIZE.X/span,MAP_SIZE.Y/span)
			map.Position=UDim2.fromScale(.5-point.X/span,.5-point.Z/span)
		end
		local idx=math.floor(point.X/step)*rows+math.floor(point.Z/step)+1
		local biome=names[(grid:byte(idx) or 64)-64] or "WILDS"
		local title=string.upper(biome)
		local best=1
		table.clear(visibleLabels)
		for i,site in sites do
			local dx,dz=site[2]-point.X,site[3]-point.Z
			local d=(dx*dx+dz*dz)/(site[4]*site[4])
			if d<best then title,best=site[1],d end
			local marker=markers[i]
			local x,y=dx*size/span,dz*size/span
			local pad=marker.Size.X.Offset*.5
			local show=(not site[5] or level<3) and (i~=1 or level==3)
				and math.abs(x)+pad<size*.5-2 and math.abs(y)<size*.5-26
				and (math.abs(x)>pad+13 or math.abs(y)>21)
			if show then
				for _,other in visibleLabels do
					if math.abs(other.Position.Y.Offset-y)<16 and math.abs(other.Position.X.Offset-x)<pad+other.Size.X.Offset*.5+3 then
						show=false
						break
					end
				end
			end
			marker.Visible=show
			if show then
				marker.Position=UDim2.new(.5,x,.5,y)
				table.insert(visibleLabels,marker)
			end
		end
		zone.Text=title
		zoom.Text=zoomNames[level]
	end)
end
return Minimap
