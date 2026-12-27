# Calculates all geometry, brush points, the dog and the path map one time, and saves them in baked/. godot --headless --path godot -s bake.gd -- point wood ...
extends SceneTree
const Y = preload("res://layout.gd")
const Geo = preload("res://geo.gd")
const Dog = preload("res://dog.gd")
func save(n: String, d): var f = FileAccess.open_compressed("res://baked/%s.bin" % n, FileAccess.WRITE, FileAccess.COMPRESSION_ZSTD); f.store_var(d); f.close()
func _init():
	var a = OS.get_cmdline_user_args(); var th = []
	for n in a: var t = Thread.new(); t.start({ "dog": dog, "path": path }.get(n, one.bind(n))); th.append(t)
	for t in th: t.wait_to_finish()
	quit()
func path():
	var f := PackedFloat32Array()
	for j in 672:
		for i in 480: var q = Y.info(-30 + (i + .5) / 480 * 60, -70 + (j + .5) / 672 * 84); f.append(q.x); f.append(q.y)
	var h = FileAccess.open("res://baked/path.bin", FileAccess.WRITE); h.store_buffer(f.to_byte_array()); h.close()
func dog():
	var d = Dog.mesh(); var g = d.g; var b: PackedByteArray = g.bytes(); var v := PackedByteArray(); var w: PackedByteArray
	for i in g.P.size(): v.append_array(b.slice(i * 40, i * 40 + 40)); w = d.BI.slice(i * 4, i * 4 + 4).to_byte_array(); v.append_array(w); v.append_array(d.BW.slice(i * 4, i * 4 + 4).to_byte_array())
	save("dog", { v = v, i = g.I.to_byte_array(), P = g.P, N = g.N, M = g.M, I = g.I, BI = d.BI, BW = d.BW }); print("dog ", g.P.size(), " vertices")
func one(n: String):
	var t0 = Time.get_ticks_msec(); var S = load("res://styles/%s.gd" % n).new(); var g = Geo.new(); S.build(g); var gg = Geo.new(); S.gate(gg); var D = { v = g.bytes(), i = g.I.to_byte_array(), gv = gg.bytes(), gi = gg.I.to_byte_array() }; var c = {}; var t1 = Time.get_ticks_msec()
	if S.dabs: sample(S, g, gg, D, c)
	save(n, D); print(n, " vertices ", g.P.size(), " dabs ", c, " ms ", t1 - t0, " + ", Time.get_ticks_msec() - t1)
# points on all surfaces. W = the largest world size of a dab at which this point is still shown
var out_p: PackedFloat32Array
func sample(S, g, gg, D: Dictionary, cnt: Dictionary):
	var d = S.dabs; var R = RandomNumberGenerator.new(); R.seed = 99; var px0: float = d.px[0]; var px1: float = d.px[1]; var px2: float = d.px[2]; var w = func(z): return (px0 + px1 * exp(-z / px2)) * z / 1158.0
	var sp := StreamPeerBuffer.new()
	var n: int = d.sky
	for i in n: var y = -.12 + 1.1 * R.randf(); var a = R.randf() * TAU; var c = sqrt(maxf(0, 1 - y * y)); sp.put_float(sin(a) * c); sp.put_float(y); sp.put_float(-cos(a) * c); sp.put_u32(128 | 128 << 8 | (R.randi() & 255) << 24); sp.put_float(1e9)
	D.d0 = sp.data_array; cnt.sky = n; sp = StreamPeerBuffer.new(); surf(S, g, null, sp, R, w, cnt); surf(S, gg, null, sp, R, w, cnt)
	S.extra_dabs(func(x, y, z, id, r, nx, nz, W): sp.put_float(x); sp.put_float(y); sp.put_float(z); sp.put_u32(int((nx * .5 + .5) * 255) | int((nz * .5 + .5) * 255) << 8 | id << 16 | int(clampf(r, 0, .999) * 256) << 24); sp.put_float(W), w, R)
	D.d1 = sp.data_array; cnt.world = D.d1.size() / 20; sp = StreamPeerBuffer.new(); var dg = FileAccess.open_compressed("res://baked/dog.bin", FileAccess.READ, FileAccess.COMPRESSION_ZSTD).get_var(); surf(S, dg, dg, sp, R, w, {}); D.d2 = sp.data_array; cnt.dog = D.d2.size() / 28
func surf(S, g, skin, sp: StreamPeerBuffer, R: RandomNumberGenerator, w: Callable, cnt: Dictionary):
	var d = S.dabs; var P: PackedVector3Array = g.P; var N: PackedVector3Array = g.N; var M: PackedVector2Array = g.M; var I: PackedInt32Array = g.I; var cover: float = d.cover; var size: Dictionary = d.get("size", {}); var dens: Dictionary = d.get("dens", {})
	for t in range(0, I.size(), 3):
		var ia = I[t]; var ib = I[t + 1]; var ic = I[t + 2]; var id = int(M[ia].x); var A = P[ia]; var B = P[ib]; var C = P[ic]; var ar = (B - A).cross(C - A).length() / 2
		if ar < 1e-7: continue
		var c = (A + B + C) / 3; var z0 = 3.0
		if skin == null:
			var zz = clampf(c.z + 3.4, -Y.L, 1.5); var dx = absf(c.x - Y.px(zz)); z0 = maxf(maxf(Vector2(dx, c.z - zz).length(), 3.6), dx * 1.5)
			if id == Y.GRASS and z0 > 30: continue
			if id == Y.SEA and Y.ground(c.x, c.z) > Y.SEAY + .5 or id == Y.GROUND and maxf(A.y, maxf(B.y, C.y)) < Y.SEAY: continue
		var wd: float = w.call(z0) * size.get(id, 1.0); var gz = clampf(2.2 / z0 + .16, .2, 1) if id == Y.PATH or id == Y.GROUND or id == Y.SEA else 1.0; var q = ar * cover * dens.get(id, 1.0) * gz / (wd * wd); var k = int(q) + (1 if R.randf() < fmod(q, 1) else 0)
		cnt[id] = cnt.get(id, 0) + k; var na = N[ia]; var nb = N[ib]; var nc = N[ic]
		for j in k:
			var u = R.randf(); var v = R.randf()
			if u + v > 1: u = 1 - u; v = 1 - v
			var s = 1 - u - v; var x = A * s + B * u + C * v; var n = na * s + nb * u + nc * v; var i2 = id
			if id == Y.GROUND: var pd = Y.info(x.x, x.z); if absf(pd.x) < Y.HW + (R.randf() - .5) * .22 and pd.y < Y.L + Y.BL: i2 = Y.PATH
			n /= maxf(absf(n.x) + absf(n.y) + absf(n.z), 1e-6); var ex = n.x; var ez = n.z
			if n.y < 0: ex = (1 - absf(n.z)) * (-1 if n.x < 0 else 1); ez = (1 - absf(n.x)) * (-1 if n.z < 0 else 1)
			sp.put_float(x.x); sp.put_float(x.y); sp.put_float(x.z); sp.put_u32(int((ex * .5 + .5) * 255) | int((ez * .5 + .5) * 255) << 8 | i2 << 16 | (R.randi() & 255) << 24); sp.put_float(wd / sqrt(R.randf() + 1e-4))
			if skin != null:
				var m = ia if s >= u and s >= v else (ib if u >= v else ic)
				for h in 4: sp.put_u8(int(skin.BI[m * 4 + h]))
				for h in 4: sp.put_u8(int(skin.BW[m * 4 + h] * 255 + .5))
