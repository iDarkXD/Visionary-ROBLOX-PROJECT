-- Edit-time only. Install updates just the six urban layers, never rebuilds Town.
local gardens=require(script.Parent.TownGardens)
local commons=require(script.Parent.TownCommons)
local districts=require(script.Parent.TownDistricts)
local Urban={}
local function layers(town)
	local old=town:FindFirstChild("UrbanDetail")
	assert(not old or old:GetAttribute("Builder")=="TownUrban","Unmanaged urban detail")
	return old
end

function Urban.Remove(town)
	local old=layers(town)
	if old then old:Destroy() end
	for _,p in town:GetDescendants() do
		for _,key in {"Color","Transparency","NightColor"} do
			local orig=p:GetAttribute("UrbanOriginal"..key)
			if orig~=nil then
				if key=="NightColor" then p:SetAttribute(key,orig) else p[key]=orig end
				p:SetAttribute("UrbanOriginal"..key,nil)
			end
		end
	end
end

function Urban.Install(town)
	local old=layers(town)
	local root=Instance.new("Model")
	root.Name="UrbanDetail"
	root:SetAttribute("Builder","TownUrban")
	root.WorldPivot=town.Square.Fountain:GetPivot()
	local pending={}
	local function change(p,key,val)
		table.insert(pending,{p,key,val})
	end
	for _,row in ipairs({
		{"Gardens",gardens,town.Square},
		{"Commons",commons.Furniture,town.Square},
		{"Market",commons.Market,town.Square},
		{"Facades",districts.Facades,town},
		{"Routes",districts.Routes,town},
		{"Lighting",districts.Lighting,town.Square},
	}) do
		local group=Instance.new("Folder")
		group.Name,group.Parent=row[1],root
		row[2](row[3],group,change)
	end
	assert(layers(town)==old,"Town changed during build")
	if old then Urban.Remove(town) end
	for _,data in pending do
		local p,key,val=unpack(data)
		if key=="NightColor" then
			p:SetAttribute("UrbanOriginalNightColor",p:GetAttribute(key))
			p:SetAttribute(key,val)
		else
			p:SetAttribute("UrbanOriginal"..key,p[key])
			p[key]=val
		end
	end
	root.Parent=town
	return root
end
return Urban
