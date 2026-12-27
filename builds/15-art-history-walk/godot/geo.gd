# Mesh builder. A vertex has position, normal, uv in metres (u = along the grain) and m = (semantic ID, random number).
var P := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array(); var M := PackedVector2Array(); var I := PackedInt32Array()
var R := RandomNumberGenerator.new()
func _init(): R.seed = 77
func n() -> int: return P.size()
func setr(count: int, r: float): # a new random number for the last vertices
	for i in range(P.size() - count, P.size()): M[i].y = r
func surf(nu: int, nv: int, f: Callable, id: int, uv = null, r := -1.0): # f(u, v) -> Vector3, smooth normals
	if r < 0: r = R.randf()
	var o = P.size(); var w = nv + 1; var p := PackedVector3Array(); p.resize((nu + 1) * w); var m = Vector2(id, r)
	for i in nu + 1:
		for j in w:
			var u = float(i) / nu; var v = float(j) / nv; var q: Vector3 = f.call(u, v); p[i * w + j] = q; U.append(uv.call(u, v, q) if uv else Vector2(q.x, q.y)); M.append(m)
	for i in nu + 1:
		var a = mini(i + 1, nu) * w; var b = maxi(i - 1, 0) * w; var c = i * w
		for j in w:
			var k = (p[a + j] - p[b + j]).cross(p[c + mini(j + 1, nv)] - p[c + maxi(j - 1, 0)]); var l = k.length(); N.append(k / l if l > 1e-9 else Vector3.UP)
	P.append_array(p)
	for i in nu:
		for j in nv: var a = o + i * w + j; var b = a + w; I.append_array([a, b, a + 1, b, b + 1, a + 1])
func quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, id: int, uvs = null, r := -1.0, nn = null):
	if r < 0: r = R.randf()
	var o = P.size(); var k = nn if nn != null else (b - a).cross(d - a).normalized(); var w = a.distance_to(b); var h = a.distance_to(d); var q = uvs if uvs else [Vector2(0, 0), Vector2(w, 0), Vector2(w, h), Vector2(0, h)]; var e = [a, b, c, d]
	for i in 4: P.append(e[i]); N.append(k); U.append(q[i]); M.append(Vector2(id, r))
	I.append_array([o, o + 1, o + 2, o, o + 2, o + 3])
func box(C: Vector3, s: Vector3, id: int, B := Basis.IDENTITY, r := -1.0): # centre, full size
	if r < 0: r = R.randf()
	for k in 3:
		for sg in [-1.0, 1.0]:
			var a = (k + 1) % 3; var b = (k + 2) % 3; var l = a if s[a] >= s[b] else b; var w = b if l == a else a
			var n0 = B[k] * sg; var F = C + n0 * s[k] / 2; var x = B[l] * s[l] / 2; var y = B[w] * s[w] / 2; var o = r * 9
			quad(F - x - y, F + x - y, F + x + y, F - x + y, id, [Vector2(o, 0), Vector2(o + s[l], 0), Vector2(o + s[l], s[w]), Vector2(o, s[w])], r, n0)
func tube(pts: Array, rad, id: int, seg := 8, cap := true, r := -1.0): # rad = number or f(t)
	var n0 = pts.size(); var F = []; var ls = [0.0]
	for i in range(1, n0): ls.append(ls[-1] + pts[i].distance_to(pts[i - 1]))
	var side = null
	for i in n0:
		var d: Vector3 = (pts[mini(i + 1, n0 - 1)] - pts[maxi(i - 1, 0)]).normalized()
		if side == null: side = Vector3.RIGHT if absf(d.y) > .9 else d.cross(Vector3.UP).normalized()
		side = (side - d * side.dot(d)).normalized(); F.append([side, d.cross(side)])
	var LL = ls[-1]; var o0 = R.randf() * 9; var fr = rad if rad is Callable else (func(_t): return rad)
	var mid = fr.call(.5) * TAU
	surf(n0 - 1, seg, func(u, v): var i = roundi(u * (n0 - 1)); var a = (0.0 if v == 1 else v) * -TAU; var q = fr.call(ls[i] / LL); return pts[i] + (F[i][0] * cos(a) + F[i][1] * sin(a)) * q, id, func(u, v, _q): return Vector2(o0 + ls[roundi(u * (n0 - 1))], v * mid), r)
	var w = seg + 1; var b = P.size() - n0 * w
	for i in n0: var a = b + i * w; var m = (N[a] + N[a + seg]).normalized(); N[a] = m; N[a + seg] = m
	if cap:
		for e in [0, n0 - 1]:
			var q = fr.call(1.0 if e else 0.0)
			if q < .004: continue
			var o = P.size(); var d = (pts[e] - pts[n0 - 2 if e else 1]).normalized(); var rr = R.randf() if r < 0 else r
			for k in seg: var a = k * TAU / seg; P.append(pts[e] + (F[e][0] * cos(a) + F[e][1] * sin(a)) * q); N.append(d); U.append(Vector2(cos(a), sin(a)) * q); M.append(Vector2(id, rr))
			for k in range(1, seg - 1): I.append_array([o, o + k, o + k + 1])
func cyl(a: Vector3, b: Vector3, r0: float, r1: float, id: int, seg := 10, r := -1.0): tube([a, b], func(t): return lerpf(r0, r1, t), id, seg, true, r)
func lathe(pr: Array, at: Vector3, id: int, seg := 12, s := 1.0, B := Basis.IDENTITY, r := -1.0): # pr = [[radius, height], ...]
	var n0 = pr.size(); var l = [0.0]
	for i in range(1, n0): l.append(l[-1] + Vector2(pr[i][0] - pr[i - 1][0], pr[i][1] - pr[i - 1][1]).length())
	surf(n0 - 1, seg, func(u, v): var p = pr[roundi(u * (n0 - 1))]; var a = (0.0 if v == 1 else v) * TAU; return at + B * Vector3(cos(a) * p[0], p[1], sin(a) * p[0]) * s, id, func(u, v, _q): return Vector2(l[roundi(u * (n0 - 1))] * s, v * 1.2), r)
# flat polygon with thickness (cut card). pts are in the x-y plane, B turns it
func card(pts: Array, at: Vector3, id: int, B := Basis.IDENTITY, s := 1.0, t := .03, r := -1.0):
	var p := PackedVector2Array()
	for a in pts: p.append((a if a is Vector2 else Vector2(a[0], a[1])) * s)
	if Geometry2D.is_polygon_clockwise(p): p.reverse()
	var tr = Geometry2D.triangulate_polygon(p); var rr = r if r >= 0 else R.randf()
	for sg in [1.0, -1.0]:
		var o = P.size()
		for a in p: P.append(at + B * Vector3(a.x, a.y, sg * t / 2)); N.append(B * Vector3(0, 0, sg)); U.append(a); M.append(Vector2(id, rr))
		for i in tr: I.append(o + i)
	for i in p.size():
		var a = p[i]; var b = p[(i + 1) % p.size()]; quad(at + B * Vector3(a.x, a.y, -t / 2), at + B * Vector3(b.x, b.y, -t / 2), at + B * Vector3(b.x, b.y, t / 2), at + B * Vector3(a.x, a.y, t / 2), id, [a, b, b, a], rr)
func field(X: Array, Z: Array, h: Callable, id: int): # height field on a stretched grid
	surf(Z.size() - 1, X.size() - 1, func(u, v): var x = X[roundi(v * (X.size() - 1))]; var z = Z[roundi(u * (Z.size() - 1))]; return Vector3(x, h.call(x, z), z), id, func(_u, _v, q): return Vector2(q.x, q.z), 0.0)
func bytes() -> PackedByteArray: # 10 floats for each vertex
	var f := PackedFloat32Array(); f.resize(P.size() * 10); var k = 0
	for i in P.size(): var p = P[i]; var q = N[i]; var u = U[i]; var m = M[i]; f[k] = p.x; f[k + 1] = p.y; f[k + 2] = p.z; f[k + 3] = q.x; f[k + 4] = q.y; f[k + 5] = q.z; f[k + 6] = u.x; f[k + 7] = u.y; f[k + 8] = m.x; f[k + 9] = m.y; k += 10
	return f.to_byte_array()
static func spline(p: Array, n0: int) -> Array: # Catmull-Rom curve
	var r = []; var m = p.size() - 1
	for i in n0 + 1:
		var t = float(i) / n0 * m; var k = mini(int(t), m - 1); var a: Vector3 = p[k]; var b: Vector3 = p[k + 1]; r.append(a.cubic_interpolate(b, p[k - 1] if k > 0 else a * 2 - b, p[k + 2] if k + 2 <= m else b * 2 - a, t - k))
	return r
