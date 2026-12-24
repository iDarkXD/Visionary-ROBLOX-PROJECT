local Debris = game:GetService("Debris")
local Lightning = {}
local random = Random.new()

local function segment(parent, a, b, width)
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = false, false, false, false
	p.Material = Enum.Material.Neon
	p.Color = Color3.fromRGB(202, 225, 255)
	p.Size = Vector3.new(width, width, (b - a).Magnitude)
	p.CFrame = CFrame.lookAt((a + b) / 2, b)
	p.Parent = parent
	return p
end

local function strike(at, low, distance)
	local model = Instance.new("Folder")
	model.Name = "LightningBolt"
	model.Parent = workspace
	Debris:AddItem(model, 0.22)
	local last = at
	local count = low and 7 or 17
	for i = 1, count do
		local nextPoint = at + Vector3.new(random:NextNumber(-9,9), i * 245 / count, random:NextNumber(-8,8))
		local p = segment(model, last, nextPoint, 0.45)
		if i == 1 then
			local glow = Instance.new("PointLight")
			glow.Brightness, glow.Range, glow.Color = 5, 48, p.Color
			glow.Parent = p
		elseif not low and i % 4 == 0 then
			local fork = last + Vector3.new(18, -18, 8)
			segment(model, last, fork, 0.18)
			segment(model, fork, fork + Vector3.new(6, -15, -6), 0.09)
		end
		last = nextPoint
	end
	-- Set the numeric asset ID on SoundService after import by the experience owner.
	local soundService = game:GetService("SoundService")
	local id = tonumber(soundService:GetAttribute("WeatherThunderId"))
	if id and id > 0 then
		task.delay(distance / 1100, function()
			local thunder = Instance.new("Sound")
			thunder.SoundId = "rbxassetid://" .. tostring(id)
			thunder.Volume = 0.75 / (1 + distance / 140)
			thunder.Parent = soundService
			Debris:AddItem(thunder, 12)
			thunder:Play()
		end)
	end
end

function Lightning.Start(active, graphics)
	workspace:GetAttributeChangedSignal("WeatherStrikeTime"):Connect(function()
		local when = workspace:GetAttribute("WeatherStrikeTime")
		local at = workspace:GetAttribute("WeatherStrike")
		if not when or not at or not active() then return end
		local delay = when - workspace:GetServerTimeNow()
		local distance = (workspace.CurrentCamera.CFrame.Position - at).Magnitude
		if delay < 0 or distance > 950 then return end
		if distance < 95 then
			local mark = segment(workspace, at, at + Vector3.yAxis * 2, 0.12)
			mark.Name = "StrikeWarning"
			local sparks = Instance.new("Sparkles")
			sparks.SparkleColor = mark.Color
			sparks.Parent = mark
			Debris:AddItem(mark, delay)
		end
		task.delay(delay, function()
			if active() and workspace:GetAttribute("WeatherStrikeTime") == when then
				strike(at, graphics.IsLow(), distance)
			end
		end)
	end)
end

return Lightning
