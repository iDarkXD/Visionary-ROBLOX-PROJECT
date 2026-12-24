-- Edit-time additions. All scenes use local frames, with +Z toward the visitor.
local Stories={}
local C,A,V=CFrame.new,CFrame.Angles,Vector3.new
local M=Enum.Material
local name="TownStories"
local function edit()
	local run=game:GetService("RunService")
	assert(run:IsStudio() and not run:IsRunning(),"Studio Edit only")
end
local function build(t,root)
	local src={}
	for _,v in t.Reclamation:GetDescendants() do
		if v:IsA("MeshPart") or v:IsA("Decal") then src[v.Name]=v end
	end
	local kit=require(script.Parent.CityKit)
	local room,frame,layer,accent
	local function begin(f,label,x,z,yaw,color)
		room=Instance.new("Model")
		room.Name=label
		frame=f.CFrame*C(x,f.Size.Y/2,z)*A(0,math.rad(yaw),0)
		room.WorldPivot=frame
		room.Parent=root
		accent=color
		for _,k in {"Aftermath","Furnishings"} do
			layer=Instance.new("Folder")
			layer.Name=k
			layer.Parent=room
		end
	end
	local function tag(p,n)
		p:SetAttribute("NV_Tier",n)
		p:AddTag("NV_UrbanDetail")
	end
	local function place(p,label,cf,size,n,solid)
		p.Name,p.Size,p.CFrame=label,size,frame*cf
		p.Anchored,p.CanCollide,p.CanTouch,p.CanQuery=true,solid==true,false,solid==true
		p.CastShadow=solid==true
		if n then tag(p,n) end
		p.Parent=layer
		return p
	end
	local finishes={[M.Metal]="NV_Iron",[M.Wood]="NV_Oak",[M.Fabric]="NV_Linen",[M.Plaster]="Town_Plaster"}
	local function box(label,cf,w,h,d,mat,color,n,solid)
		local p=Instance.new("Part")
		p.Color=Color3.fromHex(color)
		p.Material=mat
		local id=finishes[mat]
		if id and game.MaterialService:FindFirstChild(id) then
			p.MaterialVariant=id
			p:SetAttribute("NV_Surface",id)
			p:AddTag("NV_TownSurface")
		end
		return place(p,label,cf,V(w,h,d),n or 2,solid)
	end
	local function stain(kind,cf,w,h,tint,tier)
		local p=place(Instance.new("Part"),"Patina",cf,V(w,h,.02))
		p.Transparency=1
		local d=Instance.new("Decal")
		d.Texture=src[kind].Texture
		d.Color3=Color3.fromHex(tint)
		d.Face=Enum.NormalId.Back
		d.Transparency=.27
		d:SetAttribute("NV_Opacity",.73)
		tag(d,tier or 2)
		d.Parent=p
	end
	local function vines(cf,length,width)
		for i,key in {"Ivy","Climber"} do
			local p=src[key]:Clone()
			for _,c in p:GetChildren() do if not c:IsA("SurfaceAppearance") then c:Destroy() end end
			local h=i==1 and length or length*.61
			place(p,key,cf*C((i-1)*width*.48,-h/2,.13*i),V(width,h,p.Size.Z*.59),i+1)
		end
	end
	local iron,wood,ink,cream="4A504B","785039","252C29","D8C9A7"
	local function leaflets(cf,count)
		for i=1,count do
			local q=cf*C(math.sin(i*2)*1.15,.016+i*.004,math.cos(i*1.35)*.59)*A(0,.91*i,0)
			local p=box("Correspondence",q,.79,.024,1.03,M.Cardboard,i%3==0 and "AA874D" or cream,2)
			p:SetAttribute("NV_PrintKind","Note")
			p:AddTag("NV_Print")
		end
	end
	local function radio(cf)
		box("Receiver",cf*C(0,.63,0),2.26,1.26,.84,M.Wood,wood,1)
		box("Cloth grille",cf*C(-.45,.65,.43),1.15,1,.04,M.Fabric,ink)
		box("Tuning scale",cf*C(.59,.89,.43),.78,.31,.05,M.Metal,"AB9561")
		for i=1,2 do
			local p=box("Dial",cf*C(.04+i*.36,.42,.5)*A(0,math.pi/2,0),.15,.23,.23,M.Metal,ink)
			p.Shape=Enum.PartType.Cylinder
		end
		box("Aerial",cf*C(-.62,1.24,-.27)*A(0,0,.26)*C(0,.91,0),.04,1.86,.04,M.Metal,iron,3)
	end
	local function case(cf)
		box("Suitcase",cf*C(0,.32,0),2.67,.64,1.5,M.Fabric,accent,1)
		local lid=cf*C(0,.58,-.67)*A(-.35,0,0)*C(0,.72,0)
		box("Lid",lid,2.66,1.46,.15,M.Fabric,accent,1)
		box("Lining",lid*C(0,0,.09),2.41,1.22,.04,M.Fabric,"BBA079")
		for i=1,3 do
			box("Folded clothes",cf*C(.83*(i-2),.74,.02),.76,.24,1.13,M.Fabric,({cream,iron,"985D43"})[i])
		end
		box("Grip",cf*C(0,.33,.82),.77,.14,.16,M.Metal,ink)
	end
	local function seedlings(cf)
		for i=-1,1 do
			local q=cf*C(i*1.21,0,i==0 and .22 or -.1)
			local function pot(y,h,w,mat,tint)
				box("Pot",q*C(0,y,0)*A(0,0,math.pi/2),h,w,w,mat,tint,1).Shape=Enum.PartType.Cylinder
			end
			pot(.36,.72,.82,M.Concrete,"955937")
			pot(.66,.15,.99,M.Concrete,"B87553")
			pot(.74,.03,.81,M.Ground,"352B23")
			for j=-1,1 do
				box("Sprout",q*C(0,.74,0)*A(0,i+j,-.64*j)*C(0,.39,0),.22,.81+.11*i,.12,M.Grass,j==0 and "69703A" or "434F2D",2)
			end
		end
	end
	local function machine(cf)
		box("Base plate",cf*C(0,.1,0),2.68,.2,1.07,M.Metal,ink,1)
		box("Pillar",cf*C(.85,.8,0),.56,1.31,.7,M.Metal,accent,1)
		box("Sewing arm",cf*C(0,1.39,0),2.23,.48,.68,M.Metal,accent,1)
		box("Needle",cf*C(-.92,.67,0),.07,.99,.06,M.Metal,iron)
		box("Hand wheel",cf*C(1.24,1.18,0),.17,1.18,1.18,M.Metal,ink).Shape=Enum.PartType.Cylinder
		box("Spool",cf*C(.61,1.84,0)*A(0,0,math.pi/2),.46,.28,.28,M.Fabric,"9C4435",3).Shape=Enum.PartType.Cylinder
		box("Pattern",cf*C(-.92,.226,.29),1.24,.043,1.29,M.Fabric,cream)
	end
	local function register(cf)
		box("Till",cf*C(0,.32,0),2.3,.64,1.41,M.Metal,accent,1)
		box("Keypad",cf*C(0,.78,.12)*A(.32,0,0),1.95,.22,1.07,M.Metal,ink)
		box("Display",cf*C(0,1.09,-.47),2.08,.89,.35,M.Metal,accent,1)
		box("Readout",cf*C(0,1.23,-.28),1.45,.36,.05,M.Glass,"263F35")
		for i=-2,2 do box("Key",cf*C(.32*i,.91,.28),.2,.14,.19,M.Metal,cream,3) end
	end
	local function bench(cf,prop,w)
		w=w or 4.6
		box("Top",cf*C(0,2.88,0),w,.24,1.94,M.Wood,wood,1,true)
		for _,x in {-.43*w,.43*w} do
			box("Trestle",cf*C(x,1.38,0),.21,2.76,1.71,M.Metal,accent,1,true)
		end
		box("Stretcher",cf*C(0,.57,-.68),w-.57,.34,.16,M.Wood,wood)
		prop(cf*C(0,3,0))
	end
	local function kitAt(kind,cf,title)
		local model=kit.make(kind,"Town",title)
		model:PivotTo(frame*cf)
		model.Parent=layer
	end
	local function tear(cf,seed)
		stain("ash",cf*C(0,-.018,0)*A(math.pi/2,0,.15*seed),8,6,"3A3228")
		stain("split",cf*C(2,-.022,0)*A(math.pi/2,0,.73*seed),6,5,"29211B")
		box("Missing plaster",cf*C(0,-.055,0),3.92,.095,2.6,M.Plaster,"302B24",1)
		for j=-2,2 do
			local len=1.63+math.abs(math.cos(seed+j))*2.27
			local slope=j==seed%4-2 and .71 or .04
			local q=cf*C(-1.96,-.12,j*.51)*A(0,0,-slope)*C(len/2,0,0)
			box("Split lath",q,len,.12,.37,M.Wood,j%2==0 and "856245" or "654832",1)
		end
		local q=cf*C(2,-.1,.82)*A(0,0,.47+seed*.06)*C(-1,0,0)
		box("Broken soffit",q,2,.16,.88,M.Plaster,"B7AB92",2)
	end
	local function scatter(cf,seed)
		stain("ash",cf*C(0,.018,0)*A(-math.pi/2,0,.52*seed),4.7,3.3,"52412C")
		for i=1,7 do
			local p=Instance.new("WedgePart")
			p.Color=Color3.fromHex(i%2==0 and "A68F71" or "D2C7AF")
			p.Material=M.Concrete
			local d=.35+.43*math.abs(math.sin(i*seed))
			place(p,"Plaster chip",cf*C(1.45*math.sin(i*2),d*.14,math.cos(i+seed)*.77)*A(0,seed+i,0),V(d,d*.28,d*.72),i<4 and 2 or 3)
		end
	end
	local function stool(cf)
		box("Fallen stool",cf*C(0,.86,0),.24,1.72,1.63,M.Wood,wood,1)
		for _,y in {.12,1.6} do for _,z in {-.64,.64} do
			box("Leg",cf*C(.92,y,z),1.72,.19,.19,M.Wood,wood,1)
		end end
	end
	local function log(cf)
		kitAt("SalesLedger",cf)
	end
	local function home(i,f)
		local h=({
			{"Seamstress","3A524B",machine,-8,5},
			{"Last broadcast","4C5444",radio,6,5.7},
			{"Nursery","6C784E",seedlings,-8,-6},
			{"Departure","89442E",case,3,8.6},
			{"Registrar","405169",log,-5,-5},
		})[i]
		begin(f,h[1],0,0,0,h[2])
		local desk=C(i==4 and 2.6 or 3.55,0,9.52)*A(0,math.pi,0)
		bench(desk,h[3])
		-- Privacy rail separates the bunks without closing the foot of either bed.
		box("Curtain track",C(-7.51,9.8,-7.23),.12,.4,6.58,M.Metal,iron,1)
		local count=({5,2,4,1,3})[i]
		for j=1,count do
			local len=6.45-(j==count and i%3*.58 or 0)
			box("Linen fold",C(-7.51+(j%2)*.12,9.61-len/2,-10.5+j*.72)*A(0,(-1)^j*.24,0),.14,len,.87,M.Fabric,j%2==0 and h[2] or "B1A68C",2)
		end
		layer=room.Aftermath
		tear(C(h[4],10,h[5]),i)
		if i==1 then
			box("Unfinished hem",desk*C(-1.79,2.99,.4),.86,.065,1.24,M.Fabric,"924B39")
			box("Drape",desk*C(-1.79,1.91,1),.86,2.18,.058,M.Fabric,"924B39")
			stool(C(4.3,0,6.52)*A(0,.45,0))
		elseif i==2 then
			stain("soot",C(10.43,5,10.72)*A(0,math.pi,0),2.51,9,"2A211F")
			scatter(C(6.7,0,6.1),i)
		elseif i==3 then
			vines(C(-11.77,9.94,-.48)*A(0,math.pi/2,0),7.7,4.9)
			vines(C(6,9.93,10.65)*A(0,math.pi,0),5.85,2.91)
		elseif i==4 then
			leaflets(C(3,0,6.56),5)
			vines(C(7.5,9.94,10.69)*A(0,math.pi,0),4.6,2.5)
		else
			leaflets(C(4.5,0,6.58),7)
			scatter(C(-8,0,-1.26),i)
		end
	end
	local homes,towers,stalls={},{},{}
	for _,r in t:GetChildren() do
		if r.Name=="House" then table.insert(homes,r.Floor)
		elseif r.Name=="Watchtower" then table.insert(towers,r.Deck) end
	end
	for _,r in t.Square.Market:GetChildren() do
		if r.Name=="Stall" and r:FindFirstChild("CounterTop") then table.insert(stalls,r.CounterTop) end
	end
	local function byPosition(a,b)
		if a.Position.X==b.Position.X then return a.Position.Z<b.Position.Z end
		return a.Position.X<b.Position.X
	end
	for _,list in {homes,towers,stalls} do table.sort(list,byPosition) end
	assert(#homes==5,"Review the five authored home positions")
	for i,f in homes do home(i,f) end
	begin(t.Canteen.Floor,"Last orders",-16,10,180,"78513B")
	bench(C(),register)
	layer=room.Aftermath
	tear(C(0,11.4,1),2)
	stool(C(.6,0,3)*A(0,-.24,0))
	scatter(C(-1,0,3.78),2)

	begin(t.Arcade.Floor,"Prize desk",20,13,180,"4F6462")
	kitAt("Reception",C(),"PRIZE EXCHANGE")
	kitAt("Waiting",C(43,0,0))
	layer=room.Aftermath
	tear(C(.4,14.3,3),3)
	scatter(C(1,0,3.16),3)
	stool(C(39,0,2.53)*A(0,-.3,0))
	leaflets(C(4,0,4),5)

	begin(t.Chapel.Floor,"Memorial",-9.5,18.36,180,"584735")
	bench(C(),log)
	for _,x in {-1.77,1.8} do
		box("Votive",C(x,3.29,0),.58,.32,.32,M.SmoothPlastic,cream,2).CFrame*=A(0,0,math.pi/2)
	end
	layer=room.Aftermath
	vines(C(0,14.36,-1.44),8.4,4.6)
	tear(C(0,14.4,1.32),1)
	leaflets(C(1,0,1.49),4)

	begin(t.Gym.Floor,"Changing area",11,10,180,"4A584E")
	kitAt("Waiting",C())
	kitAt("Bulletin",C(22,0,0),"COMMUNITY   /   SHIFTS")
	layer=room.Aftermath
	tear(C(1,13.4,2),4)
	scatter(C(0,0,2.46),4)
	leaflets(C(22,0,1.7),4)

	begin(t.GeneralStore.Shop.Floor,"Returns",-12.3,-8.52,0,"854733")
	bench(C(),register)
	layer=room.Aftermath
	tear(C(0,13.4,2),5)
	leaflets(C(0,0,2.26),6)
	stool(C(.12,0,3.63)*A(0,-.53,0))

	begin(t.Farm.Greenhouse.Floor,"Seed exchange",0,-9,0,"555E3E")
	bench(C(),seedlings)
	for _,b in t.Farm.Greenhouse:GetChildren() do
		if b.Name=="Bush" then
			local cf=b:GetBoundingBox()
			local center=frame:PointToObjectSpace(cf.Position)
			for j=-1,1 do
				local p=src.Leaves:Clone()
				for _,c in p:GetChildren() do if not c:IsA("SurfaceAppearance") then c:Destroy() end end
				local q=C(center)*C(j*1.14,.81+.34*math.cos(center.Z+j),j*.78)*A(0,j*.84+center.X,0)
				p.Color=Color3.fromHex(j==1 and "9A995C" or "83945B")
				place(p,"Regrowth",q,V(4.15,3.29,4.34),j==0 and 2 or 3)
			end
		end
	end
	layer=room.Aftermath
	vines(C(1.84,8.49,-1.69),6,3.59)
	stain("ash",C(0,.018,2)*A(-math.pi/2,0,.36),5,4,"44331D")
	stool(C(-2.72,0,2.69)*A(0,.56,0))

	begin(t.Workshop.Floor,"Repair queue",0,-11.78,0,"574936")
	kitAt("Marquee",C(0,8.7,0),"SERVICE   /   REPAIRS")
	layer=room.Aftermath
	stain("soot",C(2,6,.032),7.5,9,"231D16")
	stain("ash",C(-5,7,.043),6,7,"514433")
	vines(C(-10.67,11.69,.44),4.23,2.67)

	begin(t.Armory.Floor,"Dispatch",2,10,180,"545943")
	kitAt("Bulletin",C(),"DISPATCH   /   ROSTER")
	layer=room.Aftermath
	tear(C(0,12.4,1.7),4)
	leaflets(C(0,0,2),4)

	begin(t.ShootingRange.Floor,"Visitor log",-10,14,180,"51584A")
	bench(C(),log)
	layer=room.Aftermath
	leaflets(C(0,0,2.24),4)
	stain("ash",C(1,.02,1)*A(-math.pi/2,0,.52),4,5,"3E3523")

	for i,f in towers do
		begin(f,"Lookout "..i,0,-4.34,0,"475143")
		bench(C(),i%2==0 and radio or log)
		layer=room.Aftermath
		local x=i%2==0 and -5.18 or 5.18
		vines(C(x,8.46,-.83),3.56+i,2.3)
		stain("ash",C(x,.018,.76)*A(-math.pi/2,0,.1*i),3,3,"3D3D28")
	end

	-- PublicSpaces supplies the scales and ledgers. Use the awning, not the goods.
	for i,f in stalls do
		begin(f,"Market "..i,0,0,0,"675037")
		room.Furnishings:Destroy()
		layer=room.Aftermath
		local side=i%2==0 and -1 or 1
		stain("ash",C(side*6.012,1,.977),.47,4.3,"463227")
		if i%4==1 then
			vines(C(side*5.94,4.9,.81),4.01,1.85)
		else
			local q
			for _,p in f.Parent:GetChildren() do
				if p.Name=="Awning" and p.Size.Y>.6 and side*f.CFrame:PointToObjectSpace(p.Position).X>5 then
					q=frame:ToObjectSpace(p.CFrame)*C(0,-p.Size.Y/2+.05,.05)*A(-.18,0,side*.13)
					break
				end
			end
			assert(q,"Missing market awning")
			box("Torn hem",q*C(0,-.38,0),1.1,.86,.07,M.Fabric,i%3==0 and "816340" or "716653",2)
			box("Fray",q*C(.46,-.95,0),.16,.45,.05,M.Fabric,"B29A72",3)
		end
	end
end

function Stories.remove()
	edit()
	local old=workspace.Town:FindFirstChild(name)
	if old then
		assert(old:GetAttribute("NV_Stories"),"Unmanaged TownStories")
		old:Destroy()
	end
end

function Stories.install()
	edit()
	local root=Instance.new("Folder")
	root.Name=name
	root:SetAttribute("NV_Stories",true)
	local ok,err=pcall(build,workspace.Town,root)
	if not ok then root:Destroy() error(err) end
	Stories.remove()
	root.Parent=workspace.Town
	return #root:GetChildren()
end
return Stories
