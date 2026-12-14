-- Edit-only layer, applied after TownUrban. Retain original parts and settings for removal.
local S=require(script.Parent.StreetKit)
local V,C,R=Vector3.new,CFrame.new,S.rotate
local Weather={}
local buildings={House=true,Clinic=true,Library=true,TownHall=true,Refuge=true,
	GeneralStore=true,Missions=true,Gym=true,Arcade=true,MainGate=true,Canteen=true,
	Workshop=true,Chapel=true,Armory=true}
local function ivy(seed)
	local rng=Random.new(seed)
	local function rand(a,b) return rng:NextNumber(a,b) end
	return S.template("Creeper",function(p,bar)
		local longest=rng:NextInteger(-2,2)
		for stem=-2,2 do
			local count=stem==longest and 23 or rng:NextInteger(4,21)
			local drift=rand(-.68,.68)
			local last=V(stem*.59,0,-.16)
			for i=1,count do
				local tip=V(stem*.59+drift*i/count+.27*math.sin(i*.58+stem),-i*.41,rand(.035,.2))
				bar("shade",last,tip,.055)
				local side=i%2==0 and -1 or 1
				local branch=tip+V(side*rand(.28,.76),rand(-.3,.17),rand(.08,.29))
				bar("shade",tip,branch,.041)
				for j=1,2 do
					local size=rand(.22,.51)*(i>count-3 and .66 or 1)
					local cf=C(j==1 and branch or tip)*R(rand(-31,31),rand(-43,43),side*rand(18,66))
					local kind=j==1 and (i%4==0 and "sage" or "leaf") or "shade"
					p(kind,cf*R(0,0,42),size*.74,size*.76,.046)
					if i%2==0 then
						p(kind,cf*C(-size*.36,.09,.06)*R(18,29,-14),size*.54,size*.6,.045)
					end
				end
				last=tip
			end
		end
	end)
end

local function damp()
	local rng=Random.new(76)
	return S.template("Runoff",function(p)
		for i=1,32 do
			local x=rng:NextNumber(-1.65,1.65)
			local h=rng:NextNumber(.2,.76)+(i%5==0 and rng:NextNumber(.44,2.5) or 0)
			p("silt",C(x,-h/2,0),h>1 and .06 or rng:NextNumber(.09,.31),h,.043)
		end
	end)
end

local function vent()
	return S.template("AirReturn",function(p)
		p("grout",C(0,0,0),2.35,1.03,.135)
		p("ink",C(0,0,.075),2.17,.89,.045)
		for i=-2,2 do p("steel",C(0,i*.155,.12)*R(22,0,0),2.09,.086,.13) end
		p("grout",C(0,0,.18),.085,.96,.06)
	end)
end

local function fallout()
	local rng=Random.new(608)
	return S.template("WallFoot",function(p)
		for i=1,29 do
			local x=rng:NextNumber(-2.3,2.3)
			local z=.08+2*rng:NextNumber()^2
			local d=rng:NextNumber(.09,.42)
			local cf=C(x,.022,z)*R(4,rng:NextNumber(0,180),rng:NextNumber(-9,9))
			if i%3==0 then
				p("russet",cf,d*.48,.043,d)
			else
				p(i%2==0 and "mortar" or "grout",cf,d,d*.35,d*.64)
			end
		end
	end)
end

-- Resolve each clump against the wall grid. The old leaves have random tilt.
local function clumps(original,axis)
	local groups={}
	while #original>0 do
		local cluster={table.remove(original)}
		local start=cluster[1]
		local normal=axis:VectorToObjectSpace(start.CFrame.ZVector)
		local yaw=math.round(math.atan2(normal.X,normal.Z)/(math.pi/2))*90
		local cf=C(start.Position)*axis.Rotation*R(0,yaw,0)
		local minX,maxX,top,bottom=0,0,0,0
		local j=1
		while j<=#cluster do
			local pt=cluster[j]
			local v=cf:PointToObjectSpace(pt.Position)
			minX,maxX=math.min(minX,v.X),math.max(maxX,v.X)
			top,bottom=math.max(top,v.Y+pt.Size.Y/2),math.min(bottom,v.Y-pt.Size.Y/2)
			for i=#original,1,-1 do
				local other=original[i]
				if (other.Position-pt.Position).Magnitude<6 and other.CFrame.ZVector:Dot(cf.ZVector)>.84
					and math.abs(cf:PointToObjectSpace(other.Position).Z)<.45 then
					table.insert(cluster,table.remove(original,i))
				end
			end
			j+=1
		end
		table.insert(groups,{cf*C((minX+maxX)/2,top,0),math.clamp((top-bottom)/9.43,.52,1.48)})
	end
	return groups
end

local function original(obj,key)
	local value=obj:GetAttribute("WeatherBase"..key)
	if value==nil then return obj[key] end
	return value
end
local keys={"Transparency","Color","Brightness","Material","CastShadow"}
function Weather.Remove(town)
	local old=town:FindFirstChild("Weathering")
	if not old then return end
	assert(old:GetAttribute("Builder")=="TownWeathering")
	for _,obj in town:GetDescendants() do
		if obj:GetAttribute("WeatherSource") then
			for _,key in keys do
				local attr="WeatherBase"..key
				local value=obj:GetAttribute(attr)
				if value~=nil then
					obj[key]=key=="Material" and Enum.Material[value] or value
					obj:SetAttribute(attr,nil)
				end
			end
			obj:SetAttribute("WeatherSource",nil)
		end
	end
	old:Destroy()
end

function Weather.Install(town)
	local root=Instance.new("Model")
	root.Name="Weathering"
	root.WorldPivot=town.Square.Fountain:GetPivot()
	root:SetAttribute("Builder","TownWeathering")
	local changes={}
	local function set(obj,key,value) table.insert(changes,{obj,key,value}) end
	local vines={ivy(28),ivy(121),ivy(438)}
	local marks,grille,chips=damp(),vent(),fallout()
	marks.silt.Transparency=.76
	local function add(group,cf,k)
		local seed=math.round(cf.X+cf.Z)
		S.place(vines[1+seed%3],group,cf,k)
	end
	for _,m in town:GetChildren() do
		if not buildings[m.Name] then continue end
		local group=Instance.new("Folder")
		group.Name,group.Parent=m.Name,root
		local ref=m:FindFirstChild("Walls",true) or m:FindFirstChild("Floor",true)
		local old={}
		if m.Name=="Refuge" then
			local garden=town.UrbanDetail.Gardens
			local oak=m:FindFirstChild("Oak",true)
			local soil=m:FindFirstChild("Soil",true)
			if oak and soil then
				S.place(garden.OldOak,group,oak:GetPivot(),oak:GetScale())
				set(oak.Trunk,"Transparency",1)
				set(oak.Leaves,"Transparency",1)
				for i=1,9 do
					local feet=soil.CFrame*C(0,soil.Size.Y/2,0)*R(0,137*i,0)*C(0,0,3+i%3)
					S.place(garden.Understory,group,feet,.9)
					S.place(garden.LeafFall,group,feet,1.05)
				end
			end
		end
		for _,p in m:GetDescendants() do
			if p:IsA("PointLight") and (p.Parent.Name=="Bulb" or p.Parent.Name=="Chandelier") and not p.Parent:HasTag("NightLight") then
				set(p,"Color",Color3.fromHex(m.Name=="Clinic" and "F6F2DE" or "FFDBAE"))
				set(p,"Brightness",original(p,"Brightness")*.72)
			end
			if not p:IsA("BasePart") then continue end
			if p.Name=="Ivy" and ref then
				table.insert(old,p)
				set(p,"Transparency",1)
			elseif p.Name=="Bar" and p.Material==Enum.Material.Wood and p.Size.Z<.45 then
				set(p,"CastShadow",true)
			elseif p.Name=="Walls" and p:IsA("Part") and p.Size.Y>5 and p.Size.X>=3.7 then
				local h,w,d=p.Size.Y,p.Size.X,p.Size.Z
				local side=C(0,h/2,d/2+.012)
				local inside=C(0,h/2,-d/2-.012)*R(0,180,0)
				if m.Name=="Refuge" then
					local cf=p.CFrame*side
					local seed=math.round(cf.X*4+cf.Z)
					local inward=(m.Floor.Position-p.Position):Dot(p.CFrame.ZVector)>0
					local foot=p.CFrame*(inward and side or inside)
					local y=m.Floor.Position.Y+m.Floor.Size.Y/2-foot.Y
					S.place(chips,group,foot*C(0,y,.08))
					if seed%2==0 then
						S.place(town.UrbanDetail.Gardens.Understory,group,foot*C(.4,y,.52),.68)
					end
					S.place(marks,group,cf*C(-.38,-.04,0))
					if seed%3~=1 then
						local k=math.min(1.35,(h-.22)/9.43)
						add(group,cf*C(.14,.03,.085),k)
						if w>6 then add(group,cf*C(-w*.31,.02,.086),k*.56) end
					end
					if seed%2==0 then add(group,p.CFrame*inside*C(.32,0,.08),math.min(1,h/10)) end
				elseif math.abs(d-1.2)<.02 and h>8 and w>6 then
					local cf=p.CFrame*inside
					if w>14 then
						S.place(grille,group,cf*C(w*.23,-3,.04))
						S.place(marks,group,cf*C(-w*.36,-1.62,.015),.74)
					end
					S.place(marks,group,p.CFrame*side*C(w*.23,-1.28,.015),.8)
				end
			end
		end
		if #old>0 then
			for _,data in clumps(old,ref.CFrame) do add(group,data[1],data[2]) end
		end
	end
	for _,p in town.Square:GetChildren() do
		if p.Name=="Flagstones" and p:IsA("UnionOperation") then
			local tone=original(p,"Color").R
			set(p,"Color",Color3.new(tone*.817,tone*.796,tone*.744))
			set(p,"Material",Enum.Material.Concrete)
		elseif p.Name=="Bed" and p:IsA("BasePart") then
			set(p,"Color",Color3.fromHex("514F46"))
		end
	end
	Weather.Remove(town)
	for _,ch in changes do
		local obj,key,val=unpack(ch)
		obj:SetAttribute("WeatherSource",true)
		obj:SetAttribute("WeatherBase"..key,key=="Material" and obj.Material.Name or obj[key])
		obj[key]=val
	end
	root.Parent=town
	return root
end
return Weather
