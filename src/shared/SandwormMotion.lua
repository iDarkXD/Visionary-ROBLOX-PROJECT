--[[
	SandwormMotion: how the Sandworm, the boss of the pyramid, and its three minions move. No animations to upload:
	each frame gives the curve of the body, and every ring rides on it. The same module works on both sides:

		SandwormMotion.Play(model, "Slam")            client: plays it, blending from what it was doing,
		                                              then goes back to Idle (Emerge, Slam...) or stays (Dive, Death)
		SandwormMotion.Stop(model)
		SandwormMotion.Apply(model, "Slam", 1.36)     puts it in the pose of that second
		SandwormMotion.Pose("Slam", 1.36)             { [joint] = CFrame from the root }: for hits on the server,
		                                              which does not see the Transform of the client

	The minions (SandwormHatchling, SandwormSpitter, SandwormArmored) go the same way, with moves of their own:
		SandwormMotion.Play(model, "Crawl", rate)     rate = speed of the root / SandwormMotion.CrawlSpeed(body)
		SandwormMotion.Pose("Bite", 0.5, "SandwormSpitter")

	The root is where it comes out of the sand, with its front to -Z: turn it towards whoever it is after.
	Generated with the .blend (scripts/anim.py and manim.py): the numbers are the same in both.
]]

local RunService = game and game:GetService("RunService")

local Motion = {}

local PITCH = 6.2 -- Studs between the rings of the boss.
local rad, sin, cos, exp, abs, min, max = math.rad, math.sin, math.cos, math.exp, math.abs, math.min, math.max

-- Seconds, whether it repeats, what comes after, and when it hits (from, to; `at`: studs ahead of the root).
Motion.MOVES = {
	Emerge = { seconds = 2.8, after = "Idle", hits = { from = 0.05, to = 0.5, at = 0 } },
	Idle = { seconds = 5, loops = true },
	Roar = { seconds = 3, after = "Idle" },
	Slam = { seconds = 2.8, after = "Idle", hits = { from = 1.24, to = 1.4, at = 72 } },
	SandSpit = { seconds = 3.1, after = "Idle", hits = { from = 1.18, to = 2.4, at = 30, sweep = 30 } },
	Breach = { seconds = 4.4, hits = { from = 1.65, to = 1.95, at = 54 } },
	Dive = { seconds = 1.8 },
	Hurt = { seconds = 1.5, after = "Idle" },
	Death = { seconds = 4.6 },
}

-- Those of the minions. `at` is in lengths of their own: times `size` of their body, in studs.
Motion.MINION_MOVES = {
	Emerge = { seconds = 1.1, after = "Idle", hits = { from = 0.1, to = 0.35, at = 0 } },
	Idle = { seconds = 2.8, loops = true },
	Crawl = { seconds = 0.9, loops = true, stride = 62 },
	Bite = { seconds = 1.1, after = "Idle", hits = { from = 0.46, to = 0.6, at = 66 } },
	Spit = { seconds = 1.5, after = "Idle", hits = { from = 0.7, to = 0.75, at = 40 } }, -- When it lets go of the shot.
	Leap = { seconds = 1.7, hits = { from = 0.25, to = 0.9, at = 70 } },
	Dive = { seconds = 0.8 },
	Hurt = { seconds = 0.6, after = "Idle" },
	Death = { seconds = 1.8 },
}

-- ---------------------------------------------------------------------------------------- the body

-- size: studs for each unit (the boss is drawn in studs; its minions, at its scale). neck: from the head to the first
-- ring. hinge: from the head to its jaws. turn: where the first jaw is. tail: how long. ring(i): how big each ring is.
Motion.Bodies = {
	Sandworm = {
		size = 1,
		rings = 30,
		neck = 7,
		hinge = Vector3.new(0, 8.9 * 0.985, -7.6),
		jaws = 6,
		turn = 0,
		tail = 22,
		head = 22,
		ring = function(i)
			return i == 1 and 0.94 or i == 2 and 0.97 or i <= 14 and 1 or 1 - 0.62 * ((i - 14) / 16) ^ 1.15
		end,
	},
	SandwormHatchling = {
		minion = true,
		size = 0.09,
		rings = 11,
		neck = 5.4,
		hinge = Vector3.new(0, 8.6, -6.6),
		jaws = 3,
		turn = 0,
		tail = 24,
		head = 18,
		ring = function(i)
			return 1 - 0.6 * ((i - 1) / 11) ^ 1.2
		end,
	},
	SandwormSpitter = {
		minion = true,
		size = 0.14,
		rings = 13,
		neck = 6.2,
		hinge = Vector3.new(0, 7, -7.8),
		jaws = 3,
		turn = math.pi,
		tail = 27,
		head = 18,
		ring = function(i)
			return i <= 5 and ({ 0.98, 1.12, 1.18, 1.1, 1 })[i] or 1 - 0.62 * ((i - 5) / 8) ^ 1.1
		end,
	},
	SandwormArmored = {
		minion = true,
		size = 0.22,
		rings = 13,
		neck = 6.4,
		hinge = Vector3.new(0, 9.1, -7.4),
		jaws = 6,
		turn = 0,
		tail = 24,
		head = 18,
		ring = function(i)
			return i <= 5 and 1 or 1 - 0.5 * ((i - 5) / 8) ^ 1.1
		end,
	},
}

for _, body in pairs(Motion.Bodies) do
	body.scales, body.joints, body.jawRest = {}, { { "Head", 0 } }, {}
	local distance = body.neck
	for i = 1, body.rings do
		body.scales[i] = body.ring(i)
		table.insert(body.joints, { ("Ring%02d"):format(i), distance })
		distance += PITCH * body.scales[i]
	end
	body.tailAt, body.tailScale = distance, body.scales[body.rings] * 0.97
	table.insert(body.joints, { "Tail", distance })
	body.length = distance + body.tail * body.tailScale + body.head
	for j = 1, body.jaws do
		body.jawRest[j] = CFrame.Angles(0, 0, -(body.turn + (j - 1) * 2 * math.pi / body.jaws)) * CFrame.new(body.hinge)
	end
end
local LENGTH = Motion.Bodies.Sandworm.length

-- ---------------------------------------------------------------------------------------- curves

local function ease(a, b, t)
	t = min(max((t - a) / (b - a), 0), 1)
	return t * t * (3 - 2 * t)
end

-- Smooth curve through some points that never goes past them (Fritsch-Carlson).
local function slopes(xs, ys)
	local n = #xs
	local h, m, d = {}, {}, {}
	for i = 1, n - 1 do
		h[i] = xs[i + 1] - xs[i]
		m[i] = (ys[i + 1] - ys[i]) / h[i]
	end
	if n == 2 then
		return { m[1], m[1] }
	end
	for i = 2, n - 1 do
		if m[i - 1] * m[i] <= 0 then
			d[i] = 0
		else
			local a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
			d[i] = (a + b) / (a / m[i - 1] + b / m[i])
		end
	end
	local function last(h0, h1, m0, m1)
		local s = ((2 * h0 + h1) * m0 - h0 * m1) / (h0 + h1)
		if s * m0 <= 0 then
			return 0
		elseif m0 * m1 <= 0 and abs(s) > 3 * abs(m0) then
			return 3 * m0
		end
		return s
	end
	d[1] = last(h[1], h[2], m[1], m[2])
	d[n] = last(h[n - 1], h[n - 2], m[n - 1], m[n - 2])
	return d
end

local function hermite(xs, ys, d, i, x)
	local h = xs[i + 1] - xs[i]
	local t = (x - xs[i]) / h
	local u = 1 - t
	return ys[i] * (1 + 2 * t) * u * u + ys[i + 1] * t * t * (3 - 2 * t) + h * (d[i] * t * u * u - d[i + 1] * t * t * u)
end

-- track({ time, value }, ...) -> function(t)
local function track(...)
	local xs, ys = {}, {}
	for i, p in ipairs({ ... }) do
		xs[i], ys[i] = p[1], p[2]
	end
	local d = slopes(xs, ys)
	return function(t)
		t = min(max(t, xs[1]), xs[#xs])
		local i = 1
		while i < #xs - 1 and t > xs[i + 1] do
			i += 1
		end
		return hermite(xs, ys, d, i, t)
	end
end

-- ---------------------------------------------------------------------------------------- postures

local KNOTS = { 0, 0.35, 0.7, 1 }
local BELOW, ABOVE, HALF = -240, 40, 11
local kernel, whole = {}, 0
for i = -HALF, HALF do
	local w = exp(-(i / HALF * 2) ^ 2)
	kernel[i] = w
	whole += w
end

local function smooth(values, n)
	local result = table.create(n)
	for i = 1, n do
		local s = 0
		for k = -HALF, HALF do
			s += values[min(max(i + k, 1), n)] * kernel[k]
		end
		result[i] = s / whole
	end
	return result
end

-- out: studs of body out of the sand. lean, sway: degrees forwards and sideways, at the KNOTS of what shows.
-- Returns function(distance behind the head) -> Vector3
local function posture(out, lean, sway)
	local high = max(out, 30)
	local n = math.ceil(high + ABOVE - BELOW)
	local dLean, dSway = slopes(KNOTS, lean), slopes(KNOTS, sway)
	local ph, ps, k = table.create(n), table.create(n), 1
	for i = 1, n do
		local l = BELOW + i - 1
		local x = min(max(l / high, 0), 1)
		while k < 3 and x > KNOTS[k + 1] do
			k += 1
		end
		ph[i] = l < 0 and lean[1] + (86 - lean[1]) * min(max((-l - 14) / 60, 0), 1) or hermite(KNOTS, lean, dLean, k, x)
		ps[i] = hermite(KNOTS, sway, dSway, k, x)
	end
	ph, ps = smooth(ph, n), smooth(ps, n)
	local points, p = table.create(n), Vector3.new(0, 0, 0)
	for i = 1, n do
		local a, b = rad(ph[i]), rad(ps[i])
		p += Vector3.new(sin(b), cos(a) * cos(b), -sin(a) * cos(b)).Unit
		points[i] = p
	end
	local ground = points[1 - BELOW]
	return function(q)
		local f = min(max(out - q - BELOW + 1, 1), n)
		local i = min(math.floor(f), n - 1)
		return points[i]:Lerp(points[i + 1], f - i) - ground
	end
end

local COBRA = { 4, -14, 28, 100 }
local function mix(...) -- mix({ a, b, c, d }, k, { ... }, k, ...)
	local r, list = { 0, 0, 0, 0 }, { ... }
	for n = 1, #list, 2 do
		for i = 1, 4 do
			r[i] += list[n][i] * list[n + 1]
		end
	end
	return r
end

local function jaws(degrees, t, wobble)
	local r = {}
	for j = 1, 6 do
		r[j] = rad(degrees + (degrees > 6 and wobble * sin(5 * t + (j - 1) * 1.05) or 0))
	end
	return r
end

local moves = {}

function moves.Idle(t)
	local w = 2 * math.pi * t / 5
	local r = {}
	for j = 1, 6 do
		r[j] = rad(15 + 7 * sin(w + 1 + 0.5 * (j - 1)))
	end
	return posture(
		80 + 1.6 * sin(w),
		{ 4 + 1.5 * sin(w), -14 + 3 * sin(w + 0.6), 28 + 4 * sin(w + 1.3), 100 + 5 * sin(w + 2) },
		{ 0, 5 * sin(w), 9 * sin(w + 0.7), 5 * sin(w + 1.6) }
	),
		r
end

do
	local out = track({ 0, -24 }, { 0.25, -12 }, { 0.85, 66 }, { 1.25, 88 }, { 1.7, 82 }, { 2.8, 80 })
	local bend = track({ 0, 0 }, { 0.8, 0.02 }, { 1.9, 1 }, { 2.8, 1 })
	local back = track({ 0, 0 }, { 1.3, 0 }, { 1.75, 1 }, { 2.3, 1 }, { 2.8, 0 })
	local open = track({ 0, 0 }, { 1.15, 2 }, { 1.6, 84 }, { 2.3, 76 }, { 2.8, 15 })
	function moves.Emerge(t)
		local w = 12 * sin(t * 9) * exp(-1.5 * t) * ease(0.2, 0.8, t)
		return posture(out(t), mix(COBRA, bend(t), { 0, -14, -26, -44 }, back(t) * 0.8), { 0, w * 0.5, w, w * 0.4 }),
			jaws(open(t), t * 4, 3)
	end
end

do
	local rise = track({ 0, 0 }, { 0.55, -0.5 }, { 0.95, 1 }, { 2.1, 1 }, { 3, 0 })
	local open = track({ 0, 15 }, { 0.55, 4 }, { 0.95, 95 }, { 2.1, 88 }, { 3, 15 })
	function moves.Roar(t)
		local k, sh = rise(t), sin(t * 26) * 2.2 * ease(0.8, 1, t) * (1 - ease(1.9, 2.3, t))
		return posture(
			80 + 5 * k,
			mix(COBRA, 1, { -2, -8, -18, -22 }, k, { 0, 0, 0.5, 1 }, sh),
			{ 0, sh * 0.3, sh * 0.6, sh }
		),
			jaws(open(t), t * 5, 4)
	end
end

do
	local back = track({ 0, 0 }, { 0.95, 1 }, { 1.05, 1 }, { 1.3, 0 })
	local fall = track({ 0, 0 }, { 1, 0 }, { 1.3, 1 }, { 1.75, 1 }, { 2.8, 0 })
	local open = track({ 0, 15 }, { 0.9, 58 }, { 1.22, 80 }, { 1.36, 6 }, { 1.8, 4 }, { 2.8, 15 })
	function moves.Slam(t)
		local b, f = back(t), fall(t)
		return posture(
			80 + 10 * f - 4 * b,
			mix(COBRA, 1 - f, { 14, 52, 112, 150 }, f, { -6, -20, -22, -8 }, b * (1 - f)),
			{ 0, 0, 0, 0 }
		),
			jaws(open(t), t * 3, 2)
	end
end

do
	local breath = track({ 0, 0 }, { 0.8, 1 }, { 1, 1 }, { 1.15, 0 })
	local blow = track({ 0, 0 }, { 1, 0 }, { 1.18, 1 }, { 2.4, 1 }, { 3.1, 0 })
	local turn = track({ 0, 0 }, { 0.8, -28 }, { 1.2, -30 }, { 2.35, 30 }, { 3.1, 0 })
	local open = track({ 0, 15 }, { 0.8, 30 }, { 1, 34 }, { 1.18, 72 }, { 2.35, 66 }, { 3.1, 15 })
	function moves.SandSpit(t)
		local a, f = breath(t), blow(t)
		local sh = sin(t * 30) * 1.2 * f
		return posture(
			80 - 5 * a + 2 * f,
			mix(COBRA, 1, { -3, -16, -26, 8 }, a, { 4, 10, 18, 14 }, f, { 0, 0, 0.5, 1 }, sh),
			mix({ 0, 0.35, 0.9, 1.25 }, turn(t))
		),
			jaws(open(t), t * 6, 3 * f + 1)
	end
end

do
	local out = track({ 0, 80 }, { 0.4, 84 }, { 1.45, -10 }, { 1.8, -26 })
	local bend = track({ 0, 1 }, { 0.45, 0.55 }, { 1, 0.05 }, { 1.3, 0 })
	local open = track({ 0, 15 }, { 0.5, 2 }, { 1.8, 0 })
	function moves.Dive(t)
		local b = bend(t)
		return posture(out(t), mix(COBRA, b), { 0, 8 * sin(t * 8) * ease(0.2, 0.5, t) * b, 0, 0 }), jaws(open(t), 0, 2)
	end
end

function moves.Hurt(t)
	local k, w = exp(-3.2 * t) * ease(0, 0.1, t) * (1 - ease(1.1, 1.5, t)), sin(t * 15)
	return posture(80 - 6 * k, mix(COBRA, 1, { -2, -20, -34, -30 }, k * abs(cos(t * 5))), mix({ 0, 10, 26, 34 }, w * k)),
		jaws(15 + 60 * k, t * 6, 5 * k)
end

do
	local writhe = track({ 0, 0 }, { 0.5, 1 }, { 1.5, 0.8 }, { 2.2, 0 })
	local fall = track({ 0, 0 }, { 1.5, 0 }, { 2.55, 1 }, { 2.75, 0.965 }, { 2.95, 1 }, { 4.6, 1 })
	local open = {}
	for j = 1, 6 do
		open[j] = track(
			{ 0, 15 },
			{ 0.5, 84 },
			{ 1.6, 66 },
			{ 2.5, 26 },
			{ 2.75, 44 },
			{ 4.6, 34 + 7 * sin((j - 1) * 2.1) }
		)
	end
	function moves.Death(t)
		local r, f = writhe(t), fall(t)
		local w = sin(t * 11) * r * 13
		local o = {}
		for j = 1, 6 do
			o[j] = rad(open[j](t))
		end
		return posture(
			80 + 4 * f,
			mix(COBRA, 1 - f, { 42, 104, 92, 90 }, f, { -4, -16, -34, -46 }, r),
			mix({ 0, 0.5, 1, 0.7 }, w, { 0, 10, 30, 52 }, f)
		),
			o
	end
end

-- A way made of straight bits. Returns function(distance along it) -> ahead, up; and the distance where it gets to `from`.
local function path(points, from)
	local along, start = { 0 }, 0
	for i = 2, #points do
		along[i] = along[i - 1]
			+ math.sqrt((points[i][1] - points[i - 1][1]) ^ 2 + (points[i][2] - points[i - 1][2]) ^ 2)
		if points[i - 1][1] <= from then
			start = along[i - 1]
				+ (from - points[i - 1][1]) / (points[i][1] - points[i - 1][1]) * (along[i] - along[i - 1])
		end
	end
	return function(s)
		local lo, hi = 1, #along
		s = min(max(s, 0), along[hi])
		while hi - lo > 1 do
			local m = (lo + hi) // 2
			if along[m] <= s then
				lo = m
			else
				hi = m
			end
		end
		local k, a, b = (s - along[lo]) / (along[hi] - along[lo]), points[lo], points[hi]
		return a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k
	end,
		start
end

-- The leap: its whole length goes along an arc over the sand, from 58 studs behind the root to 58 ahead.
do
	local points = { { -330, -42 }, { -250, -42 }, { -170, -42 }, { -115, -39 }, { -82, -29 } }
	for i = 0, 80 do
		local a = -1 + 2 * i / 80
		table.insert(points, { 58 * a, 47 * (1 - a * a) - 9 })
	end
	for _, p in ipairs({ { 82, -29 }, { 115, -39 }, { 170, -42 }, { 250, -42 }, { 330, -42 }, { 420, -42 } }) do
		table.insert(points, p)
	end
	local at, start = path(points, -74)
	local open = track({ 0, 4 }, { 0.25, 30 }, { 0.8, 70 }, { 1.3, 40 }, { 1.6, 3 }, { 4.4, 0 })
	function moves.Breach(t)
		local head = start + (LENGTH + 150) * t / 4.4
		return function(q)
			local y, z = at(head - q)
			return Vector3.new(4 * sin((head - q) * 0.035 + 1) * (abs(y) < 80 and 1 or 0.6), z, -y)
		end,
			jaws(open(t), t * 4, 3)
	end
end

-- ---------------------------------------------------------------------------------------- the minions

local small = {}
do
	local REST, UP, LIFT = { 8, -14, 14, 78 }, 46, 6
	local function mouth(body, degrees, t, wobble)
		local r = {}
		for j = 1, body.jaws do
			r[j] = rad(degrees + (degrees > 6 and wobble * sin(5 * t + (j - 1) * 2.1) or 0))
		end
		return r
	end

	function small.Idle(t, body)
		local w = 2 * math.pi * t / 2.8
		return posture(
			UP + 1.5 * sin(w),
			mix(REST, 1, { 2 * sin(w), 4 * sin(w + 0.7), 5 * sin(w + 1.4), 7 * sin(w + 2.1) }, 1),
			{ 0, 7 * sin(w), 12 * sin(w + 0.8), 8 * sin(w + 1.7) }
		),
			mouth(body, 14 + 8 * sin(w + 1), 0, 0)
	end

	-- On its belly, half in the sand. The root is its head.
	function small.Crawl(t, body)
		local a, b = 2 * math.pi * t / 0.9, 2 * math.pi
		return function(q)
			local far = max(q, 0)
			return Vector3.new(
				8.5 * min(1, 0.4 + far / 50) * sin(a - b * q / 62),
				3.5 + 2.6 * sin(a - b * q / 48 + 1) - 0.02 * far,
				q * 0.92
			)
		end,
			mouth(body, 10 + 8 * sin(a), 0, 0)
	end

	local out = track({ 0, -22 }, { 0.12, -8 }, { 0.42, 54 }, { 0.62, 50 }, { 1.1, 46 })
	local bend = track({ 0, 0 }, { 0.35, 0.05 }, { 0.8, 1 }, { 1.1, 1 })
	local open = track({ 0, 0 }, { 0.4, 6 }, { 0.6, 62 }, { 0.9, 40 }, { 1.1, 14 })
	function small.Emerge(t, body)
		return posture(out(t), mix(REST, bend(t)), { 0, 8 * sin(t * 16) * exp(-3 * t), 0, 0 }),
			mouth(body, open(t), t * 3, 4)
	end

	local biteBack = track({ 0, 0 }, { 0.34, 1 }, { 0.42, 1 }, { 0.52, 0 })
	local biteFall = track({ 0, 0 }, { 0.4, 0 }, { 0.54, 1 }, { 0.7, 1 }, { 1.1, 0 })
	local biteOpen = track({ 0, 14 }, { 0.34, 55 }, { 0.48, 72 }, { 0.56, 3 }, { 0.75, 3 }, { 1.1, 14 })
	function small.Bite(t, body)
		local b, f = biteBack(t), biteFall(t)
		return posture(
			UP + 14 * f - 5 * b,
			mix(REST, 1 - f, { 26, 74, 108, 100 }, f, { -8, -22, -14, -4 }, b),
			{ 0, 0, 0, 0 }
		),
			mouth(body, biteOpen(t), t * 3, 2)
	end

	local spitBack = track({ 0, 0 }, { 0.5, 1 }, { 0.62, 1 }, { 0.72, 0 })
	local spitBlow = track({ 0, 0 }, { 0.6, 0 }, { 0.74, 1 }, { 1, 0.85 }, { 1.5, 0 })
	local spitOpen = track({ 0, 14 }, { 0.5, 6 }, { 0.6, 8 }, { 0.72, 64 }, { 1, 50 }, { 1.5, 14 })
	function small.Spit(t, body)
		local b, f = spitBack(t), spitBlow(t)
		return posture(UP - 5 * b + 5 * f, mix(REST, 1, { -6, -20, -26, -8 }, b, { 10, 24, 28, 14 }, f), { 0, 0, 0, 0 }),
			mouth(body, spitOpen(t), t * 3, 2)
	end

	-- All of it through the air, from 70 behind the root to 70 ahead.
	local points = { { -260, -26 }, { -160, -26 }, { -112, -24 }, { -86, -17 } }
	for i = 0, 40 do
		local x = -1 + 2 * i / 40
		table.insert(points, { 70 * x, 44 * (1 - x * x) - 6 })
	end
	for _, p in ipairs({ { 86, -17 }, { 112, -24 }, { 160, -26 }, { 260, -26 }, { 360, -26 } }) do
		table.insert(points, p)
	end
	local at, start = path(points, -84)
	local leapOpen = track({ 0, 4 }, { 0.12, 30 }, { 0.55, 66 }, { 0.8, 30 }, { 0.95, 2 }, { 1.7, 0 })
	function small.Leap(t, body)
		local head = start + (body.length + 185) * t / 1.7
		return function(q)
			local y, z = at(head - q)
			return Vector3.new(0, z, -y)
		end,
			mouth(body, leapOpen(t), t * 3, 3)
	end

	local diveOut = track({ 0, 46 }, { 0.18, 50 }, { 0.62, -12 }, { 0.8, -24 })
	local diveBend = track({ 0, 1 }, { 0.2, 0.5 }, { 0.45, 0.05 }, { 0.6, 0 })
	local diveOpen = track({ 0, 14 }, { 0.2, 2 }, { 0.8, 0 })
	function small.Dive(t, body)
		return posture(diveOut(t), mix(REST, diveBend(t)), { 0, 0, 0, 0 }), mouth(body, diveOpen(t), 0, 0)
	end

	function small.Hurt(t, body)
		local k, w = exp(-5 * t) * ease(0, 0.06, t) * (1 - ease(0.4, 0.6, t)), sin(t * 28)
		return posture(UP - 6 * k, mix(REST, 1, { -10, -34, -40, -20 }, k), mix({ 0, 12, 26, 30 }, w * k)),
			mouth(body, 14 + 60 * k, 0, 0)
	end

	local writhe = track({ 0, 0 }, { 0.2, 1 }, { 0.55, 0.7 }, { 0.85, 0 })
	local fall = track({ 0, 0 }, { 0.45, 0 }, { 0.95, 1 }, { 1.05, 0.95 }, { 1.15, 1 }, { 1.8, 1 })
	local deathOpen = track({ 0, 14 }, { 0.2, 70 }, { 0.6, 50 }, { 1, 20 }, { 1.15, 34 }, { 1.8, 26 })
	function small.Death(t, body)
		local r, f = writhe(t), fall(t)
		local w = sin(t * 24) * r * 14
		local curve = posture(
			UP + 6 * f,
			mix(REST, 1 - f, { 48, 100, 90, 90 }, f, { -8, -22, -36, -30 }, r),
			mix({ 0, 0.5, 1, 0.7 }, w, { 0, 24, 78, 132 }, f)
		)
		local lift = Vector3.new(0, LIFT * f, 0)
		return function(q)
			return curve(q) + lift
		end, mouth(body, deathOpen(t), 0, 0)
	end
end

-- ---------------------------------------------------------------------------------------- poses

-- body: a name of Motion.Bodies. Without it, the boss.
function Motion.Pose(name, t, bodyName)
	local body = Motion.Bodies[bodyName or "Sandworm"]
	local curve, open = (body.minion and small or moves)[name](t, body)
	local list, points = body.joints, {}
	local n = #list
	for i, joint in ipairs(list) do
		points[i] = curve(joint[2])
	end
	points[n + 1] = curve(body.tailAt + 8)
	-- Its back comes up from the tail to the head without twisting.
	local pose, up = {}, Vector3.new(0, 1, 0)
	for i = n, 1, -1 do
		local front = (points[i] - points[i + 1]).Unit
		up = (up - front * up:Dot(front)).Unit
		pose[list[i][1]] = CFrame.fromMatrix(points[i] * body.size, front:Cross(up), up, -front)
	end
	for j, rest in ipairs(body.jawRest) do
		pose["Jaw" .. j] = pose.Head
			* CFrame.new(rest.Position * body.size)
			* rest.Rotation
			* CFrame.Angles(open[j], 0, 0)
	end
	return pose
end

-- Which moves a body has: { [name] = { seconds, loops, after, hits } }
function Motion.MovesOf(bodyName)
	return Motion.Bodies[bodyName].minion and Motion.MINION_MOVES or Motion.MOVES
end

-- Studs per second at which Crawl does not slide.
function Motion.CrawlSpeed(bodyName)
	local crawl = Motion.MINION_MOVES.Crawl
	return crawl.stride * Motion.Bodies[bodyName].size / crawl.seconds
end

local function bodyOf(model)
	return model:GetAttribute("Body") or "Sandworm"
end

local function motorsOf(model)
	local motors = {}
	for _, d in ipairs(model.PrimaryPart:GetChildren()) do
		if d:IsA("Motor6D") then
			motors[d.Name] = d
		end
	end
	return motors
end

local function put(motors, pose, from, blend)
	for name, motor in pairs(motors) do
		local cframe = pose[name]
		if cframe then
			if from and from[name] then
				cframe = from[name]:Lerp(cframe, blend)
			end
			motor.Transform = motor.C0:Inverse() * cframe
		end
	end
end

function Motion.Apply(model, name, t)
	put(motorsOf(model), Motion.Pose(name, t, bodyOf(model)))
end

local BLEND = 0.25 -- Seconds.
local playing = {} -- [model] = { name, start, motors, from, connection }

function Motion.Stop(model)
	local p = playing[model]
	if p then
		p.connection:Disconnect()
		playing[model] = nil
	end
end

-- rate: how fast, 1 if it is not given. Playing the loop it is already in only changes its rate.
function Motion.Play(model, name, rate)
	local body = bodyOf(model)
	local list = Motion.MovesOf(body)
	assert(list[name], "SandwormMotion: no move called " .. tostring(name))
	rate = rate or 1
	local before = playing[model]
	if before and before.name == name and list[name].loops then
		before.start = os.clock() - (os.clock() - before.start) * before.rate / rate
		before.rate = rate
		return
	end
	local p = { name = name, start = os.clock(), rate = rate, motors = before and before.motors or motorsOf(model) }
	-- Coming out of the sand and leaping start where it is not seen: nothing to blend.
	if before and before.last and name ~= "Emerge" and name ~= "Breach" and name ~= "Leap" then
		p.from = before.last
	end
	Motion.Stop(model)
	playing[model] = p
	p.connection = RunService.PreSimulation:Connect(function()
		if not model.Parent then
			Motion.Stop(model)
			return
		end
		local move, t = list[p.name], (os.clock() - p.start) * p.rate
		if move.loops then
			t %= move.seconds
		elseif t >= move.seconds then
			if move.after then
				p.name, p.start, p.rate, p.from, t = move.after, os.clock(), 1, p.last, 0
			else
				t = move.seconds
			end
		end
		local pose = Motion.Pose(p.name, t, body)
		local blend = (os.clock() - p.start) / BLEND
		if p.from and blend < 1 then
			for joint, cframe in pairs(pose) do
				pose[joint] = p.from[joint]:Lerp(cframe, blend)
			end
		else
			p.from = nil
		end
		p.last = pose
		put(p.motors, pose)
	end)
end

return Motion
