local Guard = require(script.Parent.Guard)
--[[
	Skills (ModuleScript, server only)

	The class of the players and the skills they have learnt (see SkillCatalog). It is saved with what
	they carry, and it is in attributes of the player: "Class" and "Skills", the places of the skills with
	commas between them. So is the experience of the branch of each class, which they always keep.

		Skills.AddBranchXp(player, amount)  -- To the one of their class. Returns whether they have one.

	Through the RemoteEvent Skills, from the client:

		"Learn", class, place   -- The first one that they learn, the Sign, makes them of that class.
		"Leave"                 -- The class: it has a price, and they get all their points back.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Currencies = require(Shared:WaitForChild("Currencies"))
local SkillCatalog = require(Shared:WaitForChild("SkillCatalog"))
local Fights = require(script.Parent.Fights)
local PlayerInventory = require(script.Parent.PlayerInventory)

local Skills = {}

-- { class, learned (a list of places), xp ({ [class] = number }, of the branches) } of the player, or nil if it is not loaded yet.
local function dataOf(player)
	local record = PlayerInventory.GetRecord(player)
	if not record then
		return nil
	end
	local data = type(record.skills) == "table" and record.skills or {}
	local class = SkillCatalog.ClassOf(data.class)
	local learned = {}
	-- What is not in the catalog any more is given back.
	for _, place in ipairs(class and type(data.learned) == "table" and data.learned or {}) do
		if SkillCatalog.SkillAt(class, place) and not table.find(learned, place) then
			table.insert(learned, place)
		end
	end
	-- From before there were Signs: who had skills of a class has its Sign.
	if #learned > 0 and not table.find(learned, SkillCatalog.SIGN) then
		table.insert(learned, 1, SkillCatalog.SIGN)
	end
	data.class = #learned > 0 and class.name or nil
	data.learned = learned
	local saved = type(data.xp) == "table" and data.xp or {}
	data.xp = {}
	for _, each in ipairs(SkillCatalog.CLASSES) do
		data.xp[each.name] = math.max(0, tonumber(saved[each.name]) or 0)
	end
	record.skills = data
	return data
end

local function publish(player, data)
	player:SetAttribute("Skills", table.concat(data.learned, ","))
	player:SetAttribute("Class", data.class)
	for name, xp in pairs(data.xp) do
		player:SetAttribute(SkillCatalog.BRANCH_XP .. name, xp)
	end
end

function Skills.AddBranchXp(player, amount)
	if player:GetAttribute("OpsDuty") then return end
	local data = dataOf(player)
	if not data or not data.class then
		return false
	end
	local before = SkillCatalog.ReadXp(data.xp[data.class])
	data.xp[data.class] += amount
	publish(player, data)
	local level = SkillCatalog.ReadXp(data.xp[data.class])
	if level > before then
		PlayerInventory.Notify(player, ("%s branch level %d!"):format(data.class, level), true)
	end
	return true
end

local function learn(player, className, place)
	local data = dataOf(player)
	local class = type(className) == "string" and SkillCatalog.ClassOf(className)
	local skill = class and type(place) == "string" and SkillCatalog.SkillAt(class, place)
	if not data or not skill then
		return
	end
	local problem = SkillCatalog.Problem(SkillCatalog.StateOf(player), class, skill)
	if problem then
		PlayerInventory.Notify(player, problem)
		return
	end
	local news = "Learned: " .. skill.name
	if not data.class then
		data.class = class.name
		news = ("You are now a %s!   %s"):format(class.name, news)
	end
	table.insert(data.learned, skill.place)
	publish(player, data)
	PlayerInventory.Notify(player, news, true)
end

local function leave(player)
	local data = dataOf(player)
	if not data or not data.class then
		return
	elseif Fights.IsIn(player) then
		PlayerInventory.Notify(player, "You cannot leave your class in the middle of a fight")
		return
	end
	local price = SkillCatalog.LEAVE_PRICE
	if not PlayerInventory.AddMoney(player, price.currency, -price.amount, "Left the class of " .. data.class) then
		PlayerInventory.Notify(player, "Leaving your class takes " .. Currencies.Name(price.amount, price.currency))
		return
	end
	data.class, data.learned = nil, {}
	publish(player, data)
	PlayerInventory.Notify(player, "You are a " .. SkillCatalog.COMMONER .. " again", true)
end

local function onPlayerAdded(player)
	PlayerInventory.WaitUntilLoaded(player)
	local data = dataOf(player)
	if data then
		publish(player, data)
	end
end

function Skills.Start()
	Guard.Connect(ReplicatedStorage:WaitForChild("Skills"), function(player, what, ...)
		if what == "Learn" then
			learn(player, ...)
		elseif what == "Leave" then
			leave(player)
		end
	end)
	Players.PlayerAdded:Connect(onPlayerAdded)
	for _, player in ipairs(Players:GetPlayers()) do
		task.spawn(onPlayerAdded, player)
	end
end

return Skills
