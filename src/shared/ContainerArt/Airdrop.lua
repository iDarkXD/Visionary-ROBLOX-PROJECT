-- Palletized rescue cargo with a split harness and a hinged cap.
local K = require(script.Parent.Kit)
local b, v, rgb = K.Block, Vector3.new, Color3.fromRGB
local orange, sun = rgb(194, 68, 32), rgb(247, 116, 44)
local olive, rail, black = rgb(91, 106, 78), rgb(65, 76, 61), K.Dark
local cloth = Enum.Material.Fabric

return function(kind)
	local box = K.New(kind, v(4.8, 3.9, 4), "Epic")
	local lid = K.Moving(box, v(0, 3.34, 1.93), v(102, 0, 0))
	for i = -1, 1 do
		b(box, "Runner", v(0.56, 0.32, 3.9), v(i*1.94, 0.16, 0), rail)
	end
	b(box, "Pallet", v(4.85, 0.19, 4.1), v(0, 0.40, 0), K.Steel)
	b(box, "Liner", v(4.55, 0.12, 3.72), v(0, 0.54, 0), black)
	b(lid, "Gasket", v(4.64, 0.09, 3.84), v(0, 3.34, 0), black)
	b(lid, "RescueCap", v(4.78, 0.4, 3.98), v(0, 3.58, 0), orange)
	for _, s in {-1, 1} do
		b(box, "Panel", v(4.58, 2.8, 0.16), v(0, 1.9, s*1.8), olive)
		b(box, "End", v(0.16, 2.8, 3.6), v(s*2.21, 1.9, 0), olive)
		b(box, "Band", v(4.6, 0.48, 0.045), v(0, 3.02, s*1.9), orange)
		b(box, "Band", v(0.045, 0.48, 3.7), v(s*2.31, 3.02, 0), orange)
		b(lid, "Strap", v(0.23, 0.068, 4.03), v(s*1.53, 3.81, 0), black, cloth)
		b(lid, "Strap", v(4.81, 0.068, 0.23), v(0, 3.816, s*1.27), black, cloth)
		for _, t in {-1, 1} do
			b(box, "Post", v(0.28, 2.86, 0.28), v(s*2.22, 1.9, t*1.81), rail)
			b(lid, "Corner", v(0.4, 0.44, 0.4), v(s*2.22, 3.59, t*1.81), sun)
			b(box, "Harness", v(0.23, 2.84, 0.09), v(s*1.53, 1.91, t*1.94), black, cloth)
			b(box, "Harness", v(0.09, 2.84, 0.23), v(s*2.35, 1.91, t*1.27), black, cloth)
			b(lid, "Harness", v(0.23, 0.49, 0.07), v(s*1.53, 3.59, t*2), black, cloth)
			b(lid, "Harness", v(0.07, 0.49, 0.23), v(s*2.4, 3.59, t*1.27), black, cloth)
			b(box, "Buckle", v(0.37, 0.46, 0.1), v(s*1.53, 2.48, t*2), K.Steel)
			b(box, "Tensioner", v(0.22, 0.25, 0.06), v(s*1.53, 2.48, t*2.07), black)
			b(box, "Rib", v(0.09, 1.94, 0.13), v(s*2.32, 1.66, t*0.78), rail)
			for i = 0, 1 do
				b(box, "Chevron", v(0.05, 0.15, 0.68), v(s*2.31, 1.5+i*0.47, t*0.26), K.Gold,
					nil, CFrame.Angles(-t*0.55, 0, 0))
			end
		end
	end
	for _, z in {-0.58, 0, 0.58} do
		b(lid, "Ridge", v(2.5, 0.08, 0.11), v(0, 3.81, z), sun)
	end
	K.Plate(box, "AIR DROP", 0, 1.55, -1.9, 2.35, 0.53, rail)
	K.Plate(box, "NV   /   07    •    RESCUE", 0, 1.08, -1.9, 2.2, 0.2, olive, K.Cream, Enum.Font.Code)
	for i = -2, 2 do
		b(box, "Canopy", v(0.22, 0.31-0.045*i*i, 0.035), v(i*0.22, 2.48-0.033*i*i, -1.91), K.Cream)
		b(box, "Cord", v(0.025, 0.43, 0.025), v(i*0.135, 2.21, -1.91), K.Cream, nil, CFrame.Angles(0,0,-i*0.37))
	end
	b(box, "Parcel", v(0.29, 0.19, 0.035), v(0, 1.99, -1.91), K.Cream)
	return box
end
