-- Original Town art pass. Decal images from Creator Store assets
-- 486848096 (gordonfreeman564), 79946498976467 (swagpwnerX_X),
-- 125856683358107 (dipsyxlipsy), 12086686573 (Starryskiestoday).
local S=require(script.Parent.StreetKit)
local R=S.rotate
local V,C,M=Vector3.new,CFrame.new,Enum.Material
local Aftermath={}
local civic={Clinic=true,GeneralStore=true,Arcade=true,Armory=true,Gym=true,Missions=true}
local shed={Farm=true,Workshop=true,ShootingRange=true}
local pitched={House=true,Library=true,Chapel=true,Canteen=true,TownHall=true}
local edge={Watchtower=true,WaterTower=true,EastGate=true,WestGate=true,NorthGate=true,MainGate=true,Palisade=true,Containers=true}
local textures={soot=486848095,ash=101217028801705,split=108868297667588,crack=12086686527}
function Aftermath.Install(town,root,part,set)
	local rng=Random.new(845)
	local function rand(a,b) return rng:NextNumber(a,b) end
	local dark=Color3.fromHex("2B2420")
	local function age(p,weight)
		if not p:HasTag("TownMaterial") then set(p,"Color",p.Color:Lerp(dark,weight)) end
	end
	local function scar(cf,w,h,kind,opacity)
		local carrier=part("Weathered surface",cf,V(w,h,.023),M.SmoothPlastic,"3A3026",true)
		carrier.Transparency=1
		local d=Instance.new("Decal")
		d.Name=kind
		d.Face=Enum.NormalId.Back
		d.Texture="rbxassetid://"..textures[kind]
		d.Color3=Color3.fromHex("45352A")
		d.Transparency=1-opacity
		d:SetAttribute("Fade",d.Transparency)
		d:AddTag("TownStain")
		d.Parent=carrier
	end
	local function char(cf,w,h,d,fine)
		return part("Burnt beam",cf,V(w,h,d),M.Wood,"362921",fine)
	end
	local function iron(cf,w,h,d,fine)
		return part("Twisted iron",cf,V(w,h,d),M.CorrodedMetal,"654337",fine)
	end
	local function cable(at,width,drop)
		local start=at.Position
		for i=1,6 do
			local t=i/6
			local finish=at*V(t*width,-drop*4*t*(1-t),0)
			part("Loose conduit",CFrame.lookAt((start+finish)/2,finish),V(.095,.095,(finish-start).Magnitude+.035),M.Metal,"292726",true)
			start=finish
		end
	end
	local function pile(at,scale)
		scar(at*C(0,.055,1.7)*R(-90,0,0),10*scale,7,"ash",.68)
		for i=1,8 do
			local k=scale*(1.2-i*.1)
			local cf=at*C(rand(-2,2),.42*k,rand(.2,2.8))*R(rand(-17,17),rand(-50,50),rand(-15,15))
			part("Broken masonry",cf,V(k*rand(1.75,3.4),k*1.2,k*1.72),i%3==0 and M.Brick or M.Slate,
				({"544B42","766C5D","7C5040","48433C"})[i%4+1],i>4,i%2==0 and "WedgePart" or "Part")
		end
		char(at*C(.44,.64,2.28)*R(8,32,12),5.72,.38,.41)
	end
	-- A partial surviving attic. Hide only non-solid gable faces and trim.
	local function attic(m,p,side)
		local s=p.Size
		local cf=C(p.Position)*m:FindFirstChild("Floor",true).CFrame.Rotation
		local w,h=s.Z,s.Y
		local base=cf*C(-side*w/2,-h/2,0)
		set(p,"Transparency",1)
		local slab=m.Name=="House" and M.WoodPlanks or M.Concrete
		for j=1,7 do
			local x=w*(j-.5)/7
			local height=h*(1-j/7)*({.92,.61,.29,.48,.23,.85,0})[j]
			if height>.1 then
				part("Burnt gable",base*C(x*side,height*.5,0),V(w/7+.01,height,.75),slab,
					j%2==1 and "514235" or "695748")
			end
			if j==2 or j==4 or j==6 then
				local post=h*(1-x/w)*rand(.78,1.03)
				char(base*C(side*x,post/2,-.56)*R(0,0,j*side),.37,post,.44)
			end
		end
		char(base*C(side*w*.34,h*.35,-.72)*R(0,0,-side*28),w*.63,.41,.49)
		iron(base*C(side*w*.75,.35,.08)*R(0,0,side*11),w*.48,.29,.56)
		local edgeCF=base*C(side*w*.04,h*.75,-.24)
		cable(edgeCF,side*w*.38,h*.39)
	end
	local function shell(at,width,height,side)
		local origin=at*C(side*(width*.5-3.2),0,-1.65)*R(0,side<0 and 180 or 0,0)
		for j=0,5 do
			local h=height*({1,.87,.63,.28,.39,.14})[j+1]*rand(.77,1.13)
			local cf=origin*C(-j*1.59,h/2,0)*R(0,rand(-8,8),rand(-6,6))
			part("Spalled upper wall",cf,V(1.72,h,1.18),j%3==1 and M.Brick or M.Concrete,
				j%3==1 and "704834" or "71695D")
			if j%2==0 then iron(cf*C(.42,h/2+.51,0)*R(0,0,13-j*8),.092,1.54,.09,true) end
		end
		iron(origin*C(-4.2,height*.58,0)*R(0,0,26),10.1,.28,.58)
		iron(origin*C(.54,height*.52,0),.39,height+.95,.51)
		iron(origin*C(-.65,height+.26,0)*R(0,0,7),3.35,.3,.56)
		scar(origin*C(-1,height*.37,side*.62)*R(0,side<0 and 180 or 0,0),4,height*.65,"crack",.81)
	end
	local function walls(m,at)
		local count=0
		for _,p in m:GetDescendants() do
			if not p:IsA("BasePart") or p.Transparency>.8 then continue end
			local s=p.Size
			if (p.Name=="Walls" or p.Name=="Side" or p.Name=="Pier" or p.Name=="Header" or p.Name=="Return")
				and s.X>2.3 and s.Y>=3 and s.Z<3 and p:IsA("Part") and count<13 then
				local sign=(p.Position-at):Dot(p.CFrame.ZVector)>0 and 1 or -1
				local face=p.CFrame*C(0,0,sign*(s.Z*.5+.03))*R(0,sign<0 and 180 or 0,0)
				local w=math.min(s.X,13)
				scar(face*C((s.X-w)*rand(-.42,.42),0,0),w,s.Y,count%3==1 and "split" or (count%4==0 and "soot" or "ash"),rand(.36,.71))
				if count%3==0 then scar(face*C(0,0,.012),w*.92,s.Y*.96,"crack",.65) end
				count+=1
			elseif p.Name=="Roof" or p.Name=="Cornice" or p.Name=="Column" or p.Name=="Frame"
				or p.Name=="Sheet" or p.Name=="Parapet" or p.Name=="Board" or p.Name=="Gable"
				or p.Name=="Awning" or p.Name=="RoofPost" or p.Name=="Coping" or p.Name=="Rib" then
				if p.Position.Y>30 then age(p,rand(.26,.63)) end
			end
		end
	end
	local function notice(at,message)
		part("Civil defence",at,V(5.3,2.63,.12),M.Metal,"32342F")
		local strip=part("Emergency strip",at*C(0,.78,.072),V(5.16,.88,.05),M.Metal,"BD6C30")
		S.label(strip,"REACTOR  /  ALERT","ink")
		local text=part("Directive",at*C(0,-.39,.076),V(4.96,1.07,.045),M.Metal,"32342F")
		S.label(text,message,"bone")
		for _,x in {-2.4,2.4} do iron(at*C(x,-1.12,.09),.12,.12,.11,true) end
	end
	local function building(m)
		local floor=m:FindFirstChild("Floor",true)
		local f=floor.CFrame
		local side=math.floor(f.X)%2==0 and 1 or -1
		local half=floor.Size.X/2
		local front=floor.Size.Z/2
		local n=m.Name
		local ledge
		for _,p in m:GetDescendants() do
			if not p:IsA("BasePart") then continue end
			local cf=f:ToObjectSpace(p.CFrame)
			if p.Name=="Gable" and cf.Z>0 and not p.CanCollide and p.Size.Z>8 then
				local dir=cf.X>0 and 1 or -1
				if n=="TownHall" then dir=cf.X> -29 and 1 or -1 end
				if dir==side or n=="Chapel" and dir==1 then attic(m,p,dir) end
			elseif p.Name=="Coping" and p.Size.X>12 and cf.Z>0 and (not ledge or cf.Z>ledge.Z) then ledge=cf
			elseif p.Name=="Canopy" and not p.CanCollide and n=="Clinic" then
				set(p,"CFrame",p.CFrame*R(0,0,-7))
			elseif p.Name=="Glass" and not p.CanCollide and p.Transparency<1 and p.Size.Z<.35 and rng:NextNumber()<.62 then
				set(p,"Transparency",1)
				for j=1,3 do
					local h=rand(.16,.51)*p.Size.Y
					part("Fractured pane",p.CFrame*C((j-2)*p.Size.X/3,(p.Size.Y-h)/2,0)*R(0,90,180),
						V(.07,h,p.Size.X/3),M.Glass,"8A9490",true,"WedgePart").Transparency=.52
				end
			end
		end
		walls(m,f.Position)
		if civic[n] then
			if ledge and n~="GeneralStore" and n~="Gym" and n~="Missions" then
				local width=n=="Missions" and 23 or half*2
				shell(f*ledge*C(0,.08,0),width,rand(4.4,7.5),side)
				scar(f*ledge*C(-side*width*.23,-1.2,.54),9,2.1,"split",.84)
			end
			if n=="GeneralStore" or n=="Gym" or n=="Missions" then
				local at=f*C(0,n=="GeneralStore" and 18 or n=="Gym" and 17.4 or 14,front-2)
				iron(at*C(-9,1.9,0)*R(0,0,12),.46,5.6,.45)
				iron(at*C(-4,1.27,0)*R(0,0,-18),.41,4,.42)
				iron(at*C(-6.65,3.61,0)*R(0,0,-14),10,.44,.46)
				iron(at*C(-8.51,3.35,0)*R(-17,11,-14),4.67,2.2,.12)
				cable(at*C(-9.3,3,0),6,2.5)
			end
			if n=="GeneralStore" then
				for _,p in m:GetDescendants() do
					if p.Name~="Awning" or not p:IsA("BasePart") or p.CanCollide then continue end
					local x=f:PointToObjectSpace(p.Position).X
					if x< -6 then
						set(p,"Transparency",1)
						if p.Size.Z>6 and x< -9 then
							local start=p.CFrame*C(0,0,-p.Size.Z/2)
							local len=p.Size.Z*rand(.38,.72)
							part("Sagging canvas",start*R(rand(13,28),0,rand(-10,8))*C(0,0,len*.5),V(p.Size.X,.14,len),M.Fabric,p.Color:ToHex())
						end
					end
				end
				cable(f*C(-17,7.4,28.24),11,1.93)
				iron(f*C(-13,6.5,28.23)*R(0,0,-12),8.4,.18,.21)
			end
			local endCF=f*C(-side*(half-2.7),.02,front+1.27)
			pile(endCF,1.32)
			iron(endCF*C(-side*.94,2.45,.33)*R(-14,7,side*22),.55,5.8,.38)
		elseif pitched[n] then
			local porch=n=="TownHall" and f*C(-35,.06,31.6) or f*C(half-2.3,.04,front+1.48)
			pile(porch,n=="House" and .92 or 1.31)
			if n=="TownHall" then
				notice(C(-219.24,35.52,2471)*R(0,90,3),"EVACUATION  ORDER")
				shell(C(-224,38.1,2471)*R(0,90,0),19,5.3,-1)
			end
		elseif n=="Refuge" then
			notice(f*C(6.19,5.65,28.29)*R(0,0,-6),"RELIEF  POINT")
			local at=f*C(-21,.09,26.7)
			pile(at*C(0,0,2.1),1.55)
			char(at*C(0,6,0)*R(0,0,-11),.66,12,.74)
			char(at*C(3.71,8.47,0)*R(0,0,-47),10.86,.62,.58)
			iron(at*C(.08,10.3,-1)*R(6,-3,-39),5.2,.18,4.43)
			cable(at*C(1.08,10.94,0),10.94,3.48)
			scar(f*C(8,6.45,28.04),3.87,11.97,"crack",.94)
			scar(f*C(7.54,7,28.07),4.22,11,"soot",.76)
		elseif shed[n] then
			local x=n=="ShootingRange" and half-3 or half-1.2
			pile(f*C(-x,0,front+1),.88)
			if n=="Workshop" then
				iron(f*C(-8,14.26,10)*R(12,4,-25),8.45,.16,8)
				cable(f*C(-11,11.8,12.8),10,3.65)
			elseif n=="Farm" then
				iron(f*C(-5,9.34,11.46)*R(0,0,28),10.3,.34,.29)
			end
		end
	end
	local function perimeter(m)
		local anchor
		for _,p in m:GetDescendants() do
			if not p:IsA("BasePart") or p.Transparency>.9 then continue end
			if p.Name=="Plank" or p.Name=="Rib" or p.Name=="Brace" or p.Name=="Roof" or p.Name=="Post" or p.Name=="Tank" or p.Name=="Sheet" then
				age(p,rand(.23,.78))
				if not p.CanCollide and p.Name=="Roof" and m.Name=="Watchtower" and not anchor then
					set(p,"CFrame",p.CFrame*R(17,4,12))
					anchor=p
				elseif p.Name=="Plank" and not p.CanCollide and rng:NextNumber()<.21 then
					set(p,"CFrame",p.CFrame*R(rand(-14,14),0,rand(-7,7)))
				elseif p.Name=="Rib" and not p.CanCollide and rng:NextNumber()<.34 then
					set(p,"CFrame",p.CFrame*R(0,0,rand(-19,19)))
				end
			elseif p.Name=="Rail" and not p.CanCollide and p.Size.X>7 then
				set(p,"CFrame",p.CFrame*R(0,3,rand(-9,9)))
			elseif p.Name=="Merlon" and not p.CanCollide and rng:NextNumber()<.42 then
				set(p,"CFrame",p.CFrame*R(19,0,27))
			end
		end
		if m.Name=="WaterTower" then
			local deck=m:FindFirstChild("Deck",true)
			local cf=C(deck.Position)*R(0,90,0)
			iron(cf*C(-1,-4,9.52)*R(0,0,17),.57,8.72,.49)
			cable(cf*C(-6,-.38,7.5),12,6.7)
		end
	end
	for _,m in town:GetChildren() do
		local n=m.Name
		if pitched[n] or civic[n] or shed[n] or n=="Refuge" then building(m)
		elseif edge[n] then perimeter(m)
		elseif n=="EastDistrict" then
			for _,site in m:GetChildren() do
				if site.Name=="East Avenue" then continue end
				local f=site:GetPivot()
				local high=site.Name=="EAST EXCHANGE"
				local y=high and 36.5 or 24.5
				walls(site,f.Position)
				if high then
					notice(f*C(21.16,5.7,8.1)*R(0,90,-9),"DISTRICT  CLOSED")
				end
				for _,p in site:GetChildren() do
					if p.Name=="Pane" and p.Position.Y>40 and p.Transparency<1 and not p.CanCollide and rand(0,1)<.58 then
						set(p,"Transparency",1)
						local w=p.Size.X
						char(p.CFrame*C(0,-.82,.16)*R(0,0,rand(-19,19)),w+.52,.47,.14)
						for j=1,3 do
							local h=rand(.34,2.03)
							part("Splinter",p.CFrame*C((j-2)*w/3,(p.Size.Y-h)/2,0)*R(0,90,180),V(.1,h,w/3),M.Glass,"919FA6",true,"WedgePart").Transparency=.44
						end
					end
				end
				local corner=f*C(21.28,y-2,11.87)*R(0,90,0)
				iron(corner*C(.16,-4.5,.14)*R(0,0,-8),.41,10.3,.42)
				iron(corner*C(4.23,-2.8,.31)*R(0,0,25),10.44,.39,.37)
				cable(corner*C(0,-1,0),10,5.8)
				for j=0,3 do
					iron(corner*C(2+j*1.18,-2.9+j*.48,.26)*R(12,0,25),1.18,rand(2.8,5.3),.12,true)
				end
				shell(f*C(0,y,15),41,high and 8.2 or 5.4,high and 1 or -1)
				cable(f*C(-18,y-.33,16.76),14,6.8)
				pile(f*C(16,.52,17.8),1.23)
				scar(f*C(21.04,6,-9)*R(0,90,0),9.83,10.5,"ash",.89)
				scar(f*C(21.042,6,10)*R(0,90,0),9.8,10.5,"split",.85)
			end
		elseif n=="WorldMap" or n=="ArrivalPlaza" or n=="Concrete" then
			for _,p in m:GetDescendants() do
				if not p:IsA("BasePart") then continue end
				if p.Name=="Post" or p.Name=="Eave" or p.Name=="Frame" or p.Name=="Tarpaulin" or p.Name=="Valance" or p.Name=="Upright" or p.Name=="Chamfer" or p.Name=="Slab" then
					age(p,rand(.29,.61))
					if p.Name=="Slab" then
						scar(p.CFrame*C(0,0,p.Size.Z/2+.04),p.Size.X,p.Size.Y,"crack",.73)
					end
				end
			end
		elseif n=="Square" then
			for _,stall in m.Market:GetChildren() do
				for _,p in stall:GetChildren() do
					if p.Name=="Awning" and not p.CanCollide and p.Transparency<1 then age(p,rand(.36,.74)) end
				end
				local cf=stall.CounterTop.CFrame
				scar(cf*C(0,-3.29,4.2)*R(-90,0,0),11,5,"ash",.51)
			end
			for _,p in m.Fountain:GetChildren() do
				if p.Name=="Rim" then scar(p.CFrame*C(0,0,p.Size.Z*.5+.04),9.8,4.5,"crack",rand(.29,.8)) end
			end
		end
	end
end
return Aftermath
