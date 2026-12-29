local Condition={}
function Condition.Wear(entry,amount)
	if entry then entry.condition=math.max(0,(entry.condition or 100)-amount) end
end
function Condition.Restore(entry,saved)
	local n=saved.condition
	if type(n)=="number" and n==n then entry.condition=math.clamp(n,0,100) end
end
function Condition.Factor(entry)
	return 0.4+0.6*(entry.condition or 100)/100
end
return Condition
