--[[
	Neighbors (ModuleScript, server only)

	Those people of the town who sell nothing (see Townsfolk; for the rest, Shop and Missions): they
	say something, or they open a page of the player's menu. Each one stands on a part of the map
	tagged as they are called in PEOPLE. Through the RemoteEvent Town, to the client:
		"Say", their model, what they say
		"Page", the name of one of the pages of InventoryMenu
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Townsfolk = require(script.Parent.Townsfolk)

local Neighbors = {}

local PALE, TAN, DARK = Color3.fromRGB(226, 178, 144), Color3.fromRGB(176, 124, 92), Color3.fromRGB(112, 78, 58)

-- page: the one they open, if any. says: one of these each time.
local PEOPLE = {
	Mayor = {
		title = "Mayor", skin = PALE, wears = { "BlazerTee", "Chinos", "Loafers" },
		says = {
			"Welcome to the last town standing.",
			"The vaults behind me are yours. Nobody else can open what you keep in them.",
			"The big map by the town hall shows every place we know of. Read it before you go.",
		},
	},
	Guard = {
		title = "Guard", skin = TAN, wears = { "GuardShirt", "TacticalVest", "UniformTrousers", "CombatBoots", "GuardCap", "TacticalGloves" },
		says = {
			"Past this gate, you are on your own.",
			"Go out with a full magazine, or do not go out.",
			"They see badly at night, but they hear you run.",
			"If you hear the ground shake, do not fight it alone.",
		},
	},
	Instructor = {
		title = "Instructor", skin = DARK, wears = { "FieldShirt", "CamoPants", "CombatBoots", "TacticalGloves" },
		says = {
			"The rounds you fire in here are on the house.",
			"Breathe out, then shoot. And aim for the middle.",
			"Crouch and aim: your shots spread much less.",
		},
	},
	Mechanic = {
		title = "Mechanic", skin = TAN, wears = { "CoverallTop", "CoverallPants", "WornBoots", "WorkGloves", "TruckerCap" },
		says = {
			"Nothing with wheels has left this town in years.",
			"If you find a car key out there, hold on to it.",
		},
	},
	Survivor = {
		title = "Survivor", skin = PALE, wears = { "PatchedJacket", "PatchedPants", "WornBoots", "WoolMitts" },
		says = {
			"I came from the city, to the west. I am not going back.",
			"Inside these walls nobody can hurt you. Rest a little.",
			"The river goes all the way from the ice to the swamp. Follow it if you get lost.",
		},
	},
	Elder = {
		title = "Elder", skin = DARK, wears = { "WoolOvercoat", "CorduroyPants", "LaceBoots" },
		says = {
			"Snow to the east, jungle to the west, sand to the south. And home, in the middle.",
			"They say there is a coliseum on the plains, to the east.",
			"Something under the lake of the power plant still shines at night.",
		},
	},
	Musician = {
		title = "Musician", skin = TAN, wears = { "SuspenderShirt", "Chinos", "LaceBoots", "FlatCap" },
		says = {
			"This one is for those who did not come back.",
			"Any requests? I only know three songs.",
		},
	},
	Villager = {
		title = "Villager", skin = TAN, wears = { "FlannelShirt", "PatchedPants", "WornBoots", "HeadScarf" },
		says = {
			"Four walls and a roof. You do not know what that is worth until you lose it.",
			"Wipe your feet before you come in.",
			"At night I count the lamps of the square. While they are lit, I sleep.",
		},
	},
	Librarian = {
		title = "Librarian", skin = PALE, wears = { "Cardigan", "Chinos", "Loafers", "ReadingGlasses" },
		says = {
			"We saved every book we could carry. Most of them are about gardening.",
			"The old maps show a bunker inside the highest mountain, in the northeast.",
			"Quiet, please. Out there you can make all the noise you want.",
		},
	},
	Caretaker = {
		title = "Caretaker", skin = DARK, wears = { "HiVisJacket", "HiVisPants", "SafetyShoes", "WorkGloves" },
		says = {
			"Sit down for a while. Nobody asks for anything in here.",
			"The soldier in the square is for all those whose names we never knew.",
		},
	},
	Farmer = {
		title = "Farmer", skin = TAN, wears = { "PlaidShortShirt", "Overalls", "RubberBoots", "StrawHat" },
		says = {
			"Everything you eat in the canteen comes out of this ground.",
			"The scarecrow works. I have not seen a single crow in two years.",
			"Do not step on the rows.",
		},
	},
	Trainer = {
		title = "Trainer", action = "Train", skin = DARK, wears = { "Jeans", "CombatBoots", "TacticalGloves" }, page = "Levels",
		says = { "Let us see what you are made of." },
	},
	Spins = {
		title = "Arcade Owner", action = "Spin", skin = PALE, wears = { "Hoodie", "CamoPants" }, page = "Spins",
		says = { "Feeling lucky?" },
	},
}

local random = Random.new()

function Neighbors.Start()
	local remote = ReplicatedStorage:WaitForChild("Town")
	for tag, who in pairs(PEOPLE) do
		local info = { title = who.title, action = who.action or "Talk", wears = who.wears, skin = who.skin }
		Townsfolk.Add(tag, info, function(player, person)
			remote:FireClient(player, "Say", person, who.says[random:NextInteger(1, #who.says)])
			if who.page then
				remote:FireClient(player, "Page", who.page)
			end
		end)
	end
end

return Neighbors
