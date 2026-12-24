-- Studio authoring. Positions are measured from each building's own finished floor.
local kit=require(script.Parent.CityKit)
local storage=game:GetService("ServerStorage")
local Public={}
local tag="NV_PublicLayout"
local function check()
	local run=game:GetService("RunService")
	assert(run:IsStudio() and not run:IsRunning(),"Edit mode only")
end

-- Kind, X, Z, yaw in degrees, optional sign copy, optional elevation.
-- Leave the centre axis, the rear stair approach and both end landings open.
local archive={
	{
		{"Portal",0,10.1,0,"01    /    PUBLIC RECORDS"},
		{"Waiting",18.2,6,-90},
		{"Bulletin",13.7,13.7,180,"PUBLIC NOTICES"},
		{"GlazedScreen",10,-6.45,90},
		{"Workstation",-6.9,-7.45,0},
		{"Washroom",15.3,-7.55,0,"WASHROOM"},
		{"ServiceSpine",0,-5.3,90},
	},
	{
		{"Portal",0,10.9,0,"02    /    READING ROOM"},
		{"Boardroom",13.95,6.72,0},
		{"CeilingPanel",13.95,6.72,0},
		{"GlazedScreen",9.25,6.7,90},
		{"Workstation",-7.15,-7.55,0},
		{"Workstation",7.3,-7.55,0},
		{"Files",18.2,-5.92,-90,"LAND   /   1960 – 1999"},
		{"ServiceSpine",0,-5.25,90},
	},
}
local exchange={
	{
		{"Portal",0,10.3,0,"01    /    CUSTOMER SERVICE"},
		{"Reception",15.46,5.8,-90,"TICKETS"},
		{"Bulletin",13.7,13.5,180,"SERVICE OUTAGES"},
		{"GlazedScreen",10.25,-6.2,90},
		{"BreakRoom",17.86,-6.63,-90,"STAFF ONLY"},
		{"Workstation",-6.7,-7.92,0},
		{"ServiceSpine",0,-5.3,90},
	},
	{
		{"Portal",0,9.75,0,"02    /    OPERATIONS"},
		{"Workstation",-6.9,-7.95,0},
		{"Workstation",6.9,-7.95,0},
		{"ServiceSpine",0,-5.3,90},
	},
	{
		{"Portal",0,10.1,0,"03    /    TRANSMISSION"},
		{"Network",-17.93,3.98,90,"RELAY   /   A"},
		{"Network",-17.93,-5.5,90,"RELAY   /   B"},
		{"CeilingPanel",-14.38,.2,90},
		{"GlazedScreen",-12.13,-5.88,90},
		{"Workstation",6.95,-7.87,0},
		{"ServiceSpine",0,-5.3,90},
	},
}

local function folder(parent,name)
	local f=Instance.new("Folder")
	f.Name=name
	f:SetAttribute(tag,true)
	f.Parent=parent
	return f
end

local function populate(parent,cf,layout,style)
	for _,entry in layout do
		local kind,x,z,yaw,title,y=table.unpack(entry)
		local unit=kit.make(kind,style,title)
		unit:PivotTo(cf*CFrame.new(x,y or 0,z)*CFrame.Angles(0,math.rad(yaw),0))
		unit.Parent=parent
	end
end

local function floor(p)
	return p.CFrame*CFrame.new(0,p.Size.Y/2,0)
end

local function build(targets)
	local town=workspace.Town
	local function new(host)
		local old=host:FindFirstChild("PublicRooms")
		assert(not old or old:GetAttribute(tag),"Existing PublicRooms belongs to the builder")
		local f=folder(nil,"PublicRooms")
		table.insert(targets,{host,f})
		return f
	end
	for _,plan in {{"CIVIC ARCHIVE",archive},{"EAST EXCHANGE",exchange}} do
		local host=town.EastDistrict:FindFirstChild(plan[1],true)
		local root=new(host)
		local cf=floor(host.Foundation)
		for level,layout in plan[2] do
			populate(folder(root,"Level"..level),cf*CFrame.new(0,12*(level-1),0),layout,"Town")
		end
	end
	local hall=town.TownHall.Middle
	populate(new(hall),floor(hall.Floor),{
		{"Bulletin",-8,1.38,0,"HOUSING REGISTER"},
		{"Bulletin",8,1.38,0,"COUNCIL NOTICES"},
		{"Marquee",0,14.23,0,"CIVIC SERVICES",10.2},
	},"Town")
	populate(new(town.Library),floor(town.Library.Floor),{
		{"Bulletin",-10.8,13.92,180,"BOOK EXCHANGE"},
		{"Files",10.8,13.72,180,"LOCAL HISTORY"},
	},"Town")
	populate(new(town.Clinic),floor(town.Clinic.Floor),{
		{"BreakRoom",-11.65,10.85,180,"WASH   /   SCRUB"},
		{"Bulletin",14.85,9.36,-90,"TRIAGE"},
	},"Town")
	populate(new(town.Refuge),floor(town.Refuge.Floor),{
		{"BreakRoom",2.62,-23.95,0,"POTABLE WATER"},
		{"Reception",-22.64,8.55,90,"RATION DESK"},
		{"Bulletin",-22.75,18.66,90,"MISSING PERSONS"},
		{"Waiting",14.65,-5.7,0},
	},"Town")
	local market=town.Square.Market
	local stalls={}
	for _,r in market:GetChildren() do
		if r.Name=="Stall" and r:FindFirstChild("CounterTop") then table.insert(stalls,r) end
	end
	table.sort(stalls,function(a,b) return a.CounterTop.Position.X<b.CounterTop.Position.X end)
	for i,r in stalls do
		populate(new(r),floor(r.CounterTop),{{i%3==0 and "SalesLedger" or "Scale",3.36,0,0}},"Town")
	end
end

function Public.remove()
	check()
	for _,f in workspace.Town:GetDescendants() do
		if f.Name=="PublicRooms" and f:GetAttribute(tag) then f:Destroy() end
	end
end

function Public.install()
	check()
	local targets={}
	local old=storage:FindFirstChild("CityInteriors")
	assert(not old or old:GetAttribute(tag),"Unmanaged CityInteriors")
	local catalog=folder(nil,"CityInteriors")
	local ok,err=pcall(function()
		for _,style in {"Town","LosAngeles","LasVegas"} do kit.catalog(style).Parent=catalog end
		build(targets)
	end)
	if not ok then
		for _,pair in targets do pair[2]:Destroy() end
		catalog:Destroy()
		error(err)
	end
	Public.remove()
	if old then old:Destroy() end
	catalog.Parent=storage
	for _,pair in targets do pair[2].Parent=pair[1] end
	return #targets
end
return Public
