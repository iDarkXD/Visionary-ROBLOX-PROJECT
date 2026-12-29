--[[
	Pings (ModuleScript, client only)

	Marking where the player looks, with its key (see Inputs): a zombie is marked as an enemy, a
	crate or a bag as loot, and anything else as a place. The server shows the mark to the player
	and to their party (see Pings, on the server); each mark shows who put it and how far it is,
	through walls, for MARK_SECONDS; out of sight, it waits at the edge of the screen, on the side to
	turn to. Each player has one mark at a time: a new one takes the place of the last. A mark that
	lands near a zombie, crate or bag is marked as it (bags cannot be hit by rays).

		Pings.Start(CameraController, isInControl)
		Pings.GetMarks()   -> { { position, color }... }: the marks there are now (see Minimap)
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local LootChest = require(Shared:WaitForChild("LootChest"))
local Inputs = require(script.Parent:WaitForChild("Inputs"))
local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create = UiKit.create

local Pings = {}

local REACH = 1000
local SNAP = 4 -- Studs: a mark this close to a zombie or loot is put on it.
local METERS = 0.28 -- In a stud (as in Senses).
local MARK_SECONDS = 12
local MARK_WIDTH, MARK_HEIGHT = 140, 54
local EDGE = 12 -- Pixels kept from the screen's edge.
local LIFT = Vector3.new(0, 1.5, 0) -- The mark is drawn this far above the point.
local ZOMBIE_TAG, WORM_TAG = "Zombie", "Sandworm"
local BAG, DROPS = "LootBag", "Drops" -- See Drops, on the server.
local KINDS = {
	Here = { color = Color3.fromRGB(90, 200, 255), text = "Here" },
	Enemy = { color = Color3.fromRGB(255, 80, 70), text = "Enemy" },
	Loot = { color = Color3.fromRGB(255, 200, 70), text = "Loot" },
	-- Only from the server, for everybody (see Airdrops): without a name, and for longer.
	Airdrop = { color = Color3.fromRGB(255, 80, 60), text = "Airdrop", seconds = 15 * 60, nameless = true },
}

local player = Players.LocalPlayer
local controller -- CameraController
local isInControl
local remote
local screen -- ScreenGui
local marks = {} -- [who] = { frame, text, position, ends, title }

-- What the ray hit, as a kind of mark.
local function kindOf(instance)
	local model = instance:FindFirstAncestorOfClass("Model")
	while model do
		if CollectionService:HasTag(model, ZOMBIE_TAG) or CollectionService:HasTag(model, WORM_TAG) then
			return "Enemy"
		elseif CollectionService:HasTag(model, LootChest.TAG) or model.Name == BAG then
			return "Loot"
		end
		model = model.Parent and model.Parent:FindFirstAncestorOfClass("Model")
	end
	return "Here"
end

local function closeTo(model, position)
	return model:IsA("Model") and (model:GetPivot().Position - position).Magnitude <= SNAP
end

-- The kind of the zombie, crate or bag next to a position, else Here.
local function nearKind(position)
	for _, model in ipairs(CollectionService:GetTagged(ZOMBIE_TAG)) do
		if closeTo(model, position) then
			return "Enemy"
		end
	end
	local drops = workspace:FindFirstChild(DROPS)
	for _, model in ipairs(drops and drops:GetChildren() or {}) do
		if model.Name == BAG and closeTo(model, position) then
			return "Loot"
		end
	end
	for _, model in ipairs(CollectionService:GetTagged(LootChest.TAG)) do
		if closeTo(model, position) then
			return "Loot"
		end
	end
	return "Here"
end

local function ping()
	local character = player.Character
	if not character or not isInControl() then
		return
	end
	local aim = controller.GetAimCFrame()
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { character, workspace.CurrentCamera }
	local hit = workspace:Raycast(aim.Position, aim.LookVector * REACH, params)
	if not hit then
		return
	end
	local kind = kindOf(hit.Instance)
	if kind == "Here" then
		-- Missing a bag or a zombie by a little still marks it (bags cannot be hit by rays).
		kind = nearKind(hit.Position)
	end
	remote:FireServer(hit.Position, kind)
end

local function removeMark(who)
	local mark = marks[who]
	if mark then
		mark.frame:Destroy()
		marks[who] = nil
	end
end

local function onMark(who, position, kind)
	local info = KINDS[kind]
	if typeof(position) ~= "Vector3" or not info then
		return
	end
	removeMark(who)
	local frame = create("Frame", screen, {
		Name = "Ping",
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundTransparency = 1,
		Size = UDim2.fromOffset(MARK_WIDTH, MARK_HEIGHT),
	})
	local diamond = UiKit.label(frame, "◆", 22, UiKit.FONT_BODY)
	diamond.Size = UDim2.new(1, 0, 0, 24)
	diamond.TextXAlignment = Enum.TextXAlignment.Center
	diamond.TextColor3 = info.color
	diamond.TextStrokeTransparency = 0.3
	local text = UiKit.label(frame, "", 12, UiKit.FONT_BODY)
	text.Position = UDim2.fromOffset(0, 24)
	text.Size = UDim2.new(1, 0, 0, 30)
	text.TextXAlignment = Enum.TextXAlignment.Center
	text.TextYAlignment = Enum.TextYAlignment.Top
	text.TextColor3 = info.color
	text.TextStrokeTransparency = 0.3
	marks[who] = { frame = frame, text = text, position = position + LIFT, ends = os.clock() + (info.seconds or MARK_SECONDS), title = info.text, nameless = info.nameless, color = info.color }
end

-- Where on the screen a point is drawn: kept inside the edges, so a mark behind the player or out
-- of sight still shows which way to turn.
local function onScreen(camera, position)
	local size = camera.ViewportSize
	local point, inFront = camera:WorldToViewportPoint(position)
	local at = Vector2.new(point.X, point.Y)
	local center = size / 2
	if not inFront then
		-- Behind: at the side to turn to, half way up (clear of the bars at the bottom).
		local side = camera.CFrame:PointToObjectSpace(position).X >= 0 and 1 or -1
		at = Vector2.new(center.X + side * size.X, center.Y)
	end
	local low = Vector2.new(MARK_WIDTH / 2 + EDGE, MARK_HEIGHT / 2 + EDGE)
	local high = size - low
	if at.X < low.X or at.Y < low.Y or at.X > high.X or at.Y > high.Y then
		-- Along the line from the centre, to the edge.
		local away = at - center
		local reach = math.min(
			away.X ~= 0 and (high.X - center.X) / math.abs(away.X) or math.huge,
			away.Y ~= 0 and (high.Y - center.Y) / math.abs(away.Y) or math.huge
		)
		at = center + away * math.min(reach, 1)
	end
	return at
end

local function update()
	local camera = workspace.CurrentCamera
	local now = os.clock()
	screen.Enabled = isInControl() -- Not over the menus.
	for who, mark in pairs(marks) do
		if now > mark.ends then
			removeMark(who)
		else
			local distance = (mark.position - camera.CFrame.Position).Magnitude
			local name = (mark.nameless or who == player.DisplayName) and "" or who .. ": "
			mark.text.Text = ("%s%s\n%dm"):format(name, mark.title, math.floor(distance * METERS + 0.5))
			local at = onScreen(camera, mark.position)
			mark.frame.Position = UDim2.fromOffset(at.X, at.Y)
		end
	end
end

function Pings.GetMarks()
	local list = {}
	local now = os.clock()
	for _, mark in pairs(marks) do
		if now <= mark.ends then
			table.insert(list, { position = mark.position, color = mark.color })
		end
	end
	return list
end

function Pings.Start(cameraController, isPlayerInControl)
	controller, isInControl = cameraController, isPlayerInControl
	remote = ReplicatedStorage:WaitForChild("Ping")
	screen = create("ScreenGui", player:WaitForChild("PlayerGui"), {
		Name = "VisionaryPings",
		ResetOnSpawn = false,
		IgnoreGuiInset = true,
		ScreenInsets = Enum.ScreenInsets.None,
		DisplayOrder = 2,
	})
	remote.OnClientEvent:Connect(onMark)
	Inputs.OnPressed("Ping", ping)
	RunService.RenderStepped:Connect(update)
end

return Pings
