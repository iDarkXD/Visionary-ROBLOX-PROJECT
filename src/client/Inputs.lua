--[[
	Inputs (ModuleScript, client only)

	What the player can do, and the key and the gamepad button for it, on Roblox's Input Action
	System. To change a key, change ACTIONS. Touch screens have buttons (see TouchControls).
	A key can be a pair { key, modifier }: the key while the modifier is held. While it is held, what
	that key does alone does not happen (aiming with L2, D-pad up switches sights, not the view).

		Inputs.Start()
		Inputs.OnPressed("Crouch", callback)
		Inputs.IsDown("Run")                -> boolean
		Inputs.AddButton("Crouch", button)  -- A GuiButton that does the same.
		Inputs.NameOf("Crouch")             -> "C", "B"... on the device in use; nil with no key for it
		Inputs.SetPlaying(playing)          -- The World actions only work while playing.
		Inputs.IsKeyboard(), Inputs.IsGamepad(), Inputs.IsTouch()
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Inputs = {}

local K = Enum.KeyCode
local ACTIONS = {
	World = {
		Run = { K.LeftShift, K.ButtonL3 },
		Crouch = { K.C, K.ButtonB },
		Dive = { K.Z, K.DPadDown },
		Attack = { K.MouseLeftButton, K.ButtonR2 },
		Aim = { K.MouseRightButton, K.ButtonL2 },
		Reload = { K.R, K.ButtonX },
		Inspect = { K.T },
		DropHeld = { K.G },
		PeekLeft = { K.Q },
		PeekRight = { K.E },
		View = { K.V, K.DPadUp },
		MapZoom = { K.M, K.ButtonR3 },
		NightVision = { K.N, { K.DPadLeft, K.ButtonL2 } },
		SwitchSight = { K.B, { K.DPadUp, K.ButtonL2 } },
		Ping = { K.MouseMiddleButton, { K.ButtonR3, K.ButtonL2 } },
		FreeMouse = { K.L },
		NextWeapon = { K.ButtonR1 },
		PreviousWeapon = { K.ButtonL1 },
		NextItem = {}, -- On a gamepad, a tap of QuickWheel (see RadialMenu).
		QuickWheel = { K.DPadRight }, -- Held, the wheel; a tap, NextItem.
		UseItem = { K.DPadLeft },
		Slot1 = { K.One }, Slot2 = { K.Two }, Slot3 = { K.Three },
		Slot4 = { K.Four }, Slot5 = { K.Five }, Slot6 = { K.Six },
		Slot7 = { K.Seven }, Slot8 = { K.Eight }, Slot9 = { K.Nine },
	},
	Screens = {
		Inventory = { K.Tab, K.ButtonY },
		Close = { K.ButtonB },
		QuickMove = { K.ButtonX },
		DropItem = { K.G },
		NextPage = { K.ButtonR1 },
		PreviousPage = { K.ButtonL1 },
	},
}
-- Above Roblox's own controls.
local PRIORITY = 2000

local actions = {} -- [name] = InputAction
local world
local shadowedBy = {} -- [name of an action] = { modifiers that, held, keep it from happening }

local function newBinding(action)
	local binding = Instance.new("InputBinding")
	binding.Parent = action
	return binding
end

function Inputs.Start()
	local folder = Instance.new("Folder")
	folder.Name = "Inputs"
	for contextName, list in pairs(ACTIONS) do
		local context = Instance.new("InputContext")
		context.Name = contextName
		context.Priority = PRIORITY
		for name, keys in pairs(list) do
			local action = Instance.new("InputAction")
			action.Name = name
			for _, key in ipairs(keys) do
				local binding = newBinding(action)
				if typeof(key) == "table" then
					binding.KeyCode, binding.PrimaryModifier = key[1], key[2]
				else
					binding.KeyCode = key
				end
			end
			action.Parent = context
			actions[name] = action
		end
		context.Parent = folder
	end
	-- What each pair keeps from happening.
	for _, list in pairs(ACTIONS) do
		for _, keys in pairs(list) do
			for _, pair in ipairs(keys) do
				if typeof(pair) == "table" then
					for _, other in pairs(ACTIONS) do
						for otherName, otherKeys in pairs(other) do
							if table.find(otherKeys, pair[1]) then
								shadowedBy[otherName] = shadowedBy[otherName] or {}
								table.insert(shadowedBy[otherName], pair[2])
							end
						end
					end
				end
			end
		end
	end
	world = folder.World
	world.Enabled = false
	folder.Parent = ReplicatedStorage
end

function Inputs.SetPlaying(playing)
	if world.Enabled ~= playing then
		world.Enabled = playing
	end
end

-- Whether a modifier of a pair with its key is held: then that key is for the pair.
local function isShadowed(name)
	for _, modifier in ipairs(shadowedBy[name] or {}) do
		if UserInputService:IsGamepadButtonDown(Enum.UserInputType.Gamepad1, modifier) then
			return true
		end
	end
	return false
end

function Inputs.OnPressed(name, callback)
	actions[name].Pressed:Connect(function()
		if not UserInputService:GetFocusedTextBox() and not isShadowed(name) then
			callback()
		end
	end)
end

function Inputs.IsDown(name)
	return actions[name]:GetState() == true and not UserInputService:GetFocusedTextBox()
end

function Inputs.AddButton(name, button)
	newBinding(actions[name]).UIButton = button
end

function Inputs.IsKeyboard()
	return UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse
end

function Inputs.IsGamepad()
	return UserInputService.PreferredInput == Enum.PreferredInput.Gamepad
end

function Inputs.IsTouch()
	return UserInputService.PreferredInput == Enum.PreferredInput.Touch
end

function Inputs.NameOf(name)
	if Inputs.IsTouch() then
		return nil
	end
	local function label(key)
		local text = UserInputService:GetStringForKeyCode(key)
		local name = text:match("^%g+$") or key.Name
		return (name:gsub("^Button", ""):gsub("^Left", ""))
	end
	for _, key in ipairs(ACTIONS.World[name] or ACTIONS.Screens[name]) do
		local pair = typeof(key) == "table" and key
		key = pair and pair[1] or key
		local ofGamepad = key.Name:find("^Button") ~= nil or key.Name:find("^DPad") ~= nil
		if ofGamepad ~= Inputs.IsKeyboard() then
			return pair and label(pair[2]) .. "+" .. label(key) or label(key)
		end
	end
	return nil
end

return Inputs
