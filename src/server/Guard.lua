local Players = game:GetService("Players")
local Guard = {}
local states = setmetatable({}, {__mode="k"})
local function state(p)
	if not states[p] then states[p]={} end
	return states[p]
end

function Guard.Allow(p, channel, rate, burst)
	local s, now = state(p), os.clock()
	local b = s[channel] or {left=burst, time=now}
	s[channel] = b
	b.left = math.min(burst, b.left + (now-b.time)*rate)
	b.time = now
	if b.left < 1 then return false end
	b.left -= 1
	return true
end

function Guard.Valid(value, depth, budget)
	local kind = typeof(value)
	if kind=="number" then return math.abs(value)<1e15 end
	if kind=="Vector3" then return value.Magnitude < 1e7 end
	if kind=="Vector2" then return value.Magnitude < 1e7 end
	if kind=="CFrame" then
		for _,n in ipairs({value:GetComponents()}) do if not (math.abs(n)<1e7) then return false end end
	end
	if kind=="string" then return #value<=2048 and utf8.len(value)~=nil end
	if kind=="table" then
		depth, budget = depth or 0, budget or {512}
		if depth>=5 then return false end
		for k,v in pairs(value) do
			budget[1]-=1
			if budget[1]<0 or not Guard.Valid(k,depth+1,budget) or not Guard.Valid(v,depth+1,budget) then return false end
		end
	end
	return true
end

function Guard.Wrap(name, handler)
	local fast = name=="Attack" or name=="SetLook"
	return function(player,...)
		if not Guard.Allow(player,"all",110,180) or not Guard.Allow(player,"remote:"..name,fast and 60 or 12,fast and 90 or 24)
			or select("#",...)>16 or not Guard.Valid({...}) then return end
		return handler(player,...)
	end
end
function Guard.Connect(remote,handler)
	return remote.OnServerEvent:Connect(Guard.Wrap(remote.Name,handler))
end

function Guard.Near(p, position, range)
	local c=p.Character
	local h=c and c:FindFirstChildOfClass("Humanoid")
	local r=c and c:FindFirstChild("HumanoidRootPart")
	return r and h and h.Health>0 and (r.Position-position).Magnitude<=range
end
function Guard.Reset(p) state(p).motion=nil end
function Guard.Start()
	task.spawn(function()
		while task.wait(0.35) do
			for _,p in Players:GetPlayers() do
				local c=p.Character
				local r=c and c:FindFirstChild("HumanoidRootPart")
				local h=c and c:FindFirstChildOfClass("Humanoid")
				if not r or not h or h.Health<=0 or h.SeatPart or r.Anchored then Guard.Reset(p) continue end
				local s, now = state(p),os.clock()
				local m=s.motion
				if m and m.root==r and now-m.at<2 then
					local delta=r.Position-m.cf.Position
					local horizontal=Vector3.new(delta.X,0,delta.Z).Magnitude
					local limit=math.max(h.WalkSpeed*1.8,40,(c:GetAttribute("OpsSpeed") or 0)*1.8,c:GetAttribute("OpsFly") and 110 or 0)*(now-m.at)
					local excess=math.max(0,m.excess+math.max(horizontal,delta.Y)-limit)
					if excess>60 or not Guard.Valid(r.Position) then
						r.CFrame=m.safe
						r.AssemblyLinearVelocity=Vector3.zero
						p:SetAttribute("MovementCorrections",(p:GetAttribute("MovementCorrections") or 0)+1)
						excess=0
					end
					m.excess=excess
					if excess==0 then m.safe=r.CFrame end
				else
					m={root=r,excess=0,safe=r.CFrame}
					s.motion=m
				end
				m.at,m.cf=now,r.CFrame
			end
		end
	end)
end
return Guard
