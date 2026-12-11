--[[
	StarrySky (ModuleScript, client only)

	A night sky that covers everything behind it.

		StarrySky.New(parent) -> a Frame as big as the parent
]]

local UiKit = require(script.Parent:WaitForChild("UiKit"))

local create = UiKit.create

local StarrySky = {}

-- Pictures that come with Roblox.
StarrySky.GLOW = "rbxasset://textures/particles/explosion01_implosion_main.dds"
StarrySky.FLARE = "rbxasset://textures/particles/sparkles_main.dds"
local MIST = "rbxasset://textures/particles/smoke_main.dds"

local TOP, BOTTOM = Color3.fromRGB(7, 12, 24), Color3.fromRGB(2, 4, 9)
local SEED = 11 -- It is always the same sky.
local STARS, BRIGHT_STARS = 170, 16
local COLORS = { Color3.fromRGB(255, 255, 255), Color3.fromRGB(150, 190, 255), Color3.fromRGB(255, 206, 140) }
-- Clouds: where, how wide and tall (in shares of the screen), turned how much, colour, transparency.
local CLOUDS = {
	{ 0.14, 0.78, 0.7, 0.4, -24, Color3.fromRGB(70, 84, 130), 0.86 },
	{ 0.88, 0.2, 0.75, 0.45, -24, Color3.fromRGB(96, 78, 92), 0.88 },
	{ 0.5, 0.5, 1, 1.2, 0, Color3.fromRGB(20, 60, 120), 0.75 },
}

local function picture(parent, image, color, transparency)
	return create("ImageLabel", parent, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundTransparency = 1,
		Image = image,
		ImageColor3 = color,
		ImageTransparency = transparency,
	})
end

function StarrySky.New(parent)
	local sky = create("Frame", parent, {
		Name = "Sky",
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Color3.new(1, 1, 1),
		BorderSizePixel = 0,
		ClipsDescendants = true,
	})
	create("UIGradient", sky, { Rotation = 90, Color = ColorSequence.new(TOP, BOTTOM) })
	for index, cloud in ipairs(CLOUDS) do
		local mist = picture(sky, index < #CLOUDS and MIST or StarrySky.GLOW, cloud[6], cloud[7])
		mist.Position = UDim2.fromScale(cloud[1], cloud[2])
		mist.Size = UDim2.fromScale(cloud[3], cloud[4])
		mist.Rotation = cloud[5]
	end

	local random = Random.new(SEED)
	for _ = 1, STARS do
		local size = random:NextNumber() < 0.8 and 1 or 2
		create("Frame", sky, {
			Position = UDim2.fromScale(random:NextNumber(), random:NextNumber()),
			Size = UDim2.fromOffset(size, size),
			BackgroundColor3 = COLORS[random:NextInteger(1, #COLORS)],
			BackgroundTransparency = random:NextNumber(0.1, 0.75),
			BorderSizePixel = 0,
		})
	end
	for _ = 1, BRIGHT_STARS do
		local star = picture(sky, StarrySky.FLARE, COLORS[random:NextInteger(1, #COLORS)], random:NextNumber(0, 0.4))
		local size = random:NextInteger(9, 20)
		star.Position = UDim2.fromScale(random:NextNumber(), random:NextNumber())
		star.Size = UDim2.fromOffset(size, size)
	end
	return sky
end

return StarrySky
