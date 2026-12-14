-- Studio-only finish layer. All dimensions are relative to the original room shell.
local Kit=require(script.Parent.TownKit)
local C,V=CFrame.new,Vector3.new
local Finish={}
local oak={"4D4034","5A4B3C","615241","695947","70604D"}
local ash={"756F61","7A7569","807B6E","868173","8A867B"}
local rooms={House=oak,Library=oak,Canteen=oak,GeneralStore=oak,Gym=oak,Clinic=ash}
local function piece(parent,name,cf,size,mat,hex)
	local p=Instance.new("Part")
	p.Name=name
	p.Anchored=true
	p.CanCollide,p.CanTouch,p.CanQuery,p.CastShadow=false,false,false,false
	p.Material,p.Color=mat,Color3.fromHex(hex)
	p.Size,p.CFrame,p.Parent=size,cf,parent
	return p
end

-- Consolidate boards of a matching finish into one renderable per tone.
local function painter(model)
	local bins={}
	local function paint(name,cf,w,h,d,mat,hex)
		local key=name..hex
		if not bins[key] then bins[key]=Instance.new("Model") end
		return piece(bins[key],name,cf,V(w,h,d),mat,hex)
	end
	local function finish()
		for _,bin in bins do
			local parts=bin:GetChildren()
			if #parts>1 then
				local u=Kit.Join(bin,parts[1].Name,Enum.RenderFidelity.Precise)
				u.CastShadow=false
				u.Parent=model
			else parts[1].Parent=model end
			bin:Destroy()
		end
	end
	return paint,finish
end

local function floor(size,palette)
	local tile=palette==ash
	local m=Instance.new("Model")
	m.Name=tile and "Limestone" or "OakFloor"
	m.WorldPivot=CFrame.identity
	local paint,finish=painter(m)
	local rng=Random.new(math.floor(size.X*100))
	local width,depth=size.X-2.12,size.Z-2.12
	local rows=math.round(depth/(tile and 2.65 or .79))
	local pitch=depth/rows
	local gap=tile and .026 or .021
	local mat=tile and Enum.Material.Limestone or Enum.Material.Wood
	piece(m,"Joint",C(0,-.005,0),V(width,.04,depth),Enum.Material.Concrete,tile and "45483E" or "281F19")
	for row=1,rows do
		local z=(row-.5)*pitch-depth/2
		local x=-width/2
		while x<width/2-.001 do
			local length=tile and width/math.round(width/2.65) or rng:NextNumber(6,11)
			if not tile and x==-width/2 then length=rng:NextNumber(2.1,9) end
			if width/2-x-length<1.75 then length=width/2-x end
			local mid=x+length/2
			local edge=math.min(width/2-math.abs(mid),depth/2-math.abs(z))
			local tone=math.clamp(math.round(rng:NextNumber(2,4.6)-(edge<1.4 and 1 or 0)),1,5)
			local y=.023+rng:NextNumber(-.002,.002)
			paint("Surface",C(mid,y,z),length-gap,.052,pitch-gap,mat,palette[tone])
			if not tile and x>-width/2+.1 and row%3==1 then
				for _,dz in {-.21,.21} do
					paint("Recess",C(x+.13,.039,z+dz),.051,.036,.051,Enum.Material.Metal,"3D352D")
				end
			end
			if not tile and rng:NextNumber()<.28 then
				local px=x+rng:NextNumber(.23,length-.23)
				local pz=z+rng:NextNumber(-.22,.22)
				for j=1,rng:NextInteger(1,3) do
					local l=math.min(rng:NextNumber(.16,1.5),2*math.min(px-x,x+length-px)-.04)
					paint("WornGrain",C(px,.043,pz+j*.037)*CFrame.Angles(0,math.rad(rng:NextNumber(-2,2)),0),l,.026,.022,mat,"77634E")
				end
			end
			x+=length
		end
	end
	finish()
	return m
end

local function lining(building,floorPart,clinic)
	local model=Instance.new("Model")
	model.Name="WallFinish"
	model.WorldPivot=CFrame.identity
	local paint,finish=painter(model)
	local floorCF=floorPart.CFrame*C(0,floorPart.Size.Y/2,0)
	for _,wall in building:GetDescendants() do
		if wall.Name=="Frame" and wall:IsA("Part") and wall.Size.X>4 and math.abs(wall.Size.Y-.6)<.01 and math.abs(wall.Size.Z-1.7)<.01 then
			local head=floorCF:ToObjectSpace(wall.CFrame)
			local sill=head*C(0,-head.Y,0)
			paint("Threshold",sill*C(0,.018,0),wall.Size.X-1.35,.084,1.62,Enum.Material.Wood,"544536")
			paint("ThresholdLip",sill*C(0,.044,-.77),wall.Size.X-1.35,.053,.16,Enum.Material.Metal,"716856")
		end
		if wall.Name~="Walls" or not wall:IsA("Part") or math.abs(wall.Size.Z-1.2)>.01 then continue end
		local cf=floorCF:ToObjectSpace(wall.CFrame)
		local bottom=cf.Y-wall.Size.Y/2
		local top=cf.Y+wall.Size.Y/2
		local w=wall.Size.X
		if top<1.7 or w<.4 then continue end
		local face=cf*C(0,-cf.Y,-wall.Size.Z/2)
		local rng=Random.new(math.round(cf.X*73+cf.Z*161+w*17))
		local height=math.min(top-.35,clinic and 2.68 or 1.94)
		local trim=clinic and "434E47" or "41372C"
		local body=clinic and "858D81" or "716756"
		if building.Name=="House" then body="554A3D" end
		if clinic or building.Name=="GeneralStore" then
			-- A plaster lining on the room side of the wall only.
			local start=math.max(height,bottom)
			paint("Limewash",face*C(0,(top+start)/2,-.009),w,top-start,.047,Enum.Material.Concrete,clinic and "BDBBAE" or "AFA28A")
		end
		if bottom>.05 then continue end
		paint("Dado",face*C(0,height/2,-.034),w,height,.076,Enum.Material.Plaster,body)
		paint("Skirting",face*C(0,.23,-.092),w,.44,.205,Enum.Material.Wood,trim)
		paint("ChairRail",face*C(0,height,-.077),w,.164,.21,Enum.Material.Wood,trim)
		paint("Bead",face*C(0,height-.135,-.101),w,.068,.14,Enum.Material.Wood,"95836A")
		local count=math.max(1, math.floor(w/3.1))
		for i=1,count-1 do
			paint("PanelJoint",face*C(w*(i/count-.5),height/2,-.082),.046,height-.17,.03,Enum.Material.Concrete,"554C40")
		end
		for i=1,math.floor(w*.42) do
			local len=rng:NextNumber(.11,.56)
			paint("Scuff",face*C(rng:NextNumber(-w/2+.32,w/2-.32),rng:NextNumber(.13,.38),-.195),len,.034,.026,Enum.Material.Wood,"6D5C48")
		end
		-- Irregular loss of finish at the lower edge, below the chair rail.
		for i=1,math.floor(w/3) do
			local x=rng:NextNumber(-w*.4,w*.4)
			for j=1,4 do
				local h=rng:NextNumber(.04,.24)
				paint("Patina",face*C(x+.09*j,.445+h/2,-.071),rng:NextNumber(.045,.18),h,.025,Enum.Material.Plaster,clinic and "747967" or "574E3E")
			end
		end
	end
	finish()
	model:PivotTo(floorCF)
	return model
end

function Finish.Install(town)
	local old=town:FindFirstChild("InteriorFinishes")
	assert(not old or old:GetAttribute("Builder")=="TownFinishes","Unmanaged finishes")
	local root=Instance.new("Model")
	root.Name="InteriorFinishes"
	root:SetAttribute("Builder","TownFinishes")
	root.WorldPivot=town.Square.Fountain:GetPivot()
	local cache={}
	for _,building in town:GetChildren() do
		local palette=rooms[building.Name]
		if not palette then continue end
		local f=building:FindFirstChild("Floor",true)
		assert(f and f:IsA("Part") and f.Size.Y==1,"Unexpected floor in "..building.Name)
		local group=Instance.new("Folder")
		group.Name,group.Parent=building.Name,root
		local key=building.Name..tostring(f.Size)
		if not cache[key] then cache[key]=floor(f.Size,palette) end
		local surface=cache[key]:Clone()
		surface:PivotTo(f.CFrame*C(0,f.Size.Y/2,0))
		surface.Parent=group
		lining(building,f,palette==ash).Parent=group
	end
	assert(town:FindFirstChild("InteriorFinishes")==old and #root:GetChildren()>0)
	if old then old:Destroy() end
	root.Parent=town
	return root
end
return Finish
