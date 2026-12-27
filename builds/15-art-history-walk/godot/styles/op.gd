# 5. Op art (after 1960). Only black and white stripes that follow the form. Lines divide in two when they come near, so the width on the picture stays in a small range.
extends "res://style.gd"
func _init(): file = "op"; name = "Op Art"; caption = "The path is straight. It is your eyes that are drunk."; key = Vector3(.6, .62, .4); sun = Vector3(.345, .37, -1); ssaa = 1.5; fxaa = false; capfont = [["Arial", "Impact"], 900, false, 27, "f7f5f0", "0b0909", 24]
func build(g):
	terrain(g); sea(g); shore(g); mountain(g, func(x, z): var a = x - 325; var b = z + 640; var r = Vector2(a * .82, b * 1.5).length(); var t = atan2(b, a); return -8 + 262 * exp(-pow(r / 205, 1.6)) * (1 + .13 * sin(t * 6 + r * .015) * ss(20, 200, r)) + 48 * absf(fposmod(t * 2.9 + r * .011, 2.0) - 1.0) * ss(12, 90, r) * ss(330, 160, r) + 74 * exp(-pow((a + 235) / 80, 2) - pow(b / 150, 2)) + 60 * exp(-pow((a - 210) / 90, 2) - pow((b + 20) / 150, 2))); house(g, { no_pots = 1 }); town(g, { no_trees = 1 }); var R = rng(6)
	for i in 74:
		var z = 0 - R.randf() * 44; var x = -5.0 - R.randf() * R.randf() * 10 - (1.6 if z > -9 else 0.0); var s = .35 + R.randf() * R.randf() * 1.25 + (-x - 4) * .05
		if Vector2(x - HOUSE.x, z - HOUSE.z).length() > 15.4: blob(g, Vector3(x, ground(x, z) + s * .7, z), Vector3.ONE * s, LEAF, { n = 0, seg = 30, pole = Vector3(-x * .06 + (R.randf() - .5) * .7, .15 + R.randf() * .4, 1) })
	var o = Vector3(OLIVE[0], ground(OLIVE[0], OLIVE[1]), OLIVE[1])
	for i in 14: var a = R.randf() * TAU; var d = R.randf() * 2.1; blob(g, o + Vector3(cos(a) * d, 3 + R.randf() * 1.9, sin(a) * d), Vector3.ONE * (.7 + R.randf() * .7), LEAF, { n = 0, seg = 32, pole = Vector3(.3 + (R.randf() - .5) * .8, .1 + R.randf() * .3, 1) })
	g.cyl(o - Vector3(0, .3, 0), o + Vector3(0, 4, 0), .4, .3, TRUNK, 16)
	for c in CYPS: var h = c[2]; g.lathe([[h * .02, 0], [h * .105, h * .12], [h * .115, h * .28], [h * .085, h * .6], [h * .04, h * .86], [0, h * 1.05]], Vector3(c[0], ground(c[0], c[1]), c[1]), CYP, 28)
	for p in [PINE1, [6.6, -13.5, 1.0]]:
		var y = ground(p[0], p[1]); var s = p[2]; g.tube(Geo.spline([Vector3(p[0], y - .2, p[1]), Vector3(p[0] + .1, y + 2, p[1]), Vector3(p[0] + .4, y + 4.3 * s, p[1])], 16), .17 * s, TRUNK, 16, false); g.lathe([[0, -.1], [1.7, .0], [2.6, .28], [2.75, .5], [2.4, .85], [1.4, 1.25], [0, 1.42]], Vector3(p[0] + .4, y + 4.2 * s, p[1]), PINE, 48, s)
	boats(g)
	for i in 9: var z = -2 - R.randf() * 34; var x = 5 + R.randf() * 5; g.lathe([[1.6, 0], [1.3, .16], [.9, .34], [.45, .52], [0, .58]], Vector3(x, ground(x, z) - .05, z), ROCK, 36, .3 + R.randf() * .5)
func gate(g): frame(g, .6, .6, .4)
