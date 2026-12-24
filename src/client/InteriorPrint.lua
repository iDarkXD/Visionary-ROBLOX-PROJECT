-- Short-range printed details. A single client budget covers all streamed interiors.
local Collection = game:GetService("CollectionService")
local Print = {}
local tag = "NV_Print"
local limits = { Low=0, Medium=24, High=56 }
local titles = {
	"FIELD ATLAS", "WEST COUNTY", "ORCHARDS", "THE LAST BUS", "NIGHT SHIFT",
	"RADIO NOTES", "NORTHBOUND", "WATERWORKS", "SEED BANK", "THE VALLEY",
	"TOWN RECORDS", "PINE TRAIL", "BEFORE DAWN", "THE COAST", "FIRST AID",
}
local food = { "OATS", "SALT", "RICE", "FLOUR", "TEA", "BEANS" }
local medical = { "GAUZE", "SALINE", "COTTON", "GLOVES" }
local cream, dark, red = "E0D1AC", "282B26", "7E392A"
local visible, budget, running = {}, 0, false

local function rectangle(parent,x,y,w,h,hex,alpha)
	local f=Instance.new("Frame")
	f.Size=UDim2.fromScale(w,h)
	f.Position=UDim2.fromScale(x,y)
	f.BackgroundColor3=Color3.fromHex(hex)
	f.BackgroundTransparency=alpha or 0
	f.BorderSizePixel=0
	f.Parent=parent
	return f
end

local function text(parent,value,x,y,w,h,hex)
	local label=Instance.new("TextLabel")
	label.Position=UDim2.fromScale(x,y)
	label.Size=UDim2.fromScale(w,h)
	label.BackgroundTransparency=1
	label.TextColor3=Color3.fromHex(hex)
	label.Text=value
	label.Font=Enum.Font.RobotoMono
	label.TextScaled=true
	label.Parent=parent
	return label
end

local function binding(gui,part,seed)
	local ink=part.Color.R+part.Color.G+part.Color.B>1.65 and dark or cream
	local count=math.clamp(math.round(part.Size.X/.4),1,3)
	for index=1,count do
		local panel=rectangle(gui,(index-1)/count,0,1/count,1,index%2==0 and "251913" or "947E59",.79)
		rectangle(panel,0,0,.055,1,dark,.24)
		rectangle(panel,.09,.07,.82,.021,ink,.25)
		rectangle(panel,.09,.80,.82,.021,ink,.25)
		local id=seed+index*7
		local width=count*.61
		local title=text(panel,titles[id%#titles+1],(.5-width)/2,.36,width,.15,ink)
		title.Rotation=90
		local tab=rectangle(panel,.18,.85,.66,.11,cream,.09)
		text(tab,string.format("%02d",id%97),.04,.06,.92,.88,dark)
	end
end

function Print.draw(part, parent)
	local kind=part:GetAttribute("NV_PrintKind")
	local q=part.Position
	local seed=math.abs(math.round(q.X*79+q.Z*11+q.Y*31))
	local gui=Instance.new("SurfaceGui")
	gui.Name="TownPrint"
	gui.Adornee=part
	gui.Active=false
	gui.LightInfluence=.88
	gui.MaxDistance=31
	gui.SizingMode=Enum.SurfaceGuiSizingMode.FixedSize
	gui.CanvasSize=Vector2.new(192,192)
	gui.Face=Enum.NormalId.Back
	if kind=="Book" then
		binding(gui,part,seed)
	elseif kind=="Ledger" then
		gui.Face=Enum.NormalId.Top
		local board=rectangle(gui,0,0,1,1,"344542")
		rectangle(board,.04,0,.08,1,"1E2925")
		text(board,"TOWN",.18,.18,.76,.12,cream)
		text(board,"REGISTER",.18,.31,.76,.105,cream)
		rectangle(board,.23,.48,.65,.015,cream,.26)
		text(board,"VOL. "..(1+seed%8),.24,.76,.61,.08,cream)
	elseif kind=="Crate" then
		gui.Face=Enum.NormalId.Top
		local sticker=rectangle(gui,.20,.19,.49,.32,cream,.08)
		text(sticker,"TOWN  /  01",.04,.02,.92,.3,dark)
		rectangle(sticker,.05,.36,.9,.04,red)
		text(sticker,"LOT "..(100+seed%899),.06,.44,.88,.28,dark)
		for i=1,14 do rectangle(sticker,.03+i*.06,.75,.014+(seed+i)%3*.009,.2,dark) end
		text(gui,"↑ ↑",.69,.57,.23,.19,cream)
	elseif kind=="Note" then
		gui.Face=Enum.NormalId.Top
		text(gui,"TOWN COUNCIL",.09,.08,.82,.11,dark)
		rectangle(gui,.09,.23,.82,.014,red)
		text(gui,seed%2==0 and "WATER RATION" or "SHIFT LOG",.1,.28,.8,.085,red)
		for i=1,6 do rectangle(gui,.1,.39+i*.055,.48+(seed*i)%6*.056,.011,dark,.25) end
		text(gui,"01 / "..(10+seed%20),.5,.82,.4,.08,red)
	else
		local stock=kind=="Medical" and medical or food
		local panel=rectangle(gui,.08,.16,.84,.65,cream,.08)
		local accent=kind=="Medical" and "3E6864" or red
		rectangle(panel,0,.08,1,.1,accent)
		text(panel,stock[seed%#stock+1],.06,.25,.88,.34,dark)
		text(panel,"NET "..(seed%5+1).."00",.16,.66,.68,.13,accent)
		rectangle(panel,0,.88,1,.04,accent)
	end
	gui.Parent=parent
	return gui
end

local function refresh()
	local camera=workspace.CurrentCamera
	local candidates, keep={},{}
	if camera and budget>0 then
		for _,p in Collection:GetTagged(tag) do
			local d=(camera.CFrame.Position-p.Position).Magnitude
			if d<30 and p:IsDescendantOf(workspace) then
				local _,onScreen=camera:WorldToViewportPoint(p.Position)
				if onScreen then table.insert(candidates,{part=p,d=d-(visible[p] and 1 or 0)}) end
			end
		end
		table.sort(candidates,function(a,b) return a.d<b.d end)
		for i=1,math.min(budget,#candidates) do keep[candidates[i].part]=true end
	end
	for p,gui in visible do
		if not keep[p] or not gui.Parent then gui:Destroy() visible[p]=nil end
	end
	for p in keep do
		if not visible[p] then visible[p]=Print.draw(p,p) end
	end
end

function Print.set(tier)
	budget=limits[tier]
	if budget==0 then refresh() return end
	if running then return end
	running=true
	task.spawn(function()
		while budget>0 do refresh() task.wait(.4) end
		running=false
	end)
end
return Print
