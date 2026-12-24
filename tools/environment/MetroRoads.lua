-- Local map coordinates, +Y is up. Road widths include shoulders.
local kit=require(script.Parent.DeadCity)
local V,C,A=Vector3.new,CFrame.new,CFrame.Angles
local roads={}
function roads.new(parent,origin)
	local api={}
	local model=kit.model(parent,"Roads",origin)
	local b=kit.factory(model,origin,"Worn")
	local sequence=0
	function api.line(name,a,d,w,h,material,color,solid,tier)
		local cf=CFrame.lookAt((a+d)/2,d)
		local p=b(name,0,0,0,w,h,(d-a).Magnitude,material,color,solid,tier)
		p.CFrame=origin*cf
		return p
	end
	function api.circle(name,point,r,h,mat,color,solid)
		local p=b(name,point.X,point.Y,point.Z,h,2*r,2*r,mat,color,solid,nil,A(0,0,math.pi/2))
		p.Shape=Enum.PartType.Cylinder
		return p
	end
	function api.triangle(a,d,e,top,color)
		local u,v,w=(a-d).Magnitude,(a-e).Magnitude,(d-e).Magnitude
		if u>v and u>w then a,e=e,a elseif v>w then a,d=d,a end
		local z=(e-d).Unit
		local x=(e-a):Cross(d-a).Unit
		local y=z:Cross(x).Unit
		local height=math.abs((a-d):Dot(y))
		for i,point in {d,e} do
			local len=math.abs((point-a):Dot(z))
			if len<.02 then continue end
			local sign=i==1 and 1 or -1
			local p=b("Pavement",0,0,0,1.6,height,len,"stone",color,true,nil,nil,"WedgePart")
			p.CFrame=origin*CFrame.fromMatrix((point+a)/2+V(0,top-.8,0),x*sign,y,z*sign)
		end
	end
	function api.segment(a,d,width,kind,trim)
		sequence+=1
		local delta=d-a
		local axis=delta.Unit
		local side=axis:Cross(Vector3.yAxis).Unit
		local main=kind=="Express"
		local urban=kind=="Arterial"
		local len=delta.Magnitude
		local deck=2.35
		local lift=V(0,(sequence%5)*.002,0)
		local h=V(0,deck/2,0)
		local overlap=main and 2.2 or .65
		local p=api.line("Carriageway",a-axis*overlap-h+lift,d+axis*overlap-h+lift,width,deck,"road",main and "757576" or "85817B",true)
		p:SetAttribute("RoadClass",kind)
		local start=trim or 0
		local function strip(id,x,i,j,w,color,raised)
			local off=side*x+V(0,raised and .24 or .026,0)
			api.line(id,a+off+axis*i,a+off+axis*j,w,raised and .49 or .03,raised and "stone" or "plain",color,raised,if raised then nil else 2)
		end
		if kind=="Lane" then return end
		if main or urban then
			for _,s in {-1,1} do
				strip("Edge",s*(width/2-1.5),start,len-start,.27,"D0CEC2")
				strip("Yellow",s*(main and 2.45 or .45),start,len-start,.29,"C5A158")
				for j=start+3,len-start-6,17 do strip("Divider",s*width*.26,j,j+6,.26,"D8D3BD") end
			end
			if main and len>14 then strip("Median",0,start+1,len-start-1,3.2,"918C7F",true) end
		else
			for j=start+4,len-start-7,20 do strip("Lane",0,j,j+7,.32,"B29756") end
		end
		if trim and trim>8 and len>trim*2+18 then
			for _,k in {start+3,len-start-3} do
				for pos=-width/2+2,width/2-1,3 do strip("Zebra",pos,k-2.4,k+2.4,1.38,"C5C1B1") end
			end
		end
	end
	function api.route(points,width,kind)
		for i=1,#points-1 do
			api.segment(points[i],points[i+1],width,kind)
			if i>1 then api.circle("Bend",points[i]-V(0,1.17,0),width/2,2.3,"road","757576",true) end
		end
	end
	return api
end
return roads
