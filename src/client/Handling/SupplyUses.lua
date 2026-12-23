--[[
	SupplyUses (ModuleScript, client only)

	How food, drinks and medicine are used up, each thing its own way, on the measures of its own model:
	a bottle is opened before drinking from it, a can is eaten from with a spoon, an injection goes
	into the arm and a bandage around it. HoldPoses hands these moves out, and WeaponHandling plays
	them as it does with the reloads (see MoveBuilder). They last what the server says that it takes.

		SupplyUses.Has(itemId) -> whether it knows how to use that item
		SupplyUses.Hold(held, base) -> `base` (one of HoldPoses) as it is for that item
		SupplyUses.Of(held, seconds) -> the move to use it up in that time (from 0 to 1), or nil

	The first aid kits are not here: they have their own animations (see USES in BodyChoices).
]]

local HeldItem = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("HeldItem"))
local Keyframes = require(script.Parent.Parent:WaitForChild("Keyframes"))
local MoveBuilder = require(script.Parent:WaitForChild("MoveBuilder"))

local SupplyUses = {}

local HARD, QUICK = Keyframes.HARD, Keyframes.QUICK
local EVEN = { Enum.EasingStyle.Linear, Enum.EasingDirection.InOut }
local v = Vector3.new

-- [itemId] = { kind, options }. Those of the kit that players can not get yet are here too.
local KINDS = {
	Apple = { "Bite", bites = 2 },
	Bread = { "Bite", bites = 2, twoHands = true },
	CookedMeat = { "Bite", bites = 3, twoHands = true, tear = true },
	RawMeat = { "Bite", bites = 2, twoHands = true, tear = true },
	Chocolate = { "Bite", bites = 1, unwrap = true, lengthwise = true },
	EnergyBar = { "Bite", bites = 1, unwrap = true, lengthwise = true },
	CookedChicken = { "Bite", bites = 2, twoHands = true, tear = true },
	CookedGoatLeg = { "Bite", bites = 2, twoHands = true, tear = true },
	CookedLambRibs = { "Bite", bites = 2, twoHands = true, tear = true },
	CookedPorkChop = { "Bite", bites = 2, twoHands = true, tear = true },
	CookedVeal = { "Bite", bites = 2, twoHands = true, tear = true },
	RawChicken = { "Bite", bites = 2, twoHands = true, tear = true },
	RawGoatLeg = { "Bite", bites = 2, twoHands = true, tear = true },
	RawLambRibs = { "Bite", bites = 2, twoHands = true, tear = true },
	RawPorkChop = { "Bite", bites = 2, twoHands = true, tear = true },
	RawVeal = { "Bite", bites = 2, twoHands = true, tear = true },

	CannedFood = { "Spoon", open = "Tab" },
	CannedMeat = { "Spoon", open = "Tab" },
	TunaCan = { "Spoon", open = "Tab" },
	InstantNoodles = { "Spoon", open = "Lid" },
	MRE = { "Spoon", open = "Tear" },
	CannedChili = { "Spoon", open = "Tab" },
	CannedCorn = { "Spoon", open = "Tab" },
	CannedPeaches = { "Spoon", open = "Tab" },
	CannedPeas = { "Spoon", open = "Tab" },
	CannedPineapple = { "Spoon", open = "Tab" },
	CannedRavioli = { "Spoon", open = "Tab" },
	CannedSoup = { "Spoon", open = "Tab" },
	CannedStew = { "Spoon", open = "Tab" },
	CannedTomatoes = { "Spoon", open = "Tab" },
	CondensedMilk = { "Spoon", open = "Tab" },
	DogFood = { "Spoon", open = "Tab" },
	Sardines = { "Spoon", open = "Tab" },

	PotatoChips = { "Bag", open = "Tear" },
	Crackers = { "Bag", open = "Flap" },
	Cereal = { "Bag", open = "Flap" },
	Rice = { "Bag", open = "Tear" },

	WaterBottle = { "Drink", cap = "Cap", gulps = 3 },
	DirtyWater = { "Drink", cap = "Cap", gulps = 2, doubt = true },
	Canteen = { "Drink", cap = "Cap", gulps = 4 },
	Thermos = { "Drink", cap = "Cup", gulps = 2, sip = true },
	WaterJug = { "Drink", cap = "Cap", gulps = 4, twoHands = true },
	SodaCan = { "Drink", tab = true, gulps = 3 },
	EnergyDrink = { "Drink", tab = true, gulps = 4 },
	JuiceBox = { "Straw", gulps = 3 },
	CannedCoffee = { "Drink", tab = true, gulps = 2 },
	EnergyPunch = { "Drink", tab = true, gulps = 4 },
	GingerAle = { "Drink", tab = true, gulps = 3 },
	IcedTea = { "Drink", cap = "Cap", gulps = 3 },
	MilkCarton = { "Drink", cap = "Cap", gulps = 3 },
	RootBeer = { "Drink", cap = "Cap", gulps = 3 },
	SodaGrape = { "Drink", tab = true, gulps = 3 },
	SodaLime = { "Drink", tab = true, gulps = 3 },
	SodaOrange = { "Drink", tab = true, gulps = 3 },
	SodaStrawberry = { "Drink", cap = "Cap", gulps = 3 },
	SportsDrink = { "Drink", cap = "Cap", gulps = 4 },
	Visioke = { "Drink", tab = true, gulps = 3 },
	VisiokeZero = { "Drink", tab = true, gulps = 3 },
	VisiokeCherry = { "Drink", tab = true, gulps = 3 },
	VisiokeBottle = { "Drink", cap = "Cap", gulps = 3 },
	VisiokeBig = { "Drink", cap = "Cap", gulps = 4, twoHands = true },

	Adrenaline = { "Inject", hard = true },
	Syringe = { "Inject" },
	Antidote = { "Inject" },
	ClottingInjector = { "Inject" },
	CombatStim = { "Inject", hard = true },
	PainInjector = { "Inject", hard = true },
	RegenStim = { "Inject" },
	Antibiotics = { "Pills", cap = "BottleCap" },
	IodinePills = { "Pills", cap = "BottleCap" },
	Painkillers = { "Pills" },
	Bandage = { "Wrap", turns = 3 },
	HemostaticGauze = { "Press" },
	Disinfectant = { "Pour" },
	Tourniquet = { "Tighten" },
	Splint = { "Strap" },
	SurgicalKit = { "Stitch" },
}

-- Where things happen: seen from the eyes, and from the middle of the chest.
local SPOTS = {
	Rest = { view = v(0.3, -0.52, -1.2), body = v(0.45, -0.35, -1.25) },
	Work = { view = v(0.06, -0.36, -1.12), body = v(0.05, -0.05, -1.35) }, -- Before the eyes, to open it.
	Bite = { view = v(0.02, -0.31, -0.72), body = v(0, 0.98, -0.8) },
	Mouth = { view = v(0.01, -0.46, -0.47), body = v(0, 1.08, -0.72) },
	Chew = { view = v(0.2, -0.46, -1.05), body = v(0.3, 0.25, -1.25) },
}
-- The left arm before the eyes: where its middle is, to where its hand is from there, and its side that
-- is hurt, which is the one that the right hand gets to without covering it.
local FOREARM = {
	view = CFrame.lookAt(v(-0.26, -0.32, -1.1), v(-0.26, -0.32, -1.1) + v(0.25, 0.53, -0.81))
		* CFrame.Angles(0, 0, math.rad(-50)),
	body = CFrame.lookAt(v(-0.75, -0.2, -1), v(-0.75, -0.2, -1) + v(0.85, -0.45, -1))
		* CFrame.Angles(0, 0, math.rad(-65)),
}
local ARM_LENGTH, ARM_DEPTH = 0.42, 0.14 -- From there to the palm, and to its skin.
local WIDE = 2.1 -- Seen from outside arms are thicker (see HoldPoses).
local UNDER = 0.5 -- Seen from outside, how far below what they hold hands are: they are big.
local AWAY = v(-0.6, -0.75, 0.35) -- Where the left hand is while it does nothing, from what is held.
local FINGERS = 0.05 -- From the palm to what it holds.
local SMALL = 0.22 -- Half of the size of what a hand does not hide.

local function turned(pitch, yaw, roll)
	return CFrame.fromOrientation(math.rad(pitch or 0), math.rad(yaw or 0), math.rad(roll or 0))
end

------------------------------------------------------------------------------- The thing itself

-- The box, seen from the handle, of the parts of what is held with those names; nil if there are none.
local function boundsOf(held, names)
	local handle = held.PrimaryPart
	local low, high = Vector3.one * math.huge, -Vector3.one * math.huge
	local found = false
	for _, part in ipairs(held:GetDescendants()) do
		if
			part:IsA("BasePart")
			and part ~= handle
			and part.Name ~= HeldItem.SPOON
			and (not names or table.find(names, part.Name))
		then
			local place = handle.CFrame:ToObjectSpace(part.CFrame)
			local half = part.Size / 2
			local x, y, z = place.RightVector, place.UpVector, place.LookVector
			local reach = v(
				math.abs(x.X) * half.X + math.abs(y.X) * half.Y + math.abs(z.X) * half.Z,
				math.abs(x.Y) * half.X + math.abs(y.Y) * half.Y + math.abs(z.Y) * half.Z,
				math.abs(x.Z) * half.X + math.abs(y.Z) * half.Y + math.abs(z.Z) * half.Z
			)
			low, high = low:Min(place.Position - reach), high:Max(place.Position + reach)
			found = true
		end
	end
	return found and { center = (low + high) / 2, half = (high - low) / 2, low = low, high = high } or nil
end

local function namesOf(held, except)
	local names = {}
	for _, part in ipairs(held:GetDescendants()) do
		if
			part:IsA("BasePart")
			and part ~= held.PrimaryPart
			and not table.find(except, part.Name)
			and not table.find(names, part.Name)
		then
			table.insert(names, part.Name)
		end
	end
	return names
end

------------------------------------------------------------------------------- Writing a move down

local Use = setmetatable({}, { __index = MoveBuilder })
Use.__index = Use

local function newUse(held, how, seconds)
	local use = setmetatable(MoveBuilder.New({}), Use)
	use.held, use.how, use.seconds = held, how, seconds
	use.box = boundsOf(held)
	local box = use.box
	-- Each hand on its side of it, a little below the middle: more if it is so small that the hand
	-- would hide it.
	local small = math.max(0, SMALL - math.max(box.half.X, box.half.Y, box.half.Z))
	local below, before = box.center.Y - box.half.Y * 0.3 - small * 0.7, box.center.Z + 0.02 + small * 0.5
	use.rightSide = v(box.high.X + FINGERS + small * 0.4, below, before)
	use.leftSide = v(box.low.X - FINGERS - small * 0.4, below, before)
	return use
end

-- That point of it is in that spot, turned (pitch, yaw, roll).
function Use:At(time, spot, angles, point, easing, push)
	local rotation = turned(table.unpack(angles))
	point, push = point or self.box.center, push or Vector3.zero
	local place = SPOTS[spot]
	self.shown = CFrame.new(place.view + push - rotation * point) * rotation
	table.insert(self.view, { time, self.shown, easing })
	table.insert(self.body, { time, CFrame.new(place.body + push * 1.5 - rotation * point) * rotation, easing })
end

-- The left hand is out of the way, going down.
function Use:LeftAway(time, farther)
	self:Left(time, self.box.center + self.shown:VectorToObjectSpace(AWAY * (farther or 1)))
end

-- The head goes back, or down: degrees.
function Use:Head(time, pitch, easing)
	self.head = self.head or {}
	table.insert(self.head, { time, turned(pitch), easing })
end

function Use:Done()
	local move = self:Finish()
	move.head, move.wide = self.head, self.wide
	if #move.left == 0 then
		move.left = nil
	end
	return move
end

-- A piece turned off, up and away in the left hand; and back on at the end, if there is time.
function Use:TakeOff(names, from, to)
	local box = boundsOf(self.held, names)
	if not box then
		return
	end
	local span = to - from
	local top = v(box.low.X - FINGERS * 0.5, box.center.Y + 0.02, box.center.Z)
	self:Group("Top", names)
	self:LeftAway(from)
	self:Left(from + span * 0.3, self:On("Top", top))
	self:Move("Top", from + span * 0.3, CFrame.identity)
	self:Move("Top", from + span * 0.5, MoveBuilder.Around(box.center, 0, 70, 0))
	self:Move("Top", from + span * 0.62, CFrame.new(0, 0.02, 0) * MoveBuilder.Around(box.center, 0, 140, 0))
	self:Move("Top", from + span * 0.78, CFrame.new(-0.12, 0.14, 0) * MoveBuilder.Around(box.center, 0, 150, 20), QUICK)
	self:Left(from + span * 0.78, self:On("Top", top))
	local away = CFrame.new(self.shown:VectorToObjectSpace(AWAY))
	self:Move("Top", to, away)
	self:Left(to, self:On("Top", top))
	self:Gone("Top", to, 1.01)
end

------------------------------------------------------------------------------- Food

local KIND = {}

function KIND.Bite(use)
	local how, box = use.how, use.box
	-- The end that is eaten: of the long things, the one away from the hand.
	local eaten = how.lengthwise and v(box.center.X, box.center.Y, box.high.Z)
		or v(box.center.X, box.high.Y * 0.4, box.high.Z)
	local calm, bitten = { 10, -12, 6 }, { 26, 4, 4 }
	if how.lengthwise then
		-- Across the view, by its other end.
		calm, bitten = { 14, -66, 0 }, { 20, -42, 0 }
		use.rightSide = v(box.center.X, box.center.Y - 0.04, box.low.Z - 0.01)
	end
	use:At(0, "Rest", calm)
	use:Right(0, use.rightSide)
	local start = 0.12
	if how.unwrap then
		use:At(0.12, "Work", { 24, -66, 0 })
		local tip = v(box.center.X, box.center.Y, box.high.Z - 0.04)
		use:LeftAway(0)
		use:Left(0.14, tip)
		use:Left(0.22, tip)
		use:At(0.24, "Work", { 24, -66, 0 })
		-- It tears.
		use:At(0.3, "Work", { 30, -60, -6 }, nil, HARD, v(0.05, -0.02, 0))
		use:Left(0.31, tip + v(-0.05, 0.05, 0.28), HARD)
		use:Left(0.42, tip + v(-0.4, -0.6, 0.4))
		start = 0.42
	elseif how.twoHands then
		use:Left(0, use.leftSide)
	end
	local each = (0.94 - start) / how.bites
	for bite = 1, how.bites do
		local from = start + each * (bite - 1)
		use:At(from + each * 0.3, "Bite", bitten, eaten)
		use:Head(from + each * 0.18, 0)
		use:Head(from + each * 0.32, -12)
		use:At(from + each * 0.4, "Bite", { bitten[1] - 10, bitten[2], bitten[3] }, eaten, nil, v(0, 0.01, 0.05))
		-- And off it comes: a pull, stronger if it is meat.
		local pull = how.tear and 1.8 or 1
		use:At(
			from + each * 0.52,
			"Bite",
			{ bitten[1] - 26 * pull, bitten[2] + 6, bitten[3] + 8 * pull },
			eaten,
			HARD,
			v(0.02, -0.03, -0.1 * pull)
		)
		use:Head(from + each * 0.42, -14)
		use:Head(from + each * 0.52, 8, HARD)
		use:At(from + each * 0.74, "Chew", calm)
		use:At(from + each, "Chew", { 14, -8, 2 }, nil, nil, v(0, -0.015, 0))
		use:Head(from + each * 0.78, 0)
	end
	use:At(1, "Rest", calm)
	use:Head(1, 0)
end

-- Held by the left hand, opened by the right one, which then goes from there to the mouth with a spoon.
function KIND.Spoon(use)
	local how, box = use.how, use.box
	local top = v(box.center.X, box.high.Y, box.center.Z)
	-- Bags come seen from their edge (see HeldItem.AIM): they are turned.
	local isFlat = box.half.Z > box.half.X * 1.6
	local face = isFlat and turned(0, 80, 0) or CFrame.identity
	local lean = isFlat and { 24, -86, 0 } or { 24, -6, -8 }
	if isFlat then
		use.leftSide = v(box.center.X, use.leftSide.Y, box.high.Z + FINGERS)
		use.rightSide = v(box.center.X, use.rightSide.Y, box.low.Z - FINGERS)
	end
	local spoon = HeldItem.SPOON
	use:Group("Spoon", { spoon })
	local grip = use:On("Spoon", v(0.03, 0, 0.33))
	use:At(0, "Rest", { 6, 0, 0 })
	use:Left(0, use.leftSide)
	use:Right(0, use.rightSide)
	local aside = v(-0.18, 0.02, -0.12) -- For the right arm not to cover it.
	use:At(0.1, "Work", lean, nil, nil, aside)
	if how.open == "Tear" then
		use:Right(0.1, top + face * v(0.12, 0, 0))
		use:Right(0.14, top + face * v(0.12, 0, 0))
		use:Right(0.21, top + face * v(0.4, 0.06, 0.05), HARD)
		use:At(0.21, "Work", { lean[1], lean[2] + 10, 6 }, nil, HARD, aside)
	else
		-- The ring at the back, and it peels towards them.
		local back = top + v(0.02, 0.02, -box.half.Z * 0.7)
		use:Right(0.1, back)
		use:Right(0.13, back + v(0, 0.04, 0.02))
		use:Right(0.21, top + v(0.06, 0.16, box.half.Z + 0.1), HARD)
		use:At(0.21, "Work", { 34, -4, -8 }, nil, HARD, aside)
		if how.open == "Lid" then
			use:Group("Lid", { "Lid" })
			use:Move("Lid", 0.13, CFrame.identity)
			use:Move("Lid", 0.21, MoveBuilder.Around(top + v(0, 0, box.half.Z), 105, 0, 0), HARD)
		end
	end
	-- Down for the spoon.
	local low = use.shown:VectorToObjectSpace(v(0.45, -0.8, 0.25))
	use:Right(0.29, box.center + low)
	use:At(0.3, "Work", lean, nil, nil, aside)
	-- The bowl of the spoon is where its part begins.
	local inside = CFrame.new(top + v(0, -0.02, 0)) * face * turned(-40, 66, 0)
	local mouth = SPOTS.Mouth.view + v(0, 0.1, -0.16)
	use:Gone("Spoon", -1, 0.29)
	use:Move("Spoon", 0.29, CFrame.new(box.center + low) * turned(-30, 60, 0))
	local bites = math.clamp(math.floor(use.seconds / 1.1), 1, 3)
	local each = 0.62 / bites
	for bite = 1, bites do
		local from = 0.3 + each * (bite - 1)
		use:At(from + each * 0.2, "Work", lean, nil, nil, aside)
		use:Move("Spoon", from + each * 0.2, inside * CFrame.new(0, 0.12, 0))
		use:Right(from + each * 0.2, grip)
		use:Move("Spoon", from + each * 0.34, inside, HARD)
		use:Move("Spoon", from + each * 0.44, inside * turned(26) * CFrame.new(0, 0.02, 0))
		use:Head(from + each * 0.5, 0)
		-- To the mouth, level so that nothing falls.
		local toMouth = CFrame.new(use.shown:PointToObjectSpace(mouth))
			* use.shown.Rotation:Inverse()
			* turned(4, 112, 0)
		use:Move("Spoon", from + each * 0.72, toMouth)
		use:Head(from + each * 0.72, -8)
		use:Move("Spoon", from + each * 0.82, toMouth * CFrame.new(0, 0, 0.02) * turned(14))
		use:Head(from + each * 0.95, 0)
	end
	use:Move("Spoon", 0.96, inside * CFrame.new(0, 0.1, 0))
	use:Right(0.96, grip)
	use:Right(1, grip)
	use:At(1, "Work", lean, nil, nil, aside)
end

-- The right hand goes in, and comes out to the mouth.
function KIND.Bag(use)
	local how, box = use.how, use.box
	local top = v(box.center.X, box.high.Y, box.center.Z)
	local lean = { 22, -86, 0 } -- Its front is seen, and its mouth is up.
	local side = v(0, 0, 0)
	local aside = v(-0.1, 0.02, -0.12)
	-- They come seen from their edge (see HeldItem.AIM): held by their sides, across.
	local isDeep = box.half.Z > box.half.X
	local across = isDeep and box.half.Z or box.half.X
	local function edge(sign, height)
		side = isDeep and v(0, 0, -sign * across) or v(sign * across, 0, 0)
		return box.center + side + v(0, height, 0)
	end
	if not isDeep then
		lean = { 22, 0, 0 }
	end
	use:At(0, "Rest", { 8, lean[2], 0 })
	use:Left(0, edge(-1, 0))
	use:Right(0, edge(1, 0))
	use:At(0.1, "Work", lean, nil, nil, aside)
	use:Left(0.1, edge(-0.35, box.half.Y * 0.95))
	use:Right(0.1, edge(0.35, box.half.Y * 0.95))
	use:Left(0.15, edge(-0.35, box.half.Y * 0.95))
	use:Right(0.15, edge(0.35, box.half.Y * 0.95))
	-- Open: both hands pull at once.
	local jolt = how.open == "Tear" and v(0, 0.03, 0.03) or v(0, -0.01, 0)
	use:At(0.21, "Work", lean, nil, HARD, aside + jolt)
	use:Left(0.21, edge(-0.95, box.half.Y * 0.9), HARD)
	use:Right(0.21, edge(1, box.half.Y * 1.05), HARD)
	use:At(0.28, "Work", lean, nil, nil, aside)
	use:Left(0.3, edge(-1, -box.half.Y * 0.1))
	local bites = math.clamp(math.floor(use.seconds / 0.9), 1, 3)
	local each = 0.66 / bites
	for bite = 1, bites do
		local from = 0.28 + each * (bite - 1)
		use:Right(from + each * 0.2, top + v(0, 0.16, 0))
		use:Right(from + each * 0.34, top + v(0, -0.06, 0), HARD)
		use:At(from + each * 0.34, "Work", lean, nil, nil, aside + v(0, -0.02, 0))
		use:At(from + each * 0.42, "Work", { lean[1], lean[2] + 4, 4 }, nil, nil, aside + v(0.01, -0.02, 0))
		use:Right(from + each * 0.46, top + v(0.02, -0.05, 0))
		use:At(from + each * 0.56, "Work", lean, nil, nil, aside)
		use:Head(from + each * 0.5, 0)
		use:Right(from + each * 0.76, use.shown:PointToObjectSpace(SPOTS.Mouth.view + v(0.06, 0.02, -0.12)))
		use:Head(from + each * 0.76, -8)
		use:Right(from + each * 0.86, use.shown:PointToObjectSpace(SPOTS.Mouth.view + v(0.06, 0.05, -0.1)))
		use:Head(from + each, 0)
	end
	use:Right(1, edge(1, 0))
	use:At(1, "Rest", { 8, lean[2], 0 })
end

------------------------------------------------------------------------------- Drinks

function KIND.Drink(use)
	local how, box = use.how, use.box
	local isShort = box.half.Y < 0.2
	use:At(0, "Rest", { 0, 10, 0 })
	use:Right(0, use.rightSide)
	use:LeftAway(0)
	use:At(0.1, "Work", { 14, 14, 6 })
	local start = 0.34
	if how.cap then
		use:TakeOff({ how.cap }, 0.06, 0.34)
	else
		-- The tab of the can: a finger under it, and it gives way.
		local tab = v(box.center.X, box.high.Y + 0.05, box.center.Z)
		use:Left(0.14, tab)
		use:At(0.2, "Work", { 14, 14, 6 })
		use:Left(0.2, tab + v(0, 0.02, 0))
		use:Left(0.24, tab + v(0, -0.03, 0.03), HARD)
		use:At(0.24, "Work", { 8, 14, 6 }, nil, HARD, v(0, -0.02, 0))
		use:At(0.29, "Work", { 14, 14, 6 })
		use:LeftAway(0.33)
		start = 0.32
	end
	if how.doubt then
		-- It is looked at against the light first.
		use:At(0.42, "Work", { 4, 40, -14 }, nil, nil, v(0, 0.12, 0))
		start = 0.46
	end
	if how.twoHands then
		use:Left(start + 0.06, use.leftSide)
		use:Left(0.9, use.leftSide)
	end
	local rim =
		v(box.center.X, box.high.Y - (how.cap and 0.03 or 0), box.center.Z + (isShort and box.half.Z * 0.6 or 0))
	local tilt = how.sip and 48 or 66
	use:Head(start, 0)
	use:At(start + 0.1, "Mouth", { tilt, 6, 0 }, rim)
	if not how.twoHands then
		use:LeftAway(start + 0.1, 1.8)
	end
	local each = (0.88 - start - 0.1) / how.gulps
	for gulp = 1, how.gulps do
		-- Each time it has to be tilted more.
		local time = start + 0.1 + each * gulp
		local more = tilt + (how.sip and 14 or 34) * gulp / how.gulps
		use:At(time - each * 0.4, "Mouth", { more, 6, 0 }, rim, nil, v(0, 0.012, 0))
		use:At(time, "Mouth", { more - 5, 6, 0 }, rim)
		use:Head(time - each * 0.4, 14 + 12 * gulp / how.gulps)
		if not how.twoHands then
			use:LeftAway(time, 1.8) -- It stays down, however much this turns.
		end
	end
	use:At(0.96, "Chew", { 8, 10, 0 })
	use:At(1, "Rest", { 0, 10, 0 })
	use:Head(0.97, 0)
end

function KIND.Straw(use)
	local how, box = use.how, use.box
	local straw = boundsOf(use.held, { "Straw" }) or box
	local tip = v(straw.center.X, straw.high.Y, straw.center.Z)
	use:At(0, "Rest", { 0, 10, 0 })
	use:Right(0, use.rightSide)
	use:LeftAway(0)
	use:At(0.12, "Work", { 10, 20, 4 })
	-- The straw is pushed in.
	use:Left(0.14, tip + v(-0.03, 0.05, 0))
	use:Left(0.2, tip + v(-0.03, 0.01, 0), HARD)
	use:At(0.2, "Work", { 10, 20, 4 }, nil, HARD, v(0, -0.03, 0))
	use:LeftAway(0.32)
	use:Head(0.26, 0)
	use:At(0.38, "Bite", { 16, 10, 0 }, tip, nil, v(0, 0.05, 0.02))
	use:Head(0.38, -10)
	for gulp = 1, how.gulps do
		local time = 0.38 + 0.5 * gulp / how.gulps
		use:At(time - 0.08, "Bite", { 22 + 5 * gulp, 10, 3 }, tip, nil, v(0, 0.06, 0.02))
		use:At(time, "Bite", { 16 + 5 * gulp, 10, 0 }, tip, nil, v(0, 0.05, 0.02))
	end
	use:Head(0.9, -6)
	use:Head(0.98, 0)
	use:At(1, "Rest", { 0, 10, 0 })
end

------------------------------------------------------------------------------- Medicine, on the left arm

-- The handle stays in the middle of the forearm, with -Z to the hand and Y out of the skin, and the
-- thing moves around it: all in one group, "Item".
function Use:OnArm(except)
	self.wide = WIDE
	self:Group("Item", namesOf(self.held, except or {}))
	for time, drop in pairs({ [0] = 0.3, [0.12] = 0, [0.9] = 0, [1] = 0.25 }) do
		table.insert(self.view, { time, CFrame.new(0, -drop, 0) * FOREARM.view })
		table.insert(self.body, { time, CFrame.new(0, -drop, 0) * FOREARM.body })
	end
	self.shown = FOREARM.view
	self:Left(0, v(0, 0, -ARM_LENGTH))
	self:Left(1, v(0, 0, -ARM_LENGTH))
	self:Head(0, 0)
	self:Head(0.14, -14)
	self:Head(0.88, -14)
	self:Head(1, 0)
end

-- The thing is there, turned that way, by that point of it.
function Use:Item(time, place, angles, point, easing)
	local frame = CFrame.new(place) * turned(table.unpack(angles)) * CFrame.new(-(point or self.box.center))
	self:Move("Item", time, frame, easing)
	return frame
end

local FROM_SIDE = v(0.45, 0.1, 0.25) -- Where the right hand comes from.

function KIND.Inject(use)
	local how, box = use.how, use.box
	local cap = boundsOf(use.held, { "Cap" })
	use:OnArm({ "Cap", "Plunger" })
	local tip, back = v(box.center.X, box.center.Y, box.low.Z), v(box.center.X, box.center.Y, box.high.Z)
	use:Right(0, use:On("Item", back + v(0, 0, FINGERS)))
	local down = { -78, 20, 0 } -- Its tip to the skin.
	local ready = use:Item(0, FROM_SIDE, { -30, 40, 0 })
	use:Item(0.16, v(0.12, ARM_DEPTH + 0.32, 0.06), { -50, 30, 0 })
	local aimed = use:Item(0.34, v(0, ARM_DEPTH + 0.2, 0), down, tip)
	if cap then
		-- The cap comes off on the way.
		use:Group("Cap", { "Cap" })
		use:Move("Cap", 0, ready)
		use:Move("Cap", 0.16, use.groups.Item.track[2][2])
		use:Move("Cap", 0.24, use.groups.Item.track[2][2] * CFrame.new(0, 0.1, 0.12), HARD)
		use:Gone("Cap", 0.24, 1.01)
	end
	use:Item(0.4, v(0, ARM_DEPTH + (how.hard and 0.28 or 0.16), 0), down, tip)
	local stuck = use:Item(how.hard and 0.45 or 0.5, v(0, ARM_DEPTH - 0.01, 0), down, tip, HARD)
	use:Item(0.72, v(0, ARM_DEPTH - 0.03, 0), { -80, 20, 0 }, tip)
	if #namesOf(use.held, {}) ~= #namesOf(use.held, { "Plunger" }) then
		local slid = box.half.Z * 0.45
		use:Group("Plunger", { "Plunger" })
		use:Move("Plunger", 0, ready)
		use:Move("Plunger", 0.16, use.groups.Item.track[2][2])
		use:Move("Plunger", 0.34, aimed)
		use:Move("Plunger", 0.5, stuck, HARD)
		use:Move("Plunger", 0.72, stuck * CFrame.new(0, 0, -slid))
		use:Move("Plunger", 0.82, CFrame.new(0.05, 0.24, 0.05) * stuck * CFrame.new(0, 0, -slid), QUICK)
		use:Move("Plunger", 1, CFrame.new(FROM_SIDE) * stuck * CFrame.new(0, 0, -slid))
	end
	use:Item(0.82, v(0.05, ARM_DEPTH + 0.24, 0.05), down, tip, QUICK)
	use:Item(1, FROM_SIDE, { -30, 40, 0 })
end

-- Around it, turn after turn, going up the arm; and a pull at the end.
function KIND.Wrap(use)
	local how, box = use.how, use.box
	use:OnArm()
	local radius = ARM_DEPTH + math.min(box.half.X, box.half.Y) + 0.05
	use:Right(0, use:On("Item", box.center + v(box.half.X + FINGERS, 0, 0.02)))
	use:Item(0, FROM_SIDE, { 0, 0, 0 })
	use:Item(0.14, v(0, radius + 0.06, -0.16), { 0, 0, 0 })
	local steps = how.turns * 8
	for step = 0, steps do
		local along = step / steps
		local angle = along * how.turns * 2 * math.pi
		local place = v(math.sin(angle) * radius, math.cos(angle) * radius, -0.16 + 0.3 * along)
		use:Item(0.18 + 0.56 * along, place, { 0, 0, -math.deg(angle) * 0.35 }, nil, EVEN)
	end
	use:Item(0.8, v(0.16, radius + 0.08, 0.14), { 0, 0, -20 })
	use:Item(0.85, v(0.34, radius + 0.16, 0.16), { 0, 0, -34 }, nil, HARD)
	use:Item(0.9, v(0.3, radius + 0.12, 0.16), { 0, 0, -30 })
	use:Item(1, FROM_SIDE, { 0, 0, 0 })
end

-- Hard against the wound, with all the weight on it.
function KIND.Press(use)
	local box = use.box
	use:OnArm()
	local flat = { 90, 0, 0 }
	local depth = ARM_DEPTH + box.half.X * 0.6
	use:Right(0, use:On("Item", box.center + v(box.half.X + FINGERS, 0, 0)))
	use:Item(0, FROM_SIDE, { 0, 0, 60 })
	use:Item(0.16, v(0.02, depth + 0.24, 0), { 0, 0, 80 })
	use:Item(0.24, v(0, depth, 0), { 0, 0, 90 }, nil, HARD)
	for push = 0, 3 do
		local time = 0.32 + push * 0.14
		use:Item(time, v(0, depth - 0.035, 0.01), { flat[2], 0, 90 })
		use:Item(time + 0.08, v(0.01, depth - 0.01, -0.01), { flat[2], 4, 90 })
	end
	use:Item(0.88, v(0, depth - 0.03, 0), { 0, 0, 90 })
	use:Item(1, FROM_SIDE, { 0, 0, 60 })
end

-- On the wound, some shakes at a time.
function KIND.Pour(use)
	local box = use.box
	use:OnArm({ "Cap" })
	local mouth = v(box.center.X, box.high.Y, box.center.Z)
	use:Right(0, use:On("Item", use.rightSide))
	use:Item(0, FROM_SIDE, { 0, 0, 0 })
	use:Item(0.2, v(0.14, ARM_DEPTH + 0.3, 0.05), { 0, 0, 0 })
	if boundsOf(use.held, { "Cap" }) then
		use:Group("Cap", { "Cap" })
		use:Move("Cap", 0, use.groups.Item.track[1][2])
		use:Move("Cap", 0.2, use.groups.Item.track[2][2])
		use:Gone("Cap", 0.24, 1.01)
	end
	for shake = 0, 2 do
		local time, along = 0.36 + shake * 0.17, -0.14 + 0.12 * shake
		use:Item(time, v(0.02, ARM_DEPTH + 0.16, along), { 0, 0, 118 }, mouth)
		use:Item(time + 0.06, v(0.01, ARM_DEPTH + 0.1, along + 0.02), { 0, 0, 130 }, mouth, HARD)
		use:Item(time + 0.11, v(0.02, ARM_DEPTH + 0.17, along + 0.06), { 0, 0, 116 }, mouth)
	end
	use:Item(0.9, v(0.2, ARM_DEPTH + 0.3, 0.1), { 0, 0, 20 })
	use:Item(1, FROM_SIDE, { 0, 0, 0 })
end

-- Up the arm, and then its rod turns until nothing gets through.
function KIND.Tighten(use)
	local box = use.box
	local rod = boundsOf(use.held, { "Windlass" })
	use:OnArm({ "Windlass" })
	local lying = { 0, 90, 0 } -- Across the arm.
	local depth = ARM_DEPTH + box.half.Y
	use:Item(0, FROM_SIDE, lying)
	use:Item(0.14, v(0, depth + 0.1, -0.3), lying)
	local set = use:Item(0.3, v(0, depth, 0.12), lying)
	use:Item(0.36, v(0, depth - 0.02, 0.14), lying, nil, HARD)
	use:Item(0.9, v(0, depth - 0.02, 0.14), lying)
	use:Item(1, v(0, depth - 0.02, 0.14), lying)
	use:Right(0, use:On("Item", box.center + v(0, 0, box.half.Z + FINGERS)))
	use:Right(0.36, use:On("Item", box.center + v(0, 0, box.half.Z + FINGERS)))
	if rod then
		set = use.groups.Item.track[4][2]
		local center = rod.center
		local tip = center + v(0, 0.03, rod.half.Z + 0.02)
		use:Group("Windlass", { "Windlass" })
		for _, key in ipairs(use.groups.Item.track) do
			if key[1] <= 0.36 then
				use:Move("Windlass", key[1], key[2], key[3])
			end
		end
		use:Right(0.44, use:On("Windlass", tip))
		-- Half a turn, and again: harder each time.
		for turn = 0, 6 do
			use:Move("Windlass", 0.46 + turn * 0.055, set * MoveBuilder.Around(center, 0, turn * 90, 0), EVEN)
		end
		use:Move("Windlass", 0.86, set * MoveBuilder.Around(center, 0, 565, 0), HARD)
		use:Right(0.9, use:On("Windlass", tip))
	end
	use:Right(1, FROM_SIDE)
end

-- Along the bone, and tied with some tugs.
function KIND.Strap(use)
	local box = use.box
	use:OnArm()
	local depth = ARM_DEPTH + box.half.Y * 0.55
	use:Right(0, use:On("Item", box.center + v(box.half.X + FINGERS, 0, 0)))
	use:Item(0, FROM_SIDE, { 0, 0, 0 })
	use:Item(0.14, v(0.05, depth + 0.3, -0.05), { 10, 0, 0 })
	use:Item(0.24, v(0, depth, 0), { 0, 0, 0 }, nil, HARD)
	use:Item(0.94, v(0, depth, 0), { 0, 0, 0 })
	use:Item(1, v(0, depth, 0), { 0, 0, 0 })
	for tie = 0, 2 do
		local time, along = 0.34 + tie * 0.19, 0.14 - 0.14 * tie
		use:Right(time, v(0.05, -ARM_DEPTH, along))
		use:Right(time + 0.06, v(0.24, 0.05, along))
		use:Right(time + 0.1, v(0.06, depth + box.half.Y + 0.06, along))
		use:Right(time + 0.14, v(0.36, depth + 0.24, along), HARD)
	end
	use:Right(1, FROM_SIDE)
end

-- The case is open on the arm that holds it, and the other hand sews.
function KIND.Stitch(use)
	local box = use.box
	local tray = { 34, 0, -4 }
	use:At(0, "Rest", { 10, 0, 0 })
	use:Left(0, v(box.low.X * 0.6, box.low.Y - FINGERS, box.center.Z))
	use:Right(0, v(box.high.X, box.center.Y, box.center.Z))
	use:At(0.1, "Work", tray, nil, nil, v(-0.2, 0, -0.3))
	local shown = use.shown
	local wound = box.center + shown:VectorToObjectSpace(v(0.3, 0.12, 0.3))
	use:Head(0, 0)
	use:Head(0.12, -16)
	for stage = 0, 2 do
		-- Something from the case...
		local from = 0.12 + stage * 0.27
		use:Right(from + 0.03, box.center + v(0.3 - 0.08 * stage, 0.14, 0.08 * stage))
		use:Right(from + 0.06, box.center + v(0.3 - 0.08 * stage, 0.07, 0.08 * stage), HARD)
		-- ...and three stitches with it.
		for stitch = 0, 2 do
			local time = from + 0.12 + stitch * 0.05
			use:Right(time, wound + v(0.05 * stitch, -0.02, 0))
			use:Right(time + 0.025, wound + v(0.05 * stitch + 0.1, 0.12, 0.05), QUICK)
		end
		use:At(from + 0.27, "Work", { tray[1], stage * 4 - 4, tray[3] }, nil, nil, v(-0.2, 0, -0.3))
	end
	use:Right(0.97, v(box.high.X, box.center.Y, box.center.Z))
	use:At(1, "Rest", { 10, 0, 0 })
	use:Head(0.9, -16)
	use:Head(1, 0)
end

-- Out to the left palm, from there to the mouth, and the head back.
function KIND.Pills(use)
	local how, box = use.how, use.box
	local palm = v(-0.2, -0.24, 0.02)
	use:At(0, "Rest", { 0, 10, 0 })
	use:Right(0, use.rightSide)
	use:At(0.1, "Work", { 10, 14, 0 })
	if how.cap then
		use:TakeOff({ how.cap }, 0.05, 0.32)
	else
		use:LeftAway(0)
	end
	-- The left hand is always at the same place while the bottle tips over it: under its mouth.
	local mouth = v(box.center.X, box.high.Y, box.center.Z)
	use:At(0.42, "Work", { 0, 10, 100 }, mouth, nil, v(0.05, 0.1, 0))
	local under = use.shown:PointToObjectSpace(SPOTS.Work.view + palm + v(0.1, 0, 0))
	use:Left(0.42, under)
	for shake = 0, 1 do
		use:At(0.47 + shake * 0.08, "Work", { 0, 10, 122 }, mouth, HARD, v(0.05, 0.06, 0))
		use:At(0.51 + shake * 0.08, "Work", { 0, 10, 104 }, mouth, nil, v(0.05, 0.1, 0))
	end
	use:Left(0.6, under)
	use:At(0.68, "Rest", { 0, 10, 0 })
	use:Head(0.64, 0)
	use:Left(0.74, use.shown:PointToObjectSpace(SPOTS.Mouth.view + v(-0.06, 0.04, -0.06)))
	use:Head(0.76, -4)
	use:Left(0.8, use.shown:PointToObjectSpace(SPOTS.Mouth.view + v(-0.06, 0.09, -0.02)))
	use:Head(0.84, 22, HARD)
	use:Head(0.92, 22)
	use:Left(0.9, use.shown:PointToObjectSpace(SPOTS.Mouth.view + v(-0.06, 0.04, -0.06)))
	use:LeftAway(1)
	use:Head(1, 0)
	use:At(1, "Rest", { 0, 10, 0 })
end

------------------------------------------------------------------------------- Handing them out

local holds, moves = {}, {} -- [base][itemId], [itemId][seconds]

function SupplyUses.Has(itemId)
	return KINDS[itemId] ~= nil
end

function SupplyUses.Hold(held, base)
	local itemId = held:GetAttribute("ItemId")
	local how = KINDS[itemId]
	if not how then
		return base
	end
	holds[base] = holds[base] or {}
	if not holds[base][itemId] then
		local hold = table.clone(base)
		hold.under = UNDER
		hold.twoHands = how[1] ~= "Bite" or how.twoHands or how.unwrap or false
		hold.supply = itemId
		holds[base][itemId] = hold
	end
	return holds[base][itemId]
end

function SupplyUses.Of(held, seconds)
	local itemId = held:GetAttribute("ItemId")
	local how = KINDS[itemId]
	if not how then
		return nil
	end
	local made = moves[itemId]
	if not made or math.abs(made.seconds - seconds) > 0.05 then
		local use = newUse(held, how, seconds)
		KIND[how[1]](use)
		made = { seconds = seconds, move = use:Done() }
		moves[itemId] = made
	end
	return made.move
end

SupplyUses.KINDS = KINDS

return SupplyUses
