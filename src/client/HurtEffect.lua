--[[
	HurtEffect (ModuleScript, client only)

	When the player is hurt, the edges of the screen turn red, above all the one on the side that it
	comes from, and the view goes to where they are pushed (see HitMarks, on the server). With little
	health left, some of the red stays.

		HurtEffect.Start()
]]

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local HitReactions = require(script.Parent:WaitForChild("Animation"):WaitForChild("HitReactions"))
local CameraFeel = require(script.Parent:WaitForChild("CameraFeel"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create = UiKit.create

local HurtEffect = {}

local COLOR = Color3.fromRGB(140, 8, 8)
local DEPTH = 0.26 -- Share of the screen that each edge takes.
local FADE_SECONDS = 1.1
local WORST_HIT = 35 -- Losing this much health at once, the edges are as red as they get.
local MAX_OPACITY = 0.65
local LOW_HEALTH = 0.3 -- Share of the health.
local FELT_AROUND = 0.35 -- Share of the red of the edges that are not on the side that it comes from.
local MARKED = 0.5 -- Seconds: the health lost so near to a hit was because of it.
-- Where each edge is, its size, and the rotation of its gradient: it begins at the border. And from
-- where what turns it red comes, seen by the player.
local EDGES = {
	{ Vector2.new(0, 0), UDim2.fromScale(DEPTH, 1), 0, -Vector3.xAxis },
	{ Vector2.new(1, 0), UDim2.fromScale(DEPTH, 1), 180, Vector3.xAxis },
	{ Vector2.new(0, 0), UDim2.fromScale(1, DEPTH), 90, -Vector3.zAxis },
	{ Vector2.new(0, 1), UDim2.fromScale(1, DEPTH), 270, Vector3.zAxis },
}

local player = Players.LocalPlayer
local pain = 0 -- From 0 to 1.
local hitFrom = Vector3.zero -- From where the last hit came, seen by the player; zero if nobody knows.

-- To where the last hit pushes that character, seen by them; nil if what has hurt them was not a hit.
local function pushOf(character)
	local hitAt, direction = character:GetAttribute("HitAt"), character:GetAttribute("HitDirection")
	local root = character:FindFirstChild("HumanoidRootPart")
	if not hitAt or not direction or not root or workspace:GetServerTimeNow() - hitAt > MARKED then
		return nil
	end
	return root.CFrame:VectorToObjectSpace(direction)
end

local function watchCharacter(character)
	pain = 0
	local humanoid = character:WaitForChild("Humanoid", 10)
	if not humanoid then
		return
	end
	local health = humanoid.Health
	humanoid.HealthChanged:Connect(function(newHealth)
		local lost = health - newHealth
		health = newHealth
		if lost > 1 then
			pain = math.min(1, pain + 0.25 + lost / WORST_HIT)
			local push = pushOf(character)
			hitFrom = push and -push or Vector3.zero
			if push then
				CameraFeel.Flinch(push, character:GetAttribute("HitKind"), HitReactions.Force(character))
			end
			CameraFeel.Shake(math.min(1, lost / WORST_HIT) * (push and 0.4 or 1))
		end
	end)
end

-- How much red there is because of the little health left.
local function weakness()
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	local share = humanoid and humanoid.Health / math.max(humanoid.MaxHealth, 1) or 1
	if share >= LOW_HEALTH or share <= 0 then
		return 0
	end
	return (1 - share / LOW_HEALTH) * (0.5 + 0.12 * math.sin(os.clock() * 4))
end

function HurtEffect.Start()
	local gui = create("ScreenGui", player:WaitForChild("PlayerGui"), {
		Name = "VisionaryHurt",
		ResetOnSpawn = false,
		DisplayOrder = -1,
		ScreenInsets = Enum.ScreenInsets.None,
	})
	local edges = {}
	for _, edge in ipairs(EDGES) do
		local frame = create("Frame", gui, {
			AnchorPoint = edge[1],
			Position = UDim2.fromScale(edge[1].X, edge[1].Y),
			Size = edge[2],
			BackgroundColor3 = COLOR,
			BorderSizePixel = 0,
		})
		create("UIGradient", frame, { Rotation = edge[3], Transparency = NumberSequence.new(0, 1) })
		table.insert(edges, { frame = frame, side = edge[4] })
	end

	RunService.RenderStepped:Connect(function(deltaTime)
		pain = math.max(0, pain - deltaTime / FADE_SECONDS)
		local weak = weakness()
		gui.Enabled = math.max(pain, weak) > 0.01
		for _, edge in ipairs(edges) do
			local share = 1
			if hitFrom ~= Vector3.zero then
				share = FELT_AROUND + (1 - FELT_AROUND) * math.max(0, hitFrom:Dot(edge.side))
			end
			edge.frame.BackgroundTransparency = 1 - math.max(pain * share, weak) * MAX_OPACITY
		end
	end)
	player.CharacterAdded:Connect(watchCharacter)
	if player.Character then
		task.spawn(watchCharacter, player.Character)
	end
end

return HurtEffect
