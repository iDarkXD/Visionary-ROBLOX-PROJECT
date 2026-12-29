--[[
	BodyTracks (ModuleScript, client only)

	The animations of AnimationCatalog on the Animator of one body, in layers: each layer plays one
	animation at a time, and the layers above win in the joints that their animations move.

		local tracks = BodyTracks.New(animator)
		tracks:Set("base", "Jugador_Caminar", { speed = 1.2 })  -- Goes on until something else is set.
		tracks:Set("base", nil)                                 -- Nothing in that layer.
		tracks:Play("action", "Arma_Fusil_Recargar", { seconds = 2.2, at = 0.4 })
		tracks:Playing("action")  -> the name of what plays in that layer, or nil
		tracks:Destroy()

	Options: speed (times its own), seconds (for it to last that long; over speed), at (seconds
	of it already gone, at the speed it is played), fade (seconds to blend in).

	The animations played on the character of the local player are seen by everybody (Roblox
	sends them); those of the others are played by each client on its own.
]]

local AnimationCatalog = require(script.Parent:WaitForChild("PackAnimations"))

local ANIMATIONS = AnimationCatalog.ANIMATIONS

local BodyTracks = {}
BodyTracks.__index = BodyTracks

BodyTracks.Strides = {
	Jugador_Caminar = true, Jugador_Caminar_Atras = true, Jugador_Caminar_Izq = true,
	Jugador_Caminar_Der = true, Jugador_Correr = true,
}

local PRIORITY = {
	pose = Enum.AnimationPriority.Idle, -- What the people of the town do.
	base = Enum.AnimationPriority.Movement, -- Standing, walking, swimming...
	hold = Enum.AnimationPriority.Action, -- How what is in the hands is held.
	action = Enum.AnimationPriority.Action2, -- Shooting, reloading, eating...
	hit = Enum.AnimationPriority.Action3, -- Getting hurt.
}
local FADE = 0.2

-- [asset id] = the name of the animation, for the tracks that arrive from somewhere else.
local nameOfId = AnimationCatalog.names

local animations = {} -- [name] = Animation, the same for every body.

local function animationOf(name)
	local animation = animations[name]
	if not animation then
		animation = Instance.new("Animation")
		animation.Name = name
		animation.AnimationId = "rbxassetid://" .. ANIMATIONS[name].id
		animations[name] = animation
	end
	return animation
end

-- The name in AnimationCatalog of a track, from wherever it was played; nil if it is not one.
function BodyTracks.NameOf(track)
	local animation = track.Animation
	return animation and nameOfId[animation.AnimationId]
end

function BodyTracks.New(animator)
	return setmetatable({ animator = animator, loaded = {}, layers = {} }, BodyTracks)
end

function BodyTracks:Track(name)
	local track = self.loaded[name]
	if not track then
		local ok, loaded = pcall(self.animator.LoadAnimation, self.animator, animationOf(name))
		if (not ok or not loaded) and AnimationCatalog.clips[name] then
			AnimationCatalog.Restore(name)
			animations[name] = nil
			ok, loaded = pcall(self.animator.LoadAnimation, self.animator, animationOf(name))
		end
		if not ok or not loaded then
			return nil
		end
		track = loaded
		self.loaded[name] = track
	end
	return track
end

local function speedOf(info, options)
	if options.seconds and options.seconds > 0 then
		return info.rate * info.length / options.seconds
	end
	return info.rate * (options.speed or 1)
end

function BodyTracks:Set(layer, name, options)
	options = options or {}
	local current = self.layers[layer]
	if current and current.name == name then
		if current.track.IsPlaying then
			current.track:AdjustSpeed(speedOf(ANIMATIONS[name], options))
			return current.track
		end
	end
	return self:Play(layer, name, options)
end

function BodyTracks:Play(layer, name, options)
	options = options or {}
	local fade = options.fade or FADE
	local current = self.layers[layer]
	local info = name and ANIMATIONS[name]
	local track = info and self:Track(name)
	local phase
	if current and BodyTracks.Strides[current.name] and BodyTracks.Strides[name] and current.track.Length > 0 then
		phase = current.track.TimePosition / current.track.Length
	end
	if current and current.track ~= track then
		current.track:Stop(fade)
	end
	if not track then
		self.layers[layer] = nil
		return nil
	end
	track.Priority = PRIORITY[layer]
	track.Looped = info.loop
	local speed = speedOf(info, options)
	track:Play(fade, 1, speed)
	local duration = track.Length > 0 and track.Length or info.length * info.rate
	if options.at then
		track.TimePosition = math.clamp(options.at * speed, 0, math.max(0, duration - 0.01))
	elseif phase then
		track.TimePosition = phase * duration
	end
	self.layers[layer] = { name = name, track = track }
	return track
end

function BodyTracks:Stop(layer, fade)
	local current = self.layers[layer]
	if current then
		current.track:Stop(fade or FADE)
		self.layers[layer] = nil
	end
end

function BodyTracks:Playing(layer)
	local current = self.layers[layer]
	if current and current.track.IsPlaying then
		return current.name, current.track
	end
	return nil
end

function BodyTracks:Destroy()
	for _, track in pairs(self.loaded) do
		track:Stop(0)
		track:Destroy()
	end
	self.loaded, self.layers = {}, {}
end

return BodyTracks
