local R={}
local places=workspace:WaitForChild("Map"):WaitForChild("Places")
local bounds={}
for _,id in {"Airfield","Pyramid","PowerPlant"} do
	local m=places:FindFirstChild(id)
	if m then
		local cf,size=m:GetBoundingBox()
		bounds[id]={cf=cf,half=size/2}
	end
end
local plant=places:FindFirstChild("PowerPlant")
local reactor=plant and plant:FindFirstChild("Reactor")
if reactor then R.core=reactor:GetPivot().Position end
function R.In(id,pos)
	local zone=bounds[id]
	if not zone then return false end
	local p=zone.cf:PointToObjectSpace(pos)
	return math.abs(p.X)<=zone.half.X and math.abs(p.Z)<=zone.half.Z
end
function R.Dose(pos)
	if not R.core or not R.In("PowerPlant",pos) then return 0 end
	local d=((pos-R.core)*Vector3.new(1,0,1)).Magnitude
	return 1.35*math.max(0,1-d/130)^1.5
end
return R
