-- Exterior-only infill. Street side is local +Z.
local kit=require(script.Parent.DeadCity)
local ruins=require(script.Parent.ReactorDistrict)
local C,V,A=CFrame.new,Vector3.new,CFrame.Angles
local stone={"AD9D85","B8AF9C","917867","9A9888","BCAC94"}
local roofs={"995B41","7B4435","A36A47","59463D"}
return function(parent,cf,w,d,index,small,style,rng,band)
	if small and (band==1 or index%3~=0) then
		local m=ruins.ruin(parent,cf,band,index,rng)
		m:ScaleTo(math.min((w-1)/61,d/47))
		m:SetAttribute("ShellOnly",true)
		return
	end
	local house=w<60 and not small
	local wing=w>=82 and index%3~=0
	local m=kit.model(parent,house and "Bungalow" or wing and "Courtyard block" or "Commercial shell",cf)
	local severe=small or index%4==0
	m:SetAttribute("ShellOnly",true)
	m:SetAttribute("ExteriorWeathered",true)
	m:SetAttribute("Decay",severe and "Devastated" or "Ruined")
	if small then m:SetAttribute("DamageRing",band) end
	local b=kit.factory(m,cf,m:GetAttribute("Decay"))
	local tone=small and "7C6A5E" or stone[rng:NextInteger(1,#stone)]
	local n=house and 1 or small and rng:NextInteger(1,4) or rng:NextInteger(2,style==1 and 4 or 7)
	local depth=wing and d*.55 or d-2
	local width=w-3
	local z=(d-depth)/2-1
	local height=n*11
	local function pane(x,y,front,span,h)
		local g=b("Damaged glazing",x,y,front,span,h,.19,"plain",small and "454545" or "46606B")
		g.Material=Enum.Material.Glass
		g.Transparency=rng:NextNumber(.2,.45)
		g.Reflectance=.085
		g:SetAttribute("NV_ExteriorGlass",true)
	end
	b("Shell",0,height/2,z,width,height,depth,house and "plaster" or "brick",tone,true)
	for level=1,n do
		local y=level*11-5
		local front=z+depth/2
		pane(0,y,front+.12,width*.91,6)
		pane(0,y,z-depth/2-.12,width*.87,5.5)
		b("Burned bay",width*(level%3-1)*.23,y,front+.26,width*.14,6.2,.16,"plain","23221F")
		if level==1 or severe and level==n then
			for j=-1,1,2 do
				b("Board",width*(level%3-1)*.23,y+j,front+.5,width*.16,.55,.29,"wood","6C4F37",false,2,A(0,0,j*.23))
			end
		end
	end
	for i=-2,2 do
		b("Pilaster",i*width*.183,height/2,z+depth/2+.22,1.1,height,.71,"stone",tone)
	end
	b("Closed entry",0,4,z+depth/2+.66,7,8,.38,"rust","403C34",true)
	b("Canopy",0,9.8,z+depth/2+1.74,14,.65,4,"iron","675D4B",true,nil,A(.08,0,.04))
	if wing then
		local span=width*.34
		local deep=d-depth-2
		local x=(index%2==0 and 1 or -1)*(width-span)*.5
		local h=height*.72
		b("Wing",x,h/2,-d/2+deep/2+1,span,h,deep,"stone",tone,true)
		b("Wing cornice",x,h,-d/2+deep/2+1,span+.7,1,deep+.73,"stone","B3A895",true)
		for j=1,math.floor(h/10) do pane(x,10*j-5,-d/2+.87,span*.8,5.4) end
	end
	if house then
		for _,s in {-1,1} do
			b("Clay pitch",width*s*.25,height+2.2,z,depth+1,4.4,width/2,"brick",roofs[index%4+1],true,nil,A(0,-s*math.pi/2,0),"WedgePart")
		end
	else
		b("Roof",0,height,z,width+1,.7,depth+1,"stone","89877E",true)
		b("Duct bank",width*.24,height+1.6,z,12,3,9,"iron","72726A",true)
		for i=1,2 do b("Fan",width*.24+i*5-7.5,height+3.2,z,.4,4,4,"iron","3D4141",false,2,A(0,0,math.pi/2)).Shape=Enum.PartType.Cylinder end
		if severe then
			for j=1,4 do b("Sheared column",-width*.41+j*5,height+2,z-4,.8,3+j,.9,"rust","5A4638",true,nil,A(.1,j,.07*j)) end
			b("Slumped parapet",-width*.25,height+2,z+4,18,.8,6,"stone","66584B",true,nil,A(.19,0,-.22))
		end
	end
	local soot=Instance.new("Decal")
	soot.Face=Enum.NormalId.Back
	soot.Texture="rbxassetid://486848095"
	soot.Color3=Color3.fromHex("211F1C")
	soot.Transparency=severe and .11 or .34
	soot.Parent=m.Shell
end
