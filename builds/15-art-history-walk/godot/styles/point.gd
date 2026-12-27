# 1. Pointillism (after 1886). Every mark is a dab of one pure colour, fixed to a point of a surface. Shade is made with violet and blue dabs, light with yellow and orange.
extends "res://style.gd"
func _init():
	file = "point"; name = "Pointillism"; caption = "Nobody had a brush larger than a pea."; key = Vector3(.70, .52, .30); sun = Vector3(.37, .37, -1); fxaa = false; capfont = [["Georgia"], 600, true, 32, "fff8e4", "3f3288", 10]
	dabs = { px = [7.5, 8.5, 9.0], cover = 1.5, sky = 210000, tol = 1.6, dens = { LEAF: 1.5, PINE: .42, CYP: 1.5, DOG: 1.9, MOUNT: 1.2, HILL: 1.2, WALL: 1.5, WIN: 2.4, SHUT: 2.4, DOOR: 2, PERSON: 4.5, DARK: 4, GRASS: 1.6, FLOWER: 1.6, TRUNK: 1.5 }, size = { DOG: .60, COLLAR: .5, DARK: .22, WIN: .42, SHUT: .42, DOOR: .45, PERSON: .30, TROOF: .8, TWALL: .85, HULL: .75, WALL: .85, ROOF: .85 } }
func build(g):
	terrain(g); sea(g); shore(g); mountain(g); house(g); town(g); bushes(g, { n = .3, f = 2.4 }); pine(g, PINE1, { clouds = 8, n = .3, f = 2.2, w = 1.25 }); pine(g, PINE2, { seed = 9, lean = -.7, h = 7.0, w = 1.7, clouds = 8, n = .3, f = 2.2 }); olive(g); cypresses(g); boats(g); rocks(g); person(g, 3.4, -36.2, .3); person(g, -3.2, -37.6, .8); person(g, 4.2, -35.2, .55, false)
func gate(g): frame(g, .42, .5, .4)
func extra_dabs(add: Callable, w: Callable, R): # grass and flowers stand above the ground
	var near = func(): return 1 / sqrt(R.randf() + 1e-4)
	for c in 460: # groups of one colour: red on the left, yellow and white on the right
		var z = 3 - R.randf() * 46; var sd = -1 if R.randf() < .62 else 1; var x = px(z) + sd * (HW + .45 + R.randf() * R.randf() * 6); var col = (0 if R.randf() < .62 else (1 if R.randf() < .5 else int(R.randf() * 6))) / 6.0 + .08 if sd < 0 else (2 if fb(z * .21, 4) > .47 else (3 if R.randf() < .5 else int(R.randf() * 6))) / 6.0 + .08
		if fb(x * .23 + 3, z * .16) < (.36 if z < -9 else .22): continue
		var rr = .35 + R.randf() * .7; var wd = w.call(maxf(3.6, absf(x) * .8 + 1.2))
		for i in 30 + int(R.randf() * 70): var a = R.randf() * TAU; var q = sqrt(R.randf()) * rr; var X = x + cos(a) * q; var Z = z + sin(a) * q; add.call(X, ground(X, Z) + .10 + R.randf() * .45, Z, FLOWER, col + R.randf() * .08, .1, .4, wd * near.call() * 1.6)
	for i in 100000: var z = 4 - R.randf() * 48; var sd = -1 if R.randf() < .55 else 1; var x = px(z) + sd * (HW + .1 + R.randf() * R.randf() * 9); add.call(x, ground(x, z) + .05 + R.randf() * .35, z, GRASS, R.randf(), 0.0, .5, w.call(maxf(3.6, absf(x) * .9 + 1)) * near.call() * 1.25)
