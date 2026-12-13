local ContentProvider = game:GetService("ContentProvider")
local Debris = game:GetService("Debris")
local Sounds = {}
-- TODO: decision pending (the team's own sounds). All of them are free for any Roblox game.
-- range: studs at which they are no longer heard. start: seconds of it that are left out.
-- length: the most seconds that it is heard. apart: the least seconds from one to the next
-- nearby; those in between, as when several crates are opened at once, are not heard.
local SOUNDS = {
	Rifle = { id = "rbxassetid://9114727430", volume = 0.6, range = 500 },
	Pistol = { id = "rbxassetid://9117396996", volume = 0.6, range = 400 },
	Shotgun = { id = "rbxassetid://9112910245", volume = 0.8, range = 500 },
	Sniper = { id = "rbxassetid://9117400892", volume = 0.9, pitch = 0.85, range = 700 },
	Silenced = { id = "rbxassetid://9119135796", volume = 0.5, range = 120 },
	Magnum = { id = "rbxassetid://9117396996", volume = 0.8, pitch = 0.78, range = 500 },
	Heavy = { id = "rbxassetid://9117400892", volume = 1, pitch = 0.62, range = 900 },
	Launcher = { id = "rbxassetid://9112910245", volume = 0.7, pitch = 0.55, range = 400 },
	Blast = { id = "rbxassetid://9120803189", volume = 1.6, pitch = 0.32, range = 700 },
	Empty = { id = "rbxassetid://9117396156", volume = 0.5, range = 40 },
	MagOut = { id = "rbxassetid://9113104335", volume = 0.7, range = 40 },
	MagIn = { id = "rbxassetid://9113104337", volume = 0.5, range = 40 },
	Bolt = { id = "rbxassetid://9113104517", volume = 0.45, pitch = 0.8, start = 0.2, range = 40 },
	Shell = { id = "rbxassetid://9113104208", volume = 0.45, pitch = 1.15, range = 40 },
	Swing = { id = "rbxassetid://9120972321", volume = 0.6, range = 60 },
	Flesh = { id = "rbxasset://sounds/splat.wav", volume = 0.5, pitch = 0.85, range = 90 },
	MetalHit = { id = "rbxassetid://9116674243", volume = 0.7, range = 120 },
	Clang = { id = "rbxassetid://9119074309", volume = 0.6, range = 120 },
	Break = { id = "rbxassetid://9120803189", volume = 0.9, range = 150, apart = 1.2 },
	Creak = { id = "rbxassetid://9116604303", volume = 0.6, range = 90 },
	LightSwitch = { id = "rbxassetid://9114480271", volume = 2, start = 0.12, range = 20 },
	PickUp = { id = "rbxassetid://9113248978", volume = 0.7, start = 0.1, range = 40, apart = 0.4 },
	Rummage = { id = "rbxassetid://9113468529", volume = 3, start = 0.8, length = 1.5, range = 60, apart = 1 },
	Slide = { id = "rbxassetid://9125380604", volume = 1.8, start = 1.45, length = 0.8, range = 90 },
	Thud = { id = "rbxassetid://9113469779", volume = 1.6, start = 1.25, length = 0.4, range = 90 },
	VaultOpen = { id = "rbxassetid://9116604318", volume = 0.8, range = 90 },
	VaultClose = { id = "rbxassetid://9116580704", volume = 0.8, range = 90 },
	Growl1 = { id = "rbxassetid://121066883602737", volume = 0.7, range = 110 },
	Growl2 = { id = "rbxassetid://129294628821291", volume = 0.7, range = 110 },
	Growl3 = { id = "rbxassetid://100949226522885", volume = 0.7, range = 110 },
	Growl4 = { id = "rbxassetid://130156156621885", volume = 0.7, range = 110 },
	Roar = { id = "rbxassetid://121066883602737", volume = 1.6, pitch = 0.5, range = 350 },
	BigGrowl = { id = "rbxassetid://129294628821291", volume = 1.2, pitch = 0.55, range = 180 },
	Stomp = { id = "rbxassetid://9116580704", volume = 0.5, pitch = 0.55, range = 110 },
	Slam = { id = "rbxassetid://9120803189", volume = 1.2, pitch = 0.5, range = 200 },
}
local SOUND_SECONDS = 6
local NEARBY = 40 -- Studs.

local random = Random.new()
local lastSounds = {} -- [name] = { at, position }, of those with `apart`.

local function attachmentAt(position, direction)
	local attachment = Instance.new("Attachment")
	-- What it throws goes towards its Y axis.
	attachment.CFrame = CFrame.new(position) * CFrame.fromRotationBetweenVectors(Vector3.yAxis, direction or Vector3.yAxis)
	attachment.Parent = workspace.Terrain
	return attachment
end

function Sounds.Play(name, position)
	local info = SOUNDS[name]
	if info.apart then
		local last, now = lastSounds[name], os.clock()
		if last and now - last.at < info.apart and (position - last.position).Magnitude < NEARBY then
			return false
		end
		lastSounds[name] = { at = now, position = position }
	end
	local attachment = attachmentAt(position)
	local sound = Instance.new("Sound")
	sound.SoundId = info.id
	sound.Volume = info.volume
	sound.PlaybackSpeed = (info.pitch or 1) * random:NextNumber(0.94, 1.06)
	sound.RollOffMode = Enum.RollOffMode.InverseTapered
	sound.RollOffMinDistance = 8
	sound.RollOffMaxDistance = info.range
	sound.TimePosition = info.start or 0
	sound.Parent = attachment
	sound:Play()
	Debris:AddItem(attachment, info.length or SOUND_SECONDS)
	return true
end
-- Loads the sounds ahead of time, or the first one of each kind would be late.
function Sounds.Preload()
	local sounds = {}
	for _, info in pairs(SOUNDS) do
		local sound = Instance.new("Sound")
		sound.SoundId = info.id
		table.insert(sounds, sound)
	end
	task.spawn(ContentProvider.PreloadAsync, ContentProvider, sounds)
end

return Sounds
