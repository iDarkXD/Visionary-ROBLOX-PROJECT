-- Tint pass. Preserve albedo detail and the original physical material.
return function(color,strength)
	return color:Lerp(Color3.fromHex("4F554C"),math.clamp(strength,0,1)*0.26)
end
