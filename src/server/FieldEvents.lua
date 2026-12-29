local F=require(script.Parent.Facilities)
local A=require(script.Parent.Frontier)
local I=require(script.Parent.PlayerInventory)
local E={}
local V=Vector3.new
local types={"Convoy","Crash","Supplies","Patrol"}
function E.Begin(kind)
	if workspace:FindFirstChild("FieldIncident") or not table.find(types,kind) then return end
	local group=Instance.new("Folder")
	group.Name="FieldIncident"
	group.Parent=workspace
	local base=kind=="Patrol" and V(-2950,-1,1480) or V(-3080,25,6900)
	local label=kind.." / "..(kind=="Patrol" and "Forest camp" or "Airfield tarmac")
	workspace:SetAttribute("FieldEvent",label)
	for _,p in game.Players:GetPlayers() do I.Notify(p,label,true) end
	local function escort(role,point)
		local m=A.Spawn(role,point,true)
		group.Destroying:Once(function() m:Destroy() end)
	end
	if kind=="Patrol" then
		escort("Mercenary",base+V(6,0,0))
		escort("Mercenary",base-V(8,0,0))
	else
		if kind~="Supplies" then
			local model=workspace.Map.Places.Bunker:FindFirstChild("Pickup")
			for i=1,kind=="Convoy" and 3 or 1 do
				local car=model:Clone()
				for _,x in car:GetDescendants() do
					if x:IsA("BasePart") then x.Anchored=true x.CanCollide=false end
					if x:IsA("LuaSourceContainer") or x:IsA("ProximityPrompt") then x:Destroy() end
				end
				local function place(t)
					car:PivotTo(CFrame.new(base+V((i-1)*25-t,3,0))*CFrame.Angles(0,0,kind=="Crash" and 2.7 or 0))
				end
				place(0)
				car.Parent=group
				if kind=="Crash" then
					Instance.new("Smoke",car:FindFirstChildWhichIsA("BasePart",true))
				else
					task.spawn(function()
						for n=1,180 do if not car.Parent then return end place(n*0.5) task.wait(0.1) end
					end)
				end
			end
		end
		if kind=="Convoy" then escort("Soldier",base+V(-70,4,10)) end
		local crate=F.Part(group,"Salvage",base+V(kind=="Convoy" and -65 or 0,1.5,9),V(5,3,3))
		local left=4
		local claimed={}
		F.Prompt(crate,kind,kind=="Crash" and "Salvage / Car Key" or "Recover supplies",function(p)
			if left<=0 or claimed[p.UserId] then return end
			if kind=="Crash" and I.Count(p,"CarKey")<1 then return I.Notify(p,"Requires Car Key") end
			local id=kind=="Crash" and "GasCan" or kind=="Convoy" and "FirstAidKit" or "Bandage"
			if I.Give(p,{id=id,amount=id~="GasCan" and 1 or nil}) then
				claimed[p.UserId]=true
				require(script.Parent.Community).Salvage(p)
				left-=1
				if left==0 then crate:Destroy() end
			end
		end)
	end
	group.Destroying:Once(function() workspace:SetAttribute("FieldEvent",nil) end)
	game.Debris:AddItem(group,240)
	return group
end
function E.Start()
	task.spawn(function()
		local previous
		while task.wait(math.random(420,780)) do
			local kind
			repeat kind=types[math.random(#types)] until kind~=previous
			previous=kind
			E.Begin(kind)
		end
	end)
end
return E
