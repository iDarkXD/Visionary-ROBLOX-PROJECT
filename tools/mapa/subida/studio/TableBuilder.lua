--[[
	The four tables of the town, made in Blender (see tools/tables): the weapon bench, the counter
	of the missions, the clothes table and the customization table. Studio tool: the game does not
	run it.

	Once Mesas_Pueblo.glb is imported (File > Import), in the command bar:

		require(game.ServerStorage.Tables.TableBuilder).install()

	It finds what was imported by the names of its meshes, gives each one its size, place, material
	and collisions, and leaves four models in workspace.Tables, on the ground where they were
	imported. They can be moved as any other model. Doing it again replaces the four of them.

	Each table is made of blocks (Frame, Back, Drawers, Rifle...): a model each, with one mesh for each
	material, its lamps and what collides. A block can be moved or deleted without touching the rest. No
	mesh is close to the 20,000 triangles that Roblox takes, and no whole block is over them.

	Each table has:
		Interact    an Attachment on the floor, in front of it: where players use it. The weapon
		            bench and the clothes table are stations that the game already has (WeaponBench
		            and GearBench, see src/server/Workshop.lua), and get their tag.
		Keeper      another one, behind the counter of the missions: where the captain stands.
]]

local Data = require(script.Parent.TableData)

local Builder = {}

local FOLDER = "Tables"
local YAWS = { 0, 90, 180, 270 }
local STATIONS = { WeaponBench = true, GearBench = true }
local LAMP = Color3.fromRGB(255, 211, 158)
local REACH = 1.6 -- Studs from the front of a table to who uses it.
-- What is too small to cast a shadow that is worth it.
local NO_SHADOW = { print = true, brass = true, glass = true, glow = true }

local function vector(list)
	return Vector3.new(list[1], list[2], list[3])
end

-- The name of the piece that something imported is: the longest one that its name begins with. The
-- importer may add something at the end, or put the mesh in a model with the name.
local function pieceOf(part)
	local found, owner
	local step = part
	while step and step ~= workspace and not found do
		for name, info in Data.Tables do
			if step.Name:sub(1, #name + 2) == name .. "__" then
				for piece in info.pieces do
					local rest = step.Name:sub(#piece + 1)
					if step.Name:sub(1, #piece) == piece and not rest:match("^%a") and not rest:match("^__%d") and (not found or #piece > #found) then
						found, owner = piece, name
					end
				end
			end
		end
		step = step.Parent
	end
	return owner, found
end

-- How the file was turned and scaled when it was imported, and where it was left: from where its
-- pieces are and where they should be.
local function placement(info, parts)
	local count, middle, wanted = 0, Vector3.zero, Vector3.zero
	for piece, part in parts do
		count += 1
		middle += part.CFrame.Position
		wanted += vector(info.pieces[piece])
	end
	middle, wanted = middle / count, wanted / count
	local spread, wantedSpread = 0, 0
	for piece, part in parts do
		spread += (part.CFrame.Position - middle).Magnitude
		wantedSpread += (vector(info.pieces[piece]) - wanted).Magnitude
	end
	local scale = spread / wantedSpread
	local turn, least = CFrame.identity, math.huge
	for _, yaw in YAWS do
		local try, wrong = CFrame.Angles(0, math.rad(yaw), 0), 0
		for piece, part in parts do
			wrong += (try * ((vector(info.pieces[piece]) - wanted) * scale) - (part.CFrame.Position - middle)).Magnitude
		end
		if wrong < least then
			turn, least = try, wrong
		end
	end
	assert(least / count < 0.05 * scale, "The pieces are not where they should be: import the file again")
	return scale, turn, middle - turn * (wanted * scale)
end

local function hidden(parent, name, size, cframe)
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
	part.CastShadow = false
	part.Transparency = 1
	part.Size = size
	part.CFrame = cframe
	part.Parent = parent
	return part
end

local function attachment(parent, name, position)
	local point = Instance.new("Attachment")
	point.Name = name
	point.CFrame = CFrame.new(position)
	point.Parent = parent
end

-- The look of a piece: the material of the library of the town (see tools/environment), with its tint.
local function dress(part, look, missing)
	local material = game:GetService("MaterialService")
	local info = Data.Looks[look]
	part.Material = Enum.Material[info.material]
	part.MaterialVariant = ""
	if info.variant then
		if material:FindFirstChild(info.variant) then
			part.MaterialVariant = info.variant
		else
			missing[info.variant] = true
		end
	end
	part.Color = Color3.fromHex(info.tint)
	if look ~= "print" then -- That one keeps the picture that comes in the file.
		for _, child in part:GetChildren() do
			if child:IsA("SurfaceAppearance") then
				child:Destroy()
			end
		end
	end
	if look == "glass" then
		part.Transparency = 0.6
	end
end

local function build(name, parts, folder, missing)
	local info = Data.Tables[name]
	local scale, turn, origin = placement(info, parts)
	local base = CFrame.new(origin)
	local model = Instance.new("Model")
	model.Name = name

	local size, center = vector(info.size), vector(info.center)
	local floor = hidden(model, "Base", Vector3.new(size.X, 0.2, size.Z), base * CFrame.new(center.X, 0.1, center.Z))
	model.PrimaryPart = floor
	local front = size.Z / 2 + REACH
	attachment(floor, "Interact", Vector3.new(-center.X, -0.1, front))
	if name == "MissionCounter" then
		attachment(floor, "Keeper", Vector3.new(0, -0.1, -front - 0.6))
	end

	local blocks = {}
	local function blockOf(key)
		if not blocks[key] then
			local block = Instance.new("Model")
			block.Name = key
			block.Parent = model
			blocks[key] = block
		end
		return blocks[key]
	end
	for piece, part in parts do
		local block, mesh = piece:match("^%a+__(%a+)__(.+)$")
		local look = mesh:match("^%a+")
		part.Size /= scale
		part.CFrame = base * CFrame.new(vector(info.pieces[piece])) * (turn:Inverse() * part.CFrame.Rotation)
		part.Name = mesh
		part.Anchored = true
		part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
		part.CastShadow = not NO_SHADOW[look]
		pcall(function() -- Studio only: the shapes below are the ones that collide.
			part.CollisionFidelity = Enum.CollisionFidelity.Box
			part.RenderFidelity = Enum.RenderFidelity.Automatic
		end)
		dress(part, look, missing)
		part.Parent = blockOf(block)
	end
	for _, solid in info.solids do
		local part = hidden(blockOf(solid[1]), "Solid", Vector3.new(solid[5], solid[6], solid[7]), base * CFrame.new(solid[2], solid[3], solid[4]))
		part.CanCollide, part.CanQuery = true, true
	end
	for _, lamp in info.lights do
		local part = hidden(blockOf(lamp[1]), "Light", Vector3.one * 0.2, base * CFrame.new(lamp[2], lamp[3], lamp[4]))
		local light = Instance.new("PointLight")
		light.Color, light.Range, light.Brightness = LAMP, lamp[5], lamp[6]
		light.Parent = part
	end
	if STATIONS[name] then
		model:AddTag("Station")
	end
	model.Parent = folder
	return model
end

-- Returns the models by their names.
function Builder.install()
	local run = game:GetService("RunService")
	assert(run:IsStudio() and not run:IsRunning(), "Use Studio Edit mode")
	local old = workspace:FindFirstChild(FOLDER)
	local found, sources = {}, {}
	for _, part in workspace:GetDescendants() do
		if part:IsA("MeshPart") and not (old and part:IsDescendantOf(old)) then
			local name, piece = pieceOf(part)
			if name then
				found[name] = found[name] or {}
				assert(not found[name][piece], "It is imported twice: delete one of them (" .. piece .. ")")
				found[name][piece] = part
				local top = part
				while top.Parent ~= workspace do
					top = top.Parent
				end
				sources[top] = true
			end
		end
	end
	assert(next(found), "Import Mesas_Pueblo.glb first")
	for name, parts in found do
		for piece in Data.Tables[name].pieces do
			assert(parts[piece], "A piece was not imported: " .. piece)
		end
		placement(Data.Tables[name], parts) -- Before anything is changed: it fails if they do not fit.
	end

	local folder = old or Instance.new("Folder")
	folder.Name = FOLDER
	folder.Parent = workspace
	local models, missing = {}, {}
	for name, parts in found do
		local before = folder:FindFirstChild(name)
		if before then
			before:Destroy()
		end
		models[name] = build(name, parts, folder, missing)
	end
	for source in sources do -- What is left of what was imported, if it is only empty models.
		if source.Parent == workspace and not source:IsA("BasePart") and not source:FindFirstChildWhichIsA("BasePart", true) then
			source:Destroy()
		end
	end
	for variant in missing do
		warn("Missing material: " .. variant .. ". Run MaterialRegistry.install(), of tools/environment, and this again")
	end
	return models
end

return Builder
