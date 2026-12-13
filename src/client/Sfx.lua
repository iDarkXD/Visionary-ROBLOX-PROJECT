local TweenService = game:GetService("TweenService")

local Variants = require(script.Parent:WaitForChild("SoundVariants"))

local Playback = require(script.Parent:WaitForChild("Audio"):WaitForChild("Playback"))
local Sfx = { Play = Playback.Play, StepsReady = Playback.StepsReady }

local surface = {
	Asphalt = "CONCRETE", Pavement = "CONCRETE", Concrete = "CONCRETE",
	Brick = "BRICK", Wood = "WOOD", WoodPlanks = "WOOD", Metal = "METAL",
	DiamondPlate = "METAL", CorrodedMetal = "METAL", Foil = "METAL",
	Cobblestone = "STONE", Rock = "STONE", Slate = "STONE", Granite = "STONE",
	Sand = "SAND", Pebble = "GRAVEL-SOUND", Grass = "GRASS", LeafyGrass = "GRASS",
	Snow = "SNOW", Ice = "ICE", Glacier = "ICE", Water = "WATER", Mud = "WET-SURFACE",
}

function Sfx.Step(body)
	if not Playback.HasClips() or body.zombie or body.person then return end
	local phase = math.floor(body.phase * 2)
	local previous = body.soundPhase
	body.soundPhase = phase
	if not previous or previous == phase or body.speed < 1 or body.lying > 0.3 then return end
	local floor = body.humanoid.FloorMaterial
	if floor == Enum.Material.Air then return end
	local kind = surface[floor.Name] or "CONCRETE"
	local step = Sfx.Play("FOOTSTEP-" .. kind, body.root.Position, 55, body.stance == "Crouch" and 0.32 or 0.66, body.character)
	local previousStep = body.stepSound
	if previousStep and previousStep.IsPlaying then
		TweenService:Create(previousStep, TweenInfo.new(0.06), { Volume = 0 }):Play()
	end
	body.stepSound = step
end

function Sfx.Shot(id, muzzle, positions, remote)
	local profile = Variants.Models[id]
	local camera = workspace.CurrentCamera
	if not profile or not camera then return nil end
	local ear = camera.CFrame.Position
	local distance = (muzzle - ear).Magnitude
	if remote and profile.flyby and distance > 12 and positions[1] then
		local path = positions[1] - muzzle
		local t = (ear - muzzle):Dot(path) / math.max(0.01, path:Dot(path))
		local near = muzzle + t * path
		if t > 0 and t < 1 and (near - ear).Magnitude < 8 then
			Sfx.Play(profile.flyby, near, 25, 0.55)
		end
	end
	if remote and distance > 110 then
		local far = Sfx.Play(profile.distant, muzzle, 850, 0.9)
		if far then
			far.RollOffMinDistance = 60
			return far
		end
	end
	return Sfx.Play(profile.shot, muzzle, 500, 0.85)
end

function Sfx.Impact(id, position, metal)
	local profile = Variants.Models[id]
	if metal and profile and Sfx.Play(profile.ricochet, position, 85, 0.6) then return end
	Sfx.Play("BULLET-IMPACT", position, 65, 0.6)
end

local reloads = setmetatable({}, { __mode = "k" })
function Sfx.Reload(character, held, since)
	local old = reloads[character]
	if old then
		old:Stop()
		reloads[character] = nil
	end
	if not held or not since then return end
	local profile = Variants.Models[held:GetAttribute("ItemId")]
	if not profile then return end
	local clip = Sfx.Play(profile.reload, held:GetPivot().Position, 45, 0.75)
	if clip then
		local offset = math.max(0, workspace:GetServerTimeNow() - since)
		if clip.PlaybackRegionsEnabled then
			local region = clip.PlaybackRegion
			clip.TimePosition = math.min(region.Max, region.Min + offset)
		else
			clip.TimePosition = offset
		end
		reloads[character] = clip
	end
	return clip
end

function Sfx.HasReload(character)
	return reloads[character] ~= nil
end

return Sfx
