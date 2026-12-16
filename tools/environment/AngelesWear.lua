local C,A,V=CFrame.new,CFrame.Angles,Vector3.new
local M=Enum.Material
local cover=require(game.StarterPlayer.StarterPlayerScripts.Client.GroundCover)
local function detail(p,tier,opacity)
	p:SetAttribute("NV_Tier",tier)
	if opacity then p:SetAttribute("NV_Opacity",opacity) p.Transparency=1-opacity end
	p:AddTag("NV_UrbanDetail")
end
return function(city)
	local rng=Random.new(531)
	local maps={}
	for _,v in workspace.Town.Reclamation:GetDescendants() do if v:IsA("Decal") then maps[v.Name]=v.Texture end end
	local function piece(parent,name,cf,size,material,color,tier)
		local p=Instance.new("Part")
		p.Anchored,p.CanCollide,p.CanQuery,p.CanTouch,p.CastShadow=true,false,false,false,false
		p.Name,p.CFrame,p.Size,p.Material,p.Color=name,cf,size,material,Color3.fromHex(color)
		if tier then detail(p,tier) end
		p.Parent=parent
		return p
	end
	local function imprint(parent,kind,cf,w,h,opacity)
		if not maps[kind] then return end
		local p=piece(parent,"Weathering",cf,V(w,.018,h),M.SmoothPlastic,"FFFFFF")
		p.Transparency=1
		local d=Instance.new("Decal")
		d.Face=Enum.NormalId.Top
		d.Texture=maps[kind]
		d.Color3=Color3.fromHex("30271F")
		detail(d,2,opacity)
		d.Parent=p
	end
	local function weeds(parent,cf,size)
		local m=cover.make("Plains","Grass",2,rng:NextInteger(1,3))
		m:ScaleTo(size)
		m:PivotTo(cf)
		for i,p in m:GetChildren() do detail(p,i<4 and 2 or 3) end
		m.Parent=parent
	end
	for _,p in city:GetDescendants() do
		if p.Name=="Asphalt" then
			local cf=p.CFrame*C(rng:NextNumber(-7,7),.524,rng:NextNumber(-55,55))*A(0,rng:NextNumber(-1,1),0)
			imprint(p,"split",cf,15,19,.8)
			imprint(p,"ash",cf*C(0,.005,7),13,14,.52)
		elseif p.Name=="Sidewalk" then
			for _,s in {-1,1} do
				local cf=p.CFrame*C(s*66,.68,s*59)
				imprint(p,"crack",cf,17,20,.72)
				weeds(p,cf,2)
				weeds(p,cf*C(3,0,-2),1.46)
			end
		elseif p:GetAttribute("Entrance") then
			local base=p:GetPivot()
			local w,d=p.Foundation.Size.X-.8,p.Foundation.Size.Z-.8
			local x=-w*.34
			local f=d/2
			local ruin=p:GetAttribute("Decay")=="Devastated"
			local corner=base*C(x,-.12,f+3)
			local length=ruin and 20 or 13
			imprint(p,"soot",corner*C(0,.026,0),length,10,.76)
			imprint(p,"crack",base*C(w/2+.022,5,1)*A(0,0,-math.pi/2),11,20,.75)
			imprint(p,"ash",base*C(x,.025,3),14,18,.57)
			for j=1,(ruin and 13 or 5) do
				local a=rng:NextNumber(-3,3)
				local size=rng:NextNumber(.42,ruin and 2.4 or 1.3)
				piece(p,"Rubble",corner*C(a*1.7,size*.16,rng:NextNumber(-2,4))*A(a*.26,j,.21),
					V(size,size*.57,size*.84),j%3==0 and M.Brick or M.Concrete,j%3==0 and "794B37" or "81796D",j%2+2)
			end
			weeds(p,corner*C(-3,0,1),1.6)
			if p:FindFirstChild("Walls") then
				local upper=p.Walls
				imprint(p,"soot",base*C(-w*.26,18,f+.48)*A(math.pi/2,0,0),w*.38,23,.83)
				if ruin or rng:NextNumber()<.56 then
					local anchor=base*C(w*.36,math.min(upper.Size.Y+12,32),f+.68)
					for i=1,11 do
						local off=math.sin(i*.75)*.64
						local cf=anchor*C(off,-1.45*i,0)
						piece(p,"Runner",cf*A(0,0,.3*math.cos(i*.75)),V(.18,1.73,.2),M.Wood,"48442A",2)
						local leaf=piece(p,"Ivy",cf*C((i%2-.5)*1.3,0,.12)*A(.12,i*.14,(-1)^i*.68),
							V(rng:NextNumber(1,2.7),2.29,.8),M.Grass,i%2==0 and "435338" or "525E39",2)
						leaf.Shape=Enum.PartType.Ball
					end
				end
			end
		end
	end
end
