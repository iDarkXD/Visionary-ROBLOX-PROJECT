local K = require(script.Parent.Kit)
local F = require(script.Parent.Fixtures)
local v, b, rgb = Vector3.new, K.Block, Color3.fromRGB
local dark, steel, cream, gold = K.Dark, K.Steel, K.Cream, K.Gold
local models = {}

local glow = Enum.Material.Neon
local mint, black = rgb(92,224,181),rgb(20,27,32)
function models.ServerRack(kind)
	local frame=rgb(53,66,76)
	local m=F.Cabinet(kind,2.78,6.11,2.48,frame,{})
	local door=K.Moving(m,v(-1.34,3,-1.24),v(0,104,0))
	for _,s in {-1,1} do
		b(door,"Post",v(.13,6.06,.11),v(s*1.31,3.055,-1.22),black)
		b(door,"Crossbar",v(2.5,.26,.12),v(0,3.055+s*2.9,-1.22),black)
	end
	local panel=b(door,"SmokedGlass",v(2.5,5.59,.038),v(0,3.04,-1.22),rgb(75,100,117),Enum.Material.SmoothPlastic)
	panel.Transparency=.76
	K.Plate(door,"NODE    /    04",0,5.94,-1.3,1.26,.21,black,cream,Enum.Font.Code)
	F.Pull(door,v(1.29,3.1,-1.33),.85,steel,true)
	for i=0,9 do
		local y=.58+i*.55
		b(m,"Server",v(2.4,.49,1.92),v(0,y,-.1),i%3==0 and steel or frame)
		b(m,"AirIntake",v(1.22,.27,.06),v(-.48,y,-1.08),black)
		for n=0,2 do
			b(m,"Link",v(.082,.067,.035),v(.4+n*.17,y+.045,-1.11),(n+i)%4==0 and gold or mint,glow)
		end
		b(m,"Bay",v(.54,.055,.038),v(.57,y-.1,-1.095),black)
	end
	return m
end

function models.VendingMachine(kind)
	local red=rgb(166,44,40)
	local m=F.Cabinet(kind,3.65,6.17,2.63,red,{})
	local door=K.Moving(m,v(-1.79,3,-1.37),v(0,98,0))
	b(door,"Front",v(3.57,6.04,.13),v(0,3.09,-1.31),red)
	K.Plate(door,"S U R G E",0,5.56,-1.39,3.12,.67,cream,red)
	b(door,"Window",v(2.43,3.57,.075),v(-.42,3.32,-1.417),black)
	local flavors={rgb(237,99,46),rgb(77,169,175),gold,rgb(108,147,78)}
	for i=0,3 do
		local y=1.72+i*.84
		b(door,"Shelf",v(2.26,.06,.19),v(-.42,y,-1.49),steel)
		for j=0,4 do
			local x=-1.31+j*.448
			local pos=v(x,y+.35,-1.5)
			F.Round(door,"Can",pos,.33,.583,flavors[(i+math.floor(j/3))%4+1],"Y")
			F.Round(door,"Rim",pos+v(0,.29,0),.31,.045,steel,"Y")
			b(door,"Label",v(.16,.09,.023),pos-v(0,0,.166),cream,nil,CFrame.Angles(0,0,-.45))
		end
	end
	b(door,"Panel",v(.64,2.47,.075),v(1.27,3.52,-1.42),dark)
	K.Plate(door,"1.50",1.27,4.44,-1.48,.53,.24,black,mint,Enum.Font.Code)
	for i=0,2 do for j=-1,1 do
		b(door,"Key",v(.115,.14,.06),v(1.27+j*.17,4-i*.21,-1.48),steel)
	end end
	b(door,"Slot",v(.48,.12,.09),v(1.27,2.87,-1.49),black)
	local flap=Instance.new("Model")
	flap.Parent=door
	flap.Name="Dispenser"
	b(door,"Chute",v(2.58,.79,.094),v(-.23,.86,-1.43),black)
	b(flap,"Flap",v(2.36,.52,.055),v(-.23,.92,-1.51),dark)
	K.Plate(flap,"PUSH",-.23,.94,-1.56,.71,.2,dark,cream)
	return m
end

function models.CashRegister(kind)
	local body=rgb(181,180,153)
	local m=K.New(kind,v(2.42,1.88,1.95),"Common")
	local till=K.Moving(m,v(0,.26,0),Vector3.zero,v(0,0,-1.28))
	F.Tray(till,v(2.19,.32,1.76),.075,dark)
	for i=-2,2 do
		b(till,"Separator",v(.038,.21,1.57),v(i*.36,.23,0),steel)
	end
	b(till,"Face",v(2.34,.39,.13),v(0,.25,-.91),body)
	F.Round(till,"Lock",v(0,.25,-1),.14,.05,dark,"Z")
	b(m,"Base",v(2.4,.13,1.86),v(0,.065,0),dark)
	b(m,"Console",v(2.4,.43,1.92),v(0,.655,0),body)
	b(m,"Printer",v(2.33,.46,.68),v(0,1.04,.55),body)
	b(m,"Receipt",v(.44,.36,.025),v(-.72,1.4,.48),cream,nil,CFrame.Angles(.22,0,0))
	b(m,"Post",v(.13,.5,.13),v(.54,1.44,.62),dark)
	b(m,"Display",v(1.13,.45,.25),v(.54,1.76,.62),dark)
	K.Plate(m,"  0.00",.54,1.76,.48,.99,.32,black,mint,Enum.Font.Code)
	for i=0,3 do for j=0,6 do
		b(m,"Key",v(.217,.11,.19),v(-.885+j*.292,.91,-.73+i*.242),j==6 and (i==0 and gold or dark) or (j<3 and steel or cream))
	end end
	return m
end

return function(kind)
	return models[kind](kind)
end
