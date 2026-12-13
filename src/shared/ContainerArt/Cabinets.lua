local K = require(script.Parent.Kit)
local F = require(script.Parent.Fixtures)
local v, b, rgb = Vector3.new, K.Block, Color3.fromRGB
local dark, steel, cream, gold = K.Dark, K.Steel, K.Cream, K.Gold
local models = {}

function models.MedicalCabinet(kind)
	local red, enamel = rgb(177,47,43),rgb(215,221,207)
	local m = F.Cabinet(kind,2.25,2.55,.78,enamel,{.85,1.65})
	local door = K.Moving(m,v(-1.1,1.27,-.39),v(0,108,0))
	b(door,"Door",v(2.23,2.52,.13),v(0,1.27,-.34),enamel)
	b(door,"Stripe",v(2.24,.18,.035),v(0,2.35,-.42),red)
	b(door,"Cross",v(.35,1.08,.04),v(0,1.5,-.42),red)
	b(door,"Cross",v(1.08,.35,.045),v(0,1.5,-.42),red)
	K.Plate(door,"FIRST AID",0,.61,-.43,1.66,.37,red)
	K.Plate(door,"NV   /   MED  02",0,.25,-.415,1.42,.16,enamel,dark,Enum.Font.Code)
	F.Pull(door,v(.91,1.36,-.48),.61,dark,true)
	for _,y in {.43,2.03} do F.Round(door,"Hinge",v(-1.09,y,-.39),.09,.3,steel,"Y") end
	for i=1,4 do
		local x=i*.37-.94
		F.Round(m,"Bottle",v(x,1.08,.025),.24,.4,i%2==0 and red or cream,"Y")
		F.Round(m,"Cap",v(x,1.32,.025),.18,.09,dark,"Y")
	end
	return m
end

function models.Refrigerator(kind)
	local enamel, trim = rgb(175,202,181),rgb(223,229,204)
	local m = F.Cabinet(kind,3.05,5.85,2.72,enamel,{.52,1.57,2.75,4.15})
	b(m,"ToeKick",v(2.99,.34,.13),v(0,.18,-1.3),dark)
	for i=-5,5 do
		b(m,"Grille",v(.11,.18,.03),v(i*.228,.18,-1.38),steel)
	end
	for i,y in {2.26,5.02} do
		local h=i==1 and 3.72 or 1.59
		local door=K.Moving(m,v(-1.49,y,-1.39),v(0,i==1 and 101 or 87,0))
		door.Name=i==1 and "Lid" or "Freezer"
		b(door,"Seal",v(3,h+.04,.05),v(0,y,-1.25),dark)
		b(door,"Door",v(3.04,h,.215),v(0,y,-1.38),enamel)
		b(door,"Trim",v(3.03,.055,.043),v(0,y+(i==1 and 1.78 or -.71),-1.49),trim)
		F.Pull(door,v(1.16,i==1 and 3.12 or 4.89,-1.56),i==1 and 1.26 or .86,steel,true)
		b(door,"Bin",v(2.45,.24,.42),v(0,y-h*.32,-1.02),trim)
		if i==2 then K.Plate(door,"FROST",- .76,5.36,-1.51,.96,.23,dark,cream) end
	end
	local door=m.Lid
	b(door,"Note",v(.59,.68,.025),v(-.64,3.28,-1.5),cream,nil,CFrame.Angles(0,0,.15))
	F.Round(door,"Magnet",v(-.68,3.53,-1.53),.15,.052,rgb(190,61,41),"Z")
	for i=1,3 do b(door,"Ink",v(.34,.023,.02),v(-.64,3.44-i*.1,-1.52),dark,nil,CFrame.Angles(0,0,.15)) end
	return m
end

function models.Safe(kind)
	local iron, bronze = rgb(54,62,68),rgb(180,138,71)
	local m=F.Cabinet(kind,2.6,2.58,2.18,iron,{1.21})
	local d=K.Moving(m,v(-1.29,1.3,-1.12),v(0,109,0))
	b(d,"SteelDoor",v(2.48,2.45,.25),v(0,1.29,-1.045),dark)
	b(d,"Inset",v(2.23,2.2,.04),v(0,1.29,-1.18),iron)
	for _,s in {-1,1} do
		b(d,"Trim",v(2.11,.028,.03),v(0,1.29+s*1.04,-1.21),bronze)
		b(d,"Trim",v(.028,2.1,.03),v(s*1.04,1.29,-1.21),bronze)
		F.Round(d,"Hinge",v(-1.24,1.29+s*.77,-1.12),.21,.47,steel,"Y")
	end
	K.Plate(d,"N V   /   0 8",0,2.05,-1.22,1.04,.21,dark,bronze)
	F.Round(d,"Dial",v(-.49,1.36,-1.25),.68,.12,bronze,"Z")
	F.Round(d,"Grip",v(-.49,1.36,-1.34),.46,.1,dark,"Z")
	for i=0,11 do
		local a=i*math.pi/6
		b(d,"Tick",v(.022,.064,.024),v(-.49-.28*math.sin(a),1.36+.28*math.cos(a),-1.32),cream,nil,CFrame.Angles(0,0,a))
	end
	F.Round(d,"Hub",v(.46,1.36,-1.35),.29,.33,bronze,"Z")
	for i=0,2 do
		local a=i*math.pi*2/3
		b(d,"Spoke",v(.089,.51,.095),v(.46-.28*math.sin(a),1.36+.28*math.cos(a),-1.455),steel,nil,CFrame.Angles(0,0,a))
	end
	return m
end

return function(kind)
	return models[kind](kind)
end
