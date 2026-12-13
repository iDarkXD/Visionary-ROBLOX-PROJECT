-- Shared details for the second collection. All fronts face -Z.
local K = require(script.Parent.Kit)
local v, b = Vector3.new, K.Block
local F = {}

function F.Round(parent, name, pos, diameter, length, color, axis)
	local rotation = axis == "Y" and CFrame.Angles(0,0,math.pi/2)
		or axis == "Z" and CFrame.Angles(0,math.pi/2,0) or CFrame.identity
	local part = b(parent,name,v(length,diameter,diameter),pos,color,nil,rotation)
	part.Shape = Enum.PartType.Cylinder
	return part
end

function F.Pull(parent, pos, width, color, vertical)
	local direction = vertical and v(0,1,0) or v(1,0,0)
	for _,s in {-1,1} do
		b(parent,"Bracket",v(.105,.105,.17),pos+direction*(s*width*.43),color)
	end
	b(parent,"Grip",vertical and v(.092,width,.092) or v(width,.092,.092),pos-v(0,0,.096),color)
end

-- Open-front shell, recessed back and shelves.
function F.Cabinet(kind, w, h, d, color, shelves)
	local m = K.New(kind,v(w,h,d),"Common")
	b(m,"Back",v(w-.21,h-.2,.1),v(0,h/2,d/2-.05),color)
	for _,s in {-1,1} do
		b(m,"Side",v(.105,h-.2,d-.12),v(s*(w/2-.0525),h/2,.06),color)
		b(m,"Cap",v(w,.1,d-.12),v(0,h/2+s*(h/2-.05),.06),color)
	end
	for _,y in shelves do
		b(m,"Shelf",v(w-.2,.065,d-.31),v(0,y,.05),K.Steel)
	end
	return m
end

function F.Tray(m, size, y, color)
	local w, h, d = size.X, size.Y, size.Z
	b(m,"Base",v(w,.095,d),v(0,y+.0475,0),color)
	b(m,"Lining",v(w-.14,.03,d-.14),v(0,y+.1,0),K.Dark)
	for _,s in {-1,1} do
		b(m,"End",v(.09,h,d),v(s*(w/2-.045),y+h/2,0),color)
		b(m,"Panel",v(w-.16,h,.09),v(0,y+h/2,s*(d/2-.045)),color)
	end
end

return F
