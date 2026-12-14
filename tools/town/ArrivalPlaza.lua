-- Studio only. require(town.ArrivalPlaza).Install(workspace.Town) updates just the entrance.
local finishes = require(script.Parent.StreetMaterials)
local Arrival = {}
local V, C = Vector3.new, CFrame.new
local function rot(x,y,z)
	return CFrame.Angles(math.rad(x),math.rad(y),math.rad(z))
end

local function workshop(root, name, origin)
	local group = Instance.new("Model")
	group.Name, group.Parent = name, root
	group.WorldPivot = origin
	local function part(label, finish, width, height, depth, frame, solid)
		local p = Instance.new("Part")
		p.Name = label
		p.Anchored = true
		p.CanCollide, p.CanTouch, p.CanQuery = solid == true, false, solid == true
		p.Material, p.Color = unpack(finishes[finish])
		p.Size, p.CFrame = V(width,height,depth), origin * frame
		p.CastShadow = math.max(width,height,depth) > .45
		p.Parent = group
		return p
	end
	local function bar(label, finish, a, b, width)
		return part(label,finish,width,width,(a-b).Magnitude,CFrame.lookAt((a+b)/2,b))
	end
	local function sign(label, finish, width, height, frame, words, color)
		local p = part(label,finish,width,height,.075,frame)
		local surface = Instance.new("SurfaceGui")
		surface.Face = Enum.NormalId.Back
		surface.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		surface.PixelsPerStud, surface.LightInfluence, surface.MaxDistance = 64,.45,105
		surface.Parent = p
		local text = Instance.new("TextLabel")
		text.Size, text.Position = UDim2.fromScale(.94,.9), UDim2.fromScale(.03,.05)
		text.Text, text.TextScaled, text.BackgroundTransparency = words,true,1
		text.FontFace = Font.fromEnum(Enum.Font.Oswald)
		text.TextColor3 = finishes[color][2]
		text.Parent = surface
	end
	local function lamp(frame, range, brightness)
		part("Hood","steel",1.55,.22,.7,frame)
		local lens = part("Diffuser","bone",1.34,.18,.52,frame*C(0,-.17,0))
		lens:SetAttribute("NightColor",Color3.fromHex("FFC27A"))
		lens:AddTag("NightLight")
		local light = Instance.new("PointLight")
		light.Color, light.Range, light.Brightness = Color3.fromHex("FFC27A"),range,brightness
		light.Enabled,light.Shadows,light.Parent = false,false,lens
	end
	return part,bar,sign,lamp
end

local function board(root, origin)
	local part,bar,sign,lamp = workshop(root,"CommunityDesk",origin)
	for _,side in {-1,1} do
		local x = side*5
		part("Upright","timber",.42,8.6,.42,C(x,4.3,0),true)
		part("Shoe","iron",.5,1,.51,C(x,.5,0))
		part("Anchor","concrete",.94,.36,.94,C(x,.18,0))
		for _,h in {.85,3.1,6.8,8.1} do
			part("Collar","steel",.47,.18,.48,C(x,h,0))
			part("Bolt","zinc",.105,.105,.08,C(x,h,.26))
		end
		part("Rafter","oak",.24,.25,4.6,C(x,8.22,1)*rot(9,0,0))
		bar("Brace","timber",V(x,6.5,.1),V(x,7.85,2.7),.19)
		part("Stretcher","steel",.14,.14,2.25,C(x,7.86,1.12))
	end
	part("Header","oak",11,.36,.4,C(0,8.3,0))
	part("Rail","steel",11.55,.13,.14,C(0,7.9,3.16))
	local roof = C(0,8.48,1)*rot(9,0,0)
	part("Tarpaulin","canvas",11.8,.105,4.8,roof)
	for i=-2,2 do
		part("Fold","hem",.072,.14,4.8,roof*C(i*2.85,0,0))
	end
	part("Repair","patch",1.6,.04,1.16,roof*C(-3.8,.058,1)*rot(0,8,0))
	part("Valance","canvas",11.8,.57,.1,C(0,7.83,3.36))
	part("Binding","hem",11.82,.07,.12,C(0,7.56,3.36))
	for _,x in {-5.6,-5,5,5.6} do
		part("Tie","patch",.19,.6,.14,C(x,7.84,3.36))
	end
	part("Back","oak",9.75,5.1,.28,C(0,4.9,-.05),true)
	part("Backing","timber",9.2,3.4,.12,C(0,4.4,.13))
	sign("Heading","enamel",9.5,1.25,C(0,6.84,.16),"COMMUNITY  BOARD","bone")
	part("Rule","amber",9.5,.075,.09,C(0,6.17,.17))
	for i,data in ipairs({
		{-3.6,4.65,-6,"MISSING","paper"}, {-1.85,4.94,4,"WATER","bone"},
		{.05,4.42,-2,"ROUTES","paper"}, {1.9,4.85,7,"WANTED","bone"},
		{3.55,4.22,-8,"NOTICE","paper"},
	}) do
		local x,y,angle,title,paper = unpack(data)
		local sheet = C(x,y,.23+i*.018)*rot(0,0,angle)
		part("Flyer",paper,1.53,2.04,.045,sheet)
		sign("Print",paper,1.42,.4,sheet*C(0,.69,.02),title,"ink")
		part("Pin","iron",.09,.09,.075,sheet*C(0,.93,.06))
		if i%2==1 and i~=3 then
			part("Photograph","steel",.73,.76,.035,sheet*C(0,.01,.035))
			part("Portrait","paper",.04,.32,.32,sheet*C(0,.1,.06)*rot(0,90,0)).Shape = Enum.PartType.Cylinder
			part("Shoulders","paper",.52,.17,.04,sheet*C(0,-.22,.06))
		else
			for j=0,2 do
				part("Type","oak",1.18-.13*j,.055,.03,sheet*C(-.06*j,.28-.21*j,.035))
			end
		end
		part("FinePrint","steel",1.14,.09,.03,sheet*C(0,-.64,.035))
	end
	for _,x in {-3.7,3.7} do
		for _,z in {.52,2.38} do
			part("Leg","steel",.16,2.68,.16,C(x,1.34,z),true)
		end
		bar("Strut","iron",V(x,.24,.52),V(x,2.43,2.38),.1)
	end
	part("Desk","faded",8.26,.22,2.35,C(0,2.72,1.48),true)
	part("Apron","oak",8,.41,.14,C(0,2.44,2.5))
	local mat = C(-.35,.032,3.56)*rot(0,-4,0)
	part("BootMat","rubber",5.35,.064,1.83,mat)
	for i=-3,3 do
		part("Tread","steel",5,.024,.047,mat*C(0,.04,i*.22))
	end
	for i=0,1 do
		local crate = C(-2.15,.52+i*1.04,1.33)*rot(0,3-i*9,0)
		part("Archive","oak",2.45,1,1.58,crate,true)
		for j=-1,1 do
			part("Slat",j==0 and "timber" or "faded",2.44,.29,.09,crate*C(0,j*.33,.82))
		end
		for _,side in {-1,1} do
			part("Strap","steel",.12,1.04,1.81,crate*C(side*.95,0,.04))
		end
		sign("Contents","paper",1,.35,crate*C(0,0,.9),"FILES  /  0"..(i+1),"ink")
	end
	part("Clipboard","timber",1.56,.09,1.95,C(.15,2.88,1.47)*rot(0,-14,0))
	part("Register","bone",1.38,.035,1.71,C(.15,2.94,1.47)*rot(0,-14,0))
	part("Pencil","amber",.065,.065,1.06,C(1.28,2.88,1.55)*rot(0,17,0))
	part("Receiver","olive",1.53,.88,.78,C(-2.9,3.28,1.16))
	part("Speaker","rubber",.78,.61,.055,C(-3.16,3.28,1.56))
	for i=0,3 do part("Grille","steel",.64,.042,.04,C(-3.16,3.08+i*.13,1.6)) end
	part("Dial","zinc",.14,.28,.28,C(-2.47,3.25,1.62)*rot(0,90,0)).Shape = Enum.PartType.Cylinder
	bar("Antenna","steel",V(-3.45,3.7,1.16),V(-3.95,5,1.16),.04)
	for i=0,2 do
		part("Ledger",({"patch","oak","hem"})[i+1],1.43,.18,1.72,C(3,2.93+i*.19,1.46)*rot(0,7*i,0))
	end
	for _,x in {-2.65,2.65} do
		bar("Drop","rubber",V(x,8.33,1.4),V(x,7.54,1.4),.07)
		lamp(C(x,7.49,1.4),11,.52)
	end
	for i=0,7 do
		local function endPoint(t) return V(-5+10*t,8.14-2.15*t*(1-t),1.4) end
		bar("Flex","rubber",endPoint(i/8),endPoint((i+1)/8),.046)
	end
end

local function directions(root, origin)
	local part,bar,sign,lamp = workshop(root,"Wayfinding",origin)
	part("Plinth","concrete",2.4,.65,2,C(0,.325,0),true)
	part("Socket","iron",.89,1.2,.85,C(0,1,0))
	part("Mast","steel",.5,9.4,.5,C(0,4.7,0),true)
	part("Arm","steel",.23,.23,2.2,C(0,9.29,.84))
	bar("Gusset","iron",V(0,8.4,.26),V(0,9.2,1.53),.13)
	lamp(C(0,9.1,1.6),15,1.65)
	part("Frame","steel",6.8,5.97,.27,C(0,5.35,.33),true)
	sign("District","olive",6.55,1.66,C(0,7.38,.49),"    TOWN  /  01","bone")
	for _,side in {-1,1} do
		part("Chevron",side==1 and "amber" or "bone",.245,1.08,.08,C(-2.53+side*.22,7.37,.56)*rot(0,0,-side*25))
	end
	for i,data in ipairs({{"VAULT",0},{"SHOP",-45},{"MISSIONS",-90}}) do
		local y = 7.08-i*1.32
		part("Panel","enamel",6.55,1.26,.08,C(0,y,.49))
		sign("Destination","enamel",4.67,1.08,C(-.73,y,.52),data[1],"bone")
		local arrow = C(2.42,y,.58)*rot(0,0,data[2])
		part("Stem","amber",.13,.82,.05,arrow)
		for _,side in {-1,1} do
			part("Tip","amber",.14,.56,.05,arrow*C(.175*side,.22,0)*rot(0,0,45*side))
		end
	end
	for i=0,2 do part("Paint","amber",.52,.14,.52,C(0,1.73+i*.22,0)) end
	local rng = Random.new(42)
	for i=1,21 do
		local x = (i%2==0 and -1 or 1)*rng:NextNumber(1.21,1.59)
		local h = rng:NextNumber(.24,1.04)
		part("Weed",i%3==0 and "patch" or "leaf",.105,h,.065,
			C(x,h*.36,rng:NextNumber(-.82,.82))*rot(rng:NextNumber(-29,29),0,rng:NextNumber(-36,36)))
	end
end

function Arrival.Install(town)
	local old = town:FindFirstChild("ArrivalPlaza")
	assert(not old or old:GetAttribute("Builder")=="ArrivalPlaza","Unmanaged entrance")
	local origin = town.Rules.SafeSpawn.CFrame * C(0,.45,0)
	local root = Instance.new("Model")
	root.Name, root.WorldPivot = "ArrivalPlaza", origin
	root:SetAttribute("Builder","ArrivalPlaza")
	board(root,origin*C(-12,0,-24)*rot(0,27,0))
	directions(root,origin*C(12,0,-24)*rot(0,-27,0))
	if old then old:Destroy() end
	root.Parent = town
	return root
end

return Arrival
