local S=require(script.Parent.StreetKit)
local C,V,R=CFrame.new,Vector3.new,S.rotate
local function furniture(square,parent)
	local back=S.template("SlattedBack",function(p,bar)
		for _,x in {-2.6,2.6} do
			bar("steel",V(x,-.56,-.6),V(x,2.28,-1.14),.18)
			bar("steel",V(x,.7,-.76),V(x,.7,.71),.14)
			bar("steel",V(x,.7,.71),V(x,.14,.71),.14)
			for i=1,3 do p("zinc",C(x,.6+i*.47,-.66-i*.09),.092,.09,.12) end
		end
		for i=1,3 do
			p(i==2 and "timber" or "faded",C(0,.6+i*.47,-.75-i*.09)*R(-11,0,0),6.9,.39,.17)
		end
	end)
	for _,b in square:GetDescendants() do
		if b.Name=="Bench" and b:FindFirstChild("Seat") then S.place(back,parent,b.Seat.CFrame) end
	end
	local rim=S.template("Overflow",function(p)
		p("patina",C(0,-1.29,1.49),2.76,1.45,.19)
		for i=-3,3 do p("steel",C(.32*i,-1.29,1.62),.13,.94,.07) end
		for _,x in {-1.2,1.2} do
			p("iron",C(x,-1.28,1.63),.16,.16,.09)
			p("patina",C(x,-1.83,1.49),.11,.96,.06)
		end
	end)
	local ledge=S.template("Limestone",function(p)
		for i=-3,3 do
			local h=.32+(i*i%5)*.23
			p("lichen",C(i*.79,-.55-h*.5,1.49),.73,h,.1)
		end
	end)
	local f=square.Fountain
	for _,edge in f:GetChildren() do
		if edge.Name=="RimTop" then
			local cf=edge.CFrame
			local angle=math.atan2(cf.ZVector.X,cf.ZVector.Z)
			if math.abs(math.sin(angle*2))<.1 then S.place(rim,parent,cf)
			else S.place(ledge,parent,cf) end
		end
	end
end

local function market(square,parent,changes)
	local stall=S.template("Merchant",function(p,bar)
		p("enamel",C(0,3.12,2.87),8.6,1.26,.19,true).Name="Board"
		p("amber",C(0,2.53,2.985),8.57,.064,.045)
		for _,x in {-3.54,3.54} do
			bar("steel",V(x,3.65,2.87),V(x,4.4,2.71),.08)
			p("iron",C(x,3.58,2.99),.11,.11,.07)
		end
		for _,x in {-5.98,5.98} do
			p("steel",C(x,-2.87,.8),.61,.75,.61)
			p("steel",C(x,2.68,.8),.62,.22,.62)
			bar("timber",V(x,2.26,.8),V(x,4.49,-1.48),.21)
		end
		for i=-2,2 do
			p("faded",C(i*2.21,.29,1.25),2.12,.32,.146)
			p("timber",C(i*2.21,.29,-.67),2.12,.32,.146)
			p("timber",C(i*2.21-.99,.29,.29),.11,.31,1.77)
		end
		p("timber",C(5.42,.29,.29),.11,.31,1.77)
		p("oak",C(0,-1.91,.9),11.24,.28,.2)
		for i=-2,2 do p("iron",C(i*2,-1.89,1.04),.13,.13,.08) end
	end)
	local goods={"ORCHARD","FIELD SUPPLIES","DRY GOODS","PROVISIONS","SALVAGE","TEXTILES"}
	local hues={"94573A","5D6543","735344","8D753D","464E45","796955"}
	local produce=S.template("Harvest",function(p)
		for i=-2,2 do
			for j=1,5 do
				local a=math.rad(j*72)
				p(i%2==0 and "russet" or "leaf",C(i*2.21+.46*math.sin(a),j==5 and .78 or .48,.29+.44*math.cos(a)),.73,.73,.73).Shape=Enum.PartType.Ball
			end
		end
	end)
	local stalls=square.Market:GetChildren()
	table.sort(stalls,function(a,b) return a.Counter.Position.X<b.Counter.Position.X end)
	for i,s in stalls do
		local cf=s.CounterTop.CFrame
		local unit=S.place(stall,parent,cf)
		local n=(i-1)%#goods+1
		S.label(unit.Board,goods[n],"bone")
		for _,item in s:GetChildren() do
			if item.Name=="Awning" then
				local x=cf:PointToObjectSpace(item.Position).X
				changes(item,"Color",Color3.fromHex(math.abs(math.abs(x)-2.7)<.4 and "B7AA88" or hues[n]))
			elseif item.Name=="Goods" then
				if n==1 and item.Position.Y<cf.Y+1.55 then changes(item,"Transparency",1)
				else changes(item,"Color",Color3.fromHex(hues[math.floor(math.abs(item.Position.X))%6+1])) end
			end
		end
		if n==1 then S.place(produce,parent,cf) end
	end
end

return {Furniture=furniture,Market=market}

