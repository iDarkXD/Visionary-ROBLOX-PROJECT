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

local olive,khaki=rgb(93,104,67),rgb(161,144,97)
function models.MilitaryDuffelBag(kind)
	local m=K.New(kind,v(3.52,1.55,1.74),"Common")
	round(m,"Canvas",v(0,.812,0),1.56,3.24,olive).Material=fabric
	local d=move(m,v(0,1.34,.55),v(111,0,0))
	b(d,"Flap",v(2.52,.12,1.16),v(0,1.526,0),olive,fabric)
	b(d,"Zip",v(2.54,.05,.076),v(0,1.6,0),dark)
	for _,s in sides do
		round(m,"Seam",v(1.61*s,.812,0),1.58,.074,khaki)
		round(m,"End",v(1.69*s,.812,0),1.41,.13,olive)
		round(m,"Strap",v(s*.99,.812,0),1.616,.16,dark)
		b(d,"Handle",v(.13,.37,.14),v(s*.49,1.75,0),khaki,fabric)
		b(m,"Clasp",v(.22,.23,.09),v(s*.99,.91,-.8),steel)
	end
	b(d,"Grip",v(1.1,.13,.16),v(0,1.922,0),dark)
	plate(m,"N V    /    09",0,.88,-.803,1.38,.35,olive,cream,Enum.Font.Code)
	return m
end

function models.Tent(kind)
	local m=K.New(kind,v(5.98,4.38,1.25),"Common")
	m.Hitbox.CanCollide=false
	b(m,"Mat",v(6.14,.13,7.12),v(0,.065,2.89),dark,fabric)
	round(m,"Ridge",v(0,4.26,2.89),.16,7.32,khaki,"Z")
	for _,s in sides do
		local wall=b(m,"Canvas",v(.13,5.22,7.14),v(1.5*s,2.17,2.89),olive,fabric,rot(0,0,.618*s))
		wall.CanCollide=true
		for _,z in {-.65,2.89,6.43} do
			b(m,"Arch",v(.18,5.31,.14),v(s*1.52,2.17,z),khaki,fabric,rot(0,0,s*.618))
		end
		local flap=move(m,v(s*2.96,0,-.69),v(0,84*s,0))
		if s>0 then flap.Name="RightFlap" end
		flap.WorldPivot=CFrame.new(s*2.96,0,-.69)*rot(0,0,s*.618)
		for i=0,11 do
			local width=2.93-i*.245
			b(flap,"Fold",v(width,.362,.067),v(s*width/2,.302+i*.345,-.685),khaki,fabric)
			b(m,"Back",v(width,.362,.067),v(s*width/2,.302+i*.345,6.42),olive,fabric)
		end
		b(flap,"Zip",v(.067,4.04,.08),v(.046*s,2.11,-.73),dark)
		b(flap,"Loop",v(.16,.32,.08),v(.125*s,1.32,-.79),gold)
	end
	return m
end

function models.AbandonedDrone(kind)
	local m=K.New(kind,v(4.42,1.21,4.42),"Common")
	b(m,"Hull",v(1.84,.56,1.83),v(0,.74,0),dark)
	local d=move(m,v(0,1,.91),v(113,0,0))
	b(d,"Hatch",v(1.73,.16,1.8),v(0,1.07,0),gold)
	for _,s in sides do
		b(d,"Stripe",v(.12,.03,1.78),v(.54*s,1.16,0),black)
		b(m,"Skid",v(.15,.14,2.08),v(.71*s,.07,0),steel)
		for _,t in sides do
			b(m,"Strut",v(.094,.51,.15),v(.71*s,.32,.54*t),steel)
			b(m,"Arm",v(.23,.19,2.01),v(1.22*s,.78,1.22*t),steel,nil,rot(0,s*t*.7854,0))
			local pos=v(1.85*s,.9,1.85*t)
			round(m,"Motor",pos,.49,.48,black,"Y")
			b(m,"Rotor",v(s==1 and t==-1 and 1.1 or 2.21,.069,.19),pos+v(0,.276,0),dark,nil,rot(0,1.07*s+.26*t,0))
			round(m,"Cap",pos+v(0,.327,0),.19,.08,t==1 and red or gold,"Y")
		end
	end
	round(m,"Camera",v(0,.65,-.945),.47,.22,black,"Z")
	round(m,"Lens",v(0,.65,-1.069),.32,.056,blue,"Z")
	return m
end

function models.SuitcaseTrolley(kind)
	local m=K.New(kind,v(3.93,5.24,2.41),"Common")
	b(m,"Deck",v(3.96,.23,2.44),v(0,.67,0),rgb(127,43,44),fabric)
	for _,s in sides do
		for _,t in sides do
			round(m,"Wheel",v(s*1.62,.3,t*.83),.6,.24,black)
			round(m,"Rail",v(s*1.82,2.64,t*.97),.114,3.94,gold,"Y")
			b(m,"Arch",v(.12,1.95,.12),v(s*.91,4.88,t*.97),gold,nil,rot(0,0,1.26*s))
		end
		round(m,"Grip",v(s*1.82,2.74,0),.15,2.03,gold,"Z")
	end
	round(m,"Ridge",v(0,5.18,0),.15,2.18,gold,"Z")
	b(m,"Luggage",v(3.17,.93,1.93),v(0,1.26,0),rgb(87,52,38))
	local d=move(m,v(0,2.45,.79),v(98,0,0))
	F.Tray(m,v(2.65,.74,1.61),1.73,blue)
	b(d,"Lid",v(2.68,.32,1.65),v(0,2.58,0),blue)
	for _,s in sides do
		b(m,"Strap",v(.16,.91,.05),v(s*1.06,1.27,-.976),khaki)
		b(d,"Latch",v(.21,.24,.059),v(s*.86,2.44,-.84),gold)
	end
	pull(m,v(0,1.28,-1.02),.81,dark)
	pull(m,v(0,2.13,-.88),.7,steel)
	return m
end

return function(kind)
	return models[kind](kind)
end
