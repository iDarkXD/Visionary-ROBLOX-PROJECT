local K = require(script.Parent.Kit)
local b, v, rgb = K.Block, Vector3.new, Color3.fromRGB
local shadow, steel = K.Dark, K.Steel

return function(kind)
	local ammo = kind == "AmmoLocker"
	local w, h = ammo and 2.75 or 2.25, ammo and 4.42 or 6.05
	local shell = ammo and rgb(85, 97, 62) or rgb(71, 91, 91)
	local face = ammo and rgb(108, 121, 76) or rgb(91, 116, 113)
	local ink = ammo and K.Gold or K.Cream
	local model = K.New(kind, v(w, h, 1.82), "Uncommon")
	local door = K.Moving(model, v(-w/2+0.06, h/2, -0.9), v(0, 106, 0))
	b(model, "Back", v(w, h-0.18, 0.1), v(0, h/2, 0.82), shadow)
	b(model, "Plinth", v(w-0.13, 0.23, 1.56), v(0, 0.115, 0), shadow)
	for _, y in {0.26, h-0.08} do
		b(model, "Frame", v(w+0.07, 0.15, 1.84), v(0, y, 0), shell)
	end
	for _, s in {-1, 1} do
		b(model, "Side", v(0.1, h-0.4, 1.75), v(s*(w/2-0.05), h/2+0.1, 0), shell)
		for _, z in {-0.52, 0.52} do
			b(model, "Bead", v(0.038, h-0.85, 0.07), v(s*w/2, h/2+0.1, z), face)
		end
	end
	for _, y in (ammo and {1.14, 1.98, 2.82, 3.66} or {0.9, 4.68}) do
		b(model, "Shelf", v(w-0.2, 0.09, 1.52), v(0, y, 0), face)
		b(model, "Lip", v(w-0.2, 0.14, 0.048), v(0, y, -0.76), steel)
	end
	if not ammo then
		for _, y in {1.04, 3.65} do
			b(model, "Rack", v(w-0.2, 0.16, 0.64), v(0,y,0.47), shell)
			for i = -2, 2 do
				b(model, "Spacer", v(0.085, 0.16, 0.46), v(i*0.44,y,-0.08), shadow)
			end
		end
	end
	b(door, "Door", v(w-0.2, h-0.55, 0.1), v(0,h/2+0.09,-0.85), face)
	b(door, "Header", v(w-0.2,0.13,0.035), v(0,h-0.31,-0.91), ink)
	for _, y in {0.65,h/2,h-0.56} do
		b(door, "Hinge", v(0.23,0.1,0.1), v(-w/2+0.075,y,-0.91), steel,
			nil, CFrame.Angles(0,0,math.pi/2)).Shape = Enum.PartType.Cylinder
	end
	for _, y in {0.68, h-1.01} do
		for i=0,3 do
			b(door, "Vent", v(w*0.54, 0.06, 0.03), v(0,y+i*0.125,-0.915), shadow)
			b(door, "Louver", v(w*0.56, 0.045, 0.08), v(0,y+i*0.125+0.04,-0.933), shell,
				nil, CFrame.Angles(0.3,0,0))
		end
	end
	local x = w/2-0.34
	b(door, "Recess", v(0.29,0.83,0.055), v(x,h*0.45,-0.92), shadow)
	b(door, "Pull", v(0.1,0.45,0.15), v(x,h*0.45+0.075,-1), steel)
	b(door, "Lock", v(0.08,0.13,0.13), v(x,h*0.45-0.25,-0.98), K.Gold,
		nil,CFrame.Angles(0,math.pi/2,0)).Shape = Enum.PartType.Cylinder
	K.Plate(door, ammo and "AMMO" or "WEAPONS", 0,h-1.48,-0.92,w*0.76,0.38,shadow,ink)
	K.Plate(door, ammo and "A / 12" or "W / 03", 0,h-1.86,-0.92,0.95,0.23,face,ink,Enum.Font.Code)
	if ammo then
		for i=-1,1 do
			b(door,"Stripe",v(0.12,0.48,0.026),v(i*0.25,1.88,-0.92),ink,nil,CFrame.Angles(0,0,-0.32))
		end
	else
		for _, dx in {-0.43,0.43} do
			b(door, "PressedRib", v(0.065,2.22,0.045), v(dx,2.69,-0.92),shell)
		end
		for i=1,3 do
			b(door, "Rank", v(0.42,0.081,0.03), v(0,3.1+i*0.165,-0.92), ink)
		end
	end
	return model
end
