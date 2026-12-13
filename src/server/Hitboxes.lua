--[[
	Hitboxes (ModuleScript, server only)

	Bigger boxes, unseen, around the parts of a body, so that shots and blows that only just miss it
	still hit it. Each one is a part named NAME inside the part that it is around, welded to it: it
	does not collide or touch anything, it only stops rays. What hits one has hit its parent (see
	Hitboxes.PartOf), so the head still counts as the head.

		Hitboxes.Add(body)      -- After it has its size (ScaleTo).
		Hitboxes.Remove(body)   -- When it dies: shots go through the corpse.
		Hitboxes.PartOf(part) -> the part of the body that it is, or the part itself
]]

local Hitboxes = {}

Hitboxes.NAME = "Hitbox"

-- Times the size of each part. TODO: decision pending (balance of the hitboxes).
local GROWTH = {
	Head = 1.6,
	UpperTorso = 1.45, LowerTorso = 1.45,
	LeftUpperArm = 1.5, RightUpperArm = 1.5, LeftLowerArm = 1.5, RightLowerArm = 1.5,
	LeftUpperLeg = 1.4, RightUpperLeg = 1.4, LeftLowerLeg = 1.4, RightLowerLeg = 1.4,
}

function Hitboxes.Add(body)
	for name, times in pairs(GROWTH) do
		local part = body:FindFirstChild(name)
		if part and part:IsA("BasePart") and not part:FindFirstChild(Hitboxes.NAME) then
			local box = Instance.new("Part")
			box.Name = Hitboxes.NAME
			box.Size = part.Size * times
			box.CFrame = part.CFrame
			box.Transparency = 1
			box.CanCollide = false
			box.CanTouch = false
			box.CanQuery = true
			box.Massless = true
			box.CastShadow = false
			local weld = Instance.new("WeldConstraint")
			weld.Part0, weld.Part1 = part, box
			weld.Parent = box
			box.Parent = part
		end
	end
end

function Hitboxes.Remove(body)
	for _, part in ipairs(body:GetDescendants()) do
		if part.Name == Hitboxes.NAME and part:IsA("BasePart") then
			part:Destroy()
		end
	end
end

function Hitboxes.PartOf(part)
	if part.Name == Hitboxes.NAME and part.Parent and part.Parent:IsA("BasePart") then
		return part.Parent
	end
	return part
end

return Hitboxes
