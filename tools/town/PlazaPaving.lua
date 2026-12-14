-- Edit-time dressing for TownGround's seed 7. Safe to rebuild on its own
-- with require(town.PlazaPaving).Install(workspace.Town).
local finishes = require(script.Parent.StreetMaterials)
local Kit = require(script.Parent.TownKit)
local C, V = CFrame.new, Vector3.new
local function turn(degrees)
	return CFrame.Angles(0, math.rad(degrees), 0)
end

-- Offsets of visible stone tops from the continuous collision floor, in studs.
local west, entry, east, plaza, north = .045, .016, -.051, -.082, -.035
local Paving = {}

function Paving.Install(town)
	local old = town:FindFirstChild("PlazaPaving")
	assert(not old or old:GetAttribute("Builder") == "PlazaPaving", "Unmanaged pavement")
	local base = town.Rules.SafeSpawn.CFrame * C(0, .45, 0)
	local model = Instance.new("Model")
	model.Name, model.WorldPivot = "PlazaPaving", base
	model:SetAttribute("Builder", "PlazaPaving")
	local rng = Random.new(237)
	local batches = {}
	local combine = {Grass=true, Root=true, Gravel=true, Fissure=true, ChippedEdge=true,
		StandingWater=true, Waterline=true, Grille=true, Tread=true, Spall=true, WornPaint=true}
	local function rand(a,b)
		return rng:NextNumber(a,b)
	end

	-- Place by upper surface so the metal frames and mortar sit flush.
	local function slab(name, finish, frame, w, d, h, fade, round)
		local p = Instance.new("Part")
		p.Name = name
		p.Anchored, p.CastShadow = true, false
		p.CanCollide, p.CanQuery, p.CanTouch = false, false, false
		p.Material, p.Color = unpack(finishes[finish])
		p.Transparency = fade or 0
		local cf = base * frame * C(0,-h/2,0)
		if round then
			p.Shape = Enum.PartType.Cylinder
			p.Size = V(h,w,w)
			cf *= CFrame.Angles(0,0,math.pi/2)
		else
			p.Size = V(w,h,d)
		end
		p.CFrame, p.Parent = cf, model
		if combine[name] then
			local key = name .. finish .. (frame.Z < -35 and "Far" or "Near")
			if not batches[key] then
				batches[key] = Instance.new("Model")
			end
			p.Parent = batches[key]
		end
		return p
	end

	local function fracture(y, points, width)
		for i=1,#points-1 do
			local a,b = points[i],points[i+1]
			local v = V(a[1],y+.013,a[2])
			local u = V(b[1],y+.013,b[2])
			local line = CFrame.lookAt((v+u)/2,u)
			local w = width*(1-.76*(i-1)/(#points-1))
			slab("Fissure","silt",line,w,(v-u).Magnitude+w*.32,.04,.19)
			if i%3 == 1 then
				slab("ChippedEdge","grout",line*C(w*.65,-.005,.05)*turn(7),w*1.45,(v-u).Magnitude*.72,.04,.38)
			end
		end
	end

	local function grate(cf)
		slab("CementBed","mortar",cf*C(0,.034,0),4.88,2.41,.22)
		slab("Oxidation","iron",cf*C(0,.052,0),4.36,1.96,.08)
		slab("Frame","castIron",cf*C(0,.067,0),4.24,1.84,.065)
		slab("Channel","ink",cf*C(0,.079,0),3.83,1.51,.04)
		for i=-7,7 do
			slab("Grille","castIron",cf*C(i*.25,.104,0),.116,1.58,.045)
		end
		slab("Crossbar","steel",cf*C(0,.114,0),3.98,.086,.04)
		for _,s in {-1,1} do
			slab("Pin","zinc",cf*C(2*s,.087,0),.11,0,.04,0,true)
		end
	end

	local function cover(cf)
		for i,layer in ipairs({{"mortar",4.34},{"iron",3.74},{"steel",3.61},{"ink",3.35},{"castIron",3.24}}) do
			slab("AccessRing",layer[1],cf*C(0,i*.016,0),layer[2],0,.13,0,true)
		end
		for i=-5,5 do
			local z = i*.256
			slab("Tread","steel",cf*C(0,.099,z),2*math.sqrt(2.13-z*z),.085,.04)
		end
		slab("Casting","castIron",cf*C(0,.11,0),1.85,.57,.045)
		for _,s in {-1,1} do
			slab("Keyway","ink",cf*C(1.24*s,.113,0),.14,.33,.04)
		end
		for i=-1,1 do
			slab("Stamp","iron",cf*C(i*.32,.127,0)*turn(-28),.15,.39,.035)
		end
	end

	local function seep(cf)
		for _,spot in ipairs({{0,0,1.97},{.81,-.31,1.72},{-.75,.3,1.29},{1.66,-.44,.84},
			{-1.27,.21,.62},{.32,.69,.77},{-.58,.78,.56},{1.32,-.12,.74},{1.81,.24,.25}}) do
			local x,z,d = unpack(spot)
			slab("Waterline","damp",cf*C(x,.012,z),d,0,.06,.44,true)
			if d>.4 then
				local pool = slab("StandingWater","wet",cf*C(x,.025,z),d*.86,0,.065,.41,true)
				pool.Reflectance = .045
			end
		end
	end

	local function tuft(x,z,scale)
		local cf = C(x,0,z)*turn(rand(0,180))
		slab("Root","moss",cf*C(0,.082,0),.73*scale,0,.35,0,true)
		for i=1,8 do
			local h = rand(.36,.94)*scale
			local lean = CFrame.Angles(0,0,math.rad(rand(14,63)))
			local leaf = cf*turn(i*137)*C(-rand(.02,.24)*scale,-.07,0)*lean*C(0,h,0)
			slab("Grass",i%4==0 and "straw" or "leaf",leaf,.094*scale,.06,h)
		end
		for i=1,3 do
			local d = rand(.1,.28)*scale
			slab("Gravel",i==1 and "grout" or "mortar",cf*turn(i*116)*C(.51,d*.43,0),d,d*.7,.25)
		end
	end

	grate(C(7.24,east,-13.42)*turn(3))
	cover(C(-3.72,plaza,-25.4)*turn(-16))
	grate(C(9.48,plaza,-46.9)*turn(3))
	seep(C(7.15,east,-11.71)*turn(9))
	seep(C(-15,west,-18.8)*turn(-34))
	seep(C(12.3,plaza,-45)*turn(38))

	-- A saw-cut utility trench, patched in two pours outside the desk.
	local patch = C(-11.6,west,-13.9)*turn(16)
	slab("SawCut","grout",patch*C(0,.017,0),7.26,2.95,.075)
	for _,side in {-1,1} do
		slab("Repair",side==1 and "mortar" or "concrete",patch*C(side*1.78,.033,0),3.48,2.79,.07)
	end
	for i=1,12 do
		slab("Spall","grout",patch*C(rand(-3.37,3.37),.043,1.42*(-1)^i)*turn(rand(-24,24)),rand(.14,.51),rand(.07,.19),.05,.23)
	end
	-- Interrupted paint on the old loading bay.
	for _,mark in ipairs({{-3,.65},{-2.28,.49},{-1.83,.12},{-.61,1.42},{.36,.26},{1.53,1.32},{2.38,.16},{3,.66}}) do
		slab("WornPaint","ochre",patch*C(mark[1],.051,.88),mark[2],rand(.12,.24),.032,.27)
	end

	fracture(entry,{{-2.6,-14.9},{-2.2,-13.85},{-.94,-13.15},{-.79,-12.32},{.35,-11.92},{.61,-10.97},{1.9,-10.45}},.155)
	fracture(entry,{{-.94,-13.15},{-.35,-13.66},{.47,-13.62},{1.14,-14.21}},.087)
	fracture(west,{{-6.5,-21.1},{-7.65,-20.77},{-8.09,-19.77},{-9.5,-19.24},{-9.35,-17.92},{-10.25,-16.35}},.17)
	fracture(plaza,{{10.25,-16.55},{8.9,-17.23},{8.68,-18.62},{7.17,-19.13},{6.18,-20.61},{5.12,-20.9},{4.73,-21.89}},.21)
	fracture(plaza,{{7.17,-19.13},{7.01,-20.41},{7.43,-21.14}},.095)
	fracture(plaza,{{-5.81,-25.4},{-6.36,-26.22},{-8.04,-26.52},{-8.61,-27.81},{-9.57,-27.87}},.14)
	fracture(plaza,{{-7.3,-49.19},{-6.3,-47.1},{-4.57,-46.31},{-4.12,-44.77},{-2.91,-44.08},{-2.68,-42.58}},.19)
	fracture(north,{{14.42,-51.32},{13.15,-52.17},{10.26,-52.44},{9.06,-53.89},{7.22,-54.81}},.2)
	for _,t in ipairs({{-6.15,-10.45,.77},{-4.52,-12.94,.54},{-7.03,-22.6,.9},
		{-9.4,-26.7,1.18},{-10,-27.8,.62},{10.67,-16.12,.82},{13.32,-18.98,.57},
		{14.08,-19.73,1.11},{-12.57,-39.5,.91},{-7.18,-49.77,.64},{12.7,-50.75,.87},
		{13.78,-50.78,.58},{-10.04,-55.04,1.06},{-4.66,-76.3,.92}}) do
		tuft(unpack(t))
	end
	for _,batch in pairs(batches) do
		local parts = batch:GetChildren()
		local first = parts[1]
		if #parts > 1 then
			local joined = Kit.Join(batch,first.Name,Enum.RenderFidelity.Precise)
			joined.Transparency, joined.Reflectance = first.Transparency, first.Reflectance
			joined.CastShadow, joined.Parent = false, model
		else
			first.Parent = model
		end
		batch:Destroy()
	end
	if old then old:Destroy() end
	model.Parent = town
	return model
end

return Paving
