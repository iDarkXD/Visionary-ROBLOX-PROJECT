--[[
	Drops (ModuleScript, server only)

	Things lying in the world, for whoever picks them up first.

		Drops.Place({ id, rarity?, amount? }, position)  -- position: of the ground

	Each one is a model named "Drop" with a ProximityPrompt. On the clients, ChestEffects makes
	it float and HoldPrompt shows its prompt.
]]

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ItemCatalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ItemCatalog"))
local PlayerInventory = require(script.Parent.PlayerInventory)

local Drops = {}

local LIFETIME = 120 -- Seconds. TODO: decision pending.
local MOST = 40 -- With more than these, the oldest one is gone.
local REACH = 8 -- Studs, like all that follows.
local SIZE = 1.8
local HEIGHT = 1.3 -- Of its middle.
local BEAM_HEIGHT, BEAM_WIDTH = 6, 0.3
local LIGHT_RANGE = 8

local drops = {} -- The models, from the oldest to the newest.
local folder

local function isNear(player, position)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	return humanoid ~= nil and humanoid.Health > 0 and (character:GetPivot().Position - position).Magnitude < REACH * 2
end

local function remove(drop)
	local index = table.find(drops, drop)
	if index then
		table.remove(drops, index)
		drop:Destroy()
	end
end

-- What there is to see: the model of the item itself, floating.
local function addItem(drop, itemId, middle)
	local models = ReplicatedStorage:FindFirstChild("ItemModels")
	local template = models and models:FindFirstChild(itemId)
	if not template then
		return
	end
	local model = template:Clone()
	local box, size = model:GetBoundingBox()
	model.WorldPivot = CFrame.new(box.Position) -- It turns around its middle.
	model:ScaleTo(model:GetScale() * SIZE / math.max(size.X, size.Y, size.Z))
	model:PivotTo(CFrame.new(middle))
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			part.Anchored = true
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
			part.CastShadow = false
		end
	end
	model:SetAttribute("Spin", 70)
	model:SetAttribute("Bob", 0.12)
	CollectionService:AddTag(model, "ChestPiece")
	model.Parent = drop
end

local function newHitbox(middle, color)
	local hitbox = Instance.new("Part")
	hitbox.Name = "Hitbox"
	hitbox.Size = Vector3.one * SIZE
	hitbox.Position = middle
	hitbox.Anchored = true
	hitbox.Transparency = 1
	hitbox.CanCollide = false
	hitbox.CanQuery = false
	hitbox.CanTouch = false

	local light = Instance.new("PointLight")
	light.Color = color
	light.Range = LIGHT_RANGE
	light.Parent = hitbox

	local bottom, top = Instance.new("Attachment"), Instance.new("Attachment")
	bottom.Position = Vector3.new(0, -HEIGHT, 0)
	top.Position = Vector3.new(0, BEAM_HEIGHT - HEIGHT, 0)
	bottom.Parent, top.Parent = hitbox, hitbox
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = bottom, top
	beam.Width0, beam.Width1 = BEAM_WIDTH, BEAM_WIDTH
	beam.Color = ColorSequence.new(color)
	beam.Transparency = NumberSequence.new(0.5, 1)
	beam.LightEmission = 1
	beam.FaceCamera = true
	beam.Parent = hitbox
	return hitbox
end

local function nameOf(entry)
	return ItemCatalog.ITEMS[entry.id].name .. (entry.amount and "  x" .. entry.amount or "")
end

local function newPrompt()
	local prompt = Instance.new("ProximityPrompt")
	prompt.Style = Enum.ProximityPromptStyle.Custom -- Shown by HoldPrompt.
	prompt.ActionText = "Pick up"
	prompt.KeyboardKeyCode = Enum.KeyCode.E
	prompt.MaxActivationDistance = REACH
	prompt.RequiresLineOfSight = false
	return prompt
end

function Drops.Place(entry, position)
	local rarity = entry.rarity or ItemCatalog.ITEMS[entry.id].rarity
	local middle = position + Vector3.new(0, HEIGHT, 0)

	local drop = Instance.new("Model")
	drop.Name = "Drop"
	drop.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	drop:SetAttribute("Rarity", rarity)
	local hitbox = newHitbox(middle, ItemCatalog.RARITIES[rarity].color)
	hitbox.Parent = drop
	drop.PrimaryPart = hitbox
	addItem(drop, entry.id, middle)
	local prompt = newPrompt()
	prompt.ObjectText = nameOf(entry)
	prompt.Triggered:Connect(function(player)
		if not table.find(drops, drop) or not isNear(player, middle) then
			return
		elseif PlayerInventory.Give(player, entry) then
			remove(drop)
		else
			prompt.ObjectText = nameOf(entry) -- Some of it may have fitted.
		end
	end)
	prompt.Parent = hitbox
	drop.Parent = folder

	table.insert(drops, drop)
	if #drops > MOST then
		remove(drops[1])
	end
	task.delay(LIFETIME, remove, drop)
end

function Drops.Start()
	folder = Instance.new("Folder")
	folder.Name = "Drops"
	folder.Parent = workspace
end

return Drops
