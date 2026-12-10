--[[
	CharacterPreview (ModuleScript, client only)

	The player's character inside a menu, as it looks now: if what it wears changes, so does this.

		local viewport = CharacterPreview.New(parent, size)  -- size: Vector2, in pixels.
]]

local Players = game:GetService("Players")

local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create = UiKit.create

local CharacterPreview = {}

local SIZE = Vector2.new(4.9, 6.4) -- Studs that have to fit: the character and its hats.
local CENTER = Vector3.new(0, -0.15, 0)
local FIELD_OF_VIEW = 30
local CHECK_SECONDS = 0.25

-- Something different each time that what the character wears changes.
local function looksOf(character)
	local worn = character:FindFirstChild("Worn")
	local looks = { #character:GetChildren() }
	for _, model in ipairs(worn and worn:GetChildren() or {}) do
		table.insert(looks, ("%s=%s/%d"):format(model.Name, tostring(model:GetAttribute("ItemId")), #model:GetDescendants()))
	end
	return table.concat(looks, " ")
end

local function doubleOf(character)
	character.Archivable = true
	local double = character:Clone()
	local held = double:FindFirstChild("HeldItem")
	if held then
		held:Destroy()
	end
	for _, item in ipairs(double:GetDescendants()) do
		if item:IsA("LuaSourceContainer") then
			item:Destroy()
		end
	end
	return double
end

function CharacterPreview.New(parent, size)
	local viewport = create("ViewportFrame", parent, {
		Name = "Character",
		Size = UDim2.fromOffset(size.X, size.Y),
		BackgroundColor3 = UiKit.DARK,
		BackgroundTransparency = 0.6,
		BorderSizePixel = 0,
		Ambient = Color3.fromRGB(150, 150, 155),
		LightColor = Color3.fromRGB(255, 244, 224),
		LightDirection = Vector3.new(-0.6, -1, 0.9),
	})
	UiKit.round(viewport, 8)
	local world = create("WorldModel", viewport, {})
	local camera = create("Camera", viewport, { FieldOfView = FIELD_OF_VIEW })
	local height = math.max(SIZE.Y, SIZE.X * size.Y / size.X)
	local distance = height / 2 / math.tan(math.rad(FIELD_OF_VIEW / 2))
	camera.CFrame = CFrame.lookAt(CENTER + Vector3.new(0, 0, -distance), CENTER)
	viewport.CurrentCamera = camera

	task.spawn(function()
		local shown, double
		while viewport:IsDescendantOf(game) do
			local character = Players.LocalPlayer.Character
			local looks = character and looksOf(character)
			if looks and looks ~= shown then
				shown = looks
				if double then
					double:Destroy()
				end
				double = doubleOf(character)
				double.Parent = world
				-- Once in there its joints hold it together, standing still.
				local root = double:FindFirstChild("HumanoidRootPart")
				if root then
					root.CFrame = CFrame.identity
				end
			end
			task.wait(CHECK_SECONDS)
		end
	end)
	return viewport
end

return CharacterPreview
