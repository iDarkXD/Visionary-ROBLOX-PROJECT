-- Run in the Studio client command bar during Play.
local player = game:GetService("Players").LocalPlayer
local client = player.PlayerScripts.Client
local tree = require(client.SkillTree)
local poses = require(client.Animation.BodyPoses)
local layout = require(client.Progression.WheelLayout)

for _, small in { false, true } do
	local gui = Instance.new("ScreenGui")
	local view = tree.New(gui, {
		size = Vector2.new(950, 540),
		isSmall = small,
		left = 0,
		onNear = function() end,
	})
	assert(view.leave.Text == "Leave this class")
	assert(view.frame.Parent == gui and #view.frame:GetChildren() > 0)
	view:Destroy()
	assert(#gui:GetChildren() == 0)
	gui:Destroy()
end

assert(math.abs(layout.angleOf(1) + math.pi / 2) < 0.00001)
assert((layout.onBranch(1, Vector2.new(10, 0)) - Vector2.new(0, -10)).Magnitude < 0.00001)
local along, lift = poses.stepAt(0.25, 0.5)
assert(along == 0 and lift == 0)
local _, raised = poses.stepAt(0.75, 0.5)
assert(math.abs(raised - 1) < 0.00001)
return "Skill views, wheel layout and step cycle OK"
