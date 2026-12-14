-- Uses the same reversible changes and decorative-only geometry as Reclamation.
local S=require(script.Parent.StreetKit)
local V,C,R,M=Vector3.new,CFrame.new,S.rotate,Enum.Material
local District={}
local civic={Library=true,Clinic=true,Canteen=true,Chapel=true,GeneralStore=true,
	Armory=true,Gym=true,Arcade=true,Missions=true,Farm=true,Workshop=true,ShootingRange=true}
local perimeter={MainGate="Coping",NorthGate="Beam",WestGate="Beam",EastGate="Deck",
	Containers="Rail",Watchtower="Deck",WaterTower="Deck",Palisade="Rail"}
function District.Install(town,kit)
	local block,vine,wild,fall,change,sapling=kit.block,kit.vine,kit.wild,kit.fall,kit.change,kit.sapling
	local function wood(at,w,h,d,fine)
		return block("Split timber",at,V(w,h,d),M.Wood,"574237",fine)
	end
	local function veil(at,w,h)
		vine(at,w,h)
		vine(at*C(w*.22,-.1,0),math.min(3.1,w*.55),h*1.34,"Tendril",true)
	end
	local function board(at,angle,width)
		wood(at*R(0,0,angle),width,.66,.18)
		for _,s in {-1,1} do
			block("Nail",at*R(0,0,angle)*C(s*(width/2-.31),0,.105),V(.09,.09,.04),M.Metal,"302C27",true)
		end
	end
	local function breach(p,side,length)
		if p.CanCollide or not p:IsA("Part") then return end
		local cf,s=p.CFrame,p.Size
		local d=math.min(length+6,s.Z*.54)
		change(p,"Size",V(s.X,s.Y,s.Z-d))
		change(p,"CFrame",cf*C(0,0,-d/2))
		local lip=cf*C(0,0,s.Z/2-d)
		for i=-3,3 do
			local l=d*({.97,.42,.18,.09,.24,.56,.96})[4+i*side]
			local x=i*s.X/7
			local lean=({0,5,16,9,20,4,0})[4+i*side]
			block("Roof fragment",lip*C(x,0,0)*R(lean,0,0)*C(0,0,l/2),V(s.X/7-.035,s.Y,l),p.Material,p.Color:Lerp(Color3.fromHex("241F19"),lean/33):ToHex())
			if math.abs(i)<3 then
				wood(lip*C(x,-.6,d*.46)*R(i*2,0,0),.36,.48,d*.95)
			end
		end
		wood(lip*C(0,-.64,d*.72)*R(0,7,0),s.X*.7,.53,.46)
	end
	local function house(m,f,variant)
		local side=variant%2==0 and -1 or 1
		for _,p in m:GetDescendants() do
			if not p:IsA("BasePart") then continue end
			local rel=f:ToObjectSpace(p.CFrame)
			if p.Name=="Roof" and rel.X*side>1 then
				breach(p,side,5+variant)
				veil(p.CFrame*C(-side*7.8,.29,13.28)*R(0,0,side*35),4.6,4+variant*.73)
			elseif p.Name=="Leaves" and rel.Z>13 and not p.CanCollide then
				change(p,"Transparency",1)
				wild(f*C(rel.X,1.21,rel.Z),.94)
			end
		end
		veil(f*C(side*10.8,11.64,12.64),5.8,6+variant)
		vine(f*C(5.6,5.6,12.46),7,4.8,"Climber")
		vine(f*C(-7.7,9.39,16.18),3.7,variant%3+2.2)
		if variant%2==1 then
			board(f*C(5.6,5.35,12.11),12,8.24)
			board(f*C(5.6,4.18,12.17),-5,8.12)
		else
			board(f*C(.06,15.4,12.66),-22,4.86)
			sapling(f*C(8,1.05,13.8),7)
		end
		local foot=f*C(10.8,.06,12.6)
		fall(foot,11,2.4)
		wood(foot*C(-.28,.48,2.38)*R(4,32,-9),4.4,.32,.64)
		wood(foot*C(.41,2.3,1.3)*R(-26,0,13),.45,5.4,.58)
		vine(f*C(-11,7.7,12.24),4.73,7.9,"Climber",true)
		-- Broken plaster and damp boards inside the rear sleeping area.
		vine(f*C(9.6,10.44,-10.45),4,5.7,nil,true)
		vine(f*C(-12.15,10.49,4)*R(0,90,0),5.1,4.4,nil,true)
	end
	local function refuge(m,f)
		veil(f*C(-25.45,9.68,28.16),6,9)
		veil(f*C(7.78,13.36,28.12),5.6,5.3)
		veil(f*C(-8,11.36,27.47),4.4,4.7)
		vine(f*C(-17,5.64,28.12),6.8,5.8,"Climber")
		vine(f*C(8.5,13.24,25.91),4.1,8.8)
		for _,p in m:GetDescendants() do
			if p.Name=="Awning" and p:IsA("BasePart") and p.Size.X>20 then
				local cf=f:ToObjectSpace(p.CFrame)
				if cf.Z>20 then
					if not p.CanCollide then
						change(p,"Transparency",1)
						for j=-4,4 do
							local len=({6.8,6.6,4.5,2.3,3.6,5.8,6.75,7,7})[j+5]
							local at=p.CFrame*C(j*2.59,0,-3.55)
							block("Canvas",at*C(0,0,len/2),V(2.59,.18,len),M.Fabric,p.Color:ToHex())
							if len<6 then
								block("Torn hem",at*C(0,0,len)*R(67,0,0)*C(0,0,.91),V(2.39,.11,1.88),M.Fabric,"654B42",true)
							end
						end
					end
					veil(p.CFrame*C(8,.09,3.49),7.4,7.8)
				elseif cf.Z<3 then
					vine(p.CFrame*C(-6,0,-3.46),7,4.2)
				end
			elseif p.Name=="Walls" and p:IsA("BasePart") then
				local cf=f:ToObjectSpace(p.CFrame)
				if cf.Z< -24 and p.Size.Y>10 then
					veil(p.CFrame*C(0,p.Size.Y/2,-p.Size.Z/2-.14),math.min(p.Size.X,7),8.8)
				end
			end
		end
		fall(f*C(-16.7,.04,28.4),27,6.2)
		fall(f*C(8.4,.04,28.25),14,2)
		sapling(f*C(-17,-.41,29.8),7.7)
		sapling(f*C(24,-.39,28),6)
		for i=0,3 do
			block("Loose course",f*C(-15+i*.36,.37+i*.49,29.56)*R(0,23-i*15,3-i*5),
				V(3.9-i*.5,.64,1.38),M.Brick,"895E48")
		end
		wood(f*C(-16.1,1.86,30.33)*R(0,-22,-21),8.4,.56,.64)
		for i=1,3 do
			block("Exposed tie",f*C(-16.2+i*.48,4.01,27.13)*R(0,7,-12*i),V(.09,2.51,.09),M.CorrodedMetal,"6B4936",true)
		end
		vine(f*C(26,11.7,13)*R(0,-90,0),8.8,8.6)
		vine(f*C(-27,10,-3)*R(0,90,0),6.7,6.2)
	end
	local function facade(m,f,side)
		local n=m.Name
		local floor=m:FindFirstChild("Floor",true)
		local half,front=floor.Size.X*.5,floor.Size.Z*.5
		local corner=side*(half-2.65)
		local top=0
		for _,p in m:GetDescendants() do
			if not p:IsA("BasePart") then continue end
			local cf=f:ToObjectSpace(p.CFrame)
			if p.Name=="Leaves" and n=="Clinic" and not p.CanCollide then
				change(p,"Transparency",1)
				wild(f*C(cf.X,1.31,cf.Z),.98)
				vine(f*C(cf.X,2.44,cf.Z),3.31,1.96,"Climber",true)
			elseif p.Name=="Cornice" or p.Name=="Coping" then
				if p.Size.X>floor.Size.X*.72 and cf.Z>=0 then
					top=math.max(top,cf.Y+p.Size.Y/2)
					if cf.Z>1 then front=cf.Z+p.Size.Z/2 else front=p.Size.Z/2 end
				end
			elseif p.Name=="Pane" and cf.Z>0 and p.Size.Z<.5 and p.Size.X>=4 then
				local at=p.CFrame*C(0,0,.85)
				if cf.X*side>0 then
					board(at,side*14,p.Size.X+1.14)
					if n~="Clinic" then board(at*C(0,-1.17,.12),-7,p.Size.X+1.05) end
				end
				vine(at*C(-p.Size.X*.38,p.Size.Y*.51,0),3.3,p.Size.Y*.83,nil,true)
			elseif p.Name=="Awning" and p.Size.Z<.25 and cf.X*side>half*.55 and not p.CanCollide then
				change(p,"Transparency",1)
			elseif p.Name=="Awning" and p.Size.Z>8 and p.Size.Y<.5 and math.abs(cf.X)>half*.55 then
				if cf.X*side>0 and not p.CanCollide and n~="ShootingRange" then
					local d=p.Size.Z
					change(p,"Size",V(p.Size.X,p.Size.Y,d*.63))
					change(p,"CFrame",p.CFrame*C(0,0,-d*.185))
					block("Dropped canvas",p.CFrame*C(0,0,d*.13)*R(66,0,0)*C(0,0,1.45),
						V(p.Size.X*.91,.12,2.94),M.Fabric,p.Color:ToHex())
				else
					vine(p.CFrame*C(0,.05,p.Size.Z*.5),3.1,3.4,nil,true)
				end
			elseif p.Name=="Roof" and (n=="Library" or n=="Canteen") and cf.X*side>0 and p.Size.Z>24 then
				breach(p,side,7.8)
			end
		end
		if n=="Farm" then
			top,front=8.96,11.08
			vine(f*C(-10,8.92,4)*R(0,-90,0),9,7)
		elseif n=="Workshop" then
			top,front=12.86,12.89
			block("Buckled sheet",f*C(11,2.1,14.76)*R(-36,-11,8),V(3.83,5.3,.17),M.CorrodedMetal,"926B4E")
		elseif n=="ShootingRange" then
			local beam=m:FindFirstChild("Beam",true)
			if beam then veil(beam.CFrame*C(beam.Size.X*.39,.45,.5),6,6.7) end
			return
		elseif n=="Missions" then top,front=13.6,22.3
		elseif n=="Chapel" then top,front=15.4,21.45 end
		if top<4 then return end
		veil(f*C(corner,top,front+.08),6.64,math.min(12,top*.72))
		vine(f*C(corner-side*4.1,top,front+.04),5.5,top*.32)
		vine(f*C(-corner,top,front+.04),5.62,top*.5)
		vine(f*C(side*(half+.32),top-.75,front-5)*R(0,side*90,0),7.46,top*.7)
		local base=f*C(corner,.04,floor.Size.Z/2+1.06)
		fall(base,10,2.7)
		vine(base*C(0,6,-.73),5.54,6.23,"Climber")
		if n=="Clinic" or n=="Arcade" or n=="Library" or n=="Farm" then
			sapling(base*C(0,-.43,1.33),n=="Library" and 11 or 7.7)
		else
			wood(base*C(.6,.51,2.25)*R(6,16,-9),4.91,.35,.57)
		end
	end
	local function boundary(m,key)
		local p=m:FindFirstChild(key,true)
		if not p then return end
		local cf,s=p.CFrame,p.Size
		if m.Name=="WaterTower" then
			veil(C(cf.Position)*C(8.9,.28,0)*R(0,90,0),6,11)
			return
		end
		if m.Name=="Palisade" and math.floor(cf.X+cf.Z)%3~=0 then return end
		local face=(V(0,0,2500)-cf.Position):Dot(cf.ZVector)>0 and 1 or -1
		local width=math.min(s.X*.46,6.2)
		vine(cf*C(s.X*.26,s.Y*.49,face*(s.Z*.5+.08)),width,math.min(width*1.5,7.9),nil,m.Name=="Palisade")
	end
	local houses={}
	for _,m in town:GetChildren() do
		if m.Name=="House" then table.insert(houses,m)
		elseif m.Name=="Refuge" then refuge(m,m.Floor.CFrame)
		elseif civic[m.Name] then
			local f=m:FindFirstChild("Floor",true)
			facade(m,f.CFrame,math.floor(f.Position.X)%2==0 and 1 or -1)
		elseif perimeter[m.Name] then boundary(m,perimeter[m.Name]) end
	end
	table.sort(houses,function(a,b) return a.Floor.Position.X<b.Floor.Position.X end)
	for i,m in houses do house(m,m.Floor.CFrame,i) end
end
return District
