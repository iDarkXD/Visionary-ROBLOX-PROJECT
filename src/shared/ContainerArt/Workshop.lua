local K = require(script.Parent.Kit)
local F = require(script.Parent.Fixtures)
local v, b, rgb = Vector3.new, K.Block, Color3.fromRGB
local dark, steel, cream, gold = K.Dark, K.Steel, K.Cream, K.Gold
local models = {}

function models.Toolbox(kind)
	local red, iron=rgb(180,54,36),rgb(106,39,31)
	local m=K.New(kind,v(2.93,1.7,1.31),"Common")
	F.Tray(m,v(2.88,.87,1.27),0,red)
	local lid=K.Moving(m,v(0,.88,.64),v(106,0,0))
	b(lid,"Lip",v(2.94,.085,1.33),v(0,.88,0),iron)
	b(lid,"Lid",v(2.89,.39,1.27),v(0,1.1,0),red)
	b(lid,"Top",v(2.77,.1,1.04),v(0,1.32,0),red)
	for _,s in {-1,1} do
		b(lid,"HandleSocket",v(.16,.26,.32),v(s*.47,1.47,0),dark)
		b(m,"BaseGuard",v(.18,.15,1.29),v(s*1.36,.08,0),iron)
		b(m,"Catch",v(.26,.29,.09),v(s*.92,.73,-.68),dark)
		b(lid,"Clasp",v(.21,.4,.1),v(s*.92,.91,-.735),steel)
		b(lid,"Pin",v(.25,.09,.13),v(s*.92,1.08,-.735),dark)
		b(m,"Divider",v(.05,.48,1.11),v(s*.58,.38,0),iron)
		for i=0,2 do b(m,"Rib",v(.04,.46,.083),v(s*1.45,.5,(i-1)*.27),iron) end
	end
	b(lid,"Grip",v(1.12,.16,.24),v(0,1.61,0),dark)
	K.Plate(m,"WORKS",0,.51,-.65,1.13,.3,iron)
	return m
end

function models.FuelTank(kind)
	local m=K.New(kind,v(3.45,3.43,2.53),"Common")
	local tank, rim=rgb(200,137,46),rgb(77,83,77)
	F.Round(m,"Reservoir",v(0,1.82,0),2.46,3.24,tank)
	for _,s in {-1,1} do
		F.Round(m,"Band",v(s*1.06,1.82,0),2.53,.18,rim)
		F.Round(m,"EndCap",v(s*1.63,1.82,0),2.29,.13,tank)
		F.Round(m,"EndRing",v(s*1.69,1.82,0),1.88,.055,rim)
		F.Round(m,"Inset",v(s*1.72,1.82,0),1.71,.055,tank)
		b(m,"Saddle",v(.3,.98,1.84),v(s*1.06,.52,0),rim)
		b(m,"Foot",v(.51,.18,2.32),v(s*1.06,.09,0),dark)
	end
	b(m,"ServiceBox",v(1.48,1.17,.48),v(0,1.82,-1.2),rim)
	b(m,"Recess",v(1.31,.97,.04),v(0,1.82,-1.45),dark)
	F.Round(m,"Gauge",v(0,1.82,-1.48),.59,.09,cream,"Z")
	b(m,"Needle",v(.044,.37,.04),v(0,1.82,-1.54),dark,nil,CFrame.Angles(0,0,.74))
	local door=K.Moving(m,v(0,2.42,-1.59),v(105,0,0))
	b(door,"Hatch",v(1.44,1.13,.073),v(0,1.82,-1.58),tank)
	K.Plate(door,"FUEL",0,1.94,-1.64,1.14,.42,dark,gold)
	F.Pull(door,v(0,1.49,-1.67),.59,rim)
	F.Round(m,"Neck",v(.58,3.085,0),.41,.25,rim,"Y")
	F.Round(m,"Cap",v(.58,3.23,0),.52,.11,dark,"Y")
	return m
end

return function(kind)
	return models[kind](kind)
end
