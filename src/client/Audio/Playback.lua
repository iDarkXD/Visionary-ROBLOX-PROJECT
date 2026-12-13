-- Optional, client-only sound library. Each Sound in SoundService.VisionarySFX
-- is named after the WAV, with or without its extension. No local paths at runtime.
local SoundService = game:GetService("SoundService")
local Debris = game:GetService("Debris")
local Variants = require(script.Parent.Parent:WaitForChild("SoundVariants"))

local banks = require(script.Parent.Parent:WaitForChild("SoundBanks"))
local Playback = {}
local packed = {}
-- Keep one template per bank. Use the existing sounds while a bank is loading.
for name, bank in pairs(banks) do
	if bank.id ~= "" then
		local template = Instance.new("Sound")
		template.Name = "Visionary " .. name
		template.SoundId = "rbxassetid://" .. bank.id
		template.Parent = SoundService
		for key, bounds in pairs(bank.regions) do
			packed[key] = { template = template, region = NumberRange.new(bounds[1], bounds[2]) }
		end
	end
end
local counters = setmetatable({}, { __mode = "k" })
local library = {}
local function index(sound)
	if sound:IsA("Sound") and sound:FindFirstAncestor("VisionarySFX") then
		library[sound.Name:upper():gsub("%.WAV$", "")] = sound
	end
end
SoundService.DescendantAdded:Connect(index)
SoundService.DescendantRemoving:Connect(function(sound)
	if not sound:IsA("Sound") then return end
	local key = sound.Name:upper():gsub("%.WAV$", "")
	if library[key] == sound then library[key] = nil end
end)
for _, child in ipairs(SoundService:GetDescendants()) do index(child) end

function Playback.Play(key, position, range, volume, actor)
	if not key or (not next(library) and not next(packed)) then return nil end
	if actor and Variants.Cycles[key] then
		local state = counters[actor] or {}
		counters[actor] = state
		key = Variants.Next(state, key)
	end
	local original = library[key]
	local segment = not original and packed[key]
	if segment and segment.template.IsLoaded then original = segment.template end
	if not original or original.SoundId == "" then return nil end
	local at = Instance.new("Attachment")
	at.CFrame = CFrame.new(position)
	at.Parent = workspace.Terrain
	local sound = original:Clone()
	if segment then
		sound.Name = key
		sound.PlaybackRegionsEnabled = true
		sound.PlaybackRegion = segment.region
		sound.TimePosition = segment.region.Min
	end
	sound.Looped = false
	sound.RollOffMinDistance = 7
	sound.RollOffMaxDistance = range
	sound.RollOffMode = Enum.RollOffMode.InverseTapered
	sound.Volume *= volume
	sound.Parent = at
	sound:Play()
	Debris:AddItem(at, 7)
	return sound
end

function Playback.StepsReady()
	local step = packed["FOOTSTEP-CONCRETE-1"]
	return step ~= nil and step.template.IsLoaded
end

function Playback.HasClips()
	return next(library) ~= nil or next(packed) ~= nil
end

return Playback
