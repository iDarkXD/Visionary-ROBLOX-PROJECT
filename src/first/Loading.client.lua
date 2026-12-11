-- The first thing that players see, before the rest of the game arrives (see LoadingScreen). It is
-- StartMenu that takes it away, when there is something behind it.

local ReplicatedFirst = game:GetService("ReplicatedFirst")

local LoadingScreen = require(script.Parent:WaitForChild("LoadingScreen"))

LoadingScreen.Show("Loading the game")
ReplicatedFirst:RemoveDefaultLoadingScreen()
