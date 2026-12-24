-- Tint pass. Preserve albedo detail and the original physical material.
return function(color,strength)
	return color:Lerp(Color3.fromHex("98522F"),math.clamp(strength,0,1)*0.33)
end
