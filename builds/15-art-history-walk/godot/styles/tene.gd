# 3. Tenebrism (after 1600). Black paint first. One cold beam of light, some lanterns, thick warm strokes only where the light falls.
extends "res://style.gd"
const LAMPS = [[2.45, 1.75, -11.0], [-3.75, 1.75, -21.0], [2.0, 1.75, -31.0]] # the same numbers are in tene.txt
func _init():
	file = "tene"; name = "Tenebrism"; caption = "One lantern. The rest of the budget was black paint."; key = Vector3(-.62, .56, .55); sun = Vector3(.37, .38, -1); fxaa = false; capfont = [["Palatino Linotype", "Georgia"], 400, true, 33, "e8c78e", "0c0806", 8]
	dabs = { px = [8.0, 12.0, 10.0], cover = 2.3, sky = 90000, tol = 1.5, dens = { LEAF: 1.3, PINE: .42, DOG: 2.4, WALL: 2.4, WIN: 4, SHUT: 4, DOOR: 3, PERSON: 5.0, EXTRB: 6.0, HULL: 2.0, GATE: 2.5 }, size = { DOG: .55, COLLAR: .45, DARK: .33, WIN: .28, SHUT: .28, DOOR: .32, PERSON: .33, TROOF: .7, TWALL: .8, HULL: .7, EXTRA: .5, EXTRB: .30, GATE: .45, ROOF: .8, WALL: .6 } }
func build(g):
	terrain(g); sea(g); shore(g); mountain(g); house(g); town(g); bushes(g, { n = .3, f = 2.4 }); pine(g, PINE1, { clouds = 9, n = .3, f = 2.4 }); pine(g, PINE2, { seed = 9, lean = -.8, h = 6.6, w = 1.6, clouds = 8, n = .3 }); olive(g); cypresses(g); boats(g); rocks(g); person(g, 2.7, -31.6, .3, false); person(g, 3.3, -31.2, .8, false); person(g, -5.6, -22.0, .5, false); person(g, -4.75, -22.5, .3, false)
	for q in LAMPS:
		var x = q[0]; var y = q[1]; var z = q[2]; var b = ground(x, z); var c = Vector3(x, y, z); g.tube(Geo.spline([Vector3(x + .35, b - .2, z), Vector3(x + .33, b + 1.5, z), Vector3(x + .2, y + .5, z), Vector3(x, y + .42, z)], 14), .055, EXTRB, 7); g.lathe([[.0, -.2], [.12, -.17], [.12, -.14], [.09, -.14]], c, EXTRB, 8); g.lathe([[.13, .16], [.05, .27], [0, .34]], c, EXTRB, 8); g.lathe([[0, -.13], [.075, -.10], [.085, .02], [.06, .12], [0, .17]], c, EXTRA, 10)
func gate(g): # a heavy gilt frame
	var pr = [[0, .0], [.10, .16], [.22, .20], [.34, .10], [.44, .22], [.56, .12]]; var c = [Vector2(-GW, -.1), Vector2(-GW, GH), Vector2(GW, GH), Vector2(GW, -.1)]; var o = [Vector2(-1, 0), Vector2(-1, 1), Vector2(1, 1), Vector2(1, 0)]
	for e in 3: g.surf(24, 5, func(u, v): var q = pr[roundi(v * 5)]; var p = (c[e] + o[e] * q[0]).lerp(c[e + 1] + o[e + 1] * q[0], u); return Vector3(p.x, p.y, q[1] + (.02 * sin(u * 75) if v > .3 and v < .9 else 0.0)), GATE)
	for s in [-1, 1]: g.box(Vector3(s * (GW + .28), GH / 2, -.06), Vector3(.56, GH + .2, .1), GATE)
	g.box(Vector3(0, GH + .28, -.06), Vector3(GW * 2 + 1.1, .56, .1), GATE)
func extra_dabs(add: Callable, w: Callable, R):
	for i in 34000: var z = 4 - R.randf() * 48; var sd = -1 if R.randf() < .55 else 1; var x = px(z) + sd * (HW + .1 + R.randf() * R.randf() * 9); add.call(x, ground(x, z) + .04 + R.randf() * .34, z, GRASS, R.randf(), 0.0, .5, w.call(maxf(3.6, absf(x) * 1.2 + 1)) / sqrt(R.randf() + 1e-4))
