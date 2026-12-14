-- Keep each oak's original collision block and archived silhouette.
local S = require(script.Parent.StreetKit)
local C,V,R = CFrame.new,Vector3.new,S.rotate

return function(square,parent,changes)
	local rng=Random.new(616)
	local function rand(a,b) return rng:NextNumber(a,b) end
	local function oak(seed)
		return S.template("OldOak",function(p,bar)
			for i=0,7 do
				local cf=R(0,i*45+rand(-8,8),0)
				local bend=cf*V(.35,.86,2.2)
				bar("bark",cf*V(0,2.4,.7),bend,1.07,1.23)
				bar("ridge",bend,cf*V(-.5,.46,rand(3.5,4.55)),.58,.5)
				bar("bark",cf*V(0,0,.85),cf*V(.22,rand(6,10),.6),1.33,1.31)
			end
			bar("bark",V(0,0,0),V(.2,10,0),2.7)
			bar("bark",V(.2,9,0),V(-1,19,1),2)
			for j=1,9 do
				local a=R(0,j*137+seed*11,0)
				local endPoint=a*V(0,rand(15,19)+j*.35,rand(5.7,10.8))
				local fork=a*V(.8,endPoint.Y-3.4,3.9)
				bar("bark",V(0,8+j*.69,0),fork,1.22)
				bar("ridge",fork,endPoint,.86)
				bar("bark",fork,endPoint+a*V(2.7,-1,-1.2),.53)
				for i=1,5 do
					local pt=endPoint+V(rand(-3,3),rand(-1.9,2),rand(-2.9,2.9))
					local size=rand(3.4,6.5)
					local cf=C(pt)*R(rand(-32,32),rand(0,180),rand(-33,33))
					p(i<=2 and "shade" or "leaf",cf,size*1.38,size*.83,size)
					if i==5 then p("sage",cf*C(0,2.4,0),size*.94,2.6,size*.89) end
				end
			end
			for i=1,9 do
				p(i%3==0 and "sage" or "leaf",C(rand(-4,4),rand(21,24),rand(-3,3))*R(rand(-32,32),i*37,19),7,4.5,6)
			end
		end)
	end
	local trees={oak(1),oak(2)}
	local grass=S.template("Understory",function(p)
		for j=1,6 do
			local clump=C(rand(-1.7,1.7),-.18,rand(-.72,.72))
			for i=1,7 do
				local h=rand(.55,1.92)
				local cf=clump*R(0,i*137,rand(16,63))*C(0,h*.5,0)
				p(i==2 and "straw" or i%2==0 and "leaf" or "sage",cf,.18,h,.11)
			end
		end
	end)
	local litter=S.template("LeafFall",function(p)
		for i=1,23 do
			local cf=C(rand(-2.5,2.5),rand(.018,.068),rand(-.66,.66))*R(rand(-9,9),rand(0,180),rand(-10,10))
			p(i%3==0 and "russet" or "straw",cf,.22,.048,rand(.32,.65))
		end
	end)
	local chipped=S.template("SplitStone",function(p)
		for i=1,4 do
			p("grout",C(.11*(i%2),.64-i*.3,0)*R(0,0,(-1)^i*22),.09,.34,1.055)
		end
		for i=1,7 do
			p("lichen",C(rand(-1.2,1.2),rand(-.5,.13),.49)*R(0,0,rand(-24,24)),rand(.25,1.2),rand(.18,.53),.1)
		end
		p("mortar",C(.4,-.51,.84)*R(7,22,4),.62,.25,.45)
	end)
	for _,bed in square.Gardens:GetChildren() do
		local small=bed.Name=="Planter"
		-- The outermost rectangular turf slabs protrude through the radial curbs.
		-- Cut only the exposed end, leaving the original collision geometry alone.
		for _,edge in bed:GetChildren() do
			if edge.Name~="Edge" or edge.Size.X>2 then continue end
			for _,turf in bed:GetChildren() do
				if turf.Name~="Grass" or (turf.Position-edge.Position).Magnitude>6 then continue end
				local cf=turf.CFrame
				local n=cf:VectorToObjectSpace(edge.CFrame.RightVector)
				local point=cf:PointToObjectSpace(edge.Position)
				local inner=-math.sign(point.X)*turf.Size.X/2
				local replacement=S.template("CutTurf",function(make)
					for i=1,6 do
						local z=(i-3.5)*5
						local outer=point.X+(point.Z-z)*n.Z/n.X
						local slab=make("leaf",C((inner+outer)/2,0,z),math.abs(outer-inner),turf.Size.Y,5)
						slab.Color=turf.Color
					end
				end)
				S.place(replacement,parent,cf)
				changes(turf,"Transparency",1)
			end
		end
		for _,obj in bed:GetChildren() do
			if obj.Name=="Oak" then
				local cf,scale=obj:GetPivot(),obj:GetScale()
				local tree=S.place(trees[math.abs(math.round(cf.X))%2+1],parent,cf,scale)
				for _,part in tree:GetChildren() do
					part.CastShadow=part.Name=="leaf" or part.Name=="shade"
					if part.Material==Enum.Material.Grass then
						part.Color=part.Color:Lerp(obj.Leaves.Color,.24)
					end
				end
				changes(obj.Leaves,"Transparency",1)
				changes(obj.Trunk,"Transparency",1)
				local ground=cf*C(0,small and .4 or .323,0)
				for i=1,small and 2 or 4 do
					local offset=ground*R(0,i*97,0)*C(0,0,small and 2.65 or 3.6)
					S.place(grass,parent,offset,small and .66 or 1)
				end
				S.place(litter,parent,ground*C(0,0,2.75),small and .65 or 1)
			elseif obj.Name=="Edge" then
				local cf=obj.CFrame
				if obj.Size.X<2 then cf*=R(0,90,0) end
				if obj.Size.X<2 or rand(0,1)<.38 then
					S.place(chipped,parent,cf)
					local outside=cf.ZVector:Dot(cf.Position-square.Fountain:GetPivot().Position)>0 and 1 or -1
					if obj.Size.X<2 then
						local test=bed:FindFirstChild("Oak"):GetPivot().Position
						outside=cf.ZVector:Dot(cf.Position-test)>0 and 1 or -1
					end
					S.place(litter,parent,cf*C(0,-.54,1.32*outside))
					S.place(grass,parent,cf*C(-1,.1,-1.26*outside),.82)
				end
			elseif obj.Name=="Flower" and obj:FindFirstChild("Petals") then
				local colors={"CFB988","B59063","DFD5B1","98644E"}
				changes(obj.Petals,"Color",Color3.fromHex(colors[rng:NextInteger(1,4)]))
			end
		end
	end
end
