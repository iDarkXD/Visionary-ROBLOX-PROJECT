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

local oak,pine=rgb(125,85,55),rgb(157,115,74)

function models.LooseFloorboards(kind)
	local m=K.New(kind,v(4.2,.69,3.1),"Common")
	F.Tray(m,v(4.18,.52,3.06),0,oak)
	local d=move(m,v(0,.55,.51),v(85,0,0))
	for i=-2,2 do
		local loose=i==0 or i==-1
		local parent=loose and d or m
		local y=loose and .628 or .57
		b(parent,"Plank",v(4.21,.155,.591),v(0,y,i*.62),i%2==0 and pine or oak,wood)
		for _,s in sides do round(parent,"Nail",v(s*1.86,y+.085,i*.62),.075,.021,dark,"Y") end
	end
	b(d,"Notch",v(.56,.025,.09),v(.21,.711,-.87),dark)
	return m
end

function models.FalseBottom(kind)
	local m=K.New(kind,v(2.92,1.59,2.31),"Common")
	F.Tray(m,v(2.88,1.56,2.29),0,oak)
	local d=move(m,v(0,1.17,1.04),v(86,0,0))
	for i=-1,1 do b(d,"Insert",v(.87,.1,2.04),v(i*.887,1.17,0),pine,wood) end
	for _,s in sides do
		b(m,"Frame",v(.14,1.6,2.31),v(s*1.39,.8,0),dark)
		b(m,"Grip",v(.12,.13,.81),v(1.49*s,1.18,0),steel)
		b(d,"Loop",v(.056,.12,.06),v(s*.17,1.26,-.71),gold)
	end
	b(d,"Pull",v(.39,.056,.06),v(0,1.33,-.71),gold)
	plate(m,"ARCHIVE",0,.96,-1.16,1.52,.34,cream,dark,Enum.Font.Code)
	return m
end

function models.VentDuct(kind)
	local m=F.Cabinet(kind,3.14,2.14,1.44,dark,{})
	local d=move(m,v(0,2.08,-.75),v(104,0,0))
	for _,s in sides do
		b(d,"Rim",v(3.17,.17,.122),v(0,1.07+s*.98,-.72),steel)
		b(d,"Rim",v(.16,1.82,.122),v(s*1.5,1.07,-.72),steel)
		for _,t in sides do round(d,"Screw",v(s*1.48,1.07+t*.97,-.793),.088,.027,dark,"Z") end
	end
	for i=0,7 do
		b(d,"Louver",v(2.88,.07,.32),v(0,.285+i*.223,-.722),steel,nil,rot(.64,0,0))
	end
	b(d,"Tab",v(.32,.118,.111),v(.21,.098,-.817),black)
	return m
end

function models.CrackedWall(kind)
	local stone=rgb(132,126,113)
	local m=K.New(kind,v(4.2,3.6,1.1),"Common")
	b(m,"Recess",v(4.16,3.58,.14),v(0,1.8,.44),dark)
	local d=move(m,v(0,0,0),Vector3.zero,v(0,0,-.69))
	for i=0,5 do
		local x=-2.1
		for _,width in (i%2==0 and {1.4,1.4,1.4} or {.7,1.4,1.4,.7}) do
			local mid=x+width/2
			local loose=(i==2 or i==3) and math.abs(mid)<1
			b(loose and d or m,"Masonry",v(width-.035,.566,.89),v(mid,.3+i*.6,loose and -.117 or -.07),
				loose and rgb(155,143,122) or stone,Enum.Material.Concrete)
			x+=width
		end
	end
	for i,p in {v(-.18,2.21,-.575),v(-.2,1.97,-.575),v(-.075,1.75,-.575),v(-.086,1.48,-.575)} do
		b(d,"Crack",v(.041,.35,.02),p,dark,nil,rot(0,0,({-.5,.69,.15,-.31})[i]))
	end
	return m
end

return function(kind)
	return models[kind](kind)
end
