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

local function rearDoors(m,w,h,y,z,paint)
	for _,s in sides do
		local d=move(m,v(s*w/2,y,z),v(0,-s*109,0))
		if s>0 then d.Name="SecondDoor" end
		b(d,"Panel",v(w/2-.045,h,.16),v(s*w/4,y,z),paint)
		for _,t in sides do
			b(d,"Rail",v(w/2-.06,.115,.095),v(s*w/4,y+t*(h/2-.08),z-.1),dark)
			b(d,"Hinge",v(.26,.33,.12),v(s*(w/2-.1),y+t*h*.31,z-.14),steel)
		end
		round(d,"Bar",v(.43*s,y,z-.155),.093,h-.12,steel,"Y")
		b(d,"Latch",v(.63,.12,.11),v(.69*s,y-.37,z-.225),dark)
		b(d,"Reflector",v(.61,.17,.053),v(s*(w/2-.54),y-h/2+.35,z-.113),gold)
	end
end

function models.CargoContainer(kind)
	local rust, trim=rgb(153,65,45),rgb(106,48,37)
	local m=K.New(kind,v(7.6,7.52,1.12),"Common")
	m.Hitbox.CanCollide=false
	local function panel(name,size,pos)
		local surface=b(m,name,size,pos,rust)
		surface.CanCollide=true
		surface.CanQuery=true
	end
	panel("Floor",v(7.48,.19,15.26),v(0,.12,7.05))
	panel("Top",v(7.48,.17,15.26),v(0,7.4,7.05))
	panel("Back",v(7.48,7.3,.15),v(0,3.75,14.58))
	for _,s in sides do
		panel("Wall",v(.14,7.26,15.24),v(3.66*s,3.74,7.05))
		for i=0,16 do
			b(m,"Flute",v(.15,7.13,.36),v(s*3.775,3.74,.21+i*.853),trim)
		end
		for _,t in sides do
			b(m,"Rail",v(.31,.24,15.36),v(3.69*s,3.75+3.61*t,7.05),trim)
			b(m,"Post",v(.34,7.49,.34),v(3.69*s,3.75,7.05+7.49*t),trim)
		end
	end
	rearDoors(m,7.19,7.11,3.78,-.55,rust)
	for _,s in sides do
		local d=s<0 and m.Lid or m.SecondDoor
		for i=0,2 do b(d,"Flute",v(.24,6.47,.1),v((1.25+i*.72)*s,3.84,-.65),trim) end
		plate(d,s<0 and "NV   7729" or "FREIGHT",s*2.1,6.26,-.734,2.33,.59,trim,cream)
		plate(d,s<0 and "22 G1" or "MAX   28 T",s*2.1,5.57,-.729,2.13,.35,rust,cream,Enum.Font.Code)
	end
	return m
end

function models.DeliveryVan(kind)
	local m=K.New(kind,v(5.49,5.26,1.89),"Common")
	b(m,"Underbody",v(4.83,.66,11.8),v(0,1.06,4.89),black)
	local cab=b(m,"Cab",v(5.12,2.17,4.6),v(0,2.19,8.72),gold)
	cab.CanCollide=true
	b(m,"Windows",v(4.84,1.72,3.07),v(0,4.03,8.05),rgb(39,64,77))
	b(m,"Roof",v(5.11,.23,3.39),v(0,4.99,8.07),gold)
	b(m,"CargoFloor",v(5.36,.31,7.43),v(0,1.46,2.78),dark)
	b(m,"CargoRoof",v(5.42,.19,7.46),v(0,5.89,2.78),white)
	local solid=b(m,"CargoCollider",v(5.3,4.42,5.61),v(0,3.56,3.63),white)
	solid.CanCollide=true
	solid.Transparency=1
	for _,s in sides do
		b(m,"Side",v(.14,4.34,7.44),v(s*2.64,3.73,2.78),white)
		b(m,"Stripe",v(.045,.53,7.41),v(s*2.72,2.36,2.78),gold)
		b(m,"Sill",v(.21,.27,7.41),v(s*2.62,1.58,2.78),dark)
		b(m,"TailLight",v(.31,1.02,.16),v(2.51*s,2.35,-.99),red)
		b(m,"Headlight",v(.98,.48,.13),v(s*1.91,2.61,11.05),cream)
		b(m,"Pillar",v(.19,1.83,.18),v(s*2.42,4.05,9.52),gold)
		b(m,"Mirror",v(.38,.67,.31),v(s*2.67,3.81,9.03),black)
		b(m,"Handle",v(.11,.12,.62),v(s*2.57,2.9,7.21),black)
		for _,z in {.91,9.08} do
			round(m,"Wheel",v(s*2.44,1.05,z),2.1,.65,black)
			round(m,"Rim",v(s*2.78,1.05,z),1.21,.08,steel)
			round(m,"Hub",v(s*2.83,1.05,z),.58,.08,dark)
		end
		for i=0,2 do b(m,"Express",v(.054,1.48,.34),v(s*2.72,4.15,2.04+i*.79),blue,nil,rot(.46,0,0)) end
	end
	b(m,"Bumper",v(5.42,.39,.42),v(0,1.25,-1.09),black)
	b(m,"Grille",v(2.58,.76,.11),v(0,2.28,11.06),black)
	rearDoors(m,4.71,4.14,3.69,-.96,white)
	plate(m.Lid,"EXPRESS",-1.41,4.98,-1.079,1.47,.44,blue)
	plate(m.SecondDoor,"NV   08",1.41,4.98,-1.079,1.47,.44,blue)
	return m
end

return function(kind)
	return models[kind](kind)
end
