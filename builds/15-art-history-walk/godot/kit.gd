# The objects of the world. Each style uses these builders, or replaces some of them with its own.
extends "res://layout.gd"
const Geo = preload("res://geo.gd")
static var HB := Basis(Vector3.UP, HA)
static func rng(s: int) -> RandomNumberGenerator:
	var r = RandomNumberGenerator.new(); r.seed = s; return r
static func steps(a: float, b: float, f: Callable) -> Array:
	var r = [a]; var x = a
	while x < b: x += f.call(x); r.append(minf(x, b))
	return r
static func terrain(g):
	g.field(steps(-150, 34, func(x): return clampf(absf(x + .5) * .07, .34, 9)), steps(-118, 26, func(z): return clampf(maxf(maxf(0, -z - 50), z - 4) * .08, .42, 5)), ground, GROUND)
static func sea(g): g.field(steps(-240, 900, func(x): return clampf(absf(x - 20) * .12, 2, 60)), steps(-1000, 90, func(z): return clampf(absf(z + 30) * .10, 2, 60)), func(_x, _z): return SEAY, SEA)
static func shore_h(x: float, z: float) -> float: return -7 + 9.5 * ss(-150, -172, z + 10 * fb(x * .02, 1)) + 9 * ss(-168, -240, z) * (.4 + fb(x * .012, z * .012 + 5)) + 30 * ss(-235, -330, z) * fb(x * .011 + 3, z * .006)
static func shore(g): g.field(steps(-260, 420, func(_x): return 7.0), steps(-420, -140, func(z): return 5.0 if z > -190 else 14.0), shore_h, HILL)
static func rugged(x: float, z: float) -> float:
	var a = x - 325; var b = z + 640; var r = Vector2(a * .86, b * 1.6).length(); var n = fb(x * .012 + 4, z * .012, 5); var rid = 1 - absf(fb(x * .016, z * .016 + 9, 4) - .47) * 3.2
	return -8 + 262 * pow(clampf(1 - r / 420, 0, 1), 1.25) * (.62 + .5 * n + .22 * rid) + 50 * ss(520, 60, Vector2(a + 330, b * 1.2).length()) * fb(x * .01, z * .01 + 2)
static func fuji(x: float, z: float) -> float:
	var r = Vector2((x - 262) * .92, (z + 640) * 1.2).length(); return -8 + minf(300 * exp(-r / 168), 262 - 9 * exp(-pow((x - 268) / 7, 2)) + 5 * sin(x * .21)) + 7 * (fb(x * .02, z * .02) - .5)
static func mountain(g, f: Callable = rugged, st := 9.0): g.field(steps(-360, 860, func(_x): return st), steps(-900, -430, func(_z): return st), f, MOUNT)
# ball with a noisy surface. uv.y = angle from the pole in radians, the pole points to the walker
static func blob(g, c: Vector3, R: Vector3, id: int, o := {}, r := -1.0):
	var n = o.get("n", .18); var f = o.get("f", 1.6); var seg = o.get("seg", 14); var q = Quaternion(Vector3.UP, (o.get("pole", Vector3(0, .25, 1)) as Vector3).normalized()); var k = c.x * 3.1 + c.z * 1.7
	g.surf(ceili(seg * .7), seg, func(u, v):
		var a = u * PI; var b = 0.0 if v == 1 else -v * TAU; var p = q * Vector3(sin(a) * cos(b), cos(a), sin(a) * sin(b)); var d = 1.0 if n == 0 else 1 + n * 2 * (fb(p.x * f + k + 40, p.y * f + p.z * f * 1.3 + k * .3 + 40, 3) - .45); return c + p * R * d, id, func(u, v, _q): return Vector2(v * TAU, u * PI), r)
static func hyp(a: float, b: float) -> float: return Vector2(a, b).length()
# free place: not on the terrace, not on a trunk
static func vacant(x: float, z: float) -> bool: return hyp(x - HOUSE.x, z - HOUSE.z) > 15.4 and hyp(x - OLIVE[0], z - OLIVE[1]) > 1.6 and hyp(x - PINE1[0], z - PINE1[1]) > 1.4 and hyp(x - PINE2[0], z - PINE2[1]) > 1.6
static func bush(g, x: float, z: float, s: float, R, o := {}): # one bush = some lumps
	var y = ground(x, z); var m = o.get("lumps", 6)
	for k in m: var a = k * 2.4 + R.randf(); var d = 0.0 if k == 0 else s * (.45 + .35 * R.randf()); var q = s * (.72 if k == 0 else .36 + .26 * R.randf()); var h = .55 if k == 0 else .22 + .62 * R.randf(); blob(g, Vector3(x + cos(a) * d * 1.15, y + s * h, z + sin(a) * d * .8), Vector3(q * 1.1, q * .92, q), LEAF, o, clampf(h * .75 + R.randf() * .3, .01, .99))
static func bushes(g, o := {}):
	var R = rng(o.get("seed", 5))
	for i in o.get("count", 34):
		var z = 1 - R.randf() * 47; var x = -5.2 - o.get("far", 0.0) - R.randf() * R.randf() * 12 - (1.6 if z > -9 else 0.0); var s = .5 + R.randf() * .6 + (-x - 4) * .055
		if vacant(x, z): bush(g, x, z, s, R, o)
	for i in 12:
		var z = -3 - R.randf() * 50; var x = 5.5 + R.randf() * 5
		if vacant(x, z): bush(g, x, z, .35 + R.randf() * .4, R, o)
# umbrella pine: a bent trunk, branches, flat clouds of leaves. o.leaf(e, s, R, i) replaces the clouds
static func pine(g, p: Array, o := {}):
	var R = rng(o.get("seed", 3)); var y = ground(p[0], p[1]) - .2; var s: float = p[2]; var H = o.get("h", 5.2) * s; var ln = o.get("lean", .5) * s; var x: float = p[0]; var z: float = p[1]; var top = Vector3(x + ln, y + H * .70, z + .2); var w = o.get("w", 1.0)
	g.tube(Geo.spline([Vector3(x, y, z), Vector3(x + ln * .02, y + H * .22, z), Vector3(x + ln * .72, y + H * .47, z + .1), top], 16), func(t): return w * s * lerpf(.23, .13, t) * (1 + 3.2 * maxf(0, .12 - t)), TRUNK, 10, false)
	var n = o.get("clouds", 10)
	for i in n:
		var a = i * TAU / n + R.randf() * .5; var d = (.55 + R.randf() * .5) * 2.35 * s * (1.0 if i % 3 else .4); var e = Vector3(top.x + cos(a) * d, y + H * (.93 + R.randf() * .10) - d * .10, top.z + sin(a) * d * .85)
		g.tube(Geo.spline([top - Vector3(0, .5 * s * R.randf(), 0), Vector3(lerpf(top.x, e.x, .42), lerpf(top.y, e.y, .28), lerpf(top.z, e.z, .42)), e], 8), func(t): return w * s * lerpf(.085, .028, t), TRUNK, 6, false)
		if o.has("leaf"): o.leaf.call(e, s, R, i)
		else: # one cloud = a flat lens with some smaller lenses on it
			var q = s * (.95 + R.randf() * .30); blob(g, e + Vector3(0, .10 * s, 0), Vector3(q * 1.12, q * .40, q), PINE, o)
			for k in o.get("puffs", 5): var a2 = k * TAU / 5 + R.randf(); var q2 = q * (.42 + R.randf() * .2); blob(g, e + Vector3(cos(a2) * q * .62, .24 * s + R.randf() * .16 * s, sin(a2) * q * .55), Vector3(q2 * 1.2, q2 * .62, q2 * 1.1), PINE, o)
	if not o.has("leaf"): blob(g, Vector3(top.x, y + H * 1.06, top.z), Vector3(1.5, .55, 1.4) * s, PINE, o)
static func olive(g, p: Array = OLIVE, o := {}):
	var R = rng(8); var x: float = p[0]; var z: float = p[1]; var s: float = p[2]; var y = ground(x, z) - .2; var at = func(a, b, c := 0.0): return Vector3(x + a * s, y + b * s, z + c * s)
	g.tube(Geo.spline([at.call(0, 0), at.call(.25, .8), at.call(.02, 1.6), at.call(.12, 2.3)], 12), func(t): return s * lerpf(.50, .26, ss(0, .6, t)) * (1 + .14 * sin(t * 19)), TRUNK, 11, false)
	for q in [[-1.4, 3.3, .2], [1.3, 3.4, -.2], [.1, 3.8, .3], [-.7, 3.5, -.6]]: g.tube(Geo.spline([at.call(.1, 1.8), at.call(q[0] * .45, 2.6, q[2] * .5), at.call(q[0], q[1], q[2])], 8), func(t): return s * lerpf(.22, .08, t), TRUNK, 7, false)
	for i in o.get("clumps", 34): var a = R.randf() * TAU; var d = sqrt(R.randf()) * 2.5; var q = (.46 + R.randf() * .44) * s; blob(g, at.call(cos(a) * d, 3.1 + R.randf() * 2.1 - d * .22, sin(a) * d * .8), Vector3(q * 1.12, q * .85, q), LEAF, o)
static func cypress(g, x: float, z: float, h: float, o := {}):
	var y = ground(x, z) - .1; var r = h * .115; var n = o.get("n", .3)
	g.surf(20, 14, func(u, v): var w = 0.0 if v == 1 else v; var a = w * TAU; var p = pow(sin(PI * pow(u, .62)), .75) * r * (1 + n * 1.4 * (fb(u * 14 + x, w * 6 + z, 3) - .5)) * (0.0 if u > .98 else 1.0); return Vector3(x + cos(a) * p, y + .2 + u * h, z + sin(a) * p), CYP, func(u, v, _q): return Vector2(v * TAU, u * h))
	g.cyl(Vector3(x, y - .2, z), Vector3(x, y + .7, z), r * .25, r * .2, TRUNK, 6)
static func cypresses(g, o := {}):
	for c in CYPS: cypress(g, c[0], c[1], c[2], o)
# frame of the house: x to the right along the front, y up, z out of the front
static func _twall(g, n: int, a0: float, a1: float):
	var R0 = 13.0
	var pos = func(u, v):
		var a = lerpf(a0, a1, u); var r = R0 + (1 - v) * .6 + .15 * sin(a * 9)
		return Vector3(HOUSE.x + sin(a) * r, lerpf(minf(ground(HOUSE.x + sin(a) * 15.6, HOUSE.z + cos(a) * 15.0), 3.4) - .4, HOUSE.y + .12, v), HOUSE.z + cos(a) * r * .95)
	g.surf(n, 5, pos, TERR, func(u, v, _q): return Vector2((lerpf(a0, a1, u) + 1.9) / 3.5 * 45, v * 3))
static func hp(x: float, y: float, z: float) -> Vector3: return HOUSE + HB * Vector3(x, y, z) * HS
static func hbox(g, c: Vector3, s: Vector3, id: int, r := -1.0): g.box(hp(c.x, c.y, c.z), s * HS, id, HB, r)
static func hip(g, F: Callable, w: float, d: float, y: float, h: float, id: int, over := .35, ridge := .45, sc := 1.0): # F = local -> world
	var a = w / 2 + over; var b = d / 2 + over; var k = maxf(0, a - b) + ridge * .3; var e = [F.call(-a, y, b), F.call(a, y, b), F.call(a, y, -b), F.call(-a, y, -b)]; var r0 = F.call(-k, y + h, 0); var r1 = F.call(k, y + h, 0); var t = hyp(b, h)
	var q = func(A, B, C, D, l, l0, l1): g.quad(A, B, C, D, id, [Vector2(0, 0), Vector2(l, 0) * sc, Vector2(l1, t) * sc, Vector2(l0, t) * sc])
	q.call(e[0], e[1], r1, r0, 2 * a, a - k, a + k); q.call(e[2], e[3], r0, r1, 2 * a, a - k, a + k); q.call(e[1], e[2], r1 + Vector3(0, .001, .001), r1, 2 * b, b, b); q.call(e[3], e[0], r0 + Vector3(0, .001, .001), r0, 2 * b, b, b); g.quad(e[3] - Vector3(0, .02, 0), e[2], e[1], e[0], id)
const UV1 = [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]
static func window_at(g, x: float, y: float, z: float, w := .85, h := 1.15):
	g.quad(hp(x - w / 2, y, z + .03), hp(x + w / 2, y, z + .03), hp(x + w / 2, y + h, z + .03), hp(x - w / 2, y + h, z + .03), WIN, UV1); hbox(g, Vector3(x, y - .05, z + .07), Vector3(w + .2, .09, .16), TERR)
	for s in [-1, 1]: hbox(g, Vector3(x + s * (w / 2 + w * .27), y + h / 2, z + .07), Vector3(w * .5, h + .08, .06), SHUT)
	hbox(g, Vector3(x, y + h / 2, z + .05), Vector3(.05, h, .04), SHUT)
static func house(g, o := {}): # main block 6.6 x 5 x 5.4, a wing on the left
	var W = 6.6; var D = 5.4; var H = 5.0; hbox(g, Vector3(0, H / 2 - .4, 0), Vector3(W, H + .8, D), WALL); hip(g, hp, W, D, H, 1.5, ROOF, .35, .45, HS); hbox(g, Vector3(-5.0, 1.2, .3), Vector3(4.2, 3.2, 4.4), WALL); hip(g, func(x, y, z): return hp(x - 5.0, y, z + .3), 4.2, 4.4, 2.8, 1.1, ROOF, .35, .45, HS)
	hbox(g, Vector3(1.7, 6.3, -.6), Vector3(.6, 1.7, .6), WALL); hbox(g, Vector3(1.7, 7.2, -.6), Vector3(.8, .16, .8), ROOF)
	var z = D / 2
	for x in [-2.1, .1, 2.2]: window_at(g, x, 3.1, z)
	window_at(g, 2.2, .75, z); window_at(g, -2.1, .75, z); window_at(g, -5.4, .8, 2.5); window_at(g, -4.0, .8, 2.5, .6)
	var w = .62; var h = 1.55; var nn = HB.z; var pts = [Vector2(-w, 0), Vector2(w, 0)]; var o0 = g.n()
	for i in 13: var a = i * PI / 12; pts.append(Vector2(cos(a) * w, h + sin(a) * w))
	for p in pts: g.P.append(hp(.1 + p.x, p.y, z + .04)); g.N.append(nn); g.U.append(p); g.M.append(Vector2(DOOR, .5))
	for i in range(1, pts.size() - 1): g.I.append_array([o0, o0 + i, o0 + i + 1])
	var e = W / 2
	for zz in [-1.2, 1.2]:
		g.quad(hp(e + .03, 3.1, zz + .42), hp(e + .03, 3.1, zz - .42), hp(e + .03, 4.25, zz - .42), hp(e + .03, 4.25, zz + .42), WIN, UV1)
		for s in [-1, 1]: hbox(g, Vector3(e + .06, 3.68, zz + s * .64), Vector3(.06, 1.2, .42), SHUT)
	if not o.has("no_terr"): # terrace wall with a curved front
		_twall(g, 41, -1.9, .65); _twall(g, 10, .98, 1.6) # the gap is for the path
	if not o.has("no_pots"):
		var R = rng(4)
		for q in [[-1.2, 3.3], [1.4, 3.3], [3.1, 3.2], [-3.2, 3.6]]:
			var p = hp(q[0], 0, q[1]); g.lathe([[.20, 0], [.28, .42], [.32, .45], [.26, .45]], p, ROOF, 10)
			for i in 5: blob(g, p + Vector3((R.randf() - .5) * .4, .66 + R.randf() * .35, (R.randf() - .5) * .4), Vector3.ONE * .24, FLOWER, { n = .4, f = 3, seg = 8 }, .05 + R.randf() * .1)
		for i in 34: var u = R.randf(); var p = hp(-2.95 - .15 * sin(u * 9) + (R.randf() - .5) * .6, .4 + u * 3.8, z + .12); blob(g, p, Vector3.ONE * (.18 + R.randf() * .2), FLOWER if R.randf() < .7 else LEAF, { n = .4, f = 3, seg = 8 }, .05 + R.randf() * .1)
static func town(g, o := {}):
	var R = rng(21)
	var B = func(x, z, w, d, h, a, roof):
		var y = shore_h(x, z) - 1; var Q = Basis(Vector3.UP, a); g.box(Vector3(x, y + h / 2, z), Vector3(w, h, d), TWALL, Q)
		if roof: hip(g, func(u, v, t): return Vector3(x, y, z) + Q * Vector3(u, v, t), w, d, h, roof, TROOF, .4, .8)
		return y
	for row in 7:
		for i in 34:
			var x = 14 + i * 5.6 + R.randf() * 3 + row * 1.5; var z = -163 - row * 8 - R.randf() * 5 + (x - 70) * .05
			if R.randf() < .10: continue
			B.call(x, z, 5 + R.randf() * 3.5, 5 + R.randf() * 2, 4.5 + R.randf() * 5.5, (R.randf() - .5) * .7, 1.3 + R.randf() * .9)
	for i in 9: B.call(-34 + i * 6 + R.randf() * 3, -176 - R.randf() * 20, 5.0, 5.0, 5 + R.randf() * 2, R.randf() - .5, 1.6)
	var y0 = B.call(40.0, -172.0, 5.0, 5.0, 22.0, .2, 0.0); hip(g, func(a, b, c): return Vector3(40 + a, y0 + b, -172 + c), 5.0, 5.0, 22, 7.5, TROOF, .5, 0)
	y0 = B.call(54.0, -180.0, 11.0, 13.0, 11.0, .1, 2.0); g.lathe([[4.4, 0], [4.4, 3], [4.1, 4.6], [2.9, 6.6], [1.2, 7.8], [.5, 8], [.4, 9.6], [0, 10]], Vector3(54, y0 + 11, -180), TROOF, 16)
	B.call(104.0, -205.0, 9.0, 9.0, 19.0, .3, 0.0)
	for i in 4: g.box(Vector3(104 + (3.4 if i & 1 else -3.4), shore_h(104, -205) + 19, -205 + (3.4 if i & 2 else -3.4)), Vector3(2, 2, 2), TWALL)
	if not o.has("no_trees"):
		for i in 40:
			var x = -40 + R.randf() * 220; var z = -178 - R.randf() * 60; var y = shore_h(x, z)
			if i % 2: g.lathe([[.1, 0], [1.3, 2.5], [1.2, 5], [.1, 10]], Vector3(x, y, z), CYP, 7)
			else: blob(g, Vector3(x, y + 3, z), Vector3(4, 3, 3.5), HILL, { seg = 8 })
static func boat(g, x: float, z: float, s: float, a: float, sail = null):
	var Q = Basis(Vector3.UP, a); var F = func(u, v, t): return Vector3(x, SEAY, z) + Q * Vector3(u, v, t) * s
	g.surf(12, 6, func(u, v): var k = u * 2 - 1; var w = pow(maxf(1 - k * k, 0), .55); var b = v * 2 - 1; return F.call(k * 3.6, .85 + .5 * k * k * b * b - (1 - b * b) * .95, b * w), HULL); g.surf(10, 6, func(u, v): var k = u * 2 - 1; var w = pow(maxf(1 - k * k, 0), .55) * .92; var b = v * 2 - 1; return F.call(k * 3.5, .7, -b * w), HULL)
	g.cyl(F.call(.2, .6, 0), F.call(.2, 7.2, 0), .07 * s, .05 * s, HULL, 6)
	if sail: sail.call(F); return
	for q in [[Vector2(.1, 1.3), Vector2(-3.2, 1.5), Vector2(.15, 6.9), .5], [Vector2(.45, 1.5), Vector2(3.4, 1.2), Vector2(.3, 6.2), .4]]: g.surf(8, 8, func(u, v): var p = q[0].lerp(q[1], v).lerp(q[2], u); return F.call(p.x, p.y, q[3] * sin(PI * v) * (1 - u)), SAIL)
static func boats(g, sail = null): boat(g, 30, -76, 1.15, .3, sail); boat(g, 60, -108, 1.35, -.5, sail); boat(g, 22, -128, 1.2, .9, sail)
static func rocks(g, o := {}):
	var R = rng(12); var q = { n = .35, f = 1.4, seg = 10 }; q.merge(o, true)
	for i in 30:
		var z = 2 - R.randf() * 58; var x = 4.4 + R.randf() * 8; var s = .16 + R.randf() * R.randf() * .85
		if vacant(x, z): blob(g, Vector3(x, ground(x, z) + s * .25, z), Vector3(s * 1.25, s * .8, s), ROCK, q)
# places for tufts and flowers beside the path: f(x, y, z, R, side)
static func beds(n: int, f: Callable, sd := 31, wide := 5.0):
	var R = rng(sd)
	for i in n: var z = 3 - R.randf() * 45; var s = -1 if R.randf() < .5 else 1; var x = px(z) + s * (HW + .25 + R.randf() * R.randf() * wide); f.call(x, ground(x, z), z, R, s)
static func tuft(g, x: float, y: float, z: float, R, o := {}): # bent blades of grass
	var n = o.get("n", 12); var h = o.get("h", .7); var w = o.get("w", .022); var sp = o.get("sp", .5); var r0 = R.randf()
	for i in n:
		var a = R.randf() * TAU; var b = (.25 + R.randf() * .75) * sp * h; var H = h * (.6 + R.randf() * .5); var ca = cos(a); var sa = sin(a); var c = Vector3(x + ca * .004 * n, y, z + sa * .004 * n)
		g.surf(5, 1, func(u, v): var k = u * u; var q = w * (1 - u * .92) * (v - .5) * 2; return c + Vector3(ca * b * k * 1.2 - sa * q * .4 + q, H * (u - .32 * k * k), sa * b * k + ca * q * .3), o.get("id", GRASS), func(u, v, _q): return Vector2(v, u), r0 * .5 + R.randf() * .5)
static func flower(g, x: float, y: float, z: float, h: float, s: float, r: float): g.cyl(Vector3(x, y, z), Vector3(x + .03, y + h, z), .012, .008, GRASS, 4); blob(g, Vector3(x + .03, y + h, z), Vector3(s, s * .7, s), FLOWER, { n = .5, f = 3, seg = 7 }, r)
# a person with a hat, seen from behind
static func person(g, x: float, z: float, r := .3, parasol := true):
	var p = Vector3(x, ground(x, z), z); g.lathe([[.42, 0], [.33, .40], [.20, .80], [.115, .98], [.18, 1.24], [.165, 1.40], [.05, 1.5]], p, PERSON, 12, 1.0, Basis.IDENTITY, r); blob(g, p + Vector3(0, 1.62, 0), Vector3(.1, .125, .11), PERSON, { n = 0, seg = 10 }, .95); g.lathe([[.24, 0], [.23, .02], [.11, .03], [.1, .13], [0, .14]], p + Vector3(0, 1.68, 0), PERSON, 12, 1.0, Basis.IDENTITY, r)
	g.cyl(p + Vector3(.17, 1.3, 0), p + Vector3(.34, 1.12, -.12), .045, .035, PERSON, 6, r)
	if parasol: g.cyl(p + Vector3(.34, 1.05, -.12), p + Vector3(.3, 2.25, -.1), .012, .012, DARK, 5); g.lathe([[.62, 0], [.45, .16], [.2, .26], [0, .3]], p + Vector3(.3, 1.98, -.1), PERSON, 12, 1.0, Basis.IDENTITY, r)
# a plain gate: two posts and a beam. Local z = 0 is the plane of the gate
static func frame(g, post := .32, beam := .42, d := .34, id := GATE):
	for s in [-1, 1]: g.box(Vector3(s * (GW + post / 2), GH / 2 - .1, 0), Vector3(post, GH + .2, d), id)
	g.box(Vector3(0, GH + beam / 2, 0), Vector3(GW * 2 + post * 2, beam, d), id)
static func circle(r: float, n := 24) -> Array: return range(n).map(func(i): return Vector2.from_angle(i * TAU / n) * r)
