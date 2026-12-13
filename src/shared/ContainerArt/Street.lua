local K = require(script.Parent.Kit)
local F = require(script.Parent.Fixtures)
local v, b, rgb = Vector3.new, K.Block, Color3.fromRGB
local dark, steel, cream, gold = K.Dark, K.Steel, K.Cream, K.Gold
local models = {}
local black, white = rgb(22,30,34), rgb(208,215,207)
local red, blue, green = rgb(177,56,42), rgb(53,98,138), rgb(64,119,93)
local sides = {-1,1}
local rot, wood, fabric = CFrame.Angles, Enum.Material.Wood, Enum.Material.Fabric
local round, pull, plate, move = F.Round, F.Pull, K.Plate, K.Moving

function models.ATM(kind)
	local m=K.New(kind,v(2.65,4.86,1.97),"Common")
	b(m,"Housing",v(2.6,4.78,1.65),v(0,2.43,.14),blue)
	b(m,"Plinth",v(2.66,.25,1.93),v(0,.125,0),dark)
	plate(m,"ATM",0,4.44,-.72,2.36,.53,cream,blue)
	b(m,"Surround",v(2.32,1.43,.15),v(0,3.28,-.77),black)
	b(m,"Display",v(1.54,1.09,.04),v(0,3.28,-.86),rgb(31,69,79))
	plate(m,"OFFLINE",0,3.28,-.89,1.34,.29,dark,gold,Enum.Font.Code)
	for _,s in sides do
		for i=0,3 do b(m,"Button",v(.17,.1,.07),v(s*.96,2.9+i*.25,-.88),steel) end
	end
	b(m,"Shelf",v(2.56,.17,.75),v(0,2.14,-.98),white)
	for i=0,2 do for j=0,3 do
		b(m,"Key",v(.145,.045,.125),v(.32+j*.18,2.25,-1.22+i*.16),j==3 and green or dark)
	end end
	b(m,"CardSlot",v(.69,.13,.26),v(-.57,2.47,-.79),green)
	local d=move(m,v(0,1.1,-.87),Vector3.zero,v(0,0,-.88))
	F.Tray(d,v(2.22,.65,1.15),.62,black)
	b(d,"ServicePanel",v(2.33,1.54,.12),v(0,1.16,-.75),dark)
	b(d,"Outlet",v(1.42,.25,.17),v(0,1.53,-.88),black)
	b(d,"Line",v(1.16,.047,.025),v(0,1.53,-.98),green)
	round(d,"Lock",v(.86,.66,-.85),.15,.12,steel,"Z")
	return m
end

function models.Mailbox(kind)
	local m=K.New(kind,v(1.48,3.99,2.25),"Common")
	b(m,"Post",v(.32,2.71,.32),v(0,1.355,.12),rgb(125,93,64),wood)
	b(m,"Foot",v(.79,.21,.78),v(0,.105,.12),steel)
	b(m,"Brace",v(.21,1.09,.19),v(0,2.14,-.29),dark,nil,rot(-.7,0,0))
	b(m,"Base",v(1.45,.18,2.23),v(0,2.61,0),dark)
	for _,s in sides do
		b(m,"Side",v(.08,.71,2.1),v(.64*s,3.03,0),blue)
	end
	for i=-3,3 do
		local a=i*math.pi/7
		b(m,"Arch",v(.32,.085,2.1),v(.64*math.sin(a),3.33+.64*math.cos(a),0),blue,nil,rot(0,0,-a))
	end
	local d=move(m,v(0,2.7,-1.09),v(-96,0,0))
	for _,s in sides do
		local p=s<0 and d or m
		b(p,"End",v(1.25,.67,.08),v(0,3.02,1.045*s),blue)
		round(p,"Cap",v(0,3.32,1.048*s),1.25,.09,blue,"Z")
	end
	plate(d,"POST",0,3.18,-1.11,.95,.29,cream,blue)
	pull(d,v(0,3.69,-1.15),.48,steel)
	b(m,"Flagstaff",v(.075,.98,.1),v(.73,3.52,.26),red)
	b(m,"Flag",v(.076,.32,.52),v(.73,3.91,.03),red)
	round(m,"Pin",v(.74,3.09,.26),.18,.15,steel)
	return m
end

function models.Dumpster(kind)
	local m=K.New(kind,v(5.5,3.47,3.12),"Common")
	local paint=rgb(57,99,85)
	F.Tray(m,v(5.35,2.71,3),.4,paint)
	for _,s in sides do
		for _,t in sides do
			round(m,"Caster",v(s*2.16,.27,t*1.17),.54,.24,black)
			b(m,"Fork",v(.16,.29,.28),v(s*2.3,.37,t*1.17),steel)
		end
		b(m,"Pocket",v(.29,.5,2.7),v(s*2.77,2,0),dark)
		b(m,"Socket",v(.2,.33,.035),v(s*2.77,2,-1.36),black)
		b(m,"RubRail",v(5.42,.11,.1),v(0,2.81,s*1.52),steel)
		local d=move(m,v(s*1.36,3.14,1.53),v(s<0 and 98 or 86,0,0))
		if s>0 then d.Name="SecondLid" end
		b(d,"Cover",v(2.68,.17,3.16),v(s*1.36,3.21,0),black)
		for i=-2,2 do
			b(d,"Flute",v(.14,.094,2.74),v(s*1.36+i*.48,3.34,0),dark)
		end
		pull(d,v(s*1.36,3.22,-1.63),.8,steel)
	end
	for i=-2,2 do b(m,"Rib",v(.15,2.3,.12),v(i*1.16,1.61,-1.53),green) end
	plate(m,"SANITATION",0,2.05,-1.625,1.96,.46,cream,dark)
	plate(m,"NV  /  032",0,1.61,-1.624,1.96,.31,dark,cream)
	return m
end

function models.RecyclingContainer(kind)
	local m=K.New(kind,v(2.86,3.96,2.67),"Common")
	F.Tray(m,v(2.74,3,2.58),.03,blue)
	local d=move(m,v(0,3,1.3),v(105,0,0))
	b(d,"Rim",v(2.9,.2,2.73),v(0,3.08,0),dark)
	b(d,"Top",v(2.7,.74,2.52),v(0,3.51,0),gold)
	b(d,"Mouth",v(2.17,.39,.069),v(0,3.53,-1.28),black)
	b(d,"Brow",v(2.32,.085,.27),v(0,3.78,-1.33),cream)
	for _,s in sides do
		b(m,"Ridge",v(.1,2.82,.08),v(s*1.14,1.52,-1.32),dark)
		b(m,"Inset",v(.054,.42,.95),v(s*1.39,2.59,0),dark)
	end
	plate(m,"RECYCLE",0,1.12,-1.32,1.89,.4,cream,blue)
	for i=0,2 do
		local a=i*2*math.pi/3
		local cf=CFrame.new(0,2.13,-1.33)*rot(0,0,a)*CFrame.new(0,.3,0)
		b(m,"Loop",v(.63,.126,.03),cf.Position,cream,nil,cf.Rotation)
		b(m,"Arrow",v(.26,.11,.04),(cf*CFrame.new(.24,.07,0)).Position,cream,nil,cf.Rotation*rot(0,0,-.7))
	end
	return m
end

function models.ShoppingCart(kind)
	local m=K.New(kind,v(2.3,3.32,3.38),"Common")
	for _,s in sides do
		b(m,"Chassis",v(.108,.14,3.1),v(s*.91,.53,0),steel)
		b(m,"Post",v(.11,2.88,.12),v(s*.99,1.88,-1.29),steel,nil,rot(-.175,0,0))
		for _,t in sides do
			round(m,"Caster",v(.91*s,.263,t*1.24),.52,.2,black)
			b(m,"Fork",v(.1,.41,.12),v(s*1.018,.426,t*1.24),steel)
			b(m,"Corner",v(.075,1.37,.075),v(s*1.05,2.29,t*1.46),steel)
		end
		for i=0,3 do
			b(m,"Rail",v(.052,.066,2.96),v(s*1.05,1.68+i*.43,0),steel)
			b(m,"End",v(2.12,.066,.053),v(0,1.68+i*.43,s*1.46),steel)
		end
		for i=-4,4 do b(m,"Wire",v(.038,1.26,.04),v(s*1.05,2.33,i*.305),steel) end
		for i=-3,3 do b(m,"Wire",v(.04,1.28,.038),v(i*.273,2.33,s*1.46),steel) end
		b(m,"Brace",v(.1,1.89,.12),v(.91*s,1.05,-.02),steel,nil,rot(1,0,0))
	end
	b(m,"Basket",v(2.12,.095,2.93),v(0,1.64,0),steel)
	round(m,"Grip",v(0,3.287,-1.53),.16,2.25,red)
	local seat=move(m,v(0,2.46,-1.33),v(-74,0,0))
	b(seat,"Seat",v(1.84,.11,.82),v(0,2.46,-.92),red)
	plate(m,"MART",0,2.29,-1.52,1.26,.45,red)
	return m
end

return function(kind)
	return models[kind](kind)
end
