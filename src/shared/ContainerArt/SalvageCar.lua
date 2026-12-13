-- The loot prompt stays at the rear. The front collider is separate.
local K = require(script.Parent.Kit)
local F = require(script.Parent.Fixtures)
local v,b,rgb = Vector3.new,K.Block,Color3.fromRGB
local body, faded = rgb(62,106,114),rgb(89,130,130)
local black, glass, steel = rgb(32,35,36), rgb(41,58,65), K.Steel

return function(kind)
	local m=K.New(kind,v(5.3,2.51,2.83),"Common")
	local trunk=K.Moving(m,v(0,2.39,1.35),v(85,0,0))
	local solid=b(m,"CabinCollider",v(5.1,2.43,7.92),v(0,1.4,5.38),black)
	solid.Transparency,solid.CanCollide,solid.CanQuery=1,true,true
	b(m,"Chassis",v(4.83,.62,10.8),v(0,.98,4),black)
	b(m,"Body",v(5.23,.84,10.86),v(0,1.55,4),body)
	b(m,"TrunkFloor",v(4.64,.1,2.36),v(0,1.99,0),black)
	b(m,"Rear",v(5.23,.48,.22),v(0,2.15,-1.34),body)
	b(m,"Cabin",v(5.22,.44,7.99),v(0,2.16,5.39),body)
	b(m,"Hood",v(4.94,.16,2.44),v(0,2.43,8.08),faded)
	b(m,"Glass",v(4.59,1.43,4.22),v(0,3.04,4.24),glass)
	b(m,"Roof",v(4.69,.23,4.27),v(0,3.87,4.24),faded)
	b(trunk,"Boot",v(4.73,.18,2.73),v(0,2.47,-.02),faded)
	b(trunk,"Handle",v(1.16,.11,.13),v(0,2.38,-1.46),steel)
	K.Plate(m,"NV   42  •  09",0,1.82,-1.47,1.34,.45,K.Cream,black,Enum.Font.Code)
	for _,s in {-1,1} do
		b(m,"Bumper",v(5.44,.29,.34),v(0,1.14,4+s*5.45),steel)
		b(m,"Taillight",v(1.27,.43,.13),v(s*1.84,1.91,-1.49),rgb(152,40,32))
		b(m,"Signal",v(.34,.43,.14),v(s*2.34,1.91,-1.51),K.Gold)
		b(m,"Lamp",v(1.24,.47,.14),v(s*1.85,1.95,9.45),K.Cream)
		b(m,"Fender",v(.27,.6,2.89),v(s*2.48,2.2,-.01),body)
		b(m,"Pillar",v(.12,1.47,.24),v(s*2.31,3.08,4.19),body)
		b(m,"Trim",v(.08,.105,10.21),v(s*2.63,1.92,4),black)
		for _,z in {2.87,5.24} do
			b(m,"DoorPull",v(.125,.102,.55),v(s*2.65,2.14,z),steel)
		end
		for _,t in {-1,1} do
			local z=4+t*3.33
			F.Round(m,"Tyre",v(s*2.49,.93,z),1.86,.55,black)
			F.Round(m,"Rim",v(s*2.775,.93,z),1.07,.065,steel)
			F.Round(m,"Axle",v(s*2.818,.93,z),.54,.087,black)
			b(m,"Pillar",v(.16,1.76,.19),v(s*2.3,3.09,4.24+t*2.34),body,nil,CFrame.Angles(-t*.44,0,0))
		end
		b(m,"Window",v(4.48,1.63,.19),v(0,3.1,4.24+s*2.34),glass,nil,CFrame.Angles(-s*.44,0,0))
	end
	b(m,"Grille",v(2.24,.51,.12),v(0,1.9,9.46),black)
	return m
end
