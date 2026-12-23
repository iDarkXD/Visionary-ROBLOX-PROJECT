--[[
	Reticle (ModuleScript, shared)

	What is seen in the middle of a sight, drawn with frames (see Kit.ReticleData): each sight has
	its own. Those of kind "Reflex" are always on the glass of the sight, whoever holds it. Those of
	kind "Scope" are only seen through it (see Aiming, on the client).

		Reticle.Draw(name, parent, share?)  -- Draws it in a square GuiObject. share: of its width, 1 if nil
		Reticle.OnGlass(model, data)        -- Puts it on the glass of the model of a sight, and makes
		                                    -- the glass clear. data: that of Kit.AccessoryData
]]

local ReticleData = require(script.Parent:WaitForChild("Kit"):WaitForChild("ReticleData"))

local Reticle = {}

Reticle.NAME = "Reticle" -- The part where it is, and the frame in it.

local CLEAR = 0.88 -- Transparency of the glass that one aims through.
local THICKNESS = 0.02
local IN_FRONT = 0.012 -- Studs from the glass to the eye, or the glass would hide it.
local CANVAS = 384 -- Pixels of the window.
local BRIGHTNESS = 2.5
local FARTHEST = 40 -- Studs from where nobody can tell it apart.
local THINNEST = 1 -- Pixel.
local MIDDLE = Vector2.new(0.5, 0.5)

local function put(className, parent, x, y, properties)
	local object = Instance.new(className)
	object.AnchorPoint = MIDDLE
	object.Position = UDim2.fromScale(0.5 + x / 2, 0.5 + y / 2)
	object.BorderSizePixel = 0
	for name, value in pairs(properties) do
		object[name] = value
	end
	object.Parent = parent
	return object
end

local function round(parent)
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.5, 0)
	corner.Parent = parent
end

-- Each one takes the frame, the color and the numbers of the shape.
local DRAW = {
	dot = function(frame, color, x, y, radius)
		round(put("Frame", frame, x, y, { Size = UDim2.fromScale(radius, radius), BackgroundColor3 = color }))
	end,
	ring = function(frame, color, x, y, radius, thickness)
		local ring = put("Frame", frame, x, y, { Size = UDim2.fromScale(radius - thickness / 2, radius - thickness / 2), BackgroundTransparency = 1 })
		round(ring)
		local stroke = Instance.new("UIStroke")
		stroke.Color = color
		-- Strokes are measured in pixels.
		local function fit()
			stroke.Thickness = math.max(THINNEST, frame.AbsoluteSize.X * thickness / 2)
		end
		frame:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
		fit()
		stroke.Parent = ring
	end,
	line = function(frame, color, x1, y1, x2, y2, thickness)
		local along = Vector2.new(x2 - x1, y2 - y1)
		local line = put("Frame", frame, (x1 + x2) / 2, (y1 + y2) / 2, {
			Size = UDim2.fromScale(along.Magnitude / 2, thickness / 2),
			Rotation = math.deg(math.atan2(along.Y, along.X)),
			BackgroundColor3 = color,
		})
		local limit = Instance.new("UISizeConstraint")
		limit.MinSize = Vector2.new(THINNEST, THINNEST)
		limit.Parent = line
	end,
	text = function(frame, color, x, y, height, text)
		put("TextLabel", frame, x, y, {
			Size = UDim2.fromScale(0.5, height * 0.7),
			BackgroundTransparency = 1,
			Font = Enum.Font.GothamBold,
			TextColor3 = color,
			TextScaled = true,
			Text = text,
		})
	end,
}

function Reticle.Draw(name, parent, share)
	local data = ReticleData[name]
	local frame = Instance.new("Frame")
	frame.Name = Reticle.NAME
	frame.AnchorPoint = MIDDLE
	frame.Position = UDim2.fromScale(0.5, 0.5)
	frame.Size = UDim2.fromScale(share or 1, share or 1)
	frame.BackgroundTransparency = 1
	frame.Parent = parent
	for _, shape in ipairs(data.shapes) do
		DRAW[shape[1]](frame, data.color, table.unpack(shape, 2))
	end
	return frame
end

function Reticle.OnGlass(model, data)
	local lens = data.points and data.points.lens
	if not (lens and data.reticleRadius and ReticleData[data.reticle]) then
		return nil
	end
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") and (part.Name:find("Lens") or part.Name:find("Glass")) then
			part.Transparency = math.max(part.Transparency, CLEAR)
			-- Glass does not let other see-through things be seen behind it.
			part.Material = Enum.Material.SmoothPlastic
			part.CastShadow = false
		end
	end
	local across = data.reticleRadius * 2
	local part = Instance.new("Part")
	part.Name = Reticle.NAME
	part.Size = Vector3.new(THICKNESS, across, across)
	part.CFrame = model:GetPivot() * CFrame.new(lens - Vector3.new(IN_FRONT + THICKNESS / 2, 0, 0))
	part.Transparency = 1
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Left -- The models point to +X: the side of the eye.
	gui.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
	gui.CanvasSize = Vector2.new(CANVAS, CANVAS)
	gui.LightInfluence = 0
	gui.Brightness = BRIGHTNESS
	gui.MaxDistance = FARTHEST
	gui.ClipsDescendants = true
	gui.Parent = part
	Reticle.Draw(data.reticle, gui)
	part.Parent = model
	return part
end

return Reticle
