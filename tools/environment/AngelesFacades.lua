-- Exterior pass shared by the original blocks and the new districts.
local C,V,A=CFrame.new,Vector3.new,CFrame.Angles
local M=Enum.Material
local tints={"63818A","526E78","789493","53636B","6F807E"}
local function detail(o,tier)
	o:SetAttribute("NV_Tier",tier)
	o:SetAttribute("NV_Opacity",1-o.Transparency)
	o:AddTag("NV_UrbanDetail")
end
local function chip(parent,cf,size,color,material,shape)
	local p=Instance.new(shape or "Part")
	p.Name="Remnant"
	p.Anchored,p.CanTouch,p.CanCollide,p.CanQuery,p.CastShadow=true,false,false,false,false
	p.Size,p.CFrame,p.Material,p.Color=size,cf,material,Color3.fromHex(color)
	p.Parent=parent
	detail(p,2)
	return p
end
local function mark(parent,cf,w,h,asset,opacity,color)
	local p=Instance.new("Part")
	p.Name="Weather stain"
	p.Transparency=1
	p.Anchored,p.CanTouch,p.CanQuery,p.CanCollide,p.CastShadow=true,false,false,false,false
	p.Size=V(w,h,.018)
	p.CFrame=cf
	local d=Instance.new("Decal")
	d.Face=Enum.NormalId.Back
	d.Texture="rbxassetid://"..asset
	d.Color3=Color3.fromHex(color)
	d.Transparency=1-opacity
	detail(d,2)
	d.Parent=p
	p.Parent=parent
end
local function glaze(p,tint,alpha)
	p.Material=M.Glass
	p.Color=Color3.fromHex(tint)
	p.Transparency=alpha
	p.Reflectance=.095
	p.CastShadow=false
	p:SetAttribute("NV_ExteriorGlass",true)
end
local function fracture(parent,cf,w,h,rng)
	local width=math.min(w*.68,h*.91)
	local point=cf*C(rng:NextNumber(-.12,.12)*w,0,.045)
	mark(parent,point,width,width,12086686527,.8,"CDDAD4")
	for j=1,4 do
		local theta=j*1.57+rng:NextNumber(-.65,.65)
		local r=width*rng:NextNumber(.09,.3)
		local ray=point*A(0,0,theta)
		chip(parent,ray*C(r/2,0,.016),V(r,.029,.018),"9CADAD",M.SmoothPlastic)
		local tip=ray*C(r,0,.016)*A(0,0,rng:NextNumber(.19,.85)*(-1)^j)
		chip(parent,tip*C(r*.28,0,0),V(r*.56,.021,.016),"829493",M.SmoothPlastic)
	end
end
local function sideBay(m,wall,side,d,tint)
	local width=math.min(15,d*.32)
	local height=m.Name=="Garage" and 3 or 5
	local y=m.Name=="Garage" and 8 or 6
	local mid=d*.17
	local function fill(name,cy,z,h,len)
		local p=wall:Clone()
		p.Name=name
		p.Size=V(1,h,len)
		p.CFrame=wall.CFrame*C(0,cy-6,z)
		p.Parent=m
	end
	local edge=(d-2*mid-width)/2
	fill("Return",6,d/2-edge/2,12,edge)
	fill("Return",6,-d/2+(edge+2*mid)/2,12,edge+2*mid)
	local top,bottom=y+height/2,y-height/2
	fill("Head",top+(12-top)/2,mid,12-top,width)
	fill("Apron",bottom/2,mid,bottom,width)
	local pane=wall.CFrame*C(0,y-6,mid)*A(0,side*math.pi/2,0)
	wall.Name="Side window"
	wall.Size=V(width,height,.14)
	wall.CFrame=pane
	wall.MaterialVariant=""
	wall:RemoveTag("NV_TownSurface")
	wall:SetAttribute("NV_Surface",nil)
	glaze(wall,tint,.47)
	for j=-1,1 do
		chip(m,pane*C(j*width/4,0,.12),V(.14,height,.28),"483F36",M.CorrodedMetal)
	end
	chip(m,pane*C(0,-height/2,.38),V(width+.52,.25,.75),"968673",M.Concrete)
	mark(m,pane*C(-width*.24,.15,.13),height,height,108868297667588,.7,"A3AC9E")
	if side==-1 then
		chip(m,pane*C(0,-.5,.49)*A(0,0,-.12),V(width+.88,.64,.23),"7E674A",M.WoodPlanks)
	end
end
return function(m,rng)
	local w,d=m.Foundation.Size.X-.8,m.Foundation.Size.Z-.8
	local cf=m:GetPivot()
	local severe=m:GetAttribute("Decay")=="Devastated"
	local tint=tints[rng:NextInteger(1,#tints)]
	local ground=m.Window
	glaze(ground,tint,rng:NextNumber(.49,.67))
	fracture(m,ground.CFrame*C(0,0,ground.Size.Z/2),ground.Size.X,ground.Size.Y,rng)
	local offset=cf:PointToObjectSpace(ground.Position)
	-- Triangular fragments keep the boarded bay open.
	for _,s in {-1,1} do
		local piece=chip(m,cf*C(-offset.X+s*(ground.Size.X*.5-1.35),8.7,offset.Z)*A(math.pi,math.pi/2*s,0),
			V(.11,rng:NextNumber(1.4,3.7),2.7),tint,M.Glass,"WedgePart")
		glaze(piece,tint,.38)
		piece:SetAttribute("NV_Opacity",.62)
	end
	local count=0
	for _,p in m:GetChildren() do
		if m:GetAttribute("ShellOnly") and p.Name=="Party wall" then
			sideBay(m,p,math.sign(cf:PointToObjectSpace(p.Position).X),d,tint)
		end
		if p.Name=="Glazing" or p.Name=="Charred windows" or p.Name=="Curtain wall" then
			glaze(p,tint,rng:NextNumber(.16,.31))
			if p.Name=="Curtain wall" then
				for j=1,11 do
					local radial=p.CFrame*C(-p.Size.X*.41+j*11,0,0)*A(rng:NextNumber(0,6.28),0,0)*C(0,0,p.Size.Z/2+.02)*A(0,0,math.pi/2)
					mark(m,radial,7,8,486848095,.82,"201B1A")
				end
			elseif p.Size.Z>d-.1 and p.Size.X<w then
				count+=1
				if count%3==1 or severe then
					local side=count%2==0 and 1 or -1
					local loc=p.CFrame*C(p.Size.X*rng:NextNumber(-.34,.34),0,side*(p.Size.Z*.5+.04))*A(0,side==1 and 0 or math.pi,0)
					local bay=math.min(7,p.Size.X*.17)
					chip(m,loc,V(bay,p.Size.Y,.06),"191E20",M.SmoothPlastic)
					chip(m,loc*C(-bay*.26,-.2,.09)*A(0,0,.24),V(.19,p.Size.Y,.22),"686860",M.CorrodedMetal)
					mark(m,loc*C(.5,1,.15),bay*1.7,p.Size.Y*1.86,486848095,.8,"2A201A")
				end
			end
		end
	end
	for _,s in {-1,1} do
		local side=cf*C(s*(w*.5+.04),5.88,-d*.18)*A(0,s*math.pi/2,0)
		mark(m,side,d*.44,11,s==1 and 108868297667588 or 101217028801705,.8,"372C24")
	end
	local corner=cf*C(-w*.38,10,d/2+.48)
	mark(m,corner,math.min(14,w*.28),9,486848095,.86,"2C211A")
	for i=1,severe and 7 or 4 do
		local length=rng:NextNumber(1,6.9)
		chip(m,corner*C(rng:NextNumber(-3,3),-length*.5,.07),V(rng:NextNumber(.13,.53),length,.04),"514331",M.CorrodedMetal)
	end
	if m:FindFirstChild("Canopy") then
		local fascia=m.Fascia
		local tilt=A(0,0,severe and .073 or .024)
		fascia.CFrame=fascia.CFrame*tilt
		m.Canopy.CFrame=m.Canopy.CFrame*tilt
	elseif m.Name=="House" then
		for i=1,3 do
			local roof=cf*C(-w*.25,15.48,7-i*3)*A(0,0,math.atan(9/w))
			chip(m,roof,V(rng:NextNumber(4,11),.13,2.8),"3C302A",M.WoodPlanks)
		end
	end
	m:SetAttribute("ExteriorWeathered",true)
end
