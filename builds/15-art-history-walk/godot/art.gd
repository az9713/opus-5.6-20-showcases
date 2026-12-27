# Draws the paper sheet of the Dada world and the six titles with the fonts of the PC, and saves them in baked/. Run: -- test art
extends Node
const HEADL = ["FISH ELECTED MAYOR", "THE CLOCK RESIGNS", "SOUP DECLARES WAR ON FORKS", "TUESDAY CANCELLED", "HAT FOUND INSIDE HAT", "STAIRS GO HOME", "MOON SUES LAMP", "UMBRELLA MARRIES PIANO", "NO NEWS. PAGE FULL.", "LADDER LEARNS FRENCH", "EGG REFUSES COMMENT", "WIND SOLD BY THE METRE"]
const WORDS = "the a of and to our every no this that wheel button horse minister trumpet onion ladder quietly loudly sideways Monday glove teapot engine moustache council bridge declared refused elected polished forgotten because although nevertheless bicycle sausage professor orchestra elbow window postage spoon chair without permission under above between"
class Pen extends Node2D:
	var f: Callable
	func _draw(): f.call(self)
var R := RandomNumberGenerator.new(); var fc := {}
func font(n: String, w := 400, it := false) -> Font:
	var k = [n, w, it]
	if not fc.has(k): fc[k] = preload("res://ui.gd").font(["Arial" if n == "Arial Black" else n, "Georgia"], w, it)
	return fc[k]
func pick(a): return a[R.randi() % a.size()]
func render(w: int, h: int, f: Callable) -> Image:
	var v = SubViewport.new(); v.size = Vector2i(w, h); v.transparent_bg = true; v.msaa_2d = Viewport.MSAA_4X; v.render_target_update_mode = SubViewport.UPDATE_ONCE; var p = Pen.new(); p.f = f; v.add_child(p); add_child(v)
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw; var im = v.get_texture().get_image(); v.queue_free(); im.convert(Image.FORMAT_RGBA8); return im
func wid(f: Font, t: String, z: int) -> float: return f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, z).x
func txt(c, f: Font, x: float, y: float, t: String, z: float, col): c.draw_string(f, Vector2(x, y), t, HORIZONTAL_ALIGNMENT_LEFT, -1, int(z), Color(col))
func run():
	R.seed = 1916; var tiles = [["e6dcc2", news], ["efe4c8", heads], ["d9cfb6", half], ["f0e6cc", sheet], ["b98f5c", glyphs], ["e2d6b8", engrave], ["cfd3b4", chart], ["e9dcbc", dials]]; var at = Image.create(4096, 2048, false, Image.FORMAT_RGBA8)
	for i in 8:
		var im = await render(1024, 1024, func(c): c.draw_rect(Rect2(0, 0, 1024, 1024), Color(tiles[i][0])); tiles[i][1].call(c); stains(c)); at.blit_rect(im, Rect2i(0, 0, 1024, 1024), Vector2i(i % 4 * 1024, (i >> 2) * 1024))
	at.convert(Image.FORMAT_RGB8); at.save_png("res://baked/atlas.png")
	for q in [["point", t_point], ["wood", t_wood], ["tene", t_tene], ["deco", t_deco], ["op", t_op], ["dada", t_dada]]: var im = await q[1].call(); im.save_png("res://baked/title_%s.png" % q[0])
	print("art saved")
func stains(c): for k in 900: c.draw_rect(Rect2(R.randf() * 1024, R.randf() * 1024, 2 + R.randf() * 30, 1 + R.randf() * 2), Color("3c2814" if R.randf() < .5 else "fffae6", R.randf() * .10))
func words(n: int) -> String:
	var s = ""; var w = WORDS.split(" ")
	while s.length() < n: s += pick(w) + (". " if R.randf() < .1 else " ")
	return s
func news(c):
	var ink = "2a241d"; var y = 14.0; var B = font("Times New Roman", 900); var T = font("Times New Roman")
	while y < 1000:
		var h = pick(HEADL); var z = 74 * minf(1.25, 980 / wid(B, h, 74)); txt(c, B, 20, y + z * .8, h, z, ink); y += z * .95; c.draw_rect(Rect2(20, y, 984, 3), Color(ink)); y += 8; var H = 180 + R.randf() * 130
		for i in 4:
			if R.randf() < .18:
				for a in range(0, 230, 9):
					for b in range(0, int(H) - 14, 9): c.draw_circle(Vector2(24 + i * 250 + a, y + b + 5), 1 + 3.6 * absf(sin(a * .02 + b * .013) * cos(b * .017)), Color(ink))
			else:
				var v = y + 17
				while v < y + H:
					var s = words(40)
					while wid(T, s, 17) > 232: s = s.left(-1)
					txt(c, T, 22 + i * 250, v, s, 17, ink); v += 19
		y += H + 12
func heads(c):
	var y = 0.0; var i = 0
	while y < 1024:
		var h = HEADL[i % 12]; var f = pick([font("Impact"), font("Arial Black", 900), font("Rockwell", 700), font("Times New Roman", 900)]); var z = minf(200, 100 * 990 / wid(f, h, 100)); var inv = R.randf() < .28; var red = R.randf() < .22; i += 1
		if inv or red: c.draw_rect(Rect2(0, y, 1024, z * 1.04), Color("1c1814" if inv else "b5291f"))
		txt(c, f, 16, y + z * .88, h, z, "efe4c8" if inv or red else "1c1814"); y += z * 1.06
func half(c):
	for j in 94:
		for i in 94: var x = i * 11 + (j & 1) * 5.5; var y = j * 11; c.draw_circle(Vector2(x, y), 1 + 5.4 * (.5 + .5 * sin(x * .012 + 2 * sin(y * .008)) * cos(y * .011 + sin(x * .006))), Color("2b2622"))
func sheet(c):
	var ink = Color("2a241d")
	for y in range(40, 1000, 118):
		for k in 5: c.draw_line(Vector2(0, y + k * 13), Vector2(1024, y + k * 13), ink, 2)
		var x = 40.0
		while x < 1000:
			var n = y + 58 - int(R.randf() * 11) * 6.5; c.draw_set_transform(Vector2(x, n), -.35, Vector2(1, .7)); c.draw_circle(Vector2.ZERO, 9.2, ink); c.draw_set_transform(Vector2.ZERO); c.draw_line(Vector2(x + 8, n), Vector2(x + 8, n - 44), ink, 3)
			if R.randf() < .4: c.draw_line(Vector2(x + 8, n - 44), Vector2(x + 24, n - 30), ink, 4)
			x += 26 + R.randf() * 34
		for q in [0, 340, 690]: c.draw_rect(Rect2(q + 12, y, 3, 52), ink)
func glyphs(c):
	for i in 26: c.draw_set_transform(Vector2(R.randf(), R.randf()) * 1024, (R.randf() - .5) * 1.2); txt(c, pick([font("Impact"), font("Georgia", 900), font("Arial Black", 900), font("Times New Roman", 900)]), -60, 60, pick("DADAUOR7&?!K83".split("")), 120 + R.randf() * 220, Color(pick(["2a2019", "8f2a20", "e8dcc0", "6a4a2a", "2f4a5a"]), .75))
	c.draw_set_transform(Vector2.ZERO)
func engrave(c):
	for i in 128:
		var p := PackedVector2Array()
		for x in range(0, 1033, 8): p.append(Vector2(x, i * 8 + 10 * sin(x * .012 + i * .09) + 6 * sin(x * .031 - i * .05)))
		c.draw_polyline(p, Color("33291f"), 1.2 + 2.6 * (.5 + .5 * sin(i * .21)), true)
func chart(c):
	for i in 16:
		var p := PackedVector2Array(); var q = Vector2(R.randf(), R.randf()) * 1024; var a = R.randf() * 6
		for k in 60: p.append(q); a += (R.randf() - .5) * .8; q += Vector2.from_angle(a) * 26
		c.draw_polyline(p, Color(pick(["8a6a4a", "5f7f8a", "a8442f"])), 1.5 + R.randf() * 5, true)
	for i in range(0, 1024, 128): c.draw_line(Vector2(i, 0), Vector2(i, 1024), Color("3c3c2859"), 1.5); c.draw_line(Vector2(0, i), Vector2(1024, i), Color("3c3c2859"), 1.5)
	for i in 40: txt(c, font("Georgia", 400, true), R.randf() * 900, R.randf() * 1024, pick(["Upper Nowhere", "Port Mistake", "Lake Maybe", "North South", "Little Error", "Bad Oracle", "Mount Elbow", "Here"]), 18 + R.randf() * 20, "2f2a20")
func dials(c):
	var ink = Color("1c1814"); var dk = Color("3a332a")
	for i in 9:
		var o = Vector2(i % 3 * 341 + 170, i / 3 * 341 + 170); c.draw_set_transform(o)
		if i % 2 == 0:
			c.draw_circle(Vector2.ZERO, 158, Color("f6ecd2")); c.draw_arc(Vector2.ZERO, 156, 0, TAU, 64, ink, 10, true)
			for k in 60: var u = Vector2.from_angle(k * TAU / 60); c.draw_line(u * 146, u * (122 if k % 5 == 0 else 134), ink, 8 if k % 5 == 0 else 3)
			for k in range(1, 13): var t = "FISH" if k == 7 else str(13 - k); txt(c, font("Georgia", 700), sin(k * PI / 6) * 104 - wid(font("Georgia", 700), t, 34) / 2, -cos(k * PI / 6) * 104 + 12, t, 34, ink)
			for q in [[1.1 + i, 96], [3.7 + i, 66]]: c.draw_line(Vector2.ZERO, Vector2.from_angle(q[0]) * q[1], ink, 9)
		else:
			var p := PackedVector2Array()
			for k in 48: p.append(Vector2.from_angle(k * TAU / 48) * (158 if (k >> 1) % 2 else 130))
			c.draw_colored_polygon(p, dk); c.draw_circle(Vector2.ZERO, 100, Color("c8a25a"))
			for k in 6: c.draw_circle(Vector2.from_angle(k * TAU / 6) * 64, 20, dk)
			c.draw_circle(Vector2.ZERO, 24, dk)
	c.draw_set_transform(Vector2.ZERO)
# ---- titles, 1100 x 330. The text line is at y = 200
func mask(t: String, f: Font, z: int, x: float, y: float) -> Image: return await render(1100, 330, func(c): txt(c, f, x, y, t, z, Color.WHITE))
func t_point():
	var m = await mask("Pointillism", font("Georgia", 700), 138, 60, 200); var d = [[], []]; var C = ["f6f0dc", "fbe08a", "f7b36b", "f3cfd6", "ffffff", "f6e9b4"]; var D = ["3a3f9a", "5b3a8c", "1f5f8c", "8a2f6a"]; var on = func(x, y): return x >= 0 and y >= 0 and x < 1100 and y < 330 and m.get_pixel(x, y).a > .5
	for i in 30000:
		var x = R.randf() * 1100; var y = 40 + R.randf() * 230
		if on.call(x, y): d[1].append([x, y, pick(C)])
		elif range(8).any(func(k): var q = Vector2.from_angle(k * TAU / 8) * 8; return on.call(x + q.x, y + q.y)): d[0].append([x, y, pick(D)])
	return await render(1100, 330, func(c): for l in d: for q in l: c.draw_set_transform(Vector2(q[0], q[1]), R.randf() * 6.3, Vector2(1, .66)); c.draw_circle(Vector2.ZERO, 5.8, Color(q[2])))
func t_wood():
	return await render(1100, 330, func(c):
		var cr = Color("f3e8d0"); var ink = Color("1b2745"); c.draw_colored_polygon(PackedVector2Array([Vector2(54, 62), Vector2(150, 58), Vector2(153, 262), Vector2(51, 265)]), Color("c5342c")); c.draw_rect(Rect2(63, 71, 79, 182), cr, false, 3); c.draw_colored_polygon(PackedVector2Array([Vector2(72, 236), Vector2(96, 158), Vector2(110, 158), Vector2(134, 236)]), cr); c.draw_circle(Vector2(121, 116), 13, cr)
		var f = font("Segoe Print", 700); for q in [["Woodblock", 144], ["Print", 250]]: c.draw_string_outline(f, Vector2(182, q[1]), q[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 106, 22, cr); txt(c, f, 182, q[1], q[0], 106, ink))
func t_tene():
	var f = font("Palatino Linotype"); var m = await mask("Tenebrism", f, 150, 60, 200); var o = await render(1100, 330, func(c): for i in 7: c.draw_string_outline(f, Vector2(66, 205), "Tenebrism", HORIZONTAL_ALIGNMENT_LEFT, -1, 150, 34 - i * 5, Color(0, 0, 0, .16)))
	var g = Gradient.new(); g.offsets = PackedFloat32Array([0, .35, .75, 1]); g.colors = PackedColorArray([Color("fff2cc"), Color("e6a848"), Color("7a4a20"), Color("2a180c")]); var im = Image.create(1100, 330, false, Image.FORMAT_RGBA8)
	for y in 330:
		for x in 1100:
			var a = m.get_pixel(x, y).a; var k = g.sample((x - 60) / 720.0)
			if y > 232 and y < 236 and x > 62 and x < 790: a = 1.0
			im.set_pixel(x, y, o.get_pixel(x, y).blend(Color(k.r, k.g, k.b, a)))
	return im
func t_deco():
	var f = font("Broadway"); var m = await mask("ART DECO", f, 118, 84, 206); var gold = Color("e2b13c"); var N = Color("12163a")
	var b = await render(1100, 330, func(c):
		for i in range(-14, 15): var a = i * .098; var l = 236 - absf(i) * 4 + (-26 if i % 2 else 0); c.draw_line(Vector2(410 + sin(a) * 60, 212 - cos(a) * 40), Vector2(410 + sin(a) * l * 1.32, 212 - cos(a) * l * .84), gold if i % 2 else N, 7 if i % 2 else 17)
		c.draw_colored_polygon(PackedVector2Array([Vector2(70, 104), Vector2(760, 104), Vector2(800, 144), Vector2(800, 222), Vector2(30, 222), Vector2(30, 144)]), N); for q in [[0, 228, 830, 7], [30, 241, 770, 4], [70, 251, 690, 3]]: c.draw_rect(Rect2(q[0], q[1], q[2], q[3]), gold))
	for y in range(90, 225):
		for x in 1100: var a = m.get_pixel(x, y).a; if a > 0: var t = (y - 118) / 90.0; var k = Color("fff0b8").lerp(gold, clampf(t * 2, 0, 1)) if t < .5 else Color("a8702a").lerp(Color("f6d578"), clampf(t * 2 - 1, 0, 1)); b.set_pixel(x, y, b.get_pixel(x, y).blend(Color(k.r, k.g, k.b, a)))
	return b
func t_op(): # rings around the letters: a distance map
	var m = await mask("Op Art", font("Arial Black", 900), 150, 90, 200); var D := PackedFloat32Array(); D.resize(1100 * 330); var S = 1.4142; var im = Image.create(1100, 330, false, Image.FORMAT_RGBA8)
	for i in D.size(): D[i] = 0.0 if m.get_pixel(i % 1100, i / 1100).a > .5 else 1e4
	for y in range(1, 330):
		for x in range(1, 1099): var i = y * 1100 + x; D[i] = minf(minf(minf(D[i], D[i - 1] + 1), D[i - 1100] + 1), minf(D[i - 1101] + S, D[i - 1099] + S))
	for y in range(328, -1, -1):
		for x in range(1098, 0, -1): var i = y * 1100 + x; D[i] = minf(minf(minf(D[i], D[i + 1] + 1), D[i + 1100] + 1), minf(D[i + 1101] + S, D[i + 1099] + S))
	for i in D.size(): var d = D[i]; var v = .03 if d == 0 else clampf(sin(d / 9 * TAU + PI) * 4 + .5, 0, 1); im.set_pixel(i % 1100, i / 1100, Color(v, v, v, clampf(46 - d, 0, 1)))
	return im
func t_dada():
	var F = [[font("Impact"), 150], [font("Times New Roman", 700), 172], [font("Arial Black", 900), 128], [font("Georgia", 700, true), 166]]; var B = [["c8301f", "f6ecd2"], ["f3ead2", "1c1814"], ["1c1814", "f3ead2"], ["e0b03a", "1c1814"]]; var O = PackedVector2Array([Vector2(-78, -92), Vector2(-20, -88), Vector2(30, -94), Vector2(80, -90), Vector2(76, -20), Vector2(82, 40), Vector2(77, 92), Vector2(0, 88), Vector2(-40, 94), Vector2(-80, 89), Vector2(-75, 10)])
	return await render(1100, 330, func(c):
		for i in 4:
			var o = Vector2(130 + i * 178, 150 + [8, -14, 12, -4][i]); var a = [-.09, .07, -.04, .12][i]
			for k in 5: c.draw_set_transform(o + Vector2(9, 11), a, Vector2.ONE * (1.06 - k * .02)); c.draw_colored_polygon(O, Color(0, 0, 0, .13))
			c.draw_set_transform(o, a); c.draw_colored_polygon(O, Color("fbf6e8")); c.draw_rect(Rect2(-71, -84, 143, 168), Color(B[i][0])); var t = "DADA"[i]; txt(c, F[i][0], -wid(F[i][0], t, F[i][1]) / 2, 56, t, F[i][1], B[i][1]))
