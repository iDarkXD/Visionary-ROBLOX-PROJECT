--[[
	Reticle (ModuleScript, client only)

	The mark in the sights, as the player chooses it in the settings (see OptionList): its shape and
	its colour. It is drawn in scopes and red dots while aiming (see Aiming). Both are attributes of
	the player, saved by the server (see Settings).

	The shapes are those of real sights: a red dot, the ring of a holographic sight, the chevron of
	a prism scope with its drop marks, the duplex cross of hunting scopes and the mil-dots of sniper
	scopes. "Auto" gives each sight its own. The lines etched in the glass are dark; what lights up
	(dots, rings, chevrons, the middle of a cross) has the chosen colour and a faint glow.

		Reticle.STYLES, Reticle.COLORS     -- { { name, ... } }, in the order they go round
		Reticle.StyleName(), ColorName()   -> what is chosen
		Reticle.NextStyle(), NextColor()   -- The next one, back to the first after the last.
		Reticle.Draw(frame, opticId?)      -- Draws it to fill that frame (clearing what it had), as it
		                                   -- is in that sight (for "Auto").
		Reticle.OnChanged(callback)        -- callback(), when the player chooses another.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Reticle = {}

local STYLE, COLOR = "ReticleStyle", "ReticleColor" -- Attributes.
local ETCHED = Color3.fromRGB(12, 12, 12) -- Lines in the glass.
local FINE, BOLD = 1, 4 -- Pixels: etched lines, and the posts of a duplex.
local GLOW = 0.8 -- Transparency of the light around what is lit.

Reticle.STYLES = {
	{ name = "Auto" },
	{ name = "Dot" },
	{ name = "Ring" },
	{ name = "Chevron" },
	{ name = "Duplex" },
	{ name = "Mil-Dot" },
}
Reticle.COLORS = {
	{ name = "Red", color = Color3.fromRGB(255, 50, 40) },
	{ name = "Green", color = Color3.fromRGB(70, 255, 90) },
	{ name = "Cyan", color = Color3.fromRGB(60, 230, 255) },
	{ name = "Amber", color = Color3.fromRGB(255, 180, 40) },
	{ name = "Black", color = Color3.fromRGB(10, 10, 10) },
}
-- What each sight has, for "Auto". Those not here: a dot.
local OWN = {
	Holographic = "Ring",
	Prism4x = "Chevron",
	ScopeLPVO = "Duplex",
	ThermalScope = "Duplex",
	ScopeSniper = "Mil-Dot",
	ScopeSunshade = "Mil-Dot",
}

local player = Players.LocalPlayer

local function chosen(attribute, list)
	local index = player:GetAttribute(attribute)
	return list[type(index) == "number" and index or 1] or list[1], type(index) == "number" and index or 1
end

function Reticle.StyleName()
	return (chosen(STYLE, Reticle.STYLES)).name
end

function Reticle.ColorName()
	return (chosen(COLOR, Reticle.COLORS)).name
end

local function choose(attribute, list)
	local _, index = chosen(attribute, list)
	local nextIndex = index % #list + 1
	player:SetAttribute(attribute, nextIndex) -- At once, without waiting for the server.
	ReplicatedStorage.SaveSetting:FireServer(attribute, nextIndex)
end

function Reticle.NextStyle()
	choose(STYLE, Reticle.STYLES)
end

function Reticle.NextColor()
	choose(COLOR, Reticle.COLORS)
end

function Reticle.OnChanged(callback)
	player:GetAttributeChangedSignal(STYLE):Connect(callback)
	player:GetAttributeChangedSignal(COLOR):Connect(callback)
end

------------------------------------------------------------------------------- Drawing

local function piece(frame, color, size, position, rotation)
	local part = Instance.new("Frame")
	part.AnchorPoint = Vector2.new(0.5, 0.5)
	part.Size = size
	part.Position = position or UDim2.fromScale(0.5, 0.5)
	part.Rotation = rotation or 0
	part.BackgroundColor3 = color
	part.BorderSizePixel = 0
	part.Parent = frame
	return part
end

local function round(part)
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.5, 0)
	corner.Parent = part
	return part
end

-- A lit dot, `pixels` wide, with its glow.
local function litDot(frame, color, pixels, position)
	local glow = round(piece(frame, color, UDim2.fromOffset(pixels * 3, pixels * 3), position))
	glow.BackgroundTransparency = GLOW
	return round(piece(frame, color, UDim2.fromOffset(pixels, pixels), position))
end

-- A lit ring, a share of the frame wide.
local function litRing(frame, color, share, pixels)
	local ring = round(piece(frame, color, UDim2.fromScale(share, share)))
	ring.BackgroundTransparency = 1
	local stroke = Instance.new("UIStroke")
	stroke.Color = color
	stroke.Thickness = pixels
	stroke.Parent = ring
	local glow = round(piece(frame, color, UDim2.fromScale(share, share)))
	glow.BackgroundTransparency = 1
	local halo = Instance.new("UIStroke")
	halo.Color = color
	halo.Thickness = pixels * 3
	halo.Transparency = GLOW
	halo.Parent = glow
end

-- A line from `from` to `to` (shares of the frame, from the middle), `pixels` thick.
local function line(frame, color, from, to, pixels)
	local middle = (from + to) / 2
	local length = (to - from).Magnitude
	local across = math.abs(to.X - from.X) > math.abs(to.Y - from.Y)
	local size = across and UDim2.new(length, 0, 0, pixels) or UDim2.new(0, pixels, length, 0)
	return piece(frame, color, size, UDim2.fromScale(0.5 + middle.X, 0.5 + middle.Y))
end

local DRAW = {}

-- A small dot, as red dot sights have (2 MOA).
function DRAW.Dot(frame, color)
	litDot(frame, color, 5)
end

-- The ring of a holographic sight (65 MOA), with its dot and the four ticks on it.
function DRAW.Ring(frame, color)
	litRing(frame, color, 0.46, 2)
	litDot(frame, color, 4)
	for _, direction in ipairs({ Vector2.new(0, -1), Vector2.new(0, 1), Vector2.new(-1, 0), Vector2.new(1, 0) }) do
		line(frame, color, direction * 0.23, direction * 0.28, 2)
	end
end

-- The chevron of a prism or ACOG scope, its post below, and the marks for farther shots.
function DRAW.Chevron(frame, color)
	local half, angle = 0.045, math.rad(38)
	for _, side in ipairs({ -1, 1 }) do
		local position = UDim2.fromScale(0.5 + side * half * math.cos(angle), 0.5 + half * math.sin(angle))
		local arm = piece(frame, color, UDim2.new(2 * half, 0, 0, 3), position, side * 38)
		local stroke = Instance.new("UIStroke")
		stroke.Color = color
		stroke.Thickness = 2
		stroke.Transparency = GLOW
		stroke.Parent = arm
	end
	line(frame, ETCHED, Vector2.new(0, 0.06), Vector2.new(0, 0.5), FINE + 1)
	for i, width in ipairs({ 0.05, 0.04, 0.03, 0.02 }) do
		local y = 0.06 + i * 0.07
		line(frame, ETCHED, Vector2.new(-width, y), Vector2.new(width, y), FINE + 1)
	end
	line(frame, ETCHED, Vector2.new(-0.5, 0), Vector2.new(-0.18, 0), FINE)
	line(frame, ETCHED, Vector2.new(0.18, 0), Vector2.new(0.5, 0), FINE)
end

-- The cross of hunting scopes: thick posts outside, fine lines inside, and a lit middle.
function DRAW.Duplex(frame, color)
	for _, direction in ipairs({ Vector2.new(0, -1), Vector2.new(0, 1), Vector2.new(-1, 0), Vector2.new(1, 0) }) do
		line(frame, ETCHED, direction * 0.02, direction * 0.22, FINE)
		line(frame, ETCHED, direction * 0.22, direction * 0.5, BOLD)
	end
	litDot(frame, color, 4)
end

-- The fine cross of sniper scopes, with a dot every mil to measure range by, and a lit middle.
DRAW["Mil-Dot"] = function(frame, color)
	line(frame, ETCHED, Vector2.new(-0.5, 0), Vector2.new(0.5, 0), FINE)
	line(frame, ETCHED, Vector2.new(0, -0.5), Vector2.new(0, 0.5), FINE)
	for _, direction in ipairs({ Vector2.new(0, -1), Vector2.new(0, 1), Vector2.new(-1, 0), Vector2.new(1, 0) }) do
		for step = 1, 4 do
			local at = direction * step * 0.07
			round(piece(frame, ETCHED, UDim2.fromOffset(5, 5), UDim2.fromScale(0.5 + at.X, 0.5 + at.Y)))
		end
		line(frame, ETCHED, direction * 0.33, direction * 0.5, BOLD)
	end
	litDot(frame, color, 3)
end

function Reticle.Draw(frame, opticId)
	frame:ClearAllChildren()
	local style = Reticle.StyleName()
	if style == "Auto" then
		style = OWN[opticId] or "Dot"
	end
	local color = (chosen(COLOR, Reticle.COLORS)).color
	DRAW[style](frame, color)
end

return Reticle
