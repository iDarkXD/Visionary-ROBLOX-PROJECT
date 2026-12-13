local K = require(script.Parent.Kit)
local b, v, rgb = K.Block, Vector3.new, Color3.fromRGB
local dark, steel = K.Dark, K.Steel

local function drawers()
	local body, paint = rgb(63,79,86), rgb(101,125,131)
	local unit = K.New("Drawers",v(3.05,3.15,2.2),"Common")
	b(unit,"Back",v(3,3,0.12),v(0,1.6,1),dark)
	b(unit,"Kickplate",v(2.86,0.2,1.96),v(0,0.1,0),dark)
	b(unit,"Worktop",v(3.16,0.16,2.32),v(0,3.07,0),rgb(145,107,76),Enum.Material.Wood)
	for _, s in {-1,1} do
		b(unit,"Wall",v(0.11,2.8,2.16),v(s*1.46,1.59,0),body)
	end
	for i=0,3 do
		local y = 0.56+i*0.69
		local tray = K.Moving(unit,v(0,y,0),Vector3.zero,v(0,0,-(0.42+i*0.29)))
		tray.Name = i==0 and "Lid" or "Drawer"..(i+1)
		b(unit,"Rail",v(2.93,0.055,2.1),v(0,y-0.35,0),body)
		b(tray,"Base",v(2.66,0.06,1.96),v(0,y-0.255,-0.08),dark)
		b(tray,"Back",v(2.66,0.44,0.06),v(0,y,0.88),steel)
		b(tray,"Face",v(2.75,0.61,0.105),v(0,y,-1.055),paint)
		for _,s in {-1,1} do
			b(tray,"Side",v(0.055,0.44,1.9),v(s*1.31,y,-0.06),steel)
			b(tray,"Anchor",v(0.095,0.175,0.19),v(s*0.4,y,-1.18),dark)
		end
		b(tray,"Pull",v(0.93,0.09,0.095),v(0,y,-1.285),steel)
		K.Plate(tray, "0"..(4-i),-0.97,y,-1.12,0.43,0.22,K.Cream,dark,Enum.Font.Code)
	end
	return unit
end

local function trashcan()
	local green, rim = rgb(52,102,83), rgb(69,129,102)
	local bin = K.New("Trashcan",v(2.14,3.14,2.05),"Common")
	local lid = K.Moving(bin,v(0,2.92,1),v(108,0,0))
	local plastic = Enum.Material.SmoothPlastic
	b(bin,"Base",v(1.77,0.22,1.64),v(0,0.25,0),green,plastic)
	for _,s in {-1,1} do
		b(bin,"Side",v(0.12,2.65,1.85),v(0.88*s,1.56,0),green,plastic,CFrame.Angles(0,0,-s*0.064))
		b(bin,"Panel",v(1.82,2.65,0.12),v(0,1.56,s*0.86),green,plastic,CFrame.Angles(s*0.06,0,0))
		b(bin,"Lip",v(2.15,0.14,0.13),v(0,2.83,s*0.96),rim,plastic)
		b(bin,"Edge",v(0.13,0.14,1.85),v(s*1.01,2.83,0),rim,plastic)
		b(bin,"Wheel",v(0.23,0.64,0.64),v(s*0.92,0.32,0.68),dark,plastic).Shape = Enum.PartType.Cylinder
		b(bin,"Hub",v(0.25,0.21,0.21),v(s*0.92,0.32,0.68),steel).Shape = Enum.PartType.Cylinder
		b(bin,"Foot",v(0.23,0.19,0.3),v(s*0.7,0.095,-0.61),dark)
		b(bin,"Rib",v(0.088,2.25,0.084),v(s*0.71,1.55,-0.935),rim,plastic,CFrame.Angles(-0.06,0,0))
		b(bin,"Hinge",v(0.38,0.19,0.19),v(s*0.74,2.9,1),dark).Shape = Enum.PartType.Cylinder
		b(bin,"Liner",v(1.02,0.78,1.45),v(s*0.39,2.18,0.05),dark,plastic).Shape = Enum.PartType.Ball
		b(lid,"Ridge",v(0.14,0.08,1.59),v(s*0.67,3.12,0),rim,plastic)
	end
	b(lid,"Cover",v(2.19,0.19,2.1),v(0,3,0),dark,plastic)
	b(lid,"Grip",v(0.75,0.11,0.21),v(0,2.97,-1.09),rim,plastic)
	local sign=K.Plate(bin,"WASTE",0,1.97,-0.969,1.12,0.38,dark,K.Cream)
	sign.CFrame *= CFrame.Angles(-0.06,0,0)
	for i=-1,1 do
		b(bin,"Reflector",v(0.16,0.25,0.035),v(i*0.27,1.48,-0.935),K.Gold,plastic,CFrame.Angles(-0.06,0,-0.4))
	end
	return bin
end

return function(kind)
	return kind == "Drawers" and drawers() or trashcan()
end
