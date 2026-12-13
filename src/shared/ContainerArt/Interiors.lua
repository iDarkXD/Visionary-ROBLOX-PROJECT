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

local function door(m,w,h,d,color)
	local panel=move(m,v(-w/2,h/2,-d/2),v(0,104,0))
	b(panel,"Panel",v(w-.12,h-.12,.13),v(0,h/2,-d/2+.046),color)
	return panel
end

function models.PharmacyCabinet(kind)
	local m=F.Cabinet(kind,3.45,5.58,1.21,white,{.52,1.54,2.53,3.54,4.55})
	for i=0,3 do
		for j=-2,2 do
			local x,y=j*.57,.57+i*1.01
			if (j+i)%2==0 then
				round(m,"Jar",v(x,y+.29,0),.38,.55,cream,"Y")
				round(m,"Cap",v(x,y+.59,0),.39,.096,green,"Y")
				b(m,"Label",v(.31,.19,.03),v(x,y+.29,-.19),blue)
			else
				b(m,"Carton",v(.38,.65,.38),v(x,y+.33,0),cream)
				b(m,"Band",v(.38,.12,.035),v(x,y+.49,-.2),red)
			end
		end
	end
	for _,s in sides do
		local d=move(m,v(1.68*s,2.52,-.63),v(0,-98*s,0))
		if s>0 then d.Name="SecondDoor" end
		for _,t in sides do
			b(d,"Rail",v(.105,4.53,.12),v(.84*s+.77*t,2.48,-.6),green)
			b(d,"Rail",v(1.62,.105,.12),v(.84*s,2.48+t*2.22,-.6),green)
		end
		b(d,"Glass",v(1.49,4.34,.04),v(.84*s,2.48,-.58),rgb(142,191,175),Enum.Material.SmoothPlastic).Transparency=.8
		pull(d,v(.12*s,2.44,-.71),.64,dark,true)
	end
	plate(m,"+   PHARMACY",0,5.14,-.6,3.4,.7,green)
	b(m,"Base",v(3.4,.28,.14),v(0,.14,-.57),green)
	return m
end

function models.SchoolLocker(kind)
	local m=F.Cabinet(kind,1.89,5.95,1.83,blue,{.63,4.6})
	local d=door(m,1.89,5.95,1.83,rgb(79,133,162))
	for _,y in {.43,4.87} do for i=0,3 do
		b(d,"Slot",v(1.14,.065,.034),v(0,y+i*.166,-.951),dark)
		b(d,"Blade",v(1.18,.047,.065),v(0,y+.049+i*.166,-.96),blue)
	end end
	plate(d,"B  /  24",0,4.29,-.958,1.09,.39,cream,black)
	pull(d,v(.61,2.85,-1.014),.63,steel,true)
	round(d,"Dial",v(.61,2.23,-1.027),.23,.17,black,"Z")
	b(d,"Sticker",v(.49,.34,.024),v(-.34,1.52,-.957),gold,nil,rot(0,0,-.22))
	b(m,"Hook",v(.095,.46,.22),v(0,4.31,.64),dark)
	return m
end

function models.WashingMachine(kind)
	local m=K.New(kind,v(3,3.45,2.81),"Common")
	b(m,"Housing",v(2.96,3.34,2.69),v(0,1.69,.035),white)
	b(m,"Top",v(3.06,.13,2.87),v(0,3.382,0),cream)
	b(m,"Controls",v(2.9,.58,.14),v(0,2.99,-1.35),steel)
	b(m,"Dispenser",v(.93,.43,.16),v(.91,2.99,-1.4),white)
	round(m,"Dial",v(.12,3,-1.46),.4,.17,dark,"Z")
	plate(m,"0 : 26",-.84,3,-1.47,1.02,.33,black,rgb(128,212,174),Enum.Font.Code)
	round(m,"Drum",v(0,1.52,-1.34),1.97,.13,dark,"Z")
	round(m,"Inset",v(0,1.52,-1.42),1.53,.04,black,"Z")
	local d=move(m,v(-1,1.52,-1.49),v(0,108,0))
	round(d,"Bezel",v(0,1.52,-1.5),2.09,.17,steel,"Z")
	round(d,"Seal",v(0,1.52,-1.61),1.72,.092,dark,"Z")
	round(d,"Porthole",v(0,1.52,-1.68),1.39,.09,rgb(48,75,86),"Z")
	b(d,"Handle",v(.13,.46,.14),v(.93,1.52,-1.64),cream)
	b(m,"Kickplate",v(2.87,.18,.12),v(0,.13,-1.32),steel)
	return m
end

function models.ElectricalPanel(kind)
	local m=F.Cabinet(kind,1.91,2.68,.66,steel,{})
	local d=door(m,1.91,2.68,.66,rgb(105,120,128))
	plate(d,"!   POWER",0,1.82,-.371,1.42,.49,gold,black)
	plate(d,"NV    12-B",0,1.38,-.371,1.25,.21,dark,cream,Enum.Font.Code)
	for i=0,3 do b(d,"Vent",v(.96,.048,.04),v(0,.34+i*.14,-.369),dark) end
	pull(d,v(.73,1.08,-.443),.46,black,true)
	for _,s in sides do
		for j=0,4 do
			local y=.47+j*.44
			b(m,"Switch",v(.59,.35,.18),v(.39*s,y,.03),dark)
			b(m,"Toggle",v(.26,.15,.16),v(.39*s,y,-.11),j==4 and red or white)
		end
	end
	return m
end

function models.OfficeFilingCabinet(kind)
	local m=F.Cabinet(kind,2.11,4.72,2.56,steel,{})
	for i=0,3 do
		local y=.66+i*1.13
		local tray=move(m,v(0,y,0),Vector3.zero,v(0,0,-(.35+i*.5)))
		tray.Name=i==0 and "Lid" or "Drawer"..(i+1)
		F.Tray(tray,v(1.83,.8,2.29),y-.47,dark)
		b(tray,"Face",v(1.96,1.06,.12),v(0,y,-1.26),rgb(156,151,130))
		plate(tray,({"S - Z","M - R","G - L","A - F"})[i+1],0,y+.19,-1.344,.86,.245,cream,dark,Enum.Font.Code)
		pull(tray,v(0,y-.187,-1.4),.78,dark)
		for j=-2,2 do
			b(tray,"File",v(1.56,.85,.085),v(0,y,.34*j),j%2==0 and cream or gold)
		end
	end
	return m
end

function models.HotelMinibar(kind)
	local walnut=rgb(105,68,49)
	local m=F.Cabinet(kind,2.31,2.66,2.16,walnut,{1.29})
	local d=door(m,2.31,2.66,2.16,dark)
	b(d,"Inset",v(1.97,2.27,.044),v(0,1.33,-1.12),walnut,wood)
	plate(d,"MINI  BAR",0,1.77,-1.16,1.34,.36,black,gold)
	pull(d,v(.81,1.16,-1.22),.61,gold,true)
	for j=-1,1 do
		local x=j*.53
		round(m,"Bottle",v(x,.51,-.33),.38,.81,green,"Y")
		round(m,"Neck",v(x,1,-.33),.18,.27,gold,"Y")
		round(m,"Can",v(x,1.71,-.33),.39,.71,j==0 and gold or red,"Y")
	end
	return m
end

function models.MorgueDrawer(kind)
	local m=F.Cabinet(kind,3.3,2.21,6.63,steel,{})
	local d=move(m,v(0,1,0),Vector3.zero,v(0,0,-3.78))
	F.Tray(d,v(2.95,.26,6.4),.39,white)
	b(d,"Front",v(3.18,2.08,.17),v(0,1.11,-3.29),dark)
	b(d,"Panel",v(2.98,1.91,.11),v(0,1.11,-3.4),steel)
	pull(d,v(0,1.01,-3.53),1.29,black)
	plate(d,"M   /   06",0,1.67,-3.47,1.24,.29,cream,dark,Enum.Font.Code)
	for _,s in sides do
		b(d,"Latch",v(.21,.48,.14),v(1.26*s,1.1,-3.52),dark)
		b(d,"Rail",v(.12,.18,6.12),v(1.32*s,.32,0),steel)
	end
	return m
end

return function(kind)
	return models[kind](kind)
end
