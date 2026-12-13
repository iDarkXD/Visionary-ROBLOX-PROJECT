-- Studio Edit command bar. Recover the existing town without rebuilding terrain or props.
-- Coordinates match TownBuilder.ORIGIN, SPAWN and TownGround.PAVED_HEIGHT.
local town = workspace.Town
local spawn = town.Rules.SafeSpawn
local origin = CFrame.new(0, 24, 2500) * CFrame.Angles(0, math.pi / 2, 0)
local target = origin * CFrame.new(0, 0.35 + 0.05 - spawn.Size.Y / 2, 122)
local delta = target * spawn.CFrame:Inverse()
local count = 0
for _, part in town.Rules:GetChildren() do
	if part.Name == "SafeZone" then
		count += 1
		assert((delta * part.Position - Vector3.new(0, 65, 2500)).Magnitude < 0.02,
			"Spawn and zone centers disagree. Inspect individual parts before moving Town.")
	end
end
assert(count == 6, "Unexpected town layout")
if (spawn.Position - target.Position).Magnitude < 0.005 and spawn.CFrame.LookVector:Dot(target.LookVector) > 0.99999 then
	return "Already aligned"
end
local before = town:GetPivot()
town:SetAttribute("BeforeTerrainAlignment", before)
town:PivotTo((delta * before):Orthonormalize())
return spawn.CFrame
