-- Material sources from Roblox Creator Store, in color / normal / roughness order.
-- Concrete and Brick-2: mo2409 11417133447. Asphalt: TheRobloxGamer15782 11135057011.
-- Plaster: RUBYMP2009 15881250566. No imported models or code.
local Materials={}
local maps={
	Concrete={11382037904,11382038989,11382039882,13,"DEDCD5"},
	Brick={11387934031,11387940794,11387944490,10,"D3CCC0"},
	Asphalt={11135004620,11135010084,11135019518,24,"F2F2EE"},
	Plaster={15881129162,15881134315,15881131398,11,"C9C3AE"},
}
local service=game:GetService("MaterialService")
local function installVariants()
	for name,data in pairs(maps) do
		local id="Town_"..name
		local mat=service:FindFirstChild(id) or Instance.new("MaterialVariant")
		assert(not mat.Parent or mat:GetAttribute("TownFinish"),"Material name already in use")
		mat.Name=id
		mat:SetAttribute("TownFinish",true)
		mat.BaseMaterial=Enum.Material[name]
		mat.ColorMap="rbxassetid://"..data[1]
		mat.NormalMap="rbxassetid://"..data[2]
		mat.RoughnessMap="rbxassetid://"..data[3]
		mat.StudsPerTile=data[4]
		mat.MaterialPattern=Enum.MaterialPattern.Regular
		mat.Parent=service
	end
end
local surfaces={Walls=true,Flagstones=true,Floor=true,RoofFloor=true,Parapet=true,Bricks=true,
	Plinth=true,Ceiling=true,Chimney=true,Coping=true,Limewash=true}
function Materials.Install(town)
	installVariants()
	local count=0
	for _,p in town:GetDescendants() do
		if not p:IsA("BasePart") then continue end
		local name=p.Material.Name
		local data=maps[name]
		if not data or not (surfaces[p.Name] or p:GetAttribute("StreetSurface")) then continue end
		if p.MaterialVariant~="" and p.MaterialVariant~="Town_"..name then continue end
		if not p:GetAttribute("BaseTint") then p:SetAttribute("BaseTint",p.Color) end
		p.MaterialVariant="Town_"..name
		p.Color=Color3.fromHex(data[5]):Lerp(p:GetAttribute("BaseTint"),name=="Plaster" and .38 or .12)
		p:SetAttribute("TownTint",p.Color)
		p:AddTag("TownMaterial")
		count+=1
	end
	return count
end
return Materials
