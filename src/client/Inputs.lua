--[[
	Inputs (ModuleScript, client only)

	What the player can do, and the key and the gamepad button for it, on Roblox's Input Action
	System. To change a key, change ACTIONS. Touch screens have buttons (see TouchControls).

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
		FreeMouse = { K.L },
		NextWeapon = { K.ButtonR1 },
		PreviousWeapon = { K.ButtonL1 },
		NextItem = { K.DPadRight },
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
				newBinding(action).KeyCode = key
			end
			action.Parent = context
			actions[name] = action
		end
		context.Parent = folder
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

function Inputs.OnPressed(name, callback)
	actions[name].Pressed:Connect(function()
		if not UserInputService:GetFocusedTextBox() then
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
	for _, key in ipairs(ACTIONS.World[name] or ACTIONS.Screens[name]) do
		local ofGamepad = key.Name:find("^Button") ~= nil or key.Name:find("^DPad") ~= nil
		if ofGamepad ~= Inputs.IsKeyboard() then
			local text = UserInputService:GetStringForKeyCode(key)
			local name = text:match("^%g+$") or key.Name
			return (name:gsub("^Button", ""):gsub("^Left", ""))
		end
	end
	return nil
end

return Inputs
