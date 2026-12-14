-- Edit-only street furniture. Coordinates are local to a template, +Z faces the viewer.
local Kit = require(script.Parent.TownKit)
local finishes = require(script.Parent.StreetMaterials)
local V,C = Vector3.new,CFrame.new
local function r(x,y,z)
	return CFrame.Angles(math.rad(x),math.rad(y),math.rad(z))
end
local Street = {rotate=r}

function Street.template(name, draw)
	local m = Instance.new("Model")
	m.Name, m.WorldPivot = name, CFrame.identity
	local batches = {}
	local function part(kind, cf, x,y,z, separate)
		local p = Instance.new("Part")
		p.Name = kind
		p.Anchored = true
		p.CanCollide,p.CanTouch,p.CanQuery,p.CastShadow = false,false,false,false
		p.Material,p.Color = unpack(finishes[kind])
		p.Size,p.CFrame = V(x,y,z),cf
		if separate then
			p.Parent = m
		else
			batches[kind] = batches[kind] or Instance.new("Model")
			p.Parent = batches[kind]
		end
		return p
	end
	local function bar(kind,a,b,w,h)
		return part(kind,CFrame.lookAt((a+b)*.5,b),w,h or w,(a-b).Magnitude+.035)
	end
	draw(part,bar)
	for kind,b in pairs(batches) do
		local items = b:GetChildren()
		if #items==1 then
			items[1].Parent = m
		else
			local u = Kit.Join(b,kind)
			u.CastShadow = false
			u.Parent = m
		end
		b:Destroy()
	end
	return m
end

function Street.place(template, parent, cf, scale)
	local m=template:Clone()
	if scale then m:ScaleTo(scale) end
	m:PivotTo(cf)
	m.Parent=parent
	return m
end

function Street.label(p,words,color,face)
	local g=Instance.new("SurfaceGui")
	g.Face=face or Enum.NormalId.Back
	g.SizingMode=Enum.SurfaceGuiSizingMode.PixelsPerStud
	g.PixelsPerStud,g.MaxDistance,g.LightInfluence=32,115,.45
	local t=Instance.new("TextLabel")
	t.BackgroundTransparency,t.TextScaled,t.Text=1,true,words
	t.Size,t.Position=UDim2.fromScale(.92,.82),UDim2.fromScale(.04,.09)
	t.Font=Enum.Font.Oswald
	t.TextColor3=finishes[color or "bone"][2]
	t.Parent,g.Parent=g,p
end

function Street.light(p,range,power)
	p:SetAttribute("NightColor",Color3.fromHex("FFC27A"))
	p:AddTag("NightLight")
	if range then
		local l=Instance.new("PointLight")
		l.Color,l.Range,l.Brightness=Color3.fromHex("FFC27A"),range,power
		l.Enabled,l.Shadows,l.Parent=false,false,p
	end
end

return Street

