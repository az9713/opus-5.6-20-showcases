# 4. Art deco (after 1925). Poster shapes, hard shade with an airbrush gradient, gold and navy, fans, sun rays, an ocean liner.
extends "res://style.gd"
const PETAL = [[.02, 0], [.05, .10], [.10, .55], [.165, .92], [.17, 1.05], [.13, 1.17], [.06, 1.235], [0, 1.25], [-.06, 1.235], [-.13, 1.17], [-.17, 1.05], [-.165, .92], [-.10, .55], [-.05, .10], [-.02, 0]]
const DROP = [[0, .80], [.05, .88], [.075, .98], [.05, 1.07], [0, 1.13], [-.05, 1.07], [-.075, .98], [-.05, .88]]
func _init(): file = "deco"; name = "Art Deco"; caption = "Everything is a fan. Nobody feels any wind."; key = Vector3(.62, .60, .42); sun = Vector3(.345, .37, -1); ssaa = 1.5; capfont = [["Century Gothic", "Bahnschrift"], 700, false, 28, "fdf0c4", "12163a", 11]
# EXTRA colours by r: .1 gold, .3 navy, .5 cream, .7 teal, .9 orange
static func fan(g, x: float, y: float, z: float, s: float, turn: float, n := 9):
	var B = Basis(Vector3.UP, turn); var c = Vector3(x, y + .42 * s, z)
	for i in n:
		var q = B * Basis(Vector3.BACK, -(float(i) / (n - 1) - .5) * 2.75); var off = (i % 2) * .035; var o = i % 2 == 1
		for l in [[PETAL, 0.0, 0.0, 1.0, .05, .3 if o else .1], [PETAL, .035, .16 * s, .80, .02, .1 if o else .32], [PETAL, .05, .24 * s, .69, .02, .3 if o else .12], [DROP, .07, -.02 * s, 1.12, .02, .5], [DROP, .085, .10 * s, .98, .02, .7]]: g.card(l[0], c + q * Vector3(0, l[2], off + l[1]), EXTRA, q, s * l[3], l[4], l[5])
	for q in [[.27, .13, .3], [.21, .16, .1], [.14, .19, .3], [.07, .22, .5]]: g.card(circle(q[0] * s, 26), c + B * Vector3(0, 0, q[1]), EXTRA, B, 1.0, .05, q[2])
	g.box(Vector3(x, y + .08 * s, z), Vector3(.62, .24, .4) * s, EXTRA, B, .3); g.box(Vector3(x, y - .1 * s, z), Vector3(.8, .2, .55) * s, EXTRA, B, .3)
static func liner(g): # l = back from the bow, b = to the right, h = up
	var O = Vector3(15.0, SEAY, -56); var a = -1.05; var L0 = 92.0; var P = func(l, b, h): return O + Vector3(-sin(a) * l + cos(a) * b, h, -cos(a) * l + sin(a) * b)
	var w = func(l): return 7.2 * pow(clampf(l / 26, 0, 1), .62)
	var H = func(l): return 12.4 + 2.6 * exp(-l / 14)
	for sd in [-1, 1]:
		g.surf(48, 14, func(u, v): var vv = 1 - v if sd > 0 else v; var l0 = u * u * L0; return P.call(l0 + (1 - vv) * 3.4 * exp(-l0 / 9), sd * w.call(l0) * lerpf(.82, 1, vv), vv * H.call(l0) - .4), EXTRB, func(u, v, _q): return Vector2(u * u * L0, (1 - v if sd > 0 else v) * H.call(u * u * L0) - .4), .1)
	g.surf(30, 1, func(u, v): var l = u * u * L0; return P.call(l, (v * 2 - 1) * w.call(l), H.call(l) - 1.0), EXTRB, null, .5)
	var B = Basis(Vector3.UP, -a)
	for i in 4: g.box(P.call(52 + i * 2.2, 0, 14.0 + i * 2.7), Vector3(12.4 - i * 1.5, 2.7, 46 - i * 6), EXTRB, B, .6); g.lathe([[6.1 - i * .8, 0], [6.1 - i * .8, 2.4], [6.5 - i * .8, 2.5], [6.5 - i * .8, 2.8], [0, 2.8]], P.call(29.4 + i * 2.8, 0, 13 + i * 2.7), EXTRB, 24, 1.0, Basis.IDENTITY, .6)
	for l in [44, 57, 70]: g.surf(8, 18, func(u, v): var t = v * TAU; return P.call(l + u * 3.2 + cos(t) * -2.9, sin(t) * 2.2, 22 + u * 12), EXTRB, func(u, v, _q): return Vector2(v, u), .8)
	var bow = P.call(.6, 0, 14.6); var top = P.call(15.5, 0, 35); g.cyl(P.call(15, 0, 12), P.call(15.6, 0, 36), .42, .2, EXTRB, 9, .12); g.box(P.call(15.4, 0, 28), Vector3(1.7, 1.3, 1.7), EXTRB, B, .12)
	for q in [[bow, top], [top, P.call(42, 0, 31)], [P.call(12, -6, 13), top], [P.call(18, -6.6, 13), top], [P.call(22, 6, 13), top]]: g.cyl(q[0], q[1], .06, .06, EXTRB, 4, .12)
	for i in range(1, 24): g.card([[-.45, 0], [.45, 0], [.35, -1.25], [-.35, -1.25]], bow.lerp(top, i / 24.0), EXTRA, Basis.IDENTITY, 1.0, .03, [.7, .5, .3, .9, .1][i % 5])
	for i in 15: var l = 3 + i * 1.7; g.lathe([[.22, 0], [.17, .75], [.27, 1.32], [.24, 1.42], [.07, 1.5], [.13, 1.62], [.13, 1.74], [.24, 1.78], [.24, 1.81], [.13, 1.83], [.12, 1.98], [0, 2.0]], P.call(l, -w.call(l) + .35, H.call(l) - 1), EXTRA, 7, 1.0, Basis.IDENTITY, .3 if i % 3 else .9)
func build(g):
	terrain(g); sea(g); shore(g); mountain(g); house(g); town(g); var o = { n = .26, f = 2.6, seg = 18, lumps = 5 }; bushes(g, o); pine(g, [-6.8, -35, .95], { seed = 4, lean = -.5, h = 4.4, clouds = 7, n = .16, f = 2.2, seg = 16 }); pine(g, PINE2, { seed = 9, lean = -.8, h = 6.6, w = 1.5, clouds = 8, n = .16, f = 2.2, seg = 16 }); olive(g, OLIVE, o); cypresses(g, { n = .10 }); rocks(g, { n = .3, seg = 9 })
	for q in [[-3.3, -10.0, 1.12, .62], [3.0, -13.0, .95, -.70], [-3.0, -21, 1.0, .10], [-4.4, -20.2, .8, .75], [2.2, -23.5, 1.0, -.55], [-3.2, -32, 1.05, .15], [2.9, -33, 1.05, -.15]]: var X = q[0] + px(q[1]) * .6; fan(g, X, ground(X, q[1]), q[1], q[2], q[3])
	liner(g); beds(60, func(x, y, z, R, _s): tuft(g, x, y, z, R, { n = 6, h = .28, w = .012, sp = .5 }), 31, 6)
func gate(g):
	for s in [-1, 1]:
		for i in 4: g.box(Vector3(s * (GW + .12 + i * .2), (GH + .5 - i * .55) / 2 - .1, -.02 * i), Vector3(.2, GH + .7 - i * .55, .5 - i * .07), EXTRA, Basis.IDENTITY, .3 if i % 2 else .1)
	for q in [[.22, 2 * GW + .5, .44, .46, .3], [.47, 2 * GW + .7, .08, .52, .1], [.06, 2 * GW, .05, .50, .1]]: g.box(Vector3(0, GH + q[0], 0), Vector3(q[1], q[2], q[3]), EXTRA, Basis.IDENTITY, q[4])
	for i in 13: var a = (i - 6) / 6.0; var l = .95 - .55 * absf(a); g.card([[-.08, 0], [.08, 0], [.13, l], [0, l + .12], [-.13, l]], Vector3(a * 1.9, GH + .5, 0), EXTRA, Basis(Vector3.BACK, -a * .75), 1.0, .1, .3 if i % 2 else .1)
