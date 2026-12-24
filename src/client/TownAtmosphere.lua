-- Client-only Town effects. DayNight owns the clock and pauses us during the menu.
local Graphics = require(script.Parent:WaitForChild("Graphics"))
local TownAtmosphere = {}
local fixtures, leaks, active = {}, {}, {}
local windows = {}
local glazed = {House=true, Library=true, Clinic=true, Canteen=true}
local town, folder, pending
local names = { Bulb=true, Chandelier=true, Diffuser=true, Light=true }
local damp = { ["Registry leak"]=true, ["Water damage"]=true, ["Burst return"]=true,
	["Transmission leak"]=true, Periodicals=true }
local rgb = Color3.fromRGB
local profiles = {
	home = { rgb(255,237,205), rgb(255,185,115), .30, 1.46 },
	clinical = { rgb(217,235,239), rgb(190,219,224), .58, 1.34 },
	office = { rgb(216,226,229), rgb(193,214,219), .44, 1.06 },
	civic = { rgb(247,229,204), rgb(255,211,157), .42, 1.27 },
}

local function track(v)
	if v.Name=="Pane" and v:IsA("BasePart") and glazed[v.Parent.Name] then
		windows[v] = true
	elseif v:IsA("Light") then
		local p = v.Parent
		if not (p and p:IsA("BasePart") and names[p.Name] and v.Enabled) or p:HasTag("NightLight") then return end
		local profile = v:FindFirstAncestor("Clinic") and profiles.clinical
			or v:FindFirstAncestor("EAST EXCHANGE") and profiles.office
			or (v:FindFirstAncestor("House") or v:FindFirstAncestor("Canteen")) and profiles.home
			or profiles.civic
		fixtures[v] = {v.Brightness, v.Color, v.Shadows, profile, p}
	elseif v:IsA("Model") and damp[v.Name] and v.Parent.Name=="InteriorDamage" then
		leaks[v] = true
	end
end

local function release(v)
	local group = active[v]
	if group then
		group:Destroy()
		active[v] = nil
	end
end

local function restore(v, info)
	v.Brightness, v.Color, v.Shadows = info[1], info[2], info[3]
end

local function untrack(v)
	if fixtures[v] then restore(v, fixtures[v]) end
	release(v)
	fixtures[v], leaks[v], windows[v] = nil, nil, nil
end

local function volume(parent, cf, size)
	local p = Instance.new("Part")
	p.Name = "Volume"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true,false,false,false,false
	p.Transparency, p.Size, p.CFrame = 1, size, cf
	p.Parent = parent
	return p
end

local function emitter(p, wet)
	local e = Instance.new("ParticleEmitter")
	e.Name = wet and "Drips" or "Motes"
	e.Texture = "rbxasset://textures/particles/smoke_main.dds"
	e.Color = ColorSequence.new(wet and rgb(206,226,232) or rgb(246,225,190))
	e.LightInfluence, e.LightEmission = .64, wet and .17 or .31
	e.EmissionDirection = Enum.NormalId.Bottom
	e.Size = NumberSequence.new(wet and .115 or .086)
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0,1), NumberSequenceKeypoint.new(.13,wet and .14 or .32),
		NumberSequenceKeypoint.new(.83,wet and .25 or .53), NumberSequenceKeypoint.new(1,1),
	})
	e.Speed = wet and NumberRange.new(1) or NumberRange.new(.12,.39)
	e.Acceleration = wet and Vector3.new(0,-28,0) or Vector3.new(.03,-.015,.018)
	e.SpreadAngle = wet and Vector2.zero or Vector2.new(66,66)
	e.Lifetime = wet and NumberRange.new(.8) or NumberRange.new(3,5)
	e.Rate = 0
	e.Parent = p
	return e
end

local function moisture(group, model)
	local base = model:GetPivot()
	local source = model:FindFirstChild("Open plenum")
	local h = source and (source.Position.Y - base.Position.Y - .52) or 9.42
	local params = RaycastParams.new()
	params.RespectCanCollide = true
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = {town}
	local hit = workspace:Raycast(base.Position + Vector3.yAxis*h, -Vector3.yAxis*(h+.25), params)
	if not hit or math.abs(hit.Distance-h)>.12 then return end
	-- Shallow overlapping lobes keep the wet silhouette off the surrounding floor.
	for i,q in {{0,0,2.8,1.17,.29},{-.83,.37,1.44,.91,-.62},{.68,-.49,1.38,.77,.1},{1.21,-.97,.4,.25,.35}} do
		local cf = base*CFrame.new(q[1],.022+i*.003,q[2])*CFrame.Angles(0,q[5],math.pi/2)
		local p = volume(group,cf,Vector3.new(.025,q[4],q[3]))
		p.Name, p.Shape = "Damp", Enum.PartType.Cylinder
		p.Material, p.Color = Enum.Material.SmoothPlastic, rgb(54,62,58)
		p.Reflectance, p.Transparency = .105,.55
	end
	local e = emitter(volume(group,base*CFrame.new(0,h,0),Vector3.new(.15,.05,.15)),true)
	e.Lifetime = NumberRange.new((math.sqrt(1+56*h)-1)/28)
	return e
end

-- Bounce daylight inward from the glass, independent of the direction the wall was built.
local function windowLight(p)
	local floor = p.Parent:FindFirstChild("Floor")
	if not floor then return end
	local axis = p.Size.Z<p.Size.X and p.CFrame.LookVector or p.CFrame.RightVector
	if axis:Dot(floor.Position-p.Position)<0 then axis=-axis end
	local origin = p.Position+axis*.84
	local group = Instance.new("Folder")
	group.Name = "Window"
	local plane = volume(group,CFrame.lookAt(origin,origin+axis),Vector3.new(3.8,3,.06))
	local light = Instance.new("SurfaceLight")
	light.Name = "Skylight"
	light.Face, light.Angle, light.Range = Enum.NormalId.Front, 112, 15
	light.Shadows = false
	light.Parent = plane
	group.Parent = folder
	return group
end

local function smooth(x)
	x = math.clamp(x,0,1)
	return x*x*(3-2*x)
end

local function update(paused)
	local camera = workspace.CurrentCamera
	if not camera or paused then
		if not pending then
			for v,info in fixtures do restore(v,info) end
			for v in active do release(v) end
			pending = true
		end
		return
	end
	pending = false
	local pos = camera.CFrame.Position
	local hour = game.Lighting.ClockTime
	local dark = smooth((math.abs(hour-12)-4.5)/2.5)
	local low = Graphics.IsLow()
	local high = not low and Graphics.HasFineDetail()
	local candidates, keep = {}, {}
	if not low and dark<1 then
		local panes = {}
		for p in windows do
			local d = (pos-p.Position).Magnitude
			if d<28 then table.insert(panes,{p,d}) end
		end
		table.sort(panes,function(a,b) return a[2]<b[2] end)
		for i,item in panes do
			if i>(high and 2 or 1) then break end
			keep[item[1]] = 1.32*(1-dark)*smooth((28-item[2])/11)
		end
	end
	for v,info in fixtures do
		local profile, p = info[4], info[5]
		local d = (pos-p.Position).Magnitude
		local fade = smooth((84-d)/36)
		if fade>0 or info.near then
			local tint = profile[1]:Lerp(profile[2],dark)
			local scale = profile[3]+dark*(profile[4]-profile[3])
			v.Color = info[2]:Lerp(tint,fade)
			v.Brightness = info[1]*(1+fade*(scale-1))
			info.near = fade>0
		end
		if not low and v.Enabled and d<38 and math.abs(pos.Y-p.Position.Y)<14 then
			table.insert(candidates,{v,d-(active[v] and 2 or 0),d})
		end
	end
	table.sort(candidates,function(a,b) return a[2]<b[2] end)
	local shadow
	for i,item in candidates do
		if i>(high and 3 or 1) then break end
		local v = item[1]
		if high and i==1 and item[3]<27 then shadow=v end
		keep[v] = (high and 9 or 4)*(1-.42*dark)*smooth((38-item[3])/14)
	end
	for v,info in fixtures do
		local shadows = v==shadow or (not info.near and info[3])
		if v.Shadows~=shadows then v.Shadows=shadows end
	end
	if not low then
		for model in leaks do
			local d = (model:GetPivot().Position-pos).Magnitude
			if d<34 then keep[model] = high and .73*smooth((34-d)/12) or 0 end
		end
	end
	for v in active do if not keep[v] then release(v) end end
	for v,rate in keep do
		local group = active[v]
		if windows[v] then
			group = group or windowLight(v)
			if group then
				active[v] = group
				local light = group.Volume.Skylight
				light.Brightness = rate
				light.Color = rgb(206,226,244):Lerp(rgb(255,180,111),hour>12 and dark or 0)
			end
			continue
		end
		if not group then
			group = Instance.new("Folder")
			group.Name = v:IsA("Model") and v.Name or "Lamplight"
			if fixtures[v] then
				local cf = CFrame.new(fixtures[v][5].Position-Vector3.yAxis*3.3)
				emitter(volume(group,cf,Vector3.new(5,4.3,5)),false)
			elseif not moisture(group,v) then
				group:Destroy()
				continue
			end
			group.Parent = folder
			active[v] = group
		end
		local e = group:FindFirstChildWhichIsA("ParticleEmitter",true)
		if e then
			e.Rate = rate
			if rate==0 then e:Clear() end
		end
	end
end

function TownAtmosphere.Start(isPaused)
	if folder then return end
	folder = Instance.new("Folder")
	folder.Name = "TownAtmosphere"
	folder.Parent = workspace
	task.spawn(function()
		town = workspace:WaitForChild("Town")
		town.DescendantAdded:Connect(track)
		town.DescendantRemoving:Connect(untrack)
		for _,v in town:GetDescendants() do track(v) end
		while folder.Parent do
			update(isPaused())
			task.wait(.25)
		end
	end)
end

return TownAtmosphere
