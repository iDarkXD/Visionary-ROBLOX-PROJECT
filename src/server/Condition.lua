local Condition={}
function Condition.Wear(entry,amount)
	if entry then entry.condition=math.max(0,(entry.condition or 100)-amount) end
end
function Condition.Restore(entry,saved)
	local n=saved.condition
	if type(n)=="number" and n==n then entry.condition=math.clamp(n,0,100) end
end
function Condition.Start()
	local I=require(script.Parent.PlayerInventory)
	local use=require(script.Parent.ItemUse)
	task.spawn(function()
		while task.wait(5) do
			for _,p in game.Players:GetPlayers() do
				local c=p.Character
				if not c or not c:GetAttribute("Light") then continue end
				local e=use.GetHeld(p)
				if not e or e.id~="Flashlight" then
					c:SetAttribute("Light",nil)
				else
					if not c:GetAttribute("OpsNoWear") then Condition.Wear(e,0.5) end
					if e.condition==0 then c:SetAttribute("Light",nil) end
					I.Refresh(p)
				end
			end
		end
	end)
end
return Condition
