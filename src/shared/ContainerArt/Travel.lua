local K = require(script.Parent.Kit)
local F = require(script.Parent.Fixtures)
local v, b, rgb = Vector3.new, K.Block, Color3.fromRGB
local dark, steel, cream, gold = K.Dark, K.Steel, K.Cream, K.Gold
local models = {}

local canvas=Enum.Material.Fabric
local plastic=Enum.Material.SmoothPlastic
function models.Suitcase(kind)
	local leather, strap=rgb(121,65,45),rgb(69,43,33)
	local m=K.New(kind,v(3.18,1.11,2),"Common")
	F.Tray(m,v(3.12,.61,1.96),0,leather)
	local lid=K.Moving(m,v(0,.62,.99),v(106,0,0))
	b(lid,"Seam",v(3.14,.065,1.99),v(0,.62,0),strap)
	b(lid,"Top",v(3.12,.43,1.96),v(0,.857,0),leather)
	for _,s in {-1,1} do
		b(lid,"Belt",v(.19,.046,2.01),v(s*.96,1.084,0),strap)
		for _,t in {-1,1} do
			b(m,"Belt",v(.19,.62,.048),v(s*.96,.31,t*.99),strap)
			b(lid,"Belt",v(.19,.47,.048),v(s*.96,.858,t*.99),strap)
			b(lid,"Guard",v(.24,.19,.24),v(s*1.46,1,t*.88),gold)
			b(m,"Guard",v(.24,.19,.24),v(s*1.46,.097,t*.88),gold)
		end
		b(lid,"Catch",v(.24,.28,.06),v(s*.96,.615,-1.04),gold)
	end
	F.Pull(m,v(0,.38,-1.06),1,strap)
	local tag=b(lid,"BaggageTag",v(.93,.032,.49),v(.13,1.09,-.21),cream,nil,CFrame.Angles(0,.32,0))
	K.Stencil(tag,Enum.NormalId.Top,"GYE   17",dark,Enum.Font.Code)
	return m
end

function models.FishingCooler(kind)
	local blue, trim=rgb(40,125,161),rgb(32,84,112)
	local m=K.New(kind,v(2.99,1.84,1.89),"Common")
	F.Tray(m,v(2.88,1.39,1.79),.06,blue)
	b(m,"Base",v(2.8,.13,1.75),v(0,.065,0),trim,plastic)
	local d=K.Moving(m,v(0,1.46,.92),v(104,0,0))
	b(d,"Seal",v(2.97,.086,1.87),v(0,1.46,0),trim)
	b(d,"Cap",v(3.04,.32,1.92),v(0,1.65,0),cream,plastic)
	for _,s in {-1,1} do
		b(m,"Grip",v(.19,.19,.98),v(1.51*s,1.21,0),cream)
		b(d,"Latch",v(.22,.51,.11),v(.98*s,1.38,-.96),dark)
		b(d,"Clip",v(.25,.1,.14),v(.98*s,1.24,-.98),steel)
		F.Round(d,"CupRing",v(s*1,1.82,.32),.56,.045,steel,"Y")
		F.Round(d,"Inset",v(s*1,1.846,.32),.47,.021,trim,"Y")
	end
	K.Plate(m,"COLD   /   24",0,.86,-.91,1.51,.32,trim)
	F.Round(m,"Drain",v(1.15,.31,-.93),.18,.12,cream,"Z")
	return m
end

function models.AbandonedBackpack(kind)
	local olive, light, trim=rgb(97,108,72),rgb(137,144,96),rgb(57,64,45)
	local m=K.New(kind,v(2.17,2.59,1.54),"Common")
	local d=K.Moving(m,v(0,2.04,.55),v(102,0,0))
	b(m,"Pack",v(1.7,1.98,1.12),v(0,1.04,.07),olive,canvas)
	b(m,"Base",v(1.79,.25,1.22),v(0,.13,.07),trim,canvas)
	b(m,"Opening",v(1.46,.03,.96),v(0,2.035,.07),dark)
	b(d,"Flap",v(1.8,.37,1.26),v(0,2.12,.03),light,canvas)
	b(d,"Apron",v(1.74,.57,.14),v(0,1.89,-.58),light,canvas)
	b(m,"Pouch",v(1.46,.91,.37),v(0,.83,-.62),olive,canvas)
	b(m,"Zip",v(1.42,.06,.04),v(0,1.14,-.818),trim)
	b(m,"Tab",v(.078,.19,.041),v(-.46,1.063,-.85),gold)
	for _,s in {-1,1} do
		b(m,"SidePocket",v(.34,1.1,.92),v(s*.93,.72,.03),light,canvas)
		b(m,"Drawcord",v(.36,.1,.94),v(s*.93,1.18,.03),trim)
		b(m,"Shoulder",v(.23,1.86,.21),v(s*.5,1.15,.72),trim,canvas,CFrame.Angles(.15,0,s*.13))
		b(d,"Belt",v(.16,.06,1.29),v(s*.55,2.32,.035),trim,canvas)
		b(d,"Strap",v(.16,.83,.068),v(s*.55,1.96,-.68),trim,canvas)
		b(d,"Clasp",v(.23,.23,.09),v(s*.55,1.65,-.72),dark)
		b(d,"Grip",v(.08,.25,.08),v(s*.26,2.43,0),trim)
		for i=0,2 do b(m,"Webbing",v(.52,.076,.035),v(s*.38,.52+.195*i,-.82),light,canvas) end
	end
	b(d,"Handle",v(.58,.09,.09),v(0,2.54,0),trim)
	K.Plate(d,"N V",0,1.91,-.66,.57,.28,trim,gold)
	return m
end

return function(kind)
	return models[kind](kind)
end
