# 2. Woodblock print (after 1830). Flat inks, key lines with a changing width, colour gradients wiped on the block, paper and wood grain. No cast shadows.
extends "res://style.gd"
func _init():
	file = "wood"; name = "Woodblock Print"; caption = "The mountain is in every view. It has a good agent."; key = Vector3(-.5, .7, .5); sun = Vector3(.235, .33, -1); ssaa = 1.5; fxaa = false; capfont = [["Segoe Print", "Georgia"], 700, false, 29, "1b2745", "f3e8d0", 11]
static func fan(g, c: Vector3, r: float, ya: float, a0: float, r0: float): # a round fan of needles, open to the bottom
	g.surf(1, 14, func(k, v): var a = (v - .5) * 3.7 + a0; var q = r * (.02 + k * (1 + .06 * (int(v * 14 + .5) % 2))); return c + Vector3(sin(a) * q * cos(ya), cos(a) * q * .82, sin(a) * q * sin(ya)), PINE, func(k, v, _q): return Vector2(k, (v - .5) * 3.5), r0)
static func clump(g, e: Vector3, s: float, R, n := 9): # a flat cloud of fans, the front ones are lower
	for i in n: var t = float(i) / n; fan(g, e + Vector3((R.randf() - .5) * 1.75 * s, (.34 - t * .42 + R.randf() * .12) * s, (t - .5) * .9 * s), (.27 + R.randf() * .13) * s, (R.randf() - .5) * .7, (R.randf() - .5) * .6, R.randf())
static func matsu(g, x: float, z: float, s: float, tr: Array, br: Array, sd: int): # a bent old pine. tr = points of the trunk, br = [start on the trunk 0-1, end point, clumps]
	var R = rng(sd); var y = ground(x, z) - .3; var P = Geo.spline(tr.map(func(p): return Vector3(x + p[0] * s, y + p[1] * s, z + p[2] * s)), 30); g.tube(P, func(t): return s * lerpf(.40, .13, pow(t, .8)) * (1 + 1.2 * maxf(0, .1 - t) * 6) * (1 + .06 * sin(t * 40)), TRUNK, 12, false)
	for b in br:
		var a: Vector3 = P[int(b[0] * 30)]; var e = Vector3(x + b[1][0] * s, y + b[1][1] * s, z + b[1][2] * s); var d = e - a; var Q = Geo.spline([a, a + d * .3 + Vector3(0, .30, 0) * s, a + d * .65 + Vector3(0, -.10, 0) * s, e], 14); g.tube(Q, func(t): return s * lerpf(.15, .035, t), TRUNK, 7, false)
		for i in b[2]: clump(g, Q[int((1 - float(i) / b[2] * .68) * 14)] + Vector3(0, .24 * s, .1), s * (1.05 - .1 * i), R, 9)
func build(g):
	terrain(g); sea(g); shore(g); mountain(g, fuji, 7.0); house(g); town(g); bushes(g, { n = .06, f = 2.0, seg = 13, lumps = 15, far = 1.4 }); cypresses(g, { n = .12 }); rocks(g, { n = .3, seg = 12 })
	matsu(g, -6.6, -16.5, 1.12, [[0, 0, 0], [-.35, 1.3, 0], [.15, 2.7, .1], [.9, 3.9, 0], [.75, 5.2, 0], [1.5, 6.6, 0], [2.0, 7.6, 0]], [[.55, [-3.0, 4.2, .3], 3], [.60, [4.3, 5.0, .2], 3], [.78, [-1.7, 6.3, .2], 2], [.80, [3.9, 6.6, -.2], 2], [.99, [2.6, 7.9, 0], 2], [.92, [.4, 7.9, .1], 2]], 14)
	matsu(g, 6.6, -28.5, .72, [[0, 0, 0], [.3, 1.2, 0], [-.2, 2.6, 0], [.5, 4.0, 0], [.2, 5.0, 0]], [[.5, [-2.4, 3.6, .2], 2], [.62, [2.6, 3.9, .1], 2], [.9, [-1.4, 5.2, 0], 2], [.99, [1.2, 5.6, 0], 2]], 21)
	boats(g, func(P): g.surf(6, 8, func(u, v): return P.call((v - .5) * 3.6, 1.6 + u * 4.8, .35 * sin(PI * v)), SAIL, func(u, v, _q): return Vector2(v * 5, u * 5)))
	beds(300, func(x, y, z, R, _s): tuft(g, x, y, z, R, { n = 9 + int(R.randf() * 10), h = .5 + R.randf() * .9, w = .02 + .010 * R.randf(), sp = .9 }), 31, 6)
	beds(64, func(x, y, z, R, _s):
		if z > -5: return
		tuft(g, x, y, z, R, { n = 12, h = .6, w = .026, sp = .3 })
		for i in 6:
			var c = Vector3(x + (R.randf() - .5) * .6, y + .5 + R.randf() * .3, z + (R.randf() - .5) * .5); var r = .3 + .4 * R.randf()
			for k in 5: var t = k * TAU / 5 + r * 9; blob(g, c + Vector3(cos(t) * .035, .025 * sin(k * 2.4), sin(t) * .03), Vector3(.038, .03, .026), FLOWER, { n = .3, seg = 6 }, r), 77, 3)
	for q in [[4.6, -5.2], [5.6, -8.6], [4.4, -13.5], [6.4, -18]]: # pampas grass
		var R = rng(int(q[0] * 9)); var y = ground(q[0], q[1]); tuft(g, q[0], y, q[1], R, { n = 26, h = 1.1, w = .02, sp = .9 })
		for i in 7: var a = R.randf() * TAU; var b = .2 + R.randf() * .45; var h = 1.1 + R.randf() * .5; var p = [Vector3(q[0], y, q[1]), Vector3(q[0] + cos(a) * b * .4, y + h * .7, q[1] + sin(a) * b * .4), Vector3(q[0] + cos(a) * b, y + h, q[1] + sin(a) * b), Vector3(q[0] + cos(a) * b * 1.7, y + h * 1.02, q[1] + sin(a) * b * 1.7)]; var P = Geo.spline(p, 12); g.tube(P.slice(0, 9), .008, GRASS, 4, false, .1); g.tube(P.slice(8), func(t): return .055 * sin(PI * minf(1, t * .9 + .1)), EXTRB, 7, false, .5)
func gate(g):
	for s in [-1, 1]: g.cyl(Vector3(s * (GW + .22), -.2, 0), Vector3(s * (GW + .12), GH + .3, 0), .2, .16, GATE, 14)
	g.box(Vector3(0, GH - .02 + .1, 0), Vector3(GW * 2 + .9, .2, .16), GATE); g.surf(16, 1, func(u, v): var x = (u - .5) * 2; return Vector3(x * (GW + .95), GH + .60 + .28 * x * x + (v - .5) * .34, .17), EXTRA, null, .2); g.surf(16, 1, func(u, v): var x = (u - .5) * 2; return Vector3(x * (GW + 1.05), GH + .82 + .32 * x * x + (v - .5) * .16, .2), EXTRA, null, .8); g.box(Vector3(0, GH + .35, .1), Vector3(.5, .42, .1), EXTRA, Basis.IDENTITY, .9)
